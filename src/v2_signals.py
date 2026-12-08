"""v2 signals (DECISIONS D41, D43, D48): regional regimes, the human four-phase read (S1), the AI scores
(S2), the ML vol forecasts per region, the H1 turbulence target and the Markov-switching benchmark.

Every value dated d uses data dated <= d only (checked by tests/test_no_lookahead.py --v2).
"""
import warnings

import numpy as np
import pandas as pd

from .regimes import walk_forward_regimes, refit_dates
from .signals import regime_inputs, tech_one
from .models import prob_models, vol_models, shrink, model_years
from .v2_data import REGIONS, CCY
from .config import SEED

PHASES = ["Recovery", "Expansion", "Slowdown", "Downturn"]
SCORE_KEYS = ["s_eq", "s_dur", "s_com", "s_gold", "s_alt"]
# D41 score map, fixed ex ante (s_eq, s_dur, s_com, s_gold, s_alt)
PHASE_SCORES = {"Recovery": (1, 0, 0, 0, 0), "Expansion": (.5, -1, 1, 0, 0),
                "Slowdown": (-.5, .5, 0, .5, 0), "Downturn": (-1, 1, -1, 1, -.5)}
TARGETS = ["EQ", "DUR", "COMM", "GOLD", "ALT"]
FIRST_OOS = pd.Timestamp("2003-01-01")
EQ_PROXY = {"US": "VFINX", "EU": "GDAXI", "IN": "NIFTY_PX"}       # D28 local equity for the H1 vol leg


# ====================================================================== regimes (D41, D48a)
def regimes_v2(B, dates):
    ins = regime_inputs(B, own_days=True)           # D52: rolling windows on own trading days
    R = {}
    for reg in REGIONS:
        X = ins[reg]
        turb_col = "log_vix"
        if reg != "US":                     # own data only: drop VIX, local realised vol decides turbulence
            X = X.drop(columns="log_vix")
            turb_col = "eq_logvol_21"
        prob, hist, log = walk_forward_regimes(X, FIRST_OOS, turb_col=turb_col)
        p = prob.reindex(prob.index.union(dates)).ffill(limit=3).reindex(dates)
        R[reg] = {"p_turb": p, "daily_prob": prob, "hist": hist, "refits": refit_dates(X.dropna().index, FIRST_OOS),
                  "log": log, "inputs": list(X.columns)}
    return R


# ====================================================================== S1 human rules (D41, D48c-d)
def local_equity_state(VU, dates):
    """Stress override and trend filter inputs on the v1 daily local equity proxies."""
    out = {}
    for r in REGIONS:
        p = VU.daily_levels[r]["EQ"].dropna()
        ret = p.pct_change(fill_method=None)
        rv = np.sqrt(252 * (ret ** 2).rolling(21).mean()).dropna()
        first = rv.index[0] + pd.DateOffset(months=60)
        thr = rv.expanding().quantile(0.8)
        rvd = rv.reindex(rv.index.union(dates)).ffill(limit=5).reindex(dates)
        thd = thr.reindex(thr.index.union(dates)).ffill(limit=5).reindex(dates)
        stress = (rvd > thd) & (pd.Series(dates, index=dates) >= first)
        tech = tech_one(p, dates, VU.R[r]["CASH"])
        out[r] = pd.DataFrame({"rv21": rvd, "rv21_p80": thd, "stress": stress,
                               "sma10_gap": tech["sma10_gap"], "below_sma10": tech["sma10_gap"] < 0})
    return out


def human_scores(mac, eqs, dates):
    """Phase per region and the S1 scores at every decision date."""
    out = {}
    for r in REGIONS:
        q = mac["quadrants"][r].reindex(dates)
        g = q["growth_score"]
        g3 = g.shift(3)
        lvl_up, rising = g >= 0, g > g3
        phase = pd.Series(np.where(~lvl_up & rising, "Recovery", np.where(lvl_up & rising, "Expansion",
                          np.where(lvl_up & ~rising, "Slowdown", "Downturn"))), index=dates)
        phase[g.isna() | g3.isna()] = "None"
        phase[q["growth_stale"].fillna(False).astype(bool)] = "Neutral (stale)"
        S = pd.DataFrame(0.0, index=dates, columns=SCORE_KEYS)
        for ph, sc in PHASE_SCORES.items():
            S.loc[phase == ph, SCORE_KEYS] = sc
        qi = q["p_inflation_up"]
        active = phase.isin(PHASES)
        hi, lo = active & (qi > 0.65), active & (qi < 0.35)
        S.loc[hi, "s_dur"] -= .5
        S.loc[hi, "s_com"] += .5
        S.loc[lo, "s_dur"] += .5
        S = S.clip(-1, 1)
        e = eqs[r]
        st = e["stress"].fillna(False).astype(bool)
        S.loc[st, "s_eq"] = -1.0
        S.loc[st, "s_alt"] = -1.0
        tr = e["below_sma10"].fillna(False).astype(bool)
        S.loc[tr, "s_eq"] = np.minimum(S.loc[tr, "s_eq"], 0)
        out[r] = S.assign(phase=phase, g=g, g_3m_ago=g3, q_infl=qi, stress=st, below_sma10=tr,
                          infl_overlay=np.where(hi, "high", np.where(lo, "low", "none")))
    return out


