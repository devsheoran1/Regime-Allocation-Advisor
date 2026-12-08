"""Targeted v2 rerun after the D52 holiday fix (DECISIONS D52-D54).

Recomputes the regional GMMs with rolling windows on each series' own trading days, then reruns only
what depends on P_turb; every signal whose inputs did not change is loaded from outputs/v2/cache.
`python run_all.py --v2` still rebuilds everything from scratch and gives the same result.

    python 07_rerun_v2_fix.py            # rerun, then write t49_fix_impact.md
    python 07_rerun_v2_fix.py --t49      # only rewrite t49 (before = the v2 freeze a85fcc3)
"""
import io
import pickle
import shutil
import subprocess
import sys
import time

import pandas as pd

from src import v2_data as V, v2_signals as SG, v2_engine as EN, v2_study as ST, v2_figures as F, v2_tier2 as T2

FREEZE = "a85fcc3"


def _before(name):
    raw = subprocess.run(["git", "show", f"{FREEZE}:outputs/v2/tables/{name}.csv"], capture_output=True, check=True).stdout
    return pd.read_csv(io.BytesIO(raw))


def _after(name):
    return pd.read_csv(ST.TAB / f"{name}.csv")


def _side(name, keys, cols, query=None):
    b, a = _before(name), _after(name)
    if query:
        b, a = b.query(query), a.query(query)
    m = b.set_index(keys)[cols].join(a.set_index(keys)[cols], lsuffix=" before", rsuffix=" after")
    for c in cols:
        m[c + " change"] = m[c + " after"] - m[c + " before"]
    return m[[f"{c} {k}" for c in cols for k in ("before", "after", "change")]]


def t49(missing=None):
    """Internal impact note of D52 (and D53, which did not change India's bonds)."""
    h = _side("t35_headline", ["region", "strategy"], ["Sharpe", "CE at profile gamma %", "Max DD %"],
              "profile == 'Balanced' or profile == 'Benchmark'")
    h.columns = [c.replace("CE at profile gamma %", "CE %").replace("Max DD %", "MaxDD %") for c in h.columns]
    d = _side("t36_bootstrap_differences", ["region", "profile", "comparison"],
              ["Sharpe diff", "Sharpe 90% CI low", "Sharpe 90% CI high", "CE diff (bp/yr)"])
    e = _side("t34e_h1_bootstrap", ["region", "comparison"], ["diff", "90% CI low", "90% CI high"])
    g = _side("t39_deflated_sharpe", ["region", "profile", "strategy"], ["Deflated Sharpe probability"],
              "profile == 'Balanced' or profile == 'Benchmark'")
    pl = _side("t47_placebo", ["region"], ["S1-S0 p95", "S2-S0 p5", "S2-S0 p95"])
    gate = []
    for nm in ["t34c_ai_probability_gate", "t34d_ai_vol_gate"]:
        for when, df in (("before", _before(nm)), ("after", _after(nm))):
            on = [c for c in df.columns if c.endswith(" on")]
            gate.append(df.groupby("region")[on].sum().assign(table=nm, run=when).reset_index())
    gate = pd.concat(gate).set_index(["table", "region", "run"])
    md = ["# t49 fix impact (internal, not a paper table): D52 holiday fix, D53 India bonds", "",
          f"Before = v2 freeze `{FREEZE}`; after = `07_rerun_v2_fix.py`. Balanced profile and benchmarks unless stated.", "",
          "- **D52:** 21-day GMM inputs now use each series' own trading days. US inputs had no holiday NaNs, so the US "
          "P_turb, AI models, vol models, S2 and S3 are identical (reused). EU and India changed.",
          "- **D53:** CCIL tenor indices could not be scripted (ccilindia.com geo-blocks this network, HTTP 403). "
          "India keeps the D38 bonds (T-bill short, no medium, halves), so India moves only through D52.", ""]
    if missing:
        md += ["## P_turb missing on out-of-sample decision dates (251)", "", "| region | before | after |", "|---|---|---|"]
        md += [f"| {r} | {b} | {a} |" for r, (b, a) in missing.items()] + [""]
    flips = []
    for nm, keys, pairs in [("t36_bootstrap_differences", ["region", "profile", "comparison"],
                             [("Sharpe 90% CI low", "Sharpe 90% CI high"), ("CE 90% CI low", "CE 90% CI high")]),
                            ("t34e_h1_bootstrap", ["region", "comparison"], [("90% CI low", "90% CI high")])]:
        b, a = _before(nm).set_index(keys), _after(nm).set_index(keys)
        for lo, hi in pairs:
            sb = (b[lo] > 0).astype(int) - (b[hi] < 0).astype(int)
            sa = (a[lo] > 0).astype(int) - (a[hi] < 0).astype(int)
            for idx in sb.index[sb != sa]:
                flips.append({"table": nm, "row": " / ".join(map(str, idx)), "interval": lo.replace(" low", ""),
                              "before": f"[{b.at[idx, lo]:.3f}, {b.at[idx, hi]:.3f}]",
                              "after": f"[{a.at[idx, lo]:.3f}, {a.at[idx, hi]:.3f}]"})
    md += ["## 90% intervals that changed side of zero", "",
           pd.DataFrame(flips).to_markdown(index=False) if flips else "none", ""]
    for title, df, f in [("Headline (t35): Sharpe, CE at profile gamma (% a year), max drawdown (%)", h, ".3f"),
                         ("Bootstrap differences, all profiles (t36)", d, ".3f"),
                         ("H1 Brier differences (t34e)", e, ".4f"),
                         ("Deflated Sharpe probability (t39)", g, ".3f"),
                         ("Placebo bands (t47)", pl, ".3f"),
                         ("Gate-on years (t34c probability gate, t34d vol gate)", gate, ".0f")]:
        md += [f"## {title}", "", df.to_markdown(floatfmt=f), ""]
    (ST.TAB / "t49_fix_impact.md").write_text("\n".join(md) + "\n")
    print("  wrote t49_fix_impact.md")


