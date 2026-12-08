"""Technical signals per bucket and the regime layer per region (spec 4, D28).

Every rolling statistic is backward-looking and is sampled at the decision date d, so a value
at d uses prices up to and including d only.
"""
import numpy as np
import pandas as pd

from .regimes import walk_forward_regimes, refit_dates
from .features import market_state
from .universe import BUCKETS, REGION

TECH = ["mom_1m", "mom_3m", "mom_12m", "mom_12_1x", "sma10_gap", "ma50_200", "dist_52wh",
        "rsi14", "macd", "bb_pctb", "rv_13w", "volvol"]


def _rsi(p, n=14):
    d = p.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def tech_features(U, dates):
    """Long frame indexed (date, bucket) with the spec-4 technicals on the local proxy."""
    cash = U.cash_m
    rows = []
    for b in BUCKETS:
        p = U.proxy_local[b].dropna()
        if p.empty:
            continue
        ccy = {"EU": "EUR", "IN": "INR"}.get(REGION[b], "USD")
        f = tech_one(p, dates, cash[ccy])
        f["bucket"] = b
        rows.append(f)
    out = pd.concat(rows)
    out.index.name = "date"
    return out.reset_index().set_index(["date", "bucket"]).sort_index()


def tech_one(p, dates, cm):
    """Spec-4 technicals of one daily price series p sampled at the decision dates; cm = monthly cash
    returns (Period index) of the series' currency, for 12-1 momentum in excess of cash."""
    if True:
        f = pd.DataFrame(index=p.index)
        f["mom_1m"] = p / p.shift(21) - 1
        f["mom_3m"] = p / p.shift(63) - 1
        f["mom_12m"] = p / p.shift(252) - 1
        f["mom_12_1"] = p.shift(21) / p.shift(252) - 1
        f["ma50_200"] = p.rolling(50).mean() / p.rolling(200).mean() - 1
        f["dist_52wh"] = p / p.rolling(252).max() - 1
        f["rsi14"] = _rsi(p)
        e12, e26 = p.ewm(span=12, adjust=False).mean(), p.ewm(span=26, adjust=False).mean()
        macd = (e12 - e26) / p
        f["macd"] = macd - macd.ewm(span=9, adjust=False).mean()
        m20, s20 = p.rolling(20).mean(), p.rolling(20).std()
        f["bb_pctb"] = (p - (m20 - 2 * s20)) / (4 * s20)
        f = f.reindex(f.index.union(dates)).ffill(limit=5).reindex(dates)
        # 10-month SMA (Faber): the last 9 month-end prices before d plus the price at d
        me = p.groupby(p.index.to_period("M")).last()
        pd_ = p.reindex(p.index.union(dates)).ffill(limit=5).reindex(dates)
        sma = []
        for d, px in pd_.items():
            prev = me[me.index < d.to_period("M")].iloc[-9:]
            sma.append((prev.sum() + px) / 10 if len(prev) == 9 else np.nan)
        f["sma10_gap"] = pd_.values / np.array(sma) - 1
        # weekly realised vol and vol-of-vol (13 and 26 weeks)
        w = p.resample("W-FRI").last().pct_change(fill_method=None)
        rv = w.rolling(13).std() * np.sqrt(52)
        vv = (w.rolling(4).std() * np.sqrt(52)).rolling(26).std()
        wk = pd.DataFrame({"rv_13w": rv, "volvol": vv})
        wk = wk.reindex(wk.index.union(dates)).ffill(limit=6).reindex(dates)
        # wk index labels are Fridays: a week is visible at d only if its Friday <= d (ffill does that)
        f["rv_13w"], f["volvol"] = wk["rv_13w"].values, wk["volvol"].values
        # 12-1 momentum in excess of local cash over the same 11 months (Moskowitz et al. 2012)
        cx = [cm[(cm.index >= d.to_period("M") - 11) & (cm.index <= d.to_period("M") - 1)].sum() for d in dates]
        f["mom_12_1x"] = f["mom_12_1"] - np.array(cx)
        return f.drop(columns="mom_12_1")


