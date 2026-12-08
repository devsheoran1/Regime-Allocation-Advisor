"""Portfolio construction and a daily backtest with costs, execution lag and leverage.

Construction at each month-end t:
  1. Covariance  Sigma = D R D, with D the forecast volatilities of the assets and
     R a correlation matrix (trailing 252 days, or the regime mixture below).
  2. Equal-risk-contribution (risk parity) weights from Sigma.
  3. Volatility targeting: scale the weights so the forecast portfolio volatility is
     10% a year, with gross exposure capped at 1.5. The rest is cash (or borrowing).

Regime correlations: correlations are higher in turbulent markets. With p the real-time
probability of the turbulent regime, R = p R_turb + (1 - p) R_calm, where R_turb and
R_calm are correlations of all past days weighted by each day's regime probability.
"""
import numpy as np
import pandas as pd

from . import config as C


def erc_weights(cov, iters=500, tol=1e-10):
    """Equal risk contribution weights (long only, sum to one), cyclical coordinate descent."""
    n = len(cov)
    w = 1 / np.sqrt(np.diag(cov))
    w = w / w.sum()
    b = np.full(n, 1 / n)
    for _ in range(iters):
        w_old = w.copy()
        for i in range(n):
            c = cov[i] @ w - cov[i, i] * w[i]
            w[i] = (-c + np.sqrt(c * c + 4 * cov[i, i] * b[i])) / (2 * cov[i, i])
        if np.max(np.abs(w - w_old)) < tol:
            break
    return w / w.sum()


def weighted_corr(x, wts):
    wts = wts / wts.sum()
    m = (x * wts[:, None]).sum(0)
    xc = x - m
    cov = (xc * wts[:, None]).T @ xc
    d = np.sqrt(np.diag(cov))
    return cov / np.outer(d, d)


def target_weights(rets, rebal_dates, vols, method, prob=None, hist=None, refits=None,
                   target=C.TARGET_VOL, max_gross=C.MAX_GROSS):
    """Risky-asset weights decided at each rebalance date. Cash is 1 - sum(weights)."""
    assets = list(rets.columns)
    n = len(assets)
    W = {}
    for t in rebal_dates:
        if method == "60/40":
            w = np.zeros(n); w[assets.index(C.EQUITY)] = .6; w[assets.index(C.BOND)] = .4
            W[t] = w; continue
        if method == "1/N":
            W[t] = np.full(n, 1 / n); continue
        model, corr_kind, scale = method
        past = rets.loc[:t]
        R = np.corrcoef(past.iloc[-C.CORR_WINDOW:].values.T)
        if corr_kind == "regime":
            d = max(r for r in refits if r <= t)
            p_hist = hist[d].reindex(past.index).fillna(0.5).values
            x = past.values
            R_t, R_c = weighted_corr(x, p_hist), weighted_corr(x, 1 - p_hist)
            p = float(prob.get(t, 0.5))
            R = p * R_t + (1 - p) * R_c
        v = vols.loc[t].reindex(assets)[model].values
        cov = np.outer(v, v) * R
        w = erc_weights(cov)
        if scale:
            k = target / np.sqrt(w @ cov @ w)
            w = w * min(k, max_gross)
        W[t] = w
    return pd.DataFrame(W, index=assets).T


def backtest(rets, rf, W, cost_bps=C.COST_BPS, lag=C.EXEC_LAG, spread=C.BORROW_SPREAD):
    """Daily returns net of costs. Weights decided at the close of t are traded at the
    close of t+lag; returns between are earned by the drifting old portfolio."""
    days = rets.index
    trade_on = {}
    for t, w in W.iterrows():
        p = days.get_loc(t) + lag
        if p < len(days):
            trade_on[days[p]] = w.values
    start = min(trade_on)
    R = rets.loc[start:].values
    RF = rf.loc[start:].values
    idx = days[days >= start]
    w = np.zeros(R.shape[1])
    out, turn, gross, held = [], [], [], []
    for k, day in enumerate(idx):
        cash = 1 - w.sum()
        cash_rate = RF[k] if cash >= 0 else RF[k] + spread / 252
        r = w @ R[k] + cash * cash_rate
        # drift
        val = w * (1 + R[k])
        tot = 1 + r
        w = val / tot
        cost = 0.0
        if day in trade_on:
            tgt = trade_on[day]
            tv = np.abs(tgt - w).sum()
            cost = tv * cost_bps / 1e4
            turn.append((day, tv))
            w = tgt.copy()
        out.append(r - cost)
        gross.append(np.abs(w).sum())
    res = pd.Series(out, index=idx)
    return res, pd.Series(dict(turn)), pd.Series(gross, index=idx)
