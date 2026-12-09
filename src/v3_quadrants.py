"""v3 quadrant evidence (DECISIONS D69, D68, D76): tables t60, t60b, t61. Full-sample and DESCRIPTIVE ONLY:
they feed the Research Explorer and nothing that trades. Post-v2 study, pre-registered in commit 11e0545.

    python -m src.v3_quadrants            # 2,000 bootstrap draws
    python -m src.v3_quadrants --quick    # 200 draws

Inputs: the frozen v2 signal cache (outputs/v2/cache/signals.pkl): D27 quadrant labels and probabilities, D41 output-gap
phases, home-currency monthly returns. Nothing from v2 is recomputed.
"""
import pickle
import sys
import time
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm

from . import config as C
from . import lab as L
from .v3_names import ASSET, DISPLAY, OG_PHASES, QUADS, dq

warnings.filterwarnings("ignore")
OUT = C.OUT / "v3"
TAB = OUT / "tables"
REGIONS = ["US", "EU", "IN"]
ORDER = ["EQ", "BD_S", "BD_M", "BD_L", "DUR", "COMM", "GOLD", "ALT", "CASHRISK", "RE"]      # seed index (D69d)
GLOBAL = ["COMM", "GOLD", "ALT"]
CRISIS = [("2008-09", "2009-06"), ("2020-02", "2020-04")]
CONF = 0.60
LEVELS = {90: (5, 95), 95: (2.5, 97.5), 99: (0.5, 99.5)}
MIN_N, MIN_SPELLS = 36, 3
KEYS = QUADS + ["G_up", "G_dn", "I_up", "I_dn"]
GROWTH_UP, INFL_UP = ["Recovery", "Overheat"], ["Overheat", "Stagflation"]


# ============================================================================ data
def load_state():
    return pickle.loads((C.OUT / "v2" / "cache" / "signals.pkl").read_bytes())


def build_region(S, r):
    """One row per holding month (Jan 2006 - Nov 2026): labels at the decision date, excess returns of the next month."""
    od, VU = S["od"], S["VU"]
    hm = pd.PeriodIndex([d.to_period("M") + 1 for d in od], freq="M")
    q = S["mac"]["quadrants"][r].loc[od]
    qus = S["mac"]["quadrants"]["US"].loc[od]
    D = pd.DataFrame(index=hm)
    D["lab"] = q["label"].values
    for k in QUADS:
        D[f"p_{k}"] = q[f"p_{k}"].values
        D[f"us_p_{k}"] = qus[f"p_{k}"].values
    D["p_max"] = q["p_max"].values
    D["us_lab"] = qus["label"].values
    D["stale"] = (q["growth_stale"].astype(bool) | q["inflation_stale"].astype(bool)).values
    D["growth_score"], D["infl_score"] = q["growth_score"].values, q["inflation_score"].values
    D["og"] = S["S1"][r]["phase"].loc[od].values
    R = VU.R[r].reindex(hm)
    ex = R.drop(columns="CASH").sub(R["CASH"], axis=0)
    bonds = VU.bonds(r)
    risky = pd.concat([ex["EQ"], ex[bonds].mean(axis=1), ex["COMM"], ex["GOLD"]], axis=1)
    X = pd.DataFrame(index=hm)
    for a in ["EQ", "BD_S", "BD_M", "BD_L", "COMM", "GOLD", "ALT"]:
        X[a] = ex[a] if (a in VU.bonds(r) or not a.startswith("BD")) else np.nan
    X["DUR"] = R["BD_L"] - R["BD_S"]
    X["CASHRISK"] = -risky.mean(axis=1, skipna=False)
    if r == "US":
        X["RE"] = VU.re_us.reindex(hm) - R["CASH"]
    else:
        X["RE"] = np.nan
    if r == "IN":
        X["BD_S"] = np.nan          # D69a: India's short bucket is the cash-like proxy, not tested as a bond
    return D, 100 * X               # percent per month


# ============================================================================ bootstrap statistics
def _members(lab, P, kind):
    """Weight matrix (n x 8): 4 quadrants, growth up / down, inflation up / down."""
    n = len(lab)
    if kind == "prob":
        M4 = P
    else:
        M4 = np.column_stack([(lab == k).astype(float) for k in QUADS])
        if kind == "conf":
            M4 = M4 * (P.max(axis=1) >= CONF)[:, None]
    gu, iu = M4[:, [0, 1]].sum(1), M4[:, [1, 2]].sum(1)
    gd, idn = M4[:, [2, 3]].sum(1), M4[:, [0, 3]].sum(1)
    return np.column_stack([M4, gu, gd, iu, idn])


