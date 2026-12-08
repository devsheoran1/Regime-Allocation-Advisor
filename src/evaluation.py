"""Performance metrics, forecast-accuracy tests and robustness statistics."""
import numpy as np
import pandas as pd

from . import config as C


def monthly(r):
    return (1 + r).groupby([r.index.year, r.index.month]).prod() - 1


def perf(r, rf, turnover=None, gross=None):
    """Headline statistics of a daily net return series."""
    ex = r - rf.reindex(r.index)
    years = len(r) / 252
    cagr = (1 + r).prod() ** (1 / years) - 1
    vol = r.std() * np.sqrt(252)
    sharpe = ex.mean() / ex.std() * np.sqrt(252)
    down = ex[ex < 0].std() * np.sqrt(252)
    wealth = (1 + r).cumprod()
    dd = wealth / wealth.cummax() - 1
    m = monthly(r)
    var5 = m.quantile(0.05)
    roll = r.rolling(63).std() * np.sqrt(252)
    out = {
        "CAGR %": 100 * cagr, "Vol %": 100 * vol, "Sharpe": sharpe,
        "Sortino": ex.mean() * 252 / down, "Max DD %": 100 * dd.min(),
        "Calmar": cagr / abs(dd.min()), "Worst month %": 100 * m.min(),
        "CVaR 5% (monthly) %": 100 * m[m <= var5].mean(),
        "Vol of 3m vol %": 100 * roll.std(),
    }
    if turnover is not None:
        out["Turnover /yr"] = turnover.sum() / years
    if gross is not None:
        out["Avg gross"] = gross.mean()
    return out


def drawdown(r):
    w = (1 + r).cumprod()
    return w / w.cummax() - 1


def qlike(real_vol, fc_vol):
    """QLIKE loss on variances (Patton 2011): robust to noise in the realised proxy."""
    ratio = real_vol ** 2 / fc_vol ** 2
    return ratio - np.log(ratio) - 1


def diebold_mariano(loss_a, loss_b, lag=3):
    """DM test of equal accuracy. Positive statistic: model b is more accurate.
    Newey-West variance with `lag` lags (targets of adjacent months barely overlap)."""
    d = (loss_a - loss_b).dropna().values
    n = len(d)
    dc = d - d.mean()
    gamma = [dc @ dc / n] + [dc[k:] @ dc[:-k] / n for k in range(1, lag + 1)]
    var = gamma[0] + 2 * sum((1 - k / (lag + 1)) * gamma[k] for k in range(1, lag + 1))
    stat = d.mean() / np.sqrt(var / n)
    from scipy.stats import norm
    return stat, 2 * (1 - norm.cdf(abs(stat)))


def sharpe_diff_bootstrap(ra, rb, rf, n_boot=2000, block=63, seed=C.SEED):
    """Stationary-block bootstrap of the Sharpe difference (a minus b), daily data."""
    ea = (ra - rf.reindex(ra.index)).values
    eb = (rb - rf.reindex(rb.index)).values
    n = len(ea)
    rng = np.random.default_rng(seed)
    sr = lambda x: x.mean() / x.std() * np.sqrt(252)
    obs = sr(ea) - sr(eb)
    diffs = np.empty(n_boot)
    for b in range(n_boot):
        idx = np.empty(n, dtype=int)
        i = 0
        while i < n:
            s = rng.integers(n)
            L = rng.geometric(1 / block)
            seg = (s + np.arange(L)) % n
            idx[i:i + L] = seg[: n - i]
            i += L
        diffs[b] = sr(ea[idx]) - sr(eb[idx])
    p_one_sided = np.mean(diffs <= 0)
    return obs, np.percentile(diffs, [2.5, 97.5]), p_one_sided


PERIODS = {
    "Pre-crisis 2006-07": ("2006-01-01", "2007-09-30"),
    "GFC Oct07-Mar09": ("2007-10-01", "2009-03-31"),
    "Recovery 2009-19": ("2009-04-01", "2019-12-31"),
    "Covid Feb-Apr 2020": ("2020-02-01", "2020-04-30"),
    "Rates shock 2022": ("2022-01-01", "2022-12-31"),
    "2023-2026": ("2023-01-01", "2026-12-31"),
}


def period_table(series, rf):
    rows = {}
    for name, r in series.items():
        row = {}
        for p, (a, b) in PERIODS.items():
            x = r.loc[a:b]
            if len(x) < 20:
                row[p] = np.nan
                continue
            ann = len(x) >= 200
            tot = (1 + x).prod() - 1
            row[p] = 100 * ((1 + tot) ** (252 / len(x)) - 1 if ann else tot)
        rows[name] = row
    return pd.DataFrame(rows).T
