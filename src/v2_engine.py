"""v2 portfolio engine (DECISIONS D39-D42, D48): SAA reviews, the tactical rules of S1-S3, the risk check,
regional benchmarks, real-asset toggles and the monthly backtest (v1 `engine.backtest`).

Weights are decided at the decision date d (D25) and held over the next calendar month.
"""
import numpy as np
import pandas as pd

from .engine import backtest
from .portfolio import erc_weights
from .v2_data import ASSETS

# name: (sigma*, eq_lo, eq_hi, band, cash, gamma, maxdd)        D39
PROFILES = {"Conservative": (.07, .10, .40, .10, .10, 10, -.12),
            "Balanced": (.10, .30, .60, .15, .05, 6, -.22),
            "Growth": (.13, .50, .80, .15, .05, 4, -.32),
            "Aggressive": (.16, .65, .85, .20, .00, 2, -.42)}
TOGGLES = {"a": {"COMM": .05, "GOLD": .05}, "b": {"COMM": .10, "GOLD": .0}, "c": {"COMM": .0, "GOLD": .10}}
ALT_W, REAL_MAX, REAL_STEP = .05, .10, .05
RISKY = ["EQ", "COMM", "GOLD", "ALT"]
STRATS = ["S0", "S1", "S2", "S3"]
STRAT_NAMES = {"S0": "S0 Buy-and-hold SAA", "S1": "S1 Human rules", "S2": "S2 AI", "S3": "S3 Man + Machine"}
BENCH = ["60/40", "Diversified 60/20", "Permanent", "1/N", "Risk parity"]
OOS_FIRST, OOS_LAST = pd.Timestamp("2005-12-01"), pd.Timestamp("2026-10-31")


def held(VU, r):
    return [a for a in ASSETS if not (a == "BD_M" and not VU.has_medium(r))]


# ====================================================================== SAA (D40, D48b)
def saa_cov(VU, r, d):
    """Annualised pairwise-complete sample covariance of complete months before decision date d."""
    X = VU.R[r][held(VU, r)]
    X = X[X.index < d.to_period("M")]
    return X.cov(min_periods=12) * 12, int(X["EQ"].notna().sum())


def saa_weights(VU, r, d, profile, toggle="a"):
    sig, lo, hi, band, cash, gamma, _ = PROFILES[profile]
    real = TOGGLES[toggle]
    cov, n_eq = saa_cov(VU, r, d)
    bonds = VU.bonds(r)
    names = held(VU, r)
    best = None
    for e in range(int(round(100 * lo)), int(round(100 * hi)) + 1):
        e = e / 100
        bd = 1 - e - ALT_W - real["COMM"] - real["GOLD"] - cash
        w = {a: 0.0 for a in names}
        w["EQ"], w["COMM"], w["GOLD"], w["ALT"] = e, real["COMM"], real["GOLD"], ALT_W
        for b in bonds:
            w[b] = bd / len(bonds)
        x = np.array([w[a] for a in names])
        vol = float(np.sqrt(max(x @ cov.loc[names, names].fillna(0).values @ x, 0)))
        if best is None or abs(vol - sig) < abs(best[1] - sig) - 1e-12:
            best = (w, vol, e)
    w, vol, e = best
    w["CASH"] = cash
    info = {"ex_ante_vol": vol, "equity": e, "at_lower_bound": abs(e - lo) < 1e-9, "at_upper_bound": abs(e - hi) < 1e-9,
            "eq_months": n_eq}
    return w, info


def review_dates(dates):
    return [d for d in dates if d.month == 12 and d >= OOS_FIRST]


def saa_table(VU, r, dates, toggle="a"):
    """{profile: {review date: (weights, info)}} for every December review."""
    return {p: {d: saa_weights(VU, r, d, p, toggle) for d in review_dates(dates)} for p in PROFILES}


def saa_at(saa_p, d):
    rv = max(x for x in saa_p if x <= d)
    return saa_p[rv][0]


# ====================================================================== risk inputs (D48e)
def risk_inputs(VU, r, dates, vols):
    """{d: {"assets": [...], "EWMA": cov, "ML_gated": cov}} with the D48e fallbacks."""
    names = held(VU, r)
    W = VU.W[r]
    Rm = VU.R[r]
    out = {}
    for d in dates:
        m = d.to_period("M")
        past_m = Rm[Rm.index < m][names]
        wk = W.reindex(columns=names).loc[:d].iloc[-52:]
        Rw = wk.corr(min_periods=26)
        Rmo = past_m.corr(min_periods=12)
        Rc = Rw.combine_first(Rmo).reindex(index=names, columns=names).fillna(0).to_numpy(copy=True)
        np.fill_diagonal(Rc, 1.0)
        res = {"assets": names}
        for model in ["EWMA", "ML_gated"]:
            v = []
            for a in names:
                if r == "IN" and a == "BD_S":
                    v.append(0.0)
                    continue
                try:
                    x = float(vols.loc[(d, a), model])
                except KeyError:
                    x = np.nan
                if np.isnan(x):
                    s = past_m[a].dropna()
                    x = float(s.std() * np.sqrt(12)) if len(s) >= 12 else 0.0
                v.append(x)
            v = np.array(v)
            res[model] = np.outer(v, v) * Rc
        out[d] = res
    return out