def _spells(mask, pos):
    """Number of runs of consecutive calendar months inside the mask."""
    if not mask.any():
        return 0
    adj = np.r_[False, np.diff(pos) == 1]
    cont = mask & np.r_[False, mask[:-1]] & adj
    return int(mask.sum() - cont.sum())


def _stats(X, M, idx):
    Xi, Mi = X[idx], M[idx]
    num = np.einsum("bn,bnk->bk", Xi, Mi)
    den = Mi.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = np.where(den > 0, num / den, np.nan)
    unc = Xi.mean(1)
    diff = mean - unc[:, None]
    return mean, diff


def analyse(x, M, hard, pos, seed, B, with_t=False):
    """Rows for the 4 quadrant cells and the 2 axis contrasts of one version. x: percent excess returns, M: weights.
    hard: the hard-label membership matrix (n x 8) used for n and spells; pos: calendar month ordinal."""
    n = len(x)
    idx = L.stationary_paths(n, B, n, 12, np.random.default_rng(seed))
    mean_b, diff_b = _stats(x, M, idx)
    mean_p, diff_p = _stats(x, M, np.arange(n)[None, :])
    rows = []
    specs = [(k, KEYS.index(k), "cell") for k in QUADS] + [("growth", (4, 5), "contrast"), ("inflation", (6, 7), "contrast")]
    for key, j, kind in specs:
        if kind == "cell":
            pt, pt_mean = diff_p[0, j], mean_p[0, j]
            dist, dmean = diff_b[:, j], mean_b[:, j]
            mem = hard[:, j] > 0
            n_eff = float(M[:, j].sum())
        else:
            a, b = j
            pt, pt_mean = mean_p[0, a] - mean_p[0, b], np.nan
            dist, dmean = mean_b[:, a] - mean_b[:, b], None
            mem = hard[:, a] > 0
            n_eff = float(min(M[:, a].sum(), M[:, b].sum()))
        row = {"key": key, "kind": kind, "n": int(mem.sum()), "n_eff": n_eff,
               "spells": _spells(mem, pos) if kind == "cell" else min(_spells(hard[:, a] > 0, pos), _spells(hard[:, b] > 0, pos)),
               "mean": pt_mean, "diff": pt, "draws_ok": int(np.isfinite(dist).sum())}
        if kind == "contrast":
            row["n"] = int(min((hard[:, a] > 0).sum(), (hard[:, b] > 0).sum()))
        for lv, (lo, hi) in LEVELS.items():
            row[f"diff_lo{lv}"], row[f"diff_hi{lv}"] = (np.nanpercentile(dist, lo), np.nanpercentile(dist, hi)) \
                if np.isfinite(dist).sum() > 20 else (np.nan, np.nan)
            if dmean is not None:
                row[f"mean_lo{lv}"], row[f"mean_hi{lv}"] = (np.nanpercentile(dmean, lo), np.nanpercentile(dmean, hi)) \
                    if np.isfinite(dmean).sum() > 20 else (np.nan, np.nan)
            else:
                row[f"mean_lo{lv}"] = row[f"mean_hi{lv}"] = np.nan
        row["t_nw3"] = np.nan
        if with_t:
            d = hard[:, j] if kind == "cell" else hard[:, j[0]]
            if 0 < d.sum() < n:
                m = sm.OLS(x, sm.add_constant(d)).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
                row["t_nw3"] = float(m.tvalues[1])
        rows.append(row)
    return rows


def _crisis_mask(hm):
    m = np.zeros(len(hm), bool)
    for a, b in CRISIS:
        m |= (hm >= pd.Period(a, "M")) & (hm <= pd.Period(b, "M"))
    return m


