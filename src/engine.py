"""Profile portfolios, ablation ladders, benchmarks and the monthly backtest (spec 6; D22, D25, D31, D32).

Weights are decided at the decision date d (second-to-last trading day of month m), traded at
the month-end close and held through month m+1. Cash = 1 - sum(weights); negative cash is
borrowing at the cash rate + 50 bp a year. Costs: bps per unit of turnover on the risky legs.
"""
import numpy as np
import pandas as pd

from . import config as C
from .portfolio import erc_weights, weighted_corr

PROFILES = {
    #               eq    bd    comm  re    alt   cash  band  gamma maxdd
    "Conservative": (.25, .55, .05, .05, .05, .05, .10, 10, -.10),
    "Balanced":     (.45, .35, .05, .05, .05, .05, .15, 6, -.20),
    "Growth":       (.65, .15, .05, .05, .05, .05, .15, 4, -.30),
    "Aggressive":   (.80, .05, .05, .05, .05, .00, .20, 2, -.40),
}
BKT = ["eq", "bd", "comm", "re", "alt", "cash"]
STEPS = ["Strategic", "+VT risky sleeve", "+regimes", "+ML vol", "+probability tilt (Full)"]
RP_STEPS = ["RP", "RP +VT risky sleeve", "RP +regimes", "RP +ML vol", "RP +probability tilt"]
MAX_GROSS, MAX_K = 1.5, 1.5
LONGRUN_MIN_WEEKS = 156
CORR_WEEKS = 52                    # 252 trading days in weeks (D18)


def engine_config(kind):
    """kind: 'GLOBAL' (USD investor, global equity, home bonds) or region-alone 'US', 'EU', 'IN'."""
    if kind == "GLOBAL":
        return dict(ccy="USD", eq={"EQ_US": .60, "EQ_EU": .25, "EQ_IN": .15}, bd={"GOV_US": .7, "CR_US": .3},
                    bd_p="BD_US", sleeve_extra=["CR_US"], region="US", vs={})
    if kind == "US":
        return dict(ccy="USD", eq={"EQ_US": 1.0}, bd={"GOV_US": .7, "CR_US": .3}, bd_p="BD_US",
                    sleeve_extra=["CR_US"], region="US", vs={})
    if kind == "EU":
        return dict(ccy="EUR", eq={"EQ_EU": 1.0}, bd={"BD_EU": 1.0}, bd_p="BD_EU", sleeve_extra=[], region="EU",
                    vs={"EQ_EU": "EQ_EU@EUR", "RE": "RE@EUR"})
    if kind == "IN":
        return dict(ccy="INR", eq={"EQ_IN": 1.0}, bd={"BD_IN": 1.0}, bd_p="BD_IN", sleeve_extra=[], region="IN",
                    vs={"EQ_IN": "EQ_IN@INR", "RE": "RE@INR"})
    raise ValueError(kind)


class Context:
    """Everything known at each decision date, prepared once."""

    def __init__(self, U, dates, probs, vols, reg, kind="GLOBAL"):
        self.cfg = engine_config(kind)
        self.U, self.dates = U, dates
        self.p = probs["p_final"].unstack("bucket")
        self.vols = vols
        self.reg = reg[self.cfg["region"]]
        self.W = U.weekly(self.cfg["ccy"])
        self.vix = U.B["daily"]["VIX"]

    def vol(self, d, sub, model):
        name = self.cfg["vs"].get(sub, sub)
        try:
            v = self.vols.loc[(d, name), model]
        except KeyError:
            return np.nan
        return float(v)

    def corr(self, d, subs, regime):
        X = self.W[subs].loc[:d].dropna()
        if not regime:
            return np.corrcoef(X.iloc[-CORR_WEEKS:].values.T)
        refit = max(r for r in self.reg["refits"] if r <= d)
        ph = self.reg["hist"][refit]
        ph = ph.reindex(ph.index.union(X.index)).ffill(limit=5).reindex(X.index).fillna(0.5).values
        p = self.reg["p_turb"].get(d, np.nan)
        p = 0.5 if np.isnan(p) else float(p)
        return p * weighted_corr(X.values, ph) + (1 - p) * weighted_corr(X.values, 1 - ph)

    def longrun_vol(self, d, subs, u):
        X = self.W[subs].loc[:d].dropna()
        if len(X) < LONGRUN_MIN_WEEKS:
            return np.nan
        return float((X.values @ u).std() * np.sqrt(52))