# ====================================================================== S2 AI return models (D41, D48f)
MK = ["log_vix", "baa10y", "t10y2y", "t10y3m", "nfci", "sahm"]
TECH = ["mom_1m", "mom_3m", "mom_12m", "mom_12_1x", "sma10_gap", "ma50_200", "dist_52wh", "rsi14",
        "macd", "bb_pctb", "rv_13w", "volvol"]


def target_proxies(VU, r):
    L = VU.daily_levels[r]
    dur = L["BD_L"] / L["BD_S"] if "BD_S" in L else L["BD_L"]
    return {"EQ": L["EQ"], "DUR": dur, "COMM": L["COMM"], "GOLD": L["GOLD"], "ALT": L["ALT"]}


def prob_panel_v2(VU, r, dates, mac, preg):
    dl = VU.B["daily"]
    mk = pd.DataFrame({"log_vix": np.log(dl["VIX"]), "baa10y": dl["BAA10Y"], "t10y2y": dl["T10Y2Y"],
                       "t10y3m": dl["T10Y3M"], "nfci": dl["NFCI"]}).reindex(dates)
    mk["sahm"] = mac["raw"]["SAHM"].reindex(dates)
    q = mac["quadrants"][r]
    R = VU.R[r]
    nxt = [d.to_period("M") + 1 for d in dates]
    rows = []
    for t, p in target_proxies(VU, r).items():
        f = tech_one(p.dropna(), dates, R["CASH"])
        f["growth_score"], f["infl_score"] = q["growth_score"].reindex(dates), q["inflation_score"].reindex(dates)
        f["p_turb"] = preg[r]["p_turb"].reindex(dates)
        f = f.join(mk)
        f["st_mom"] = np.sign(f["mom_12_1x"]).where(f["mom_12_1x"].notna())
        f["st_faber"] = np.sign(f["sma10_gap"]).where(f["sma10_gap"].notna())
        f["st_quad"] = q["label"].where(q["valid"]).reindex(dates)
        a, b = {"EQ": ("EQ", "CASH"), "DUR": ("BD_L", "BD_S"), "COMM": ("COMM", "CASH"), "GOLD": ("GOLD", "CASH"),
                "ALT": ("ALT", "CASH")}[t]
        rr, cc = R[a].reindex(nxt).values, R[b].reindex(nxt).values
        f["ret_next"], f["cash_next"] = rr, cc
        f["y"] = np.where(np.isnan(rr) | np.isnan(cc), np.nan, (rr > cc).astype(float))
        f["close"] = [m.to_timestamp(how="end").normalize() for m in nxt]
        f["bucket"] = t
        rows.append(f)
    P = pd.concat(rows)
    P.index.name = "date"
    return P.reset_index().set_index(["date", "bucket"]).sort_index()


def feats_v2(P):
    X = P[TECH + ["growth_score", "infl_score", "p_turb"] + MK].copy()
    for b in TARGETS[1:]:
        X["is_" + b] = (P.index.get_level_values("bucket") == b).astype(float)
    return X


def ai_probs(VU, r, dates, mac, preg):
    """Per-region pooled models; p_ai = shrink(mean of the ML models that pass the gate), NaN if none."""
    P = prob_panel_v2(VU, r, dates, mac, preg)
    probs, gate = prob_models(P, dates, feats=feats_v2)
    on = {(int(g["year"]), k): bool(g[f"{k} on"]) for _, g in gate.iterrows() for k in ["LR", "GBM"]}
    yrs = probs.index.get_level_values("date").year
    lr_on = np.array([on.get((y, "LR"), False) for y in yrs])
    gb_on = np.array([on.get((y, "GBM"), False) for y in yrs])
    num = np.where(lr_on, probs["LR"], 0) + np.where(gb_on, probs["GBM"], 0)
    n = lr_on.astype(int) + gb_on.astype(int)
    raw = np.where(n > 0, num / np.maximum(n, 1), np.nan)
    probs["ml_gated_raw"] = raw
    probs["p_ai"] = shrink(pd.Series(raw, index=probs.index))
    probs["ml_always_raw"] = probs[["LR", "GBM"]].mean(axis=1)
    probs["gate_on"] = n > 0
    return probs, gate.assign(region=r), P