def quadrant_rows(D, X, r, B):
    """All quadrant-keyed versions for one region (D69b-e)."""
    rows = []
    ri = REGIONS.index(r)
    hm = D.index
    crisis = _crisis_mask(hm)
    P = D[[f"p_{k}" for k in QUADS]].values
    Pus = D[[f"us_p_{k}" for k in QUADS]].values
    lab, labus = D["lab"].values, D["us_lab"].values
    base_ok = (~D["stale"].values) & np.isin(lab, QUADS)
    for a in ORDER:
        if X[a].notna().sum() == 0:
            continue
        seed = 6000 + 100 * ri + ORDER.index(a)
        ok = base_ok & X[a].notna().values
        xs = X[a].values
        versions = [("main", ok, lab, P, "hard"), ("prob", ok, lab, P, "prob"), ("conf", ok, lab, P, "conf"),
                    ("excrisis", ok & ~crisis, lab, P, "hard")]
        if r != "US" and a in GLOBAL:
            versions.append(("uskeyed", ok & np.isin(labus, QUADS), labus, Pus, "hard"))
        for vname, m, lb, Pm, kind in versions:
            pos = hm.asi8[m] if hasattr(hm, "asi8") else np.array([p.ordinal for p in hm[m]])
            hard = _members(lb[m], Pm[m], "hard" if kind != "conf" else "conf")
            M = _members(lb[m], Pm[m], kind)
            res = analyse(xs[m], M, hard if kind != "prob" else _members(lb[m], Pm[m], "hard"), pos, seed, B,
                          with_t=(vname == "main"))
            for row in res:
                rows.append({"region": r, "asset": a, "framework": "quadrant", "version": vname, **row})
    return rows


def og_rows(D, X, r, B):
    """Output-gap cycle phases (D41 S1 states): hard labels, main and crisis-excluded."""
    rows, ri = [], REGIONS.index(r)
    hm = D.index
    crisis = _crisis_mask(hm)
    og = D["og"].values
    for a in ["EQ", "DUR", "COMM", "GOLD", "ALT"]:
        if X[a].notna().sum() == 0:
            continue
        seed = 6000 + 100 * ri + ORDER.index(a)
        ok = np.isin(og, OG_PHASES) & X[a].notna().values
        for vname, m in [("main", ok), ("excrisis", ok & ~crisis)]:
            pos = np.array([p.ordinal for p in hm[m]])
            M = np.column_stack([(og[m] == k).astype(float) for k in OG_PHASES] + [np.zeros(m.sum())] * 4)
            res = analyse(X[a].values[m], M, M, pos, seed, B, with_t=(vname == "main"))
            for row in res[:4]:
                row = dict(row)
                row["key"] = OG_PHASES[QUADS.index(row["key"])]
                rows.append({"region": r, "asset": a, "framework": "og", "version": vname, **row})
    return rows


# ============================================================================ claims and verdicts (D69h, D69i)
def claims():
    """(id, framework, kind, key, asset, direction, text) - fixed in D69h before t60 was computed."""
    C_ = [("C1", "Investment Clock", "cell", "Recovery", "EQ", +1),
          ("C2", "Investment Clock", "cell", "Overheat", "COMM", +1),
          ("C3", "Investment Clock", "cell", "Stagflation", "CASHRISK", +1),
          ("C4", "Investment Clock", "cell", "Reflation", "BD_HOME", +1)]
    B_ = [("B1", "All Weather", "contrast", "growth", "EQ", +1), ("B2", "All Weather", "contrast", "growth", "COMM", +1),
          ("B3", "All Weather", "contrast", "growth", "BD_HOME", -1), ("B4", "All Weather", "contrast", "inflation", "COMM", +1),
          ("B5", "All Weather", "contrast", "inflation", "GOLD", +1), ("B6", "All Weather", "contrast", "inflation", "EQ", -1),
          ("B7", "All Weather", "contrast", "inflation", "BD_HOME", -1)]
    O_ = []
    sc = {"Recovery": {"EQ": 1}, "Expansion": {"EQ": 1, "DUR": -1, "COMM": 1},
          "Slowdown": {"EQ": -1, "DUR": 1, "GOLD": 1},
          "Downturn": {"EQ": -1, "DUR": 1, "COMM": -1, "GOLD": 1, "ALT": -1}}
    for i, (ph, d) in enumerate(sc.items()):
        for a, s in d.items():
            O_.append((f"O{len(O_) + 1}", "Output-gap cycle rules", "cell", ph, a, s))
    return C_ + B_ + O_


