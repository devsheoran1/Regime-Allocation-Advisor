"""Exploratory baselines for the AI ranking (DECISIONS D87 item 3): ridge only, same walk-forward, embargo, inner grid and
seeds as the frozen ridge model. Written to outputs/v3/tables/t82_baselines.*. Frozen numbers are not changed.

    python -m src.v3_baselines            # 100 placebo runs per country and variant
    python -m src.v3_baselines --quick    # 10 placebo runs
"""
import pickle
import sys
import time

import numpy as np
import pandas as pd
import statsmodels.api as sm
from joblib import Parallel, delayed

from . import config as C
from . import v3_engine as E
from .v3_features import ASSET_FEATURES, DATE_FEATURES
from .v3_names import ASSET
from .v3_quadrants import REGIONS

OUT = C.OUT / "v3" / "tables"
DATE_SETS = {
    "phase probabilities only": ["p_Recovery", "p_Overheat", "p_Stagflation", "p_Reflation", "growth_score", "infl_score"],
    "macro only": ["ogap_z", "cli_z", "cli_chg3_z", "taylor_gap_z", "slope_10y2y_z", "slope_10y3m_z", "sb_corr36_z", "gap_x_rv_z"],
}
ASSET_SETS = {"momentum and bond carry only": ["mom3", "mom12", "carry_z"]}
NOTE = ("Exploratory, added after the v3 freeze (D87 item 3). Ridge only; same walk-forward, 3-month embargo, inner grid and "
        "seeds as the frozen ridge model. Rank IC against realised 3-month excess returns; Newey-West t with lag 2; placebo = "
        "the same model refitted on targets shuffled within date, scored against the real targets (100 runs per country).")


def variant_fe(FE, dates=None, assets=None):
    """Copy of the feature dictionary with excluded features blanked: date features -> NaN (dropped), asset features -> 0."""
    out = {"date": {}, "asset": {}}
    for r in REGIONS:
        d = FE["date"][r].copy()
        keep = dates if dates is not None else list(d.columns)
        for c in d.columns:
            if c not in keep:
                d[c] = np.nan
        out["date"][r] = d
        a = {}
        for k, v in FE["asset"][r].items():
            if assets is not None and k not in assets:
                a[k] = v * 0.0
            else:
                a[k] = v
        out["asset"][r] = a
    return out


def historical_mean_scores(P):
    """Expanding mean of each asset's realised target, using only targets known at the decision date (no model)."""
    n = P.n
    S_ = np.full((n, 5), np.nan)
    use = np.where(np.isfinite(P.Y), P.Y, np.nan)
    for i in range(n):
        ok = (P.mi <= P.mi[i] - P.h - 1)[:, None] & np.isfinite(P.Y)
        cnt = ok.sum(axis=0)
        s = np.where(ok, P.Y, 0.0).sum(axis=0)
        with np.errstate(invalid="ignore", divide="ignore"):
            S_[i] = np.where(cnt >= E.MIN_ROWS, s / cnt, np.nan)
    return S_


def _real(S, FE, r, ri, od, dates, assets):
    P = E.Panel(S, FE, r, 3)
    sc, logs, oofs, models = E.walk_forward(P, "ridge", ri, 0, od)
    return sc, models


def _placebo(S, FE, r, ri, od, cfgs, run):
    P = E.Panel(S, FE, r, 3)
    sc, *_ = E.walk_forward(P, "ridge", ri, 0, od, frozen_cfg=cfgs, shuffle_seed=50000 + 1000 * ri + run)
    return sc


def stats(P, S_, od):
    ic = E.ic_series(P, S_, od).dropna()
    if len(ic) < 12:
        return np.nan, np.nan, len(ic), ic
    t = sm.OLS(ic.values, np.ones(len(ic))).fit(cov_type="HAC", cov_kwds={"maxlags": 2}).tvalues[0]
    return ic.mean(), t, len(ic), ic