if "--t49" in sys.argv:
    A, Z = (pickle.loads((ST.CACHE / n).read_bytes()) for n in ("signals_pre_d52.pkl", "signals.pkl"))
    t49({r: tuple(int(X["preg"][r]["p_turb"].loc[X["od"]].isna().sum()) for X in (A, Z)) for r in V.REGIONS})
    sys.exit()

t0 = time.time()
old_p = ST.CACHE / "signals.pkl"
pre = ST.CACHE / "signals_pre_d52.pkl"
if not pre.exists():
    shutil.copy(old_p, pre)
S = pickle.loads(pre.read_bytes())
dd = S["dd"]

# ---- inputs that D52 does not touch: check they are what the current code produces, then reuse
eqs = SG.local_equity_state(S["VU"], dd)
S1 = SG.human_scores(S["mac"], eqs, dd)
for r in V.REGIONS:
    assert S1[r].equals(S["S1"][r]), f"S1 {r} differs from the cache: run run_all.py --v2 instead"
print("reused : bundle, universe, macro, stress/trend inputs, S1 human scores, SAA reviews (checked/unchanged inputs)")

# ---- GMM regimes: recomputed (D52), then a per-region dependency check
preg = SG.regimes_v2(S["B"], dd)
changed = [r for r in V.REGIONS if not (preg[r]["daily_prob"].equals(S["preg"][r]["daily_prob"]))]
print("rerun  : regional GMMs (all regions)")
print("P_turb changed in:", changed or "none")
od = S["od"]
missing = {}
for r in V.REGIONS:
    b, a = S["preg"][r]["p_turb"].loc[od], preg[r]["p_turb"].loc[od]
    missing[r] = (int(b.isna().sum()), int(a.isna().sum()))
    print(f"  {r}: P_turb missing on OOS decision dates {missing[r][0]} -> {missing[r][1]}")

probs, vols, pg, vg = dict(S["probs"]), dict(S["vols"]), S["pgate"], S["vgate"]
for r in changed:
    probs[r], g1, _ = SG.ai_probs(S["VU"], r, dd, S["mac"], preg)
    vols[r], g2 = SG.vol_region(S["VU"], r, dd, preg)
    pg = pd.concat([pg[pg["region"] != r], g1])
    vg = pd.concat([vg[vg["region"] != r], g2])
print("rerun  : AI return models, ML vol models, S2, S3, risk inputs for", changed)
print("reused : the same for", [r for r in V.REGIONS if r not in changed])
S2 = {r: (SG.ai_scores(probs[r], preg[r], dd) if r in changed else S["S2"][r]) for r in V.REGIONS}
S3 = {r: (EN.combined_scores(S1[r], S2[r]) if r in changed else S["S3"][r]) for r in V.REGIONS}
rdates = od.union(dd[-1:])
rinp = {r: (EN.risk_inputs(S["VU"], r, rdates, vols[r]) if r in changed else S["rinp"][r]) for r in V.REGIONS}
S.update(preg=preg, probs=probs, vols=vols, pgate=pg, vgate=vg, S2=S2, S3=S3, rinp=rinp)
old_p.write_bytes(pickle.dumps(S))

# ---- downstream stages (all read P_turb or S2/S3); T1 data audit and the v1 badge table t48b are reused
print("reused : T1 data audit (t30*), t48b v1 badges (v1 inputs only)")
print("rerun  : T3 regimes, T4 H1, T5 backtests, T6 duration, T7 toggles, DSR, T8 forward view, today, figures,"
      " ADF, paper numbers, dashboard, t34e, t44-t48")
T3 = ST.t3_regimes(S)
ST.t4_h1(S)
T5 = ST.t5_backtests(S, 2000)
ST.t6_duration(S)
T7 = ST.t7_toggles(S)
ST.t39_dsr(S, T5, T7["trials"])
T8 = ST.t8_forward(S, T5, 2000, 2000)
ST.today(S)
F.f30_timelines(S); F.f31_corr_heatmaps(T3["t32b"]); F.f32_cross_region(T3["P"])
F.f33_cumulative(T5["BT"]); F.f34_ce_diff(T5["t36"])
ST.t43_adf(S)
T2.run(tasks=("t34e", "t44", "t45", "t46", "t47", "t48"), S=S)
ST.paper_numbers()
ST.dashboard(S, T5, T7, T8, T3["t32b"])
t49(missing)
(ST.CACHE / "v2_state.pkl").write_bytes(pickle.dumps({"BT": T5["BT"], "t35": T5["t35"], "t36": T5["t36"]}))
print(f"== targeted rerun done in {time.time() - t0:.0f}s")