def claim_text(cid, fw, kind, key, asset, s):
    an = {"BD_HOME": "Home bonds", "CASHRISK": "Cash"}.get(asset, ASSET.get(asset, asset))
    if fw == "Investment Clock":
        if asset == "CASHRISK":
            return f"{dq(key)}: cash does better than the risky assets"
        return f"{dq(key)}: {an.lower()} above its average"
    if fw == "All Weather":
        ax = "growth" if key == "growth" else "inflation"
        up_dn = ("rising", "falling") if s > 0 else ("falling", "rising")
        return f"{an}: stronger when {ax} is {up_dn[0]} than when it is {up_dn[1]}"
    dirn = "above" if s > 0 else "below"
    return f"OG cycle: {key}: {ASSET.get(asset, asset).lower()} {dirn} its average"


def _excl(lo, hi, s):
    return (lo > 0) if s > 0 else (hi < 0)


def verdict(row, s):
    if row["n"] < MIN_N or row["spells"] < MIN_SPELLS:
        return "insufficient"
    pt, lo, hi = row["diff"], row["diff_lo90"], row["diff_hi90"]
    if not np.isfinite(pt) or not np.isfinite(lo):
        return "insufficient"
    if _excl(lo, hi, s):
        return "holds"
    if np.sign(pt) == s:
        return "partly"
    if _excl(lo, hi, -s):
        return "fails"
    return "not supported"


def t61(T):
    rows = []
    for cid, fw, kind, key, asset, s in claims():
        fwk = "og" if fw.startswith("Output") else "quadrant"
        for r in REGIONS:
            a = asset
            if a == "BD_HOME":
                a = "BD_L" if r == "IN" else "BD_M"
            t = T[(T.region == r) & (T.asset == a) & (T.framework == fwk) & (T.key == key)]
            main = t[t.version == "main"]
            if main.empty:
                continue
            m = main.iloc[0]
            v = verdict(m, s)
            out = {"id": cid, "framework": fw, "claim": claim_text(cid, fw, kind, key, asset, s), "region": r,
                   "tested asset": a, "direction": "+" if s > 0 else "-", "n": m["n"], "spells": m["spells"],
                   "estimate (% per month)": m["diff"], "CI90 low": m["diff_lo90"], "CI90 high": m["diff_hi90"],
                   "CI95 low": m["diff_lo95"], "CI95 high": m["diff_hi95"], "CI99 low": m["diff_lo99"],
                   "CI99 high": m["diff_hi99"], "verdict": v, "t (NW 3)": m["t_nw3"],
                   "|t| >= 3": bool(abs(m["t_nw3"]) >= 3) if np.isfinite(m["t_nw3"]) else False}
            hold = {}
            for vn in ["prob", "conf", "excrisis", "uskeyed"]:
                x = t[t.version == vn]
                if x.empty:
                    out[f"{vn}: estimate"], out[f"{vn}: holds"], out[f"{vn}: n"] = np.nan, "", np.nan
                    continue
                x = x.iloc[0]
                out[f"{vn}: estimate"] = x["diff"]
                out[f"{vn}: n"] = x["n_eff"] if vn == "prob" else x["n"]
                ok = np.isfinite(x["diff_lo90"]) and _excl(x["diff_lo90"], x["diff_hi90"], s)
                out[f"{vn}: holds"] = "yes" if ok else "no"
                hold[vn] = ok
            if fw.startswith("Output"):
                robust = v == "holds" and hold.get("excrisis", False)
            else:
                robust = v == "holds" and hold.get("excrisis", False) and hold.get("prob", False)
            out["robust"] = "yes" if robust else ("" if v != "holds" else "no")
            rows.append(out)
    return pd.DataFrame(rows)


# ============================================================================ sensitivities (D69k)
def t60b(DD, XX):
    rows = []
    for r in REGIONS:
        D, X = DD[r], XX[r]
        for a in ORDER:
            if X[a].notna().sum() == 0:
                continue
            ok = X[a].notna() & D["growth_score"].notna() & D["infl_score"].notna() & ~D["stale"]
            y = X[a][ok].values
            Z = sm.add_constant(np.column_stack([D["growth_score"][ok].values, D["infl_score"][ok].values]))
            m = sm.OLS(y, Z).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
            rows.append({"region": r, "asset": ASSET[a], "n": int(ok.sum()), "growth coef (% per month per z)": m.params[1],
                         "growth t (NW 3)": m.tvalues[1], "inflation coef (% per month per z)": m.params[2],
                         "inflation t (NW 3)": m.tvalues[2], "R2": m.rsquared})
    return pd.DataFrame(rows).set_index(["region", "asset"])


