"""t50: confidence-level robustness (DECISIONS D58).

Re-reads the SAME bootstrap draws as t34e (H1) and t36 (H2/H3): same functions, seeds and 2,000
stationary-block resamples, from the cached v2.1 state. Only the percentiles change:
90% = [5, 95] (primary, D44), 95% = [2.5, 97.5], 99% = [0.5, 99.5]. Nothing is refitted.

    python -m src.v2_ci_levels
"""
import json
import pickle

import numpy as np
import pandas as pd

from . import config as C
from . import v2_engine as EN
from .v2_study import CACHE, TAB, V2, boot_dists, save
from .v2_tier2 import h1_dists

LEVELS = {"90%": (5, 95), "95%": (2.5, 97.5), "99%": (0.5, 99.5)}
PAIRS = [("S2", "S1"), ("S3", "S1"), ("S1", "S0"), ("S2", "S0"), ("S0", "60/40"), ("S0", "Diversified 60/20")]
HYP = {"S2 - S1": "H2", "S3 - S1": "H2", "S1 - S0": "H3", "S2 - S0": "H3",
       "S0 - 60/40": "H3 (S0 vs benchmark)", "S0 - Diversified 60/20": "H3 (S0 vs benchmark)"}


def _levels(point, draws):
    out = {"point": point}
    for lv, (lo, hi) in LEVELS.items():
        a, b = np.percentile(draws, lo), np.percentile(draws, hi)
        out[f"{lv} low"], out[f"{lv} high"] = a, b
        out[f"{lv} verdict"] = "excludes zero" if (a > 0 or b < 0) else "includes zero"
    return out


def build():
    S = pickle.loads((CACHE / "signals.pkl").read_bytes())
    BT = pickle.loads((CACHE / "v2_state.pkl").read_bytes())["BT"]
    rows = []
    for r, cmp, n, d, bd in h1_dists(S):
        hyp = "H1" if cmp == "Brier GMM - Brier Human" else "H1 (info)"
        rows.append({"hypothesis": hyp, "region": r, "profile": "-", "comparison": cmp, "metric": "Brier diff",
                     **_levels(d.mean(), bd)})
    for r in ("US", "EU", "IN"):
        for p, v in EN.PROFILES.items():
            for i, (a, b) in enumerate(PAIRS):
                A = BT[(r, p, a)]
                Bb = BT[(r, p, b)] if b in EN.STRATS else BT[(r, "Benchmark", b)]
                pS, pC, dS, dC = boot_dists(A, Bb, v[5], 2000, seed=C.SEED + i)
                cmp = f"{a} - {b}"
                rows.append({"hypothesis": HYP[cmp], "region": r, "profile": p, "comparison": cmp, "metric": "Sharpe diff",
                             **_levels(pS, dS)})
                rows.append({"hypothesis": HYP[cmp], "region": r, "profile": p, "comparison": cmp, "metric": "CE diff (bp/yr)",
                             **_levels(pC, dC)})
    return pd.DataFrame(rows)


def gate(T):
    """Recomputed 90% bounds must equal the frozen t34e / t36 bounds to the stored precision (CSV, full float)."""
    e = pd.read_csv(TAB / "t34e_h1_bootstrap.csv").set_index(["region", "comparison"])
    t36 = pd.read_csv(TAB / "t36_bootstrap_differences.csv").set_index(["region", "profile", "comparison"])
    bad = 0
    for _, x in T.iterrows():
        if x["metric"] == "Brier diff":
            f = e.loc[(x["region"], x["comparison"])]
            ref = [f["diff"], f["90% CI low"], f["90% CI high"]]
        else:
            f = t36.loc[(x["region"], x["profile"], x["comparison"])]
            k = "Sharpe" if x["metric"] == "Sharpe diff" else "CE"
            ref = [f["Sharpe diff" if k == "Sharpe" else "CE diff (bp/yr)"], f[f"{k} 90% CI low"], f[f"{k} 90% CI high"]]
        got = [x["point"], x["90% low"], x["90% high"]]
        bad += sum(not np.isclose(g, r_, rtol=1e-12, atol=1e-12) for g, r_ in zip(got, ref))
    return bad