def ai_scores(probs_r, preg_r, dates):
    p = probs_r["p_ai"].unstack("bucket").reindex(dates)
    S = pd.DataFrame(index=dates)
    for k, t in zip(SCORE_KEYS, TARGETS):
        S[k] = (2 * p[t] - 1).fillna(0.0) if t in p else 0.0
    pt = preg_r["p_turb"].reindex(dates)
    turb = pt > 0.5
    S.loc[turb, "s_eq"] = np.minimum(S.loc[turb, "s_eq"], 0)
    S.loc[turb, "s_alt"] = np.minimum(S.loc[turb, "s_alt"], 0)
    return S.assign(p_turb=pt, turbulent=turb)


# ====================================================================== ML vol per region (D47, D48g)
def vol_region(VU, r, dates, preg):
    W = VU.W[r][[a for a in ["EQ", "BD_S", "BD_M", "BD_L", "COMM", "GOLD", "ALT"] if a in VU.W[r]]]
    W = W.loc[:, W.notna().sum() > 60]
    vols, gate = vol_models(VU.U, W, dates, preg[r]["daily_prob"], chronos=None)
    return vols, gate.assign(region=r)


# ====================================================================== H1 target and Markov (D43, D48h)
def turbulence_target(VU, dates):
    dl = VU.B["daily"]
    out = {}
    for r in REGIONS:
        eqr = VU.R[r]["EQ"].dropna()
        d = dl[EQ_PROXY[r]].pct_change(fill_method=None)
        mv = d.groupby(d.index.to_period("M")).std() * np.sqrt(252)
        ex = (VU.R[r]["EQ"] - VU.R[r]["CASH"]).dropna()
        y_t, y_r, y_v, y_pos = [], [], [], []
        for dt in dates:
            m1 = dt.to_period("M") + 1
            pr, pv = eqr[eqr.index < m1], mv[mv.index < m1]
            r1, v1 = eqr.get(m1, np.nan), mv.get(m1, np.nan)
            low = np.nan if len(pr) < 36 or np.isnan(r1) else float(r1 <= pr.quantile(0.2))
            hiv = np.nan if len(pv) < 36 or np.isnan(v1) else float(v1 > pv.quantile(0.8))
            y_r.append(low); y_v.append(hiv)
            y_t.append(np.nan if np.isnan(low) or np.isnan(hiv) else float(low or hiv))
            e1 = ex.get(m1, np.nan)
            y_pos.append(np.nan if np.isnan(e1) else float(e1 > 0))
        out[r] = pd.DataFrame({"turb": y_t, "low_ret": y_r, "high_vol": y_v, "eq_pos": y_pos}, index=dates)
    return out


def markov_probs(VU, dates, first_year=2006):
    """2-state Markov switching (switching variance) on monthly local equity excess returns, refit each
    January; at decision date d (month m) the filtered P(high-variance state) of month m-1."""
    from statsmodels.tsa.regime_switching.markov_regression import MarkovRegression
    out = {}
    for r in REGIONS:
        ex = (VU.R[r]["EQ"] - VU.R[r]["CASH"]).dropna() * 100
        ex.index = ex.index.to_timestamp()
        vals = pd.Series(np.nan, index=dates)
        log = []
        for Y, R0 in model_years(dates).items():
            if Y < first_year:
                continue
            m0 = R0.to_period("M")
            train = ex[ex.index.to_period("M") < m0]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                mod = MarkovRegression(train.values, k_regimes=2, trend="c", switching_variance=True)
                res = mod.fit(disp=False, search_reps=20, rng=SEED)     # seeded random start search (D49)
            params = res.params
            names = list(mod.param_names)
            s2 = [params[names.index(f"sigma2[{k}]")] for k in range(2)]
            hi = int(np.argmax(s2))
            log.append({"region": r, "year": Y, "n_train": len(train), "sigma_calm": np.sqrt(min(s2)),
                        "sigma_turb": np.sqrt(max(s2))})
            for d in dates[dates.year == Y]:
                obs = ex[ex.index.to_period("M") < d.to_period("M")]
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    f = MarkovRegression(obs.values, k_regimes=2, trend="c", switching_variance=True).filter(params)
                vals[d] = float(f.filtered_marginal_probabilities[-1, hi])
        out[r] = (vals, pd.DataFrame(log))
    return out