# ============================================================================ output
def _save(df, name, note=None, md_df=None, floatfmt=".3f"):
    TAB.mkdir(parents=True, exist_ok=True)
    df.to_csv(TAB / f"{name}.csv")
    md = (md_df if md_df is not None else df).to_markdown(floatfmt=floatfmt)
    (TAB / f"{name}.md").write_text((note.strip() + "\n\n" if note else "") + md + "\n")
    print(f"  wrote {name} {df.shape}")


def india_refresh_check(S):
    """D69l: can India CPI and IP be refreshed from OECD KEI (already downloaded, data/macro_snapshot) without a break?
    CPI: ratio of the IMF IFS index to the OECD index over their overlap (stable = can be chain-linked).
    IP: year-on-year growth of the IMF index against the OECD year-on-year rate over their overlap."""
    d = pd.read_csv(C.ROOT / "data" / "macro_snapshot" / "oecd_kei_india.csv")
    P = S["B"]["pit"]
    mon = lambda x, t: pd.Series(x.OBS_VALUE.values, index=pd.PeriodIndex(x.TIME_PERIOD, freq="M")).sort_index()
    cpo = mon(d[(d.MEASURE == "CP") & (d.UNIT_MEASURE == "IX") & (d.TRANSFORMATION == "_Z")], "")
    cpi = P["IN_CPI_IMF"].set_index("ref")["value"]
    j = pd.concat([cpi, cpo], axis=1, join="inner").dropna()
    ratio = j.iloc[:, 0] / j.iloc[:, 1]
    ipi = P["IN_IP_IMF"].set_index("ref")["value"]
    yy = (ipi.pct_change(12) * 100)
    out = [f"IMF IFS CPI ends {cpi.index[-1]}; IMF IFS IP ends {ipi.index[-1]}; OECD KEI India CPI ends {cpo.index[-1]}.",
           f"CPI: {len(j)} overlapping months, ratio IMF/OECD mean {ratio.mean():.3f}, sd/mean {ratio.std() / ratio.mean():.4f} -> chain-linkable."]
    for act in ["BTE", "C"]:
        x = d[(d.MEASURE == "PRVM") & (d.TRANSFORMATION == "GY") & (d.ACTIVITY == act) & (d.UNIT_MEASURE == "GR")]
        o = pd.Series(x.OBS_VALUE.values, index=pd.PeriodIndex(x.TIME_PERIOD, freq="M")).sort_index()
        k = pd.concat([o, yy], axis=1, join="inner").dropna()
        out.append(f"IP ({act}): {len(k)} overlapping months, correlation of year-on-year rates {k.corr().iloc[0, 1]:.2f}, "
                   f"mean absolute gap {(k.iloc[:, 0] - k.iloc[:, 1]).abs().mean():.1f} pp -> not reconcilable.")
    out += ["Outcome: the growth axis needs IP, which cannot be refreshed without a break, and D27 may not be redefined, so the "
            "stale India months stay Neutral with a badge (D20) and are excluded from t60 and t61. A CPI-only refresh would leave "
            "the growth axis at 0.5 and make the quadrant label an artefact of tie-breaking, so it is not used."]
    TAB.mkdir(parents=True, exist_ok=True)
    (TAB / "t60c_india_refresh.md").write_text("# t60c India staleness refresh (D69l)\n\n" + "\n\n".join(out) + "\n")
    print("  wrote t60c_india_refresh.md")