# ------------------------------------------------------------------ regimes
def on_own_days(x, fn, cal, limit=5):
    """D52: apply fn to x on the dates x trades (its NaNs dropped first), then put the result back on
    the calendar cal, forward-filling at most `limit` rows on the dates x did not trade."""
    own = x.dropna()
    out = fn(own).reindex(cal)
    off = ~cal.isin(own.index)
    filled = out.ffill(limit=limit)
    out[off] = filled[off]
    return out


def _eq_inputs(px, cal, own_days):
    def f(p):
        r = p.pct_change(fill_method=None).clip(-0.25, 0.25)
        return pd.DataFrame({"eq_ret_21": (1 + r).rolling(21).apply(np.prod, raw=True) - 1,
                             "eq_logvol_21": np.log(np.sqrt(252 * (r ** 2).rolling(21).mean()) + 1e-8)})
    return on_own_days(px, f, cal) if own_days else f(px)


def regime_inputs(B, own_days=False):
    """own_days=False: v1 behaviour (frozen). own_days=True: v2 fix D52 (rolling windows on each
    series' own trading days)."""
    dl = B["daily"]
    vix = np.log(dl["VIX"])
    out = {}
    # US: the existing CP0 model inputs, unchanged
    rets = dl[["VFINX", "VWEHX", "VFITX"]].pct_change(fill_method=None).clip(-0.25, 0.25)
    state = pd.DataFrame({"vix": dl["VIX"], "term": dl["TNX"] - dl["IRX"]})
    if own_days:
        px = dl[["VFINX", "VWEHX", "VFITX"]]
        own = lambda p: market_state(p.pct_change(fill_method=None).clip(-0.25, 0.25), state.reindex(p.index))
        s = on_own_days(px.where(px.notna().all(axis=1)), own, dl.index)
        s["log_vix"], s["term"] = np.log(state["vix"]), state["term"]       # levels: no window
        out["US"] = s
    else:
        out["US"] = market_state(rets, state)
    for reg, col in [("EU", "GDAXI"), ("IN", "NIFTY_PX")]:
        s = _eq_inputs(dl[col], dl.index, own_days)
        s["log_vix"] = vix
        out[reg] = s
    return out


def regimes(B, dates, first_oos=pd.Timestamp("2003-01-01")):
    """Filtered GMM per region + the two simple twins, sampled at the decision dates."""
    ins = regime_inputs(B)
    dl = B["daily"]
    R = {}
    for reg, X in ins.items():
        prob, hist, log = walk_forward_regimes(X, first_oos)
        refits = refit_dates(X.dropna().index, first_oos)
        p = prob.reindex(prob.index.union(dates)).ffill(limit=3).reindex(dates)
        R[reg] = {"p_turb": p, "daily_prob": prob, "hist": hist, "refits": refits, "log": log}
    vix25 = (dl["VIX"].reindex(dates) > 25).astype(float)
    for reg in R:
        R[reg]["vix25"] = vix25
    return R


def turbulent_event(B, dates):
    """Evaluation target (D28): next month's realised vol of the regional equity proxy above the
    80th percentile of the monthly realised vols known at d. Never a feature."""
    dl = B["daily"]
    ev = {}
    for reg, col in [("US", "VFINX"), ("EU", "GDAXI"), ("IN", "NIFTY_PX")]:
        r = dl[col].pct_change(fill_method=None)
        mv = r.groupby(r.index.to_period("M")).std() * np.sqrt(252)
        y = []
        for d in dates:
            m = d.to_period("M")
            past = mv[mv.index < m]
            nxt = mv.get(m + 1, np.nan)
            y.append(np.nan if len(past) < 36 or np.isnan(nxt) else float(nxt > past.quantile(0.8)))
        ev[reg] = pd.Series(y, index=dates)
    return ev