def summary(T):
    lines = []
    main = T[T["hypothesis"] != "H1 (info)"]
    sig90 = main["90% verdict"] == "excludes zero"
    for lv in ("95%", "99%"):
        flip = main[sig90 & (main[f"{lv} verdict"] == "includes zero")]
        lines.append(f"**90% → {lv}: {len(flip)} of {int(sig90.sum())} verdicts that exclude zero at 90% include zero at {lv}"
                     f" (no verdict can flip the other way).**")
    cnt = (main.assign(**{f"s{lv}": main[f"{lv} verdict"] == "excludes zero" for lv in LEVELS})
           .groupby(["hypothesis", "region"], sort=False)[[f"s{lv}" for lv in LEVELS]].sum().astype(int))
    cnt["rows"] = main.groupby(["hypothesis", "region"], sort=False).size()
    cnt.columns = ["excl. zero at 90%", "excl. zero at 95%", "excl. zero at 99%", "rows"]
    order = [(h, r) for h in ("H1", "H2", "H3", "H3 (S0 vs benchmark)") for r in ("US", "EU", "IN")]
    cnt = cnt.reindex([o for o in order if o in cnt.index])
    sig = main[sig90].copy()
    sig["holds at"] = np.where(sig["99% verdict"] == "excludes zero", "99%",
                               np.where(sig["95% verdict"] == "excludes zero", "95%", "90% only"))
    lines.append("Rows whose CI excludes zero at 90%, and the strictest level at which it still does:\n\n"
                 + sig[["hypothesis", "region", "profile", "comparison", "metric", "point", "holds at"]]
                 .to_markdown(index=False, floatfmt=".3f"))
    return lines, cnt


def run():
    T = build()
    bad = gate(T)
    if bad:
        print(f"  SANITY GATE FAILED: {bad} recomputed 90% values differ from t34e/t36; t50 not written")
        return None
    print(f"  sanity gate passed: all {len(T) * 3} recomputed 90% values equal t34e/t36")
    lines, cnt = summary(T)
    T = T.set_index(["hypothesis", "region", "profile", "comparison", "metric"])
    note = ("Confidence-level robustness (D58, added after results). Same bootstrap draws as t34e/t36 (stationary block, "
            "mean block 12, 2,000 reps, same seeds); only the percentiles change: 90% = [5, 95] (primary, pre-registered D44), "
            "95% = [2.5, 97.5], 99% = [0.5, 99.5]. Sanity gate: every recomputed 90% bound equals t34e/t36. "
            "H1 rows: Brier(first) - Brier(second), negative = first better; H2/H3 rows: Sharpe and CE (bp/yr, profile gamma) "
            "differences. 'H1 (info)' rows (VIX twin) are not counted in the summary.\n\n"
            + "\n\n".join(lines) + "\n\nCount of rows whose CI excludes zero, by hypothesis and region:\n\n"
            + cnt.to_markdown() + "\n\nFull table:")
    save(T, "t50_ci_levels", ".3f", note=note)
    cnt.reset_index().to_csv(TAB / "t50b_ci_level_counts.csv", index=False)
    return T, cnt


def add_paper_numbers():
    """Append t50 entries to paper_numbers_v2.json; assert every pre-existing entry is unchanged."""
    p = V2 / "paper_numbers_v2.json"
    old = json.loads(p.read_text())
    base = [x for x in old if not x["source"].endswith(("t50_ci_levels.csv", "t50b_ci_level_counts.csv"))]
    new = []
    T = pd.read_csv(TAB / "t50_ci_levels.csv")
    for _, x in T.iterrows():
        if x["hypothesis"] == "H1 (info)":
            continue
        key = f"{x['region']} {x['profile']} {x['comparison']} {x['metric']}"
        if x["profile"] == "-":
            key = f"{x['region']} H1 {x['comparison']}"
        for lv in ("95%", "99%"):
            for side in ("low", "high"):
                col = f"{lv} {side}"
                new.append({"name": f"t50 {key} {lv} CI {side}", "value": float(x[col]),
                            "unit": "ratio" if x["metric"] != "CE diff (bp/yr)" else "bp/yr",
                            "source": "outputs/v2/tables/t50_ci_levels.csv",
                            "row": {k: x[k] for k in ("hypothesis", "region", "profile", "comparison", "metric")}, "column": col})
    cnt = pd.read_csv(TAB / "t50b_ci_level_counts.csv")
    for _, x in cnt.iterrows():
        for col in ("excl. zero at 90%", "excl. zero at 95%", "excl. zero at 99%", "rows"):
            new.append({"name": f"t50 {x['hypothesis']} {x['region']} {col}", "value": float(x[col]), "unit": "count",
                        "source": "outputs/v2/tables/t50b_ci_level_counts.csv",
                        "row": {"hypothesis": x["hypothesis"], "region": x["region"]}, "column": col})
    out = base + new
    assert out[:len(base)] == base and len(base) == 711, "pre-existing paper numbers changed"
    p.write_text(json.dumps(out, indent=1))
    print(f"  paper_numbers_v2.json: {len(base)} unchanged + {len(new)} t50 entries")


if __name__ == "__main__":
    if run() is not None:
        add_paper_numbers()