def _vt_scale(ctx, d, w, subs, model, regime, max_k=MAX_K):
    """Scale the weights of `subs` so their forecast vol hits their own long-run realised vol."""
    subs = [s for s in subs if w.get(s, 0) > 1e-12]
    if not subs:
        return w, np.nan
    x = np.array([w[s] for s in subs])
    u = x / x.sum()
    v = np.array([ctx.vol(d, s, model) for s in subs])
    if np.isnan(v).any():
        return w, np.nan
    R = ctx.corr(d, subs, regime)
    sig = float(np.sqrt(u @ (np.outer(v, v) * R) @ u))
    tau = ctx.longrun_vol(d, subs, u)
    if np.isnan(tau) or sig <= 0:
        return w, np.nan
    k = min(tau / sig, max_k)
    w = dict(w)
    for s in subs:
        w[s] *= k
    return w, k


def _cap_gross(w, cap):
    g = sum(abs(v) for v in w.values())
    if g > cap:
        w = {k: v * cap / g for k, v in w.items()}
    return w


def profile_weights(ctx, d, profile, step, vt="sleeve", no_leverage=False, use_tilt=None):
    """Sub-asset weights at d. step = index into STEPS. vt: 'sleeve' (main) or 'whole' (comparison)."""
    s = dict(zip(BKT, PROFILES[profile][:6]))
    band = PROFILES[profile][6]
    cfg = ctx.cfg
    tilt = step >= 4 if use_tilt is None else use_tilt
    p = ctx.p.loc[d] if d in ctx.p.index else pd.Series(dtype=float)
    pget = lambda b: float(p.get(b, 0.5)) if not np.isnan(p.get(b, np.nan)) else 0.5
    eq_split = dict(cfg["eq"])
    if tilt and len(eq_split) > 1:            # regional equity tilt, +-10 pp, demeaned (D31)
        dev = {k: 0.10 * (2 * pget(k) - 1) for k in eq_split}
        mu = np.mean(list(dev.values()))
        eq_split = {k: max(v + dev[k] - mu, 0) for k, v in eq_split.items()}
        tot = sum(eq_split.values())
        eq_split = {k: v / tot for k, v in eq_split.items()}
    w = {b: s[b] for b in BKT if b != "cash"}
    if tilt:
        pb = {"eq": sum(eq_split[k] * pget(k) for k in eq_split), "bd": pget(cfg["bd_p"]),
              "comm": pget("COMM"), "re": pget("RE"), "alt": pget("ALT")}
        for b in w:
            bb = band if b in ("eq", "bd") else min(band, s[b])
            w[b] = s[b] + bb * (2 * pb[b] - 1)
        pos = sum(max(w[b] - s[b], 0) for b in w)
        excess = sum(w.values()) - 1
        if excess > 0 and pos > 0:            # cash would go negative: scale the positive tilts down
            f = max(0.0, 1 - excess / pos)
            w = {b: s[b] + (w[b] - s[b]) * (f if w[b] > s[b] else 1) for b in w}
    put = 0.0
    if step >= 2 and ctx.vix.get(d, 0) > 25:     # high-VIX rule (D22, D31)
        if profile in ("Conservative", "Balanced"):
            w["eq"] = min(w["eq"], s["eq"] - band)
        elif profile == "Aggressive":
            put = 0.10 * w["eq"]
            w["eq"] -= put
    out = {k: w["eq"] * v for k, v in eq_split.items()}
    for k, v in cfg["bd"].items():
        out[k] = out.get(k, 0) + w["bd"] * v
    out["COMM"], out["RE"], out["ALT"] = w["comm"], w["re"], w["alt"]
    if put:
        out["PUT"] = put
    k = np.nan
    if step >= 1 and vt != "none":
        model = "ML_gated" if step >= 3 else "EWMA"
        if vt == "sleeve":
            subs = list(cfg["eq"]) + ["RE"] + cfg["sleeve_extra"]
        else:
            subs = [x for x in out if x != "PUT"]
        out, k = _vt_scale(ctx, d, out, subs, model, regime=step >= 2, max_k=1.0 if no_leverage else MAX_K)
        out = _cap_gross(out, 1.0 if no_leverage else MAX_GROSS)
    if no_leverage:
        out = _cap_gross(out, 1.0)
    return out, k


