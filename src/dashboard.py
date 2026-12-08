"""outputs/dashboard/*.json for the static dashboard (spec 10). Front-end only from here: every
number the site shows is written by this file. No LLM text is generated here (commentary is a later
step and never feeds the backtest)."""
import numpy as np
import pandas as pd

from . import engine as E
from . import lab as L
from .macro import PLAIN, QUADS
from .universe import NAMES, BUCKETS
from .study import dump, rnd


def _bt_json(bt):
    w = (1 + bt["ret"]).cumprod()
    return {"month": [str(m) for m in bt.index], "ret": bt["ret"].round(6).tolist(),
            "wealth": w.round(5).tolist(), "drawdown": (w / w.cummax() - 1).round(5).tolist()}


def write(S, cp2, BT, W, K, lab, mc, Gd, ft, rp, t15a, t16):
    dd, mac, reg, probs, U = S["dd"], S["mac"], S["reg"], S["probs"], S["U"]
    last = dd[-1]
    # (1) Today
    today = {"as_of": last, "regions": {}, "methodology_badge": "No LLM output is used in any backtest (Lecture 9)."}
    for r, q in mac["quadrants"].items():
        x = q.loc[last]
        today["regions"][r] = {
            "quadrant": x["label"], "plain_english": PLAIN.get(x["label"], "Data too stale to call (D20): strategic weights."),
            "probabilities": {k: float(x[f"p_{k}"]) for k in QUADS}, "p_growth_up": float(x["p_growth_up"]),
            "p_inflation_up": float(x["p_inflation_up"]), "growth_stale": bool(x["growth_stale"]),
            "inflation_stale": bool(x["inflation_stale"]), "p_turbulent": float(reg[r]["p_turb"].get(last, np.nan)),
            "vix_above_25": bool(reg[r]["vix25"].get(last, 0) > 0),
            "survey_z3": float(mac["survey"][r]["z3"].get(last, np.nan))}
    today["guardrails"] = {c: (None if pd.isna(v) else bool(v)) for c, v in Gd.iloc[-1].items()}
    today["history"] = {r: rnd(q[["p_Recovery", "p_Overheat", "p_Stagflation", "p_Reflation", "label", "p_max"]].loc["2000":])
                        for r, q in mac["quadrants"].items()}
    dump("today", today)
    # (2) Signals: P(beats cash) per bucket and model, agreement meter
    pl = probs.xs(last, level="date")
    sig = {"as_of": last, "buckets": {}}
    for b in BUCKETS:
        if b not in pl.index:
            continue
        x = pl.loc[b]
        models = {k: float(x[k]) for k in ["tw_mom", "tw_faber", "tw_quad", "LR", "GBM"] if not pd.isna(x[k])}
        sig["buckets"][b] = {"name": NAMES[b], "models": models, "twin": float(x["twin"]),
                             "ensemble_raw": float(x["ensemble_raw"]), "p_final": float(x["p_final"]),
                             "agreement": float(np.mean([v > .5 for v in models.values()])),
                             "ml_models_on": int(x["n_ml_on"])}
    sig["gate"] = {"probability": rnd(S["pgate"].set_index("year")), "volatility": rnd(S["vgate"].set_index("year"))}
    sig["vol_forecasts_today"] = rnd(S["vols"].xs(last, level="date")[["EWMA", "HAR", "GBM", "Chronos", "ML_gated"]])
    dump("signals", sig)
    # (3) Allocation by profile, current weights, history, region tabs and currency switch
    alloc = {"as_of": last, "profiles": {}}
    for p in E.PROFILES:
        wf = W[f"{p} | +probability tilt (Full)"]
        alloc["profiles"][p] = {
            "strategic": dict(zip(E.BKT, E.PROFILES[p][:6])), "band": E.PROFILES[p][6], "gamma": E.PROFILES[p][7],
            "max_dd_tolerance": E.PROFILES[p][8], "weights_today": wf.iloc[-1].round(4).to_dict(),
            "weights_history": rnd(wf), "vt_scale": rnd(K[f"{p} | +probability tilt (Full)"].to_frame("k")),
            "performance": {ccy: {s: _bt_json(BT[(f"{ccy}:" if ccy != "USD" else "") + f"{p} | {s}"])
                                  for s in ["Strategic", "+probability tilt (Full)"]} for ccy in ["USD", "EUR", "INR"]}}
    alloc["benchmarks"] = {k: _bt_json(BT[k]) for k in ["60/40", "1/N", "RP", "baseline_v1 (VT: GBM + regimes)"]}
    alloc["headline"] = rnd(t15a.reset_index())
    alloc["robustness"] = rnd(t16.reset_index())
    dump("allocation", alloc)
    # (4) Allocation Lab: grid explorer (USD/EUR/INR), start-year heatmap, archetypes
    labj = {"common_sample": lab["common_sample"], "buckets": L.BKT, "hindsight_warning":
            "History mode uses hindsight on purpose: it describes the past, it does not choose anything.",
            "grid_weights": (lab["grid"] * 100).round().astype(int).tolist(), "grid_metrics": {}}
    for ccy, (BR, net, met) in lab["hist"].items():
        labj["grid_metrics"][ccy] = {c: met[c].round(2).tolist() for c in met}
    labj["bucket_returns"] = {ccy: rnd(h[0]) for ccy, h in lab["hist"].items()}
    labj["candidates"] = {k: np.round(v, 4).tolist() for k, v in lab["cand"].items()}
    labj["startyear_rank"] = rnd(lab["rank"])
    labj["archetypes"] = rnd(lab["arche"])
    labj["by_state"] = rnd(lab["by_state"])
    labj["strategy_mode"] = {k: _bt_json(v) for k, v in lab["strategy"].items()}
    dump("lab", labj)
    # (5) Build-your-own: Monte Carlo summary + fans, crisis replays
    mcj = {"p_turbulent_now": mc["p_now"], "table": rnd(mc["table"].reset_index()),
           "fan_10y": {k: np.round(v, 4).tolist() for k, v in mc["fan"].items()},
           "calibration": rnd(mc["cal"]), "crises": {"GFC": ["2007-10", "2009-03"], "Covid": ["2020-02", "2020-04"],
                                                     "2022": ["2022-01", "2022-12"]},
           "method": "Stationary block bootstrap (mean block 12 months) of monthly bucket returns, start months weighted "
                     "by similarity to today's turbulence probability. Gross of costs."}
    dump("montecarlo", mcj)
    # (6) Research: does our data agree?
    dump("research", {"panel": rnd(rp.reset_index()), "guardrail_fire_table": rnd(ft.astype(object).reset_index()),
                      "guardrails_monthly": rnd(Gd.astype(float))})
    # (7) Methods and limitations
    dump("methods", {"disclaimer": "Educational, not investment advice.",
                     "decisions_log": "DECISIONS.md D18-D33 (provisional items flagged)",
                     "timing": "Decide on the second-to-last trading day, trade at the month-end close, hold one month.",
                     "costs": "10 bp per unit of turnover; borrowing at cash + 50 bp.",
                     "limitations": ["India macro inputs stale after 2025 (D20): India axes neutral.",
                                     "Non-ALFRED macro series are latest vintage.",
                                     "Chronos-Bolt pretraining may overlap the sample before Nov 2024 (D23).",
                                     "Fund NAV smoothing (VWEHX, MERFX) understates daily risk; weekly data used (D18)."]})
