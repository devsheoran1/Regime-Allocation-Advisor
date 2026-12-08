"""Features and targets for the volatility models, and inputs for the regime model.

Every feature at date t uses returns up to and including the close of t.
The target at date t is the realised volatility of the NEXT 21 trading days.
"""
import numpy as np
import pandas as pd

from . import config as C

EPS = 1e-8


def realised_vol(rets, window):
    """Annualised realised volatility over the last `window` days (root mean square)."""
    return np.sqrt(252 * (rets ** 2).rolling(window).mean())


def ewma_vol(rets, lam=C.EWMA_LAMBDA):
    """RiskMetrics EWMA volatility, annualised: s2_t = lam*s2_{t-1} + (1-lam)*r_t^2."""
    var = (rets ** 2).ewm(alpha=1 - lam, adjust=False).mean()
    return np.sqrt(252 * var)


def future_vol(rets, h=C.HORIZON):
    """Target: realised volatility over days t+1..t+h (annualised). NaN at the end."""
    sq = rets ** 2
    fwd = sq[::-1].rolling(h).mean()[::-1].shift(-1)
    return np.sqrt(252 * fwd)


def market_state(rets, state):
    """Daily inputs of the regime model, all known at the close of day t."""
    eq, cr, tr = rets[C.EQUITY], rets.get("VWEHX"), rets.get("VFITX")
    s = pd.DataFrame(index=rets.index)
    s["eq_ret_21"] = (1 + eq).rolling(21).apply(np.prod, raw=True) - 1
    s["eq_logvol_21"] = np.log(realised_vol(eq, 21) + EPS)
    s["log_vix"] = np.log(state["vix"])
    s["term"] = state["term"]
    if cr is not None and tr is not None:
        # credit stress proxy: high-yield minus Treasury return over the last quarter
        s["credit_63"] = (cr - tr).rolling(63).sum()
    return s


def vol_panel(rets, state, regime_prob=None):
    """Long panel (date, asset) with HAR-type features and the target log volatility."""
    frames = []
    vix = np.log(state["vix"])
    for k, a in enumerate(rets.columns):
        r = rets[a]
        f = pd.DataFrame(index=rets.index)
        f["asset"] = a
        f["asset_id"] = k
        f["lv_5"] = np.log(realised_vol(r, 5) + EPS)
        f["lv_21"] = np.log(realised_vol(r, 21) + EPS)
        f["lv_63"] = np.log(realised_vol(r, 63) + EPS)
        f["lv_126"] = np.log(realised_vol(r, 126) + EPS)
        f["lv_ewma"] = np.log(ewma_vol(r) + EPS)
        f["ret_21"] = r.rolling(21).sum()          # leverage effect: falls raise vol
        f["log_vix"] = vix
        f["term"] = state["term"]
        if regime_prob is not None:
            f["p_turb"] = regime_prob.reindex(rets.index)
        f["y"] = np.log(future_vol(r) + EPS)
        frames.append(f)
    panel = pd.concat(frames)
    panel.index.name = "date"
    panel = panel.reset_index()
    return panel.set_index(["date", "asset"]).sort_index()