def run(quick=False):
    t0 = time.time()
    n_runs = 10 if quick else 100
    S = pickle.loads((C.OUT / "v2" / "cache" / "signals.pkl").read_bytes())
    FE = pickle.loads((C.OUT / "v3" / "cache" / "features.pkl").read_bytes())
    MOD = pickle.loads((C.OUT / "v3" / "cache" / "v3_models.pkl").read_bytes())
    od = [i for i, d in enumerate(S["dd"]) if d in set(S["od"])]
    variants = [("all features (frozen ridge model)", None, None)] + \
               [(k, v, None) for k, v in DATE_SETS.items()] + \
               [(k, None, v) for k, v in ASSET_SETS.items()]
    rows = []
    for name, dates, assets in variants:
        for ri, r in enumerate(REGIONS):
            if name.startswith("all features"):
                S_ = MOD[(r, "ridge")]["scores"]
                P = E.Panel(S, FE, r, 3)
                cfgs = {D: m["cfg"] for D, m in MOD[(r, "ridge")]["models"].items()}
            else:
                FEv = variant_fe(FE, dates, assets)
                P = E.Panel(S, FEv, r, 3)
                S_, _, _, models = E.walk_forward(P, "ridge", ri, 0, od)
                cfgs = {D: m["cfg"] for D, m in models.items()}
            m, t, n, _ = stats(P, S_, od)
            rows.append({"region": r, "baseline": name, "months": n, "mean rank IC": m, "NW t (lag 2)": t, "_S": S_, "_cfg": cfgs,
                         "_FE": FEv if not name.startswith("all") else FE, "_P": P})
            print(f"  {r} {name}: IC {m:.3f} t {t:.2f} [{time.time() - t0:.0f}s]", flush=True)
    # historical mean
    for ri, r in enumerate(REGIONS):
        P = E.Panel(S, FE, r, 3)
        Sh = historical_mean_scores(P)
        m, t, n, _ = stats(P, Sh, od)
        rows.append({"region": r, "baseline": "historical mean only", "months": n, "mean rank IC": m, "NW t (lag 2)": t,
                     "_S": Sh, "_cfg": None, "_FE": FE, "_P": P})
    # placebo per variant (not for the historical mean: it has no fitted model)
    jobs = []
    for row in rows:
        if row["baseline"] == "historical mean only" or row["_cfg"] is None:
            continue
        ri = REGIONS.index(row["region"])
        for run_i in range(n_runs):
            jobs.append((row["baseline"], row["region"], delayed(_placebo)(S, row["_FE"], row["region"], ri, od, row["_cfg"], run_i)))
    res = Parallel(n_jobs=6, backend="loky")(j[2] for j in jobs)
    plac = {}
    for (name, r, _), sc in zip(jobs, res):
        P = [x for x in rows if x["baseline"] == name and x["region"] == r][0]["_P"]
        m, _, _, _ = stats(P, sc, od)
        plac.setdefault((name, r), []).append(m)
    out = []
    for row in rows:
        key = (row["baseline"], row["region"])
        pl = np.array(plac.get(key, []), dtype=float)
        pct = float(100 * np.mean(pl < row["mean rank IC"])) if len(pl) and np.isfinite(row["mean rank IC"]) else np.nan
        out.append({"country": row["region"], "baseline": row["baseline"], "months": row["months"],
                    "mean rank IC": row["mean rank IC"], "NW t (lag 2)": row["NW t (lag 2)"],
                    "placebo runs": int(len(pl)), "placebo mean IC": float(np.nanmean(pl)) if len(pl) else np.nan,
                    "percentile against placebo": pct})
    df = pd.DataFrame(out)
    df.to_csv(OUT / "t82_baselines.csv", index=False)
    md = NOTE + "\n\n" + df.to_markdown(index=False, floatfmt=".3f") + "\n"
    (OUT / "t82_baselines.md").write_text("# t82 baselines for the AI ranking (exploratory, D87 item 3)\n\n" + md)
    print(f"[baselines] wrote t82 {df.shape} in {time.time() - t0:.0f}s")
    return df


if __name__ == "__main__":
    run(quick="--quick" in sys.argv)