def port_vol(w, names, cov):
    x = np.array([w.get(a, 0.0) for a in names])
    return float(np.sqrt(max(x @ cov @ x, 0)))


def risk_check(w, names, cov, cap):
    """Scale EQ, COMM, GOLD, ALT down into cash until ex-ante vol = cap (D41). Returns weights and k."""
    if port_vol(w, names, cov) <= cap:
        return w, 1.0
    scaled = lambda k: {a: (v * k if a in RISKY else v) for a, v in w.items()}
    lo, hi = 0.0, 1.0
    if port_vol(scaled(0.0), names, cov) > cap:
        k = 0.0
    else:
        for _ in range(60):
            mid = (lo + hi) / 2
            if port_vol(scaled(mid), names, cov) > cap:
                hi = mid
            else:
                lo = mid
        k = lo
    out = scaled(k)
    out["CASH"] = 1 - sum(v for a, v in out.items() if a != "CASH")
    return out, k


# ====================================================================== tactical weights (D41, D42)
def tactical(base, s, profile, bonds, toggle="a"):
    """SAA base weights (incl. CASH) + scores -> weights before the risk check."""
    band = PROFILES[profile][3]
    real = dict(TOGGLES[toggle], ALT=ALT_W)
    w = {a: v for a, v in base.items() if a != "CASH"}
    w["EQ"] = max(base["EQ"] + band * s["s_eq"], 0.0)
    for a, k in [("COMM", "s_com"), ("GOLD", "s_gold"), ("ALT", "s_alt")]:
        w[a] = float(np.clip(real[a] + REAL_STEP * s[k], 0.0, REAL_MAX))
    sd = s["s_dur"]
    if sd != 0:
        sleeve = sum(base[b] for b in bonds)
        mv = sleeve * abs(sd) / 3
        src, dst = ("BD_S", "BD_L") if sd > 0 else ("BD_L", "BD_S")
        mv = min(mv, w[src])
        w[src] -= mv
        w[dst] += mv
    excess = sum(w.values()) - 1
    if excess > 1e-12:                 # cash would go negative: scale the positive tilts down
        pos = {a: w[a] - base[a] for a in RISKY if w[a] > base[a]}
        tot = sum(pos.values())
        f = max(0.0, 1 - excess / tot) if tot > 0 else 1.0
        for a, dv in pos.items():
            w[a] = base[a] + dv * f
    w["CASH"] = 1 - sum(w.values())
    return w


def strategy_weights(strat, d, base, scores, profile, bonds, rinp, toggle="a"):
    """strat in S0..S3; scores = {"S1": frame, "S2": frame, "S3": frame}; rinp = risk_inputs()[d]."""
    if strat == "S0":
        return dict(base), np.nan
    s = scores[strat].loc[d]
    w = tactical(base, s, profile, bonds, toggle)
    model = "EWMA" if strat == "S1" else "ML_gated"
    return risk_check(w, rinp["assets"], rinp[model], 1.1 * PROFILES[profile][0])


def combined_scores(S1, S2):
    keys = ["s_eq", "s_dur", "s_com", "s_gold", "s_alt"]
    return (S1[keys] + S2[keys]) / 2


# ====================================================================== benchmarks (D41, D48i)
def bench_weights(VU, r, name, rinp=None):
    med = "BD_M" if VU.has_medium(r) else "BD_L"
    names = held(VU, r)
    if name == "60/40":
        return {"EQ": .6, med: .4}
    if name == "Diversified 60/20":
        return {"EQ": .6, med: .2, "COMM": .05, "GOLD": .05, "ALT": .05}
    if name == "Permanent":
        return {"EQ": .25, "BD_L": .25, "GOLD": .25}
    if name == "1/N":
        return {a: 1 / len(names) for a in names}
    if name == "Risk parity":
        rk = [a for a in names if not (r == "IN" and a == "BD_S")]
        idx = [rinp["assets"].index(a) for a in rk]
        cov = rinp["EWMA"][np.ix_(idx, idx)]
        return dict(zip(rk, erc_weights(cov)))
    raise ValueError(name)


# ====================================================================== grid job (one region x profile)
def run_job(r, profile, dates, R, saa_p, scores, rinp, bonds, toggle="a", cost_bps=10, extra=None):
    """Weights and backtests of S0-S3 for one region x profile (x toggle). Returns dicts."""
    W, K = {}, {}
    for st in STRATS:
        rows, ks = {}, {}
        for d in dates:
            base = saa_at(saa_p, d)
            w, k = strategy_weights(st, d, base, scores, profile, bonds, rinp[d], toggle)
            rows[d] = {a: v for a, v in w.items() if a != "CASH"}
            ks[d] = k
        W[st] = pd.DataFrame(rows).T.fillna(0.0)
        K[st] = pd.Series(ks)
    if extra is not None:
        for nm, wfun in extra.items():
            W[nm] = pd.DataFrame({d: wfun(saa_at(saa_p, d)) for d in dates}).T.fillna(0.0)
    BT = {k: backtest(w, R, R["CASH"], cost_bps=cost_bps) for k, w in W.items()}
    return {"W": W, "K": K, "BT": BT}