RP_ASSETS = ["EQ_US", "EQ_EU", "EQ_IN", "BD_US", "COMM", "RE", "ALT"]


def rp_weights(ctx, d, step):
    model = "ML_gated" if step >= 3 else "EWMA"
    regime = step >= 2
    v = np.array([ctx.vol(d, a, model) for a in RP_ASSETS])
    R = ctx.corr(d, RP_ASSETS, regime)
    w = dict(zip(RP_ASSETS, erc_weights(np.outer(v, v) * R)))
    if step >= 4:
        p = ctx.p.loc[d]
        tot = sum(w.values())
        w = {a: w[a] * 2 * float(p.get(a, 0.5)) for a in w}
        w = {a: x * tot / sum(w.values()) for a, x in w.items()}
    k = np.nan
    if step >= 1:
        w, k = _vt_scale(ctx, d, w, ["EQ_US", "EQ_EU", "EQ_IN", "RE"], model, regime)
        w = _cap_gross(w, MAX_GROSS)
    return _split_bd(w), k


def _split_bd(w):
    w = dict(w)
    if "BD_US" in w:
        b = w.pop("BD_US")
        w["GOV_US"] = w.get("GOV_US", 0) + .7 * b
        w["CR_US"] = w.get("CR_US", 0) + .3 * b
    return w


def bench_weights(name):
    if name == "60/40":
        return _split_bd({"EQ_US": .6, "BD_US": .4})
    if name == "1/N":
        return _split_bd({a: 1 / len(RP_ASSETS) for a in RP_ASSETS})
    raise ValueError(name)


# ---------------------------------------------------------------------- backtest
def backtest(W, R, cash, cost_bps=C.COST_BPS, spread=C.BORROW_SPREAD):
    """W: DataFrame (decision dates x sub-assets). R: monthly returns (Period M). cash: Series (Period M).
    Returns monthly net returns indexed by the holding month, turnover and gross exposure."""
    cols = list(W.columns)
    prev = None
    rows = []
    for d, w in W.iterrows():
        m = d.to_period("M") + 1
        if m not in R.index:
            continue
        w = w.fillna(0).values
        r = R.loc[m, cols].values
        if np.isnan(r[w != 0]).any():
            raise ValueError(f"missing return in {m} for {[c for c, x, y in zip(cols, w, r) if x != 0 and np.isnan(y)]}")
        r = np.nan_to_num(r)
        turn = np.abs(w - prev).sum() if prev is not None else np.abs(w).sum()
        cw = 1 - w.sum()
        cr = cash.get(m, np.nan)
        cr = cr if cw >= 0 else cr + spread / 12
        gross_ret = w @ r + cw * cr
        net = gross_ret - turn * cost_bps / 1e4
        rows.append((m, net, turn, np.abs(w).sum(), cash.get(m, np.nan)))
        prev = w * (1 + r) / (1 + gross_ret)
    df = pd.DataFrame(rows, columns=["month", "ret", "turnover", "gross", "cash"]).set_index("month")
    return df


def stats(bt, gamma=None):
    r, c = bt["ret"], bt["cash"]
    ex = r - c
    n = len(r)
    cagr = (1 + r).prod() ** (12 / n) - 1
    wealth = (1 + r).cumprod()
    dd = (wealth / wealth.cummax() - 1).min()
    down = ex[ex < 0].std() * np.sqrt(12)
    var5 = r.quantile(0.05)
    out = {"CAGR %": 100 * cagr, "Vol %": 100 * r.std() * np.sqrt(12),
           "Sharpe": ex.mean() / ex.std() * np.sqrt(12), "Sortino": ex.mean() * 12 / down,
           "Max DD %": 100 * dd, "Calmar": cagr / abs(dd), "CVaR 5% (monthly) %": 100 * r[r <= var5].mean(),
           "Turnover /yr": bt["turnover"].iloc[1:].mean() * 12, "Avg gross": bt["gross"].mean()}
    for g in (2, 4, 6, 10):
        out[f"CE g={g} %"] = 100 * ce(bt, g)
    if gamma is not None:
        out["CE (profile gamma) %"] = 100 * ce(bt, gamma)
    return out


def ce(bt, gamma):
    """Certainty-equivalent excess return, annualised (mean-variance, D32)."""
    ex = bt["ret"] - bt["cash"]
    return 12 * ex.mean() - gamma / 2 * 12 * ex.var()