def run(quick=False):
    t0 = time.time()
    B = 200 if quick else 2000
    S = load_state()
    india_refresh_check(S)
    DD, XX, rows = {}, {}, []
    for r in REGIONS:
        DD[r], XX[r] = build_region(S, r)
        rows += quadrant_rows(DD[r], XX[r], r, B)
        rows += og_rows(DD[r], XX[r], r, B)
        print(f"  {r}: {len(DD[r])} holding months, {int(DD[r]['stale'].sum())} stale-excluded")
    T = pd.DataFrame(rows)
    T["display"] = [dq(k) if k in QUADS else (k if k in OG_PHASES else k) for k in T["key"]]
    first, last = DD["US"].index[0], DD["US"].index[-1]
    stale = {r: int(DD[r]["stale"].sum()) for r in REGIONS}
    note = (f"Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0), D69. Descriptive, full sample, no look-ahead "
            f"claim: not used by any strategy. Holding months {first} to {last}; labels are the real-time D27 quadrants at the "
            f"decision date, outcome = next-month return minus home cash in home currency (percent per month). Stationary "
            f"block bootstrap, mean block 12 months, {B} draws, seeds 6000+100*region+asset. India months with a stale axis "
            f"excluded (US 0, EU 0, IN {stale['IN']}). 'diff' = cell mean minus the asset's unconditional mean over the same months "
            f"(for a contrast: mean with the axis up minus mean with it down).")
    cols = ["region", "asset", "framework", "kind", "key", "display", "version", "n", "n_eff", "spells", "mean", "diff",
            "mean_lo90", "mean_hi90", "mean_lo95", "mean_hi95", "mean_lo99", "mean_hi99", "diff_lo90", "diff_hi90",
            "diff_lo95", "diff_hi95", "diff_lo99", "diff_hi99", "t_nw3", "draws_ok"]
    T = T[cols]
    TAB.mkdir(parents=True, exist_ok=True)
    T.to_csv(TAB / "t60_quadrant_evidence.csv", index=False)
    md = T[(T.version == "main") & (T.framework == "quadrant")][
        ["region", "asset", "display", "n", "spells", "mean", "diff", "diff_lo90", "diff_hi90", "t_nw3"]].copy()
    md["asset"] = md["asset"].map(ASSET)
    md.columns = ["region", "asset", "phase", "months", "spells", "mean % per month", "minus average", "90% low", "90% high", "t (NW 3)"]
    (TAB / "t60_quadrant_evidence.md").write_text(note + "\n\nMain version (hard label) only; every version, CI level and the "
                                                  "output-gap phases are in t60_quadrant_evidence.csv.\n\n" +
                                                  md.to_markdown(index=False, floatfmt=".2f") + "\n")
    print(f"  wrote t60_quadrant_evidence {T.shape}")
    _save(t60b(DD, XX), "t60b_sensitivities", note="Descriptive (D69k): r_next = a + b_g growth_z + b_i infl_z, D27 axis scores, "
          "Newey-West 3 lags, percent per month. Signs are compared with Ilmanen, Maloney & Ross (2014) on the research card "
          "only after that paper's table has been checked (CP6c).", floatfmt=".2f")
    V = t61(T)
    V.to_csv(TAB / "t61_framework_verdicts.csv", index=False)
    wide = V.pivot_table(index=["id", "framework", "claim"], columns="region", values="verdict", aggfunc="first")[REGIONS]
    robust = V.pivot_table(index=["id", "framework", "claim"], columns="region", values="robust", aggfunc="first")[REGIONS]
    wide = wide.where(robust.fillna("") != "yes", wide + " (robust)")
    order = [c[0] for c in claims()]
    wide = wide.reset_index().set_index("id").loc[order].reset_index()
    num = V[["id", "region", "tested asset", "n", "spells", "estimate (% per month)", "CI90 low", "CI90 high", "verdict",
             "t (NW 3)", "|t| >= 3", "prob: holds", "excrisis: holds", "uskeyed: holds"]]
    counts = V["verdict"].value_counts().to_dict()
    (TAB / "t61_framework_verdicts.md").write_text(
        note + "\n\n**Verdict rule (D69i, 90% interval, hard label, full sample).** holds: interval excludes zero in the claimed "
        "direction. partly: right sign, interval includes zero. not supported: wrong sign, interval includes zero. fails: wrong "
        "sign, interval excludes zero. insufficient: fewer than 36 months or 3 spells. 'robust' = holds and also holds without the "
        "2008-09 and 2020 crisis months and probability-weighted (output-gap claims: crisis-excluded only).\n\n"
        f"Verdict counts: {counts}\n\n## Verdicts by region\n\n" + wide.to_markdown(index=False) + "\n\n## Numbers behind each verdict\n\n" +
        num.to_markdown(index=False, floatfmt=".2f") + "\n")
    print(f"  wrote t61_framework_verdicts {V.shape}; {counts}")
    print(f"[v3 quadrants] {time.time() - t0:.0f}s, {B} draws")
    return T, V


if __name__ == "__main__":
    run(quick="--quick" in sys.argv)
