"""Allocation Lab (spec 7) and forward Monte Carlo with its calibration test (D32).

History mode is descriptive and uses hindsight on purpose (labelled as such). Strategy mode and
the Monte Carlo calibration use only data before each decision.
"""
import itertools

import numpy as np
import pandas as pd

from . import config as C
from .engine import PROFILES, BKT

STEP = 0.05


def grid():
    n = int(round(1 / STEP))
    out = []
    for c in itertools.combinations(range(n + len(BKT) - 1), len(BKT) - 1):
        parts = np.diff((-1,) + c + (n + len(BKT) - 1,)) - 1
        out.append(parts)
    return np.array(out, dtype=float) * STEP              # 53,130 x 6


def bucket_returns(U, ccy):
    """Six-bucket monthly returns in base currency `ccy`, common sample only (D32)."""
    R = U.monthly(ccy)
    eq = .60 * R["EQ_US"] + .25 * R["EQ_EU"] + .15 * R["EQ_IN"]
    bd = {"USD": R["BD_US"], "EUR": R["BD_EU"], "INR": R["BD_IN"]}[ccy]
    out = pd.DataFrame({"eq": eq, "bd": bd, "comm": R["COMM"], "re": R["RE"], "alt": R["ALT"],
                        "cash": U.cash_m[ccy].reindex(R.index)})
    out = out.dropna()
    return out[out.index <= pd.Period("2026-11", "M")]


def simulate(W, R, cash, cost_bps=C.COST_BPS):
    """Monthly-rebalanced returns of many mixes at once. W: (M x 6), R: (T x 6) incl. cash column.
    Returns net returns (T x M)."""
    T, M = R.shape[0], W.shape[0]
    out = np.empty((T, M))
    drift = W.copy()
    for t in range(T):
        turn = np.abs(W - drift)[:, :5].sum(1) if t else np.zeros(M)
        g = W @ R[t]
        out[t] = g - turn * cost_bps / 1e4
        drift = W * (1 + R[t]) / (1 + g)[:, None]
    return out


def metrics(ret, cash):
    """ret: (T x M) monthly, cash: (T,). Vectorised CAGR, vol, Sharpe, MaxDD, CVaR 5%."""
    T = ret.shape[0]
    ex = ret - cash[:, None]
    wealth = np.cumprod(1 + ret, axis=0)
    dd = (wealth / np.maximum.accumulate(wealth, axis=0) - 1).min(0)
    q = np.quantile(ret, 0.05, axis=0)
    cvar = np.where(ret <= q, ret, np.nan)
    return pd.DataFrame({"CAGR %": 100 * (wealth[-1] ** (12 / T) - 1), "Vol %": 100 * ret.std(0, ddof=1) * np.sqrt(12),
                         "Sharpe": ex.mean(0) / ex.std(0, ddof=1) * np.sqrt(12), "Max DD %": 100 * dd,
                         "CVaR 5% %": 100 * np.nanmean(cvar, 0)})


def ce_paths(ret, cash, gamma):
    ex = ret - cash[..., None] if ret.ndim == cash.ndim + 1 else ret - cash
    return 12 * ex.mean(-2) - gamma / 2 * 12 * ex.var(-2, ddof=1)


def candidates(G, met):
    """Columns of the heatmaps: profile mixes and standard mixes, plus three hindsight picks."""
    c = {f"{p} strategic": np.array(v[:6]) for p, v in PROFILES.items()}
    c["60/40"] = np.array([.6, .4, 0, 0, 0, 0])
    c["1/N (6 buckets)"] = np.full(6, 1 / 6)
    c["All equity"] = np.array([1., 0, 0, 0, 0, 0])
    c["25/25/25/25 eq-bd-comm-cash"] = np.array([.25, .25, .25, 0, 0, .25])
    c["Hindsight max Sharpe"] = G[met["Sharpe"].idxmax()]
    c["Hindsight min vol (no cash > 20%)"] = G[met["Vol %"].where(G[:, 5] <= .2).idxmin()]
    ok = met["Max DD %"] > -20
    c["Hindsight max CAGR with MaxDD > -20%"] = G[met["CAGR %"].where(ok).idxmax()]
    return c


def label_months(index, dates, labels):
    """Holding month m+1 gets the label known at the decision date of month m."""
    lab = pd.Series(labels.reindex(dates).values, index=[d.to_period("M") + 1 for d in dates])
    return lab.reindex(index)


# ------------------------------------------------------------------ bootstrap
def stationary_paths(n_obs, n_paths, length, block, rng, start_weights=None):
    idx = np.empty((n_paths, length), dtype=int)
    p = None if start_weights is None else start_weights / start_weights.sum()
    for i in range(n_paths):
        k = 0
        while k < length:
            s = rng.choice(n_obs, p=p)
            L = min(rng.geometric(1 / block), length - k)
            seg = np.arange(s, s + L)
            seg = seg[seg < n_obs]
            idx[i, k:k + len(seg)] = seg
            k += len(seg)
    return idx


def path_stats(port, cash, gamma):
    """port, cash: (paths x months)."""
    ce = 12 * (port - cash).mean(1) - gamma / 2 * 12 * (port - cash).var(1, ddof=1)
    w = np.cumprod(1 + port, axis=1)
    dd = (w / np.maximum.accumulate(w, axis=1) - 1).min(1)
    return ce, dd, w[:, -1]


def regime_weights(p_hist, p_now):
    p_hist = np.nan_to_num(p_hist, nan=0.5)
    return p_now * p_hist + (1 - p_now) * (1 - p_hist)
