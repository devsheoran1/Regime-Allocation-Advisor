"""v2 study (DECISIONS D35-D47): regional home investors, human (Lumholdt four phases) vs AI.

Tasks T1-T9 of the v2 prompt. Every output goes to outputs/v2/{tables,figures,dashboard}; v1 outputs
are never touched. Intermediate objects are cached in outputs/v2/cache (gitignored).
"""
import json
import pickle
import time
import warnings

import numpy as np
import pandas as pd

from . import config as C

warnings.filterwarnings("ignore")
V2 = C.OUT / "v2"
TAB, FIG, DASH, CACHE = V2 / "tables", V2 / "figures", V2 / "dashboard", V2 / "cache"


def save(df, name, floatfmt=".3f", note=None):
    TAB.mkdir(parents=True, exist_ok=True)
    df.to_csv(TAB / f"{name}.csv")
    md = df.to_markdown(floatfmt=floatfmt)
    if note:
        md = note.strip() + "\n\n" + md
    (TAB / f"{name}.md").write_text(md + "\n")
    print(f"  wrote {name} {df.shape}")


def cache_get(name, fn):
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / f"{name}.pkl"
    if p.exists():
        return pickle.loads(p.read_bytes())
    obj = fn()
    p.write_bytes(pickle.dumps(obj))
    return obj


# ====================================================================== T1
def t1_data(B=None, VU=None):
    from . import v2_data as V
    t, o, ck = V.audit_t30()
    save(t, "t30a_new_series_audit", ".2f")
    save(o if len(o) else pd.DataFrame({"note": ["no daily move above 15%"]}), "t30b_outliers", ".2f")
    save(ck, "t30c_checksums")
    if VU is not None:
        rows = []
        for r in V.REGIONS:
            x = VU.R[r]
            for a in V.ASSETS + ["CASH"]:
                s = x[a].dropna()
                rows.append({"region": r, "asset": a, "what": V.NAMES[a], "first month": str(s.index[0]) if len(s) else "",
                             "last month": str(s.index[-1]) if len(s) else "", "months": len(s)})
            rows.append({"region": r, "asset": "ALL", "what": "first month with every held asset",
                         "first month": str(VU.first_full_month(r)), "last month": "", "months": np.nan})
        save(pd.DataFrame(rows).set_index(["region", "asset"]), "t30d_regional_coverage")
    md = ["# t30 v2 data audit (T1, DECISIONS D37-D38)", "",
          "Same grading as t0 (D13, D16, D17): stale run >= 10 FAIL, 5-9 WARN; daily |r| > 15% checked against a second source.",
          "Yield and implied-vol levels are not put through the % return outlier rule (D17b).", "",
          "## New series", "", t.to_markdown(floatfmt=".2f"), "", "## Daily moves above 15%", "",
          o.to_markdown(floatfmt=".2f") if len(o) else "none", "", "## Checksums (data/SHA256.txt)", "", ck.to_markdown()]
    if (TAB / "t30d_regional_coverage.md").exists():
        md += ["", "## Regional monthly coverage (home currency)", "", (TAB / "t30d_regional_coverage.md").read_text()]
    md += ["", "## Notes", "",
           "- VFISX: flat-NAV runs (up to 21 days, 2013) are cent rounding on a low-vol fund; monthly vol is not understated "
           "(monthly/daily vol ratio 0.88). Kept.",
           "- ARBFX: two daily jumps in early 2001 (+16.8%, +20.0%) not confirmed by MERFX and a stale run of 11 days (Jul 2013): "
           "graded FAIL under D13, kept because it covers Jan 2001-Nov 2026 as D38 requires; it is 25% of ALT and the flagged "
           "days are before the out-of-sample period (they only enter early covariance and training windows).",
           "- VSTOXX (1999+) does not cover the whole EU regime sample (1995+) and India VIX starts 2008: neither is added to the "
           "regional GMMs (D38 rule; logged in DECISIONS).",
           "- NSE G-Sec tenor indices: the historical-data endpoint serves only price indices from 2018 (4-8y, 8-13y, 11-15y, 15y+, "
           "composite); no 1-3y index is served. India therefore uses the D38 fallback: short = 91-day T-bill return "
           "(cash-like proxy), no medium bucket."]
    TAB.mkdir(parents=True, exist_ok=True)
    (TAB / "t30_data_v2.md").write_text("\n".join(md) + "\n")
    print("  wrote t30_data_v2.md")


# ====================================================================== signals (shared by every task and the look-ahead test)
def signals_v2(B=None, offset=2, n_jobs=-1):
    from joblib import Parallel, delayed
    from . import v2_data as V, v2_signals as SG, v2_engine as EN
    from .universe import Universe, decision_dates
    from .macro import macro_panel
    t0 = time.time()
    B = V.load_bundle_v2(B)
    U = Universe(B)
    VU = V.V2Universe(B, U)
    dd = decision_dates(U.cal, offset)
    mac = macro_panel(B, dd)
    preg = SG.regimes_v2(B, dd)
    eqs = SG.local_equity_state(VU, dd)
    S1 = SG.human_scores(mac, eqs, dd)
    jobs = [delayed(SG.ai_probs)(VU, r, dd, mac, preg) for r in V.REGIONS] + \
           [delayed(SG.vol_region)(VU, r, dd, preg) for r in V.REGIONS]
    res = Parallel(n_jobs=min(6, n_jobs if n_jobs > 0 else 6))(jobs)
    probs = {r: res[i][0] for i, r in enumerate(V.REGIONS)}
    pgate = pd.concat([res[i][1] for i in range(3)])
    vols = {r: res[3 + i][0] for i, r in enumerate(V.REGIONS)}
    vgate = pd.concat([res[3 + i][1] for i in range(3)])
    S2 = {r: SG.ai_scores(probs[r], preg[r], dd) for r in V.REGIONS}
    S3 = {r: EN.combined_scores(S1[r], S2[r]) for r in V.REGIONS}
    od = dd[(dd >= EN.OOS_FIRST) & (dd <= EN.OOS_LAST)]
    rdates = od.union(dd[-1:])
    rinp = {r: EN.risk_inputs(VU, r, rdates, vols[r]) for r in V.REGIONS}
    saa = {(r, tg): EN.saa_table(VU, r, dd, tg) for r in V.REGIONS for tg in EN.TOGGLES}
    print(f"[v2 signals, offset {offset}] {time.time() - t0:.0f}s")
    return dict(B=B, U=U, VU=VU, dd=dd, od=od, mac=mac, preg=preg, eqs=eqs, S1=S1, S2=S2, S3=S3, probs=probs,
                pgate=pgate, vols=vols, vgate=vgate, rinp=rinp, saa=saa)


def scores_of(S, r):
    return {"S1": S["S1"][r], "S2": S["S2"][r], "S3": S["S3"][r]}


def all_weights(S, r, profile, dates, toggle="a"):
    """Weights of S0-S3 at the given decision dates (look-ahead test and today.json)."""
    from . import v2_engine as EN
    out = {}
    for st in EN.STRATS:
        rows = {}
        for d in dates:
            base = EN.saa_at(S["saa"][(r, toggle)][profile], d)
            w, _ = EN.strategy_weights(st, d, base, scores_of(S, r), profile, S["VU"].bonds(r), S["rinp"][r][d], toggle)
            rows[d] = w
        out[st] = pd.DataFrame(rows).T
    return out


# ====================================================================== helpers
def _runs(lab):
    """Average run length (months) of each state of a label series."""
    lab = lab.dropna()
    grp = (lab != lab.shift()).cumsum()
    runs = lab.groupby(grp).agg(["first", "size"])
    return runs.groupby("first")["size"].mean()


def _transition(lab, states):
    lab = lab.dropna()
    M = pd.crosstab(lab.iloc[:-1].values, lab.iloc[1:].values, normalize="index")
    return M.reindex(index=states, columns=states).fillna(0)


def _hold(series_at_d, index):
    """Label of holding month m+1 = value known at the decision date of month m."""
    s = pd.Series(series_at_d.values, index=[d.to_period("M") + 1 for d in series_at_d.index])
    return s.reindex(index)


def _ai_state(p):
    return pd.Series(np.where(p.isna(), None, np.where(p > 0.5, "Turbulent", "Calm")), index=p.index)


def kappa(a, b):
    ok = a.notna() & b.notna()
    a, b = a[ok].astype(str), b[ok].astype(str)
    po = (a == b).mean()
    cats = sorted(set(a) | set(b))
    pe = sum((a == c).mean() * (b == c).mean() for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else np.nan


# ====================================================================== T3 regime analysis
def t3_regimes(S):
    from . import v2_data as V, v2_signals as SG
    od, VU = S["od"], S["VU"]
    rows, trans, dur = [], [], []
    for r in V.REGIONS:
        ph = S["S1"][r]["phase"].loc[od]
        ai = _ai_state(S["preg"][r]["p_turb"].loc[od])
        for kind, lab, states in [("AI regime", ai, ["Calm", "Turbulent"]),
                                  ("Human phase", ph, SG.PHASES + ["Neutral (stale)", "None"])]:
            rl = _runs(lab)
            for st in states:
                n = int((lab == st).sum())
                if n == 0 and st in ("Neutral (stale)", "None"):
                    continue
                rows.append({"region": r, "classifier": kind, "state": st, "months": n,
                             "% of months": 100 * n / len(lab), "avg duration (months)": rl.get(st, np.nan)})
            M = _transition(lab, [s for s in states if (lab == s).any()])
            for a in M.index:
                for b in M.columns:
                    trans.append({"region": r, "classifier": kind, "from": a, "to": b, "prob": M.loc[a, b]})
    save(pd.DataFrame(rows).set_index(["region", "classifier", "state"]), "t31a_regime_phase_summary", ".2f",
         note=f"Decision dates {od[0].date()} to {od[-1].date()} ({len(od)} months). AI regime: P_turb > 0.5.")
    save(pd.DataFrame(trans).set_index(["region", "classifier", "from", "to"]), "t31b_transition_matrices")
    # ---- t32 asset stats by state (home currency, holding month labelled at its decision date)
    rows, corr_rows = [], []
    for r in V.REGIONS:
        R = VU.R[r].loc[pd.Period("2006-01", "M"):pd.Period("2026-11", "M")]
        ex = R.drop(columns="CASH").sub(R["CASH"], axis=0)
        labs = {"AI regime": _hold(_ai_state(S["preg"][r]["p_turb"].loc[od]), R.index),
                "Human phase": _hold(S["S1"][r]["phase"].loc[od], R.index)}
        for kind, lab in labs.items():
            for st in lab.dropna().unique():
                m = lab == st
                for a in ex.columns:
                    x = ex.loc[m, a].dropna()
                    if len(x) < 2:
                        continue
                    rows.append({"region": r, "classifier": kind, "state": st, "asset": a, "months": len(x),
                                 "mean excess % ann.": 1200 * x.mean(), "vol % ann.": 100 * x.std() * np.sqrt(12),
                                 "Sharpe": x.mean() / x.std() * np.sqrt(12) if x.std() > 0 else np.nan})
                if kind == "AI regime":
                    C_ = R.drop(columns="CASH").loc[m].dropna(axis=1, how="all").corr()
                    for a in C_.index:
                        for b in C_.columns:
                            corr_rows.append({"region": r, "state": st, "a": a, "b": b, "corr": C_.loc[a, b]})
    save(pd.DataFrame(rows).set_index(["region", "classifier", "state", "asset"]), "t32a_asset_stats_by_state", ".2f")
    t32b = pd.DataFrame(corr_rows).set_index(["region", "state", "a", "b"])
    save(t32b, "t32b_correlations_by_ai_regime")
    # ---- t33 cross-region
    P = pd.DataFrame({r: S["preg"][r]["p_turb"].loc[od] for r in V.REGIONS})
    st = P.apply(_ai_state)
    rows = []
    for a, b in [("US", "EU"), ("US", "IN"), ("EU", "IN")]:
        row = {"pair": f"{a}-{b}", "% months same AI regime": 100 * (st[a] == st[b]).mean(),
               "Cohen's kappa": kappa(st[a], st[b])}
        for lag in range(-3, 4):
            row[f"corr P_turb {a}(t) vs {b}(t{lag:+d})"] = P[a].corr(P[b].shift(-lag))
        rows.append(row)
    save(pd.DataFrame(rows).set_index("pair"), "t33a_cross_region_regimes")
    U = VU.U
    usd = {}
    for r in V.REGIONS:
        ccy = V.CCY[r]
        x = VU.R[r][["EQ", "BD_L"]]
        fxr = U.fx_m[ccy].pct_change(fill_method=None).reindex(x.index) if ccy != "USD" else 0
        usd[r] = (1 + x).mul(1 + fxr, axis=0) - 1 if ccy != "USD" else x
    hold_idx = pd.period_range("2006-01", "2026-11", freq="M")
    hst = {r: _hold(st[r], hold_idx) for r in V.REGIONS}
    rows = []
    for a, b in [("US", "EU"), ("US", "IN"), ("EU", "IN")]:
        for asset in ["EQ", "BD_L"]:
            xa, xb = usd[a][asset].reindex(hold_idx), usd[b][asset].reindex(hold_idx)
            for state in ["Calm", "Turbulent"]:
                m = (hst[a] == state) & (hst[b] == state)
                rows.append({"pair": f"{a}-{b}", "asset": "equity" if asset == "EQ" else "long bond",
                             "joint state": f"both {state.lower()}", "months": int(m.sum()),
                             "corr (USD)": xa[m].corr(xb[m]) if m.sum() > 5 else np.nan})
            rows.append({"pair": f"{a}-{b}", "asset": "equity" if asset == "EQ" else "long bond", "joint state": "all months",
                         "months": len(hold_idx), "corr (USD)": xa.corr(xb)})
    save(pd.DataFrame(rows).set_index(["pair", "asset", "joint state"]), "t33b_cross_region_correlations",
         note="Joint state: both regions in the same AI regime at the decision date (D48 provisional reading of 'calm vs turbulent months').")
    g = VU.glob_usd.reindex(hold_idx)
    cash = U.cash_m["USD"].reindex(hold_idx)
    rows = []
    for r in V.REGIONS:
        for state in ["Calm", "Turbulent"]:
            m = hst[r] == state
            for a in ["COMM", "GOLD", "ALT"]:
                x = (g[a] - cash)[m].dropna()
                rows.append({"region regime": r, "state": state, "asset": a, "months": len(x),
                             "mean excess % ann. (USD)": 1200 * x.mean(), "vol % ann.": 100 * x.std() * np.sqrt(12),
                             "worst month %": 100 * x.min()})
    save(pd.DataFrame(rows).set_index(["region regime", "state", "asset"]), "t33c_global_assets_by_region_regime", ".2f")
    return {"t32b": t32b, "P": P}


# ====================================================================== T4 H1
def t4_h1(S):
    from . import v2_data as V, v2_signals as SG
    from .study import _expanding_hit
    from .models import brier
    od, dd = S["od"], S["dd"]
    tgt = SG.turbulence_target(S["VU"], dd)
    mk = SG.markov_probs(S["VU"], dd)
    rows = []
    for r in V.REGIONS:
        y = tgt[r]["turb"]
        ph = S["S1"][r]["phase"].where(S["S1"][r]["phase"].isin(SG.PHASES))
        clim = _expanding_hit(pd.Series(1.0, index=dd), y, dd)            # base rate, past months only
        p_gmm = S["preg"][r]["p_turb"]
        fc = {"Human: phase hit rate": _expanding_hit(ph, y, dd), "AI: GMM P_turb": p_gmm,
              "AI: Markov switching (filtered)": mk[r][0],
              "Twin: VIX > 25 hit rate (v1)": _expanding_hit((S["B"]["daily"]["VIX"].reindex(dd) > 25).astype(float), y, dd)}
        ok = y.loc[od].notna() & clim.loc[od].notna()
        for name, p in fc.items():
            m = ok & p.loc[od].notna()
            yy, pp, cc = y.loc[od][m], p.loc[od][m], clim.loc[od][m]
            rows.append({"region": r, "target": "next-month turbulence", "forecast": name, "months": int(m.sum()),
                         "event rate": yy.mean(), "Brier": brier(pp, yy), "Brier (base rate)": brier(cc, yy),
                         "Brier skill vs base rate": 1 - brier(pp, yy) / brier(cc, yy),
                         "hit rate": ((pp > .5) == (yy == 1)).mean()})
        # sign of next-month equity excess return
        ys = tgt[r]["eq_pos"]
        clim = _expanding_hit(pd.Series(1.0, index=dd), ys, dd)
        pr = S["probs"][r].xs("EQ", level="bucket").reindex(dd)
        gmm_state = (p_gmm > .5).astype(float).where(p_gmm.notna())
        mk_state = (mk[r][0] > .5).astype(float).where(mk[r][0].notna())
        fc = {"Human: phase hit rate": _expanding_hit(ph, ys, dd),
              "AI: S2 p_eq (0.5 when gate off)": pr["p_ai"].fillna(0.5),
              "AI: ML always on (LR+GBM mean, shrunk)": 0.5 + 0.5 * (pr["ml_always_raw"] - 0.5),
              "AI: GMM state hit rate": _expanding_hit(gmm_state, ys, dd),
              "AI: Markov state hit rate": _expanding_hit(mk_state, ys, dd)}
        ok = ys.loc[od].notna() & clim.loc[od].notna()
        for name, p in fc.items():
            m = ok & p.loc[od].notna()
            yy, pp, cc = ys.loc[od][m], p.loc[od][m], clim.loc[od][m]
            rows.append({"region": r, "target": "sign of next-month equity excess return", "forecast": name,
                         "months": int(m.sum()), "event rate": yy.mean(), "Brier": brier(pp, yy),
                         "Brier (base rate)": brier(cc, yy), "Brier skill vs base rate": 1 - brier(pp, yy) / brier(cc, yy),
                         "hit rate": ((pp > .5) == (yy == 1)).mean()})
    t34 = pd.DataFrame(rows).set_index(["region", "target", "forecast"])
    save(t34, "t34_h1_classification",
         note="H1 (D43, D48h). Out-of-sample decision dates Dec 2005-Oct 2026. Base rate = Laplace-smoothed expanding event rate (past months only). Hit rate = share of months where (forecast > 0.5) matches the outcome.")
    save(pd.concat([mk[r][1] for r in V.REGIONS]).set_index(["region", "year"]), "t34b_markov_refits")
    save(S["pgate"].set_index(["region", "year"]), "t34c_ai_probability_gate")
    save(S["vgate"].set_index(["region", "year"]), "t34d_ai_vol_gate")
    return {"t34": t34, "tgt": tgt, "markov": {r: mk[r][0] for r in V.REGIONS}}


# ====================================================================== T5 backtest grid
def _job(args):
    from . import v2_engine as EN
    return EN.run_job(*args[:-2], toggle=args[-2], cost_bps=args[-1])


def run_grid(S, toggles=("a",), costs=(10,), n_jobs=-1):
    from joblib import Parallel, delayed
    from . import v2_data as V, v2_engine as EN
    VU, od = S["VU"], S["od"]
    tasks, keys = [], []
    for tg in toggles:
        for c in costs:
            for r in V.REGIONS:
                for p in EN.PROFILES:
                    extra = None
                    tasks.append((r, p, od, VU.R[r], S["saa"][(r, tg)][p], scores_of(S, r), S["rinp"][r], VU.bonds(r), tg, c))
                    keys.append((tg, c, r, p))
    res = Parallel(n_jobs=n_jobs)(delayed(_job)(t) for t in tasks)
    return dict(zip(keys, res))


def run_benchmarks(S, cost=10):
    from . import v2_data as V, v2_engine as EN
    from .engine import backtest
    VU, od = S["VU"], S["od"]
    out = {}
    for r in V.REGIONS:
        for b in EN.BENCH:
            W = pd.DataFrame({d: EN.bench_weights(VU, r, b, S["rinp"][r][d]) for d in od}).T.fillna(0.0)
            out[(r, b)] = (W, backtest(W, VU.R[r], VU.R[r]["CASH"], cost_bps=cost))
    return out


def reit_rows(S):
    """D48j: US S0 with 5% Nareit equity REITs funded from equity."""
    from . import v2_engine as EN
    from .engine import backtest
    VU, od = S["VU"], S["od"]
    R = VU.R["US"].copy()
    R["RE"] = VU.re_us.reindex(R.index)
    out = {}
    for p in EN.PROFILES:
        rows = {}
        for d in od:
            w = dict(EN.saa_at(S["saa"][("US", "a")][p], d))
            w.pop("CASH")
            w["RE"] = .05
            w["EQ"] -= .05
            rows[d] = w
        W = pd.DataFrame(rows).T
        out[p] = backtest(W, R, R["CASH"])
    return out


def _stats_row(bt, gamma, cost=10):
    from . import engine as E0
    st = E0.stats(bt, gamma)
    return {"CAGR %": st["CAGR %"], "Vol %": st["Vol %"], "Sharpe": st["Sharpe"], "Sortino": st["Sortino"],
            "Max DD %": st["Max DD %"], "CE at profile gamma %": st["CE (profile gamma) %"],
            "Turnover /yr": st["Turnover /yr"], "Cost drag %/yr": st["Turnover /yr"] * cost / 100}


def _boot_idx(n, n_boot, seed):
    from . import lab as L
    return L.stationary_paths(n, n_boot, n, 12, np.random.default_rng(seed))


def boot_dists(a, b, gamma, n_boot=2000, seed=C.SEED):
    """Point Sharpe/CE differences a - b and their block-bootstrap draws (same resampled months)."""
    j = pd.concat([a["ret"] - a["cash"], b["ret"] - b["cash"]], axis=1, join="inner").dropna().values
    idx = _boot_idx(len(j), n_boot, seed)
    A, Bm = j[:, 0][idx], j[:, 1][idx]
    sr = lambda x: x.mean(-1) / x.std(-1, ddof=1) * np.sqrt(12)
    ce = lambda x: 12 * x.mean(-1) - gamma / 2 * 12 * x.var(-1, ddof=1)
    dS, dC = sr(A) - sr(Bm), 1e4 * (ce(A) - ce(Bm))
    pS = sr(j[:, 0]) - sr(j[:, 1])
    pC = 1e4 * (ce(j[:, 0]) - ce(j[:, 1]))
    return pS, pC, dS, dC


def boot_diff(a, b, gamma, n_boot=2000, seed=C.SEED):
    """Block-bootstrap 90% CIs of Sharpe and CE differences a - b (same resampled months)."""
    pS, pC, dS, dC = boot_dists(a, b, gamma, n_boot, seed)
    return {"Sharpe diff": pS, "Sharpe 90% CI low": np.percentile(dS, 5), "Sharpe 90% CI high": np.percentile(dS, 95),
            "CE diff (bp/yr)": pC, "CE 90% CI low": np.percentile(dC, 5), "CE 90% CI high": np.percentile(dC, 95),
            "P(Sharpe diff <= 0)": float((dS <= 0).mean())}


SUBPERIODS = {"2006-07": ("2006-01", "2007-12"), "GFC Oct07-Mar09": ("2007-10", "2009-03"),
              "2009-19": ("2009-01", "2019-12"), "COVID Feb-Apr 2020": ("2020-02", "2020-04"),
              "2022": ("2022-01", "2022-12"), "2023-26": ("2023-01", "2026-11")}


def t5_backtests(S, n_boot=2000):
    from . import v2_data as V, v2_engine as EN
    from .guardrails import deflated_sharpe
    t0 = time.time()
    G = run_grid(S, toggles=("a",), costs=(10, 25, 50))
    BM = run_benchmarks(S)
    BM25 = run_benchmarks(S, 25)
    BM50 = run_benchmarks(S, 50)
    REIT = reit_rows(S)
    print(f"  grid + benchmarks {time.time() - t0:.0f}s")
    trials = {}
    BT = {}
    for (tg, c, r, p), res in G.items():
        for st, bt in res["BT"].items():
            trials[f"v2 | {r} | {p} | {st} | toggle {tg} | {c}bp"] = bt
            if c == 10:
                BT[(r, p, st)] = bt
    for (r, b), (W, bt) in BM.items():
        trials[f"v2 | {r} | bench {b} | 10bp"] = bt
        BT[(r, "Benchmark", b)] = bt
    for cc, bm in [(25, BM25), (50, BM50)]:
        for (r, b), (W, bt) in bm.items():
            trials[f"v2 | {r} | bench {b} | {cc}bp"] = bt
    for p, bt in REIT.items():
        trials[f"v2 | US | {p} | S0 + 5% REIT (robustness) | 10bp"] = bt
    # ---- t35 headline
    rows = []
    for r in V.REGIONS:
        for p, v in EN.PROFILES.items():
            g = v[5]
            for st in EN.STRATS:
                rows.append({"region": r, "profile": p, "strategy": EN.STRAT_NAMES[st], **_stats_row(BT[(r, p, st)], g)})
            for b in EN.BENCH:
                rows.append({"region": r, "profile": p, "strategy": f"Benchmark: {b}", **_stats_row(BT[(r, "Benchmark", b)], g)})
    t35 = pd.DataFrame(rows).set_index(["region", "profile", "strategy"])
    save(t35, "t35_headline", ".2f",
         note="Holding months Jan 2006-Nov 2026, home currency, net of 10 bp per unit turnover. CE at the profile's gamma (benchmarks repeated under each profile's gamma).")
    rows = []
    for (tg, c, r, p), res in G.items():
        if c == 10:
            continue
        for st, bt in res["BT"].items():
            rows.append({"region": r, "profile": p, "strategy": EN.STRAT_NAMES[st], "cost bp": c,
                         **_stats_row(bt, EN.PROFILES[p][5], c)})
    for cc, bm in [(25, BM25), (50, BM50)]:
        for (r, b), (W, bt) in bm.items():
            rows.append({"region": r, "profile": "Benchmark", "strategy": b, "cost bp": cc, **_stats_row(bt, 6, cc)})
    for p, bt in REIT.items():
        rows.append({"region": "US", "profile": p, "strategy": "S0 + 5% US REIT from equity", "cost bp": 10,
                     **_stats_row(bt, EN.PROFILES[p][5])})
    save(pd.DataFrame(rows).set_index(["region", "profile", "strategy", "cost bp"]), "t35b_robustness_costs_reit", ".2f")
    # SAA reviews
    rows = []
    for r in V.REGIONS:
        for p in EN.PROFILES:
            for d, (w, info) in S["saa"][(r, "a")][p].items():
                rows.append({"region": r, "profile": p, "review": d.date(), **{k: w.get(k, 0) for k in V.ASSETS + ["CASH"]}, **info})
    save(pd.DataFrame(rows).set_index(["region", "profile", "review"]), "t35c_saa_reviews")
    # ---- t36 bootstrap differences
    pairs = [("S2", "S1"), ("S3", "S1"), ("S1", "S0"), ("S2", "S0"), ("S0", "60/40"), ("S0", "Diversified 60/20")]
    rows = []
    for r in V.REGIONS:
        for p, v in EN.PROFILES.items():
            for i, (a, b) in enumerate(pairs):
                A = BT[(r, p, a)]
                Bb = BT[(r, p, b)] if b in EN.STRATS else BT[(r, "Benchmark", b)]
                rows.append({"region": r, "profile": p, "comparison": f"{a} - {b}",
                             **boot_diff(A, Bb, v[5], n_boot, seed=C.SEED + i)})
    t36 = pd.DataFrame(rows).set_index(["region", "profile", "comparison"])
    save(t36, "t36_bootstrap_differences", ".3f",
         note=f"Stationary block bootstrap, mean block 12 months, {n_boot} reps; 90% CIs; CE difference at the profile's gamma in bp/yr.")
    # ---- t37 subperiods
    rows = []
    for (r, p, st), bt in BT.items():
        if p not in ("Balanced", "Benchmark"):
            continue
        for nm, (a, b) in SUBPERIODS.items():
            x = bt.loc[pd.Period(a, "M"):pd.Period(b, "M")]
            ex = x["ret"] - x["cash"]
            rows.append({"region": r, "strategy": EN.STRAT_NAMES.get(st, st), "period": nm, "months": len(x),
                         "total return %": 100 * ((1 + x["ret"]).prod() - 1),
                         "Sharpe": ex.mean() / ex.std() * np.sqrt(12) if len(x) >= 12 else np.nan,
                         "Max DD %": 100 * ((1 + x["ret"]).cumprod() / (1 + x["ret"]).cumprod().cummax() - 1).min()})
    save(pd.DataFrame(rows).set_index(["region", "strategy", "period"]), "t37_subperiods", ".2f",
         note="Balanced profile and the regional benchmarks.")
    # ---- t38 by regime / phase
    rows = []
    for (r, p, st), bt in BT.items():
        labs = {"AI regime": _hold(_ai_state(S["preg"][r]["p_turb"].loc[S["od"]]), bt.index),
                "Human phase": _hold(S["S1"][r]["phase"].loc[S["od"]], bt.index)}
        ex = bt["ret"] - bt["cash"]
        for kind, lab in labs.items():
            for state in lab.dropna().unique():
                x = ex[lab == state]
                rows.append({"region": r, "profile": p, "strategy": EN.STRAT_NAMES.get(st, st), "classifier": kind,
                             "state": state, "months": len(x), "mean excess % ann.": 1200 * x.mean(),
                             "Sharpe": x.mean() / x.std() * np.sqrt(12) if len(x) > 2 and x.std() > 0 else np.nan})
    save(pd.DataFrame(rows).set_index(["region", "profile", "strategy", "classifier", "state"]), "t38_by_regime_phase", ".2f")
    return {"G": G, "BM": BM, "BT": BT, "trials": trials, "t35": t35, "t36": t36, "REIT": REIT}


def t39_dsr(S, T5, extra_trials=None):
    from . import v2_data as V, v2_engine as EN
    from .guardrails import deflated_sharpe
    trials = dict(T5["trials"])
    trials.update(extra_trials or {})
    sr = {k: (bt["ret"] - bt["cash"]).mean() / (bt["ret"] - bt["cash"]).std() for k, bt in trials.items()}
    v1 = pd.read_csv(C.TAB / "trials_log.csv")
    n1 = len(v1)
    all_sr = pd.concat([v1["SR monthly"], pd.Series(sr)])
    N, sr_var = len(all_sr), all_sr.var()
    log = pd.DataFrame({"variant": list(sr), "SR monthly": list(sr.values()),
                        "Sharpe (ann.)": [s * np.sqrt(12) for s in sr.values()]}).set_index("variant")
    save(log, "trials_log_v2")
    rows = []
    for (r, p, st), bt in T5["BT"].items():
        if p not in EN.PROFILES and p != "Benchmark":
            continue
        ex = (bt["ret"] - bt["cash"]).values
        prb, sr0 = deflated_sharpe(ex, N, sr_var)
        rows.append({"region": r, "profile": p, "strategy": EN.STRAT_NAMES.get(st, st),
                     "Sharpe": ex.mean() / ex.std(ddof=1) * np.sqrt(12), "trials N": N,
                     "expected max Sharpe of N unskilled trials": sr0, "Deflated Sharpe probability": prb})
    t39 = pd.DataFrame(rows).set_index(["region", "profile", "strategy"])
    save(t39, "t39_deflated_sharpe", ".3f", note=f"N = {n1} (v1 trials_log) + {len(sr)} v2 variants = {N}.")
    return t39


# ====================================================================== T6 duration
def t6_duration(S):
    from . import v2_data as V
    rows = []
    od = S["od"]
    for r in V.REGIONS:
        R = S["VU"].R[r].loc[pd.Period("2006-01", "M"):pd.Period("2026-11", "M")]
        S1 = S["S1"][r].loc[od]
        labs = {"phase x inflation overlay": _hold(S1["phase"] + " | infl " + S1["infl_overlay"], R.index),
                "human phase": _hold(S1["phase"], R.index),
                "AI regime": _hold(_ai_state(S["preg"][r]["p_turb"].loc[od]), R.index)}
        for kind, lab in labs.items():
            for st in sorted(lab.dropna().unique()):
                m = lab == st
                row = {"region": r, "classifier": kind, "state": st, "months": int(m.sum())}
                for b in S["VU"].bonds(r):
                    x = (R[b] - R["CASH"])[m]
                    row[f"{b} excess % ann."] = 1200 * x.mean()
                row["long minus short % ann."] = 1200 * (R["BD_L"] - R["BD_S"])[m].mean()
                rows.append(row)
    save(pd.DataFrame(rows).set_index(["region", "classifier", "state"]), "t40_duration_by_state", ".2f",
         note="Monthly home-currency excess returns over home cash; holding month labelled by the state at its decision date. India: BD_S is the 91-day T-bill (cash-like proxy).")


# ====================================================================== T7 toggles
def t7_toggles(S):
    from . import v2_data as V, v2_engine as EN
    G = run_grid(S, toggles=("b", "c"), costs=(10,))
    rows, trials = [], {}
    for (tg, c, r, p), res in G.items():
        for st, bt in res["BT"].items():
            trials[f"v2 | {r} | {p} | {st} | toggle {tg} | 10bp"] = bt
            rows.append({"toggle": {"b": "(b) 10% comm, 0% gold", "c": "(c) 0% comm, 10% gold"}[tg], "region": r,
                         "profile": p, "strategy": EN.STRAT_NAMES[st], **_stats_row(bt, EN.PROFILES[p][5])})
    save(pd.DataFrame(rows).set_index(["toggle", "region", "profile", "strategy"]), "t41_toggles", ".2f",
         note="D42 real-asset toggles; toggle (a) = main results in t35.")
    return {"G": G, "trials": trials}


# ====================================================================== T8 forward view and today
def t8_forward(S, T5, n_paths=2000, n_cal=2000):
    from . import v2_data as V, v2_engine as EN
    from . import lab as L
    rng = np.random.default_rng(C.SEED)
    od, dd = S["od"], S["dd"]
    rows, cal, fan = [], [], {}
    for r in V.REGIONS:
        pt = S["preg"][r]["p_turb"]
        idx_m = T5["BT"][(r, "Balanced", "S0")].index
        p_hist = _hold(pt.loc[od], idx_m).astype(float).values
        p_now = float(pt.loc[dd[-1]])
        wts = L.regime_weights(p_hist, p_now)
        idx = L.stationary_paths(len(idx_m), n_paths, 60, 12, rng, wts)
        for p, v in EN.PROFILES.items():
            for st in EN.STRATS:
                bt = T5["BT"][(r, p, st)]
                ret, cash = bt["ret"].values, bt["cash"].values
                port = ret[idx]
                wealth = np.cumprod(1 + port, axis=1)
                ann = wealth[:, -1] ** (1 / 5) - 1
                ce, ddn, _ = L.path_stats(port, cash[idx], v[5])
                rows.append({"region": r, "profile": p, "strategy": EN.STRAT_NAMES[st], "P_turb today": p_now,
                             "P(loss over 5y) %": 100 * (wealth[:, -1] < 1).mean(),
                             "bad (5th pct) ann. %": 100 * np.percentile(ann, 5), "median ann. %": 100 * np.median(ann),
                             "good (95th pct) ann. %": 100 * np.percentile(ann, 95),
                             "median max DD %": 100 * np.median(ddn),
                             f"P(max DD worse than tolerance) %": 100 * (ddn < v[6]).mean()})
                fan[f"{r} | {p} | {st}"] = np.percentile(wealth, [5, 25, 50, 75, 95], axis=0)
        # calibration: each month-start Jan 2008-Nov 2021, strategy returns before it only
        starts = [m for m in idx_m if pd.Period("2008-01", "M") <= m <= pd.Period("2021-11", "M")]
        for m in starts:
            past = idx_m < m
            n = int(past.sum())
            if n < 24:
                continue
            d_prev = [d for d in od if d.to_period("M") == m - 1]
            pn = float(pt.get(d_prev[0], 0.5)) if d_prev else 0.5
            pn = 0.5 if np.isnan(pn) else pn
            ix = L.stationary_paths(n, n_cal, 60, 12, rng, L.regime_weights(p_hist[past], pn))
            fut = (idx_m >= m) & (idx_m < m + 60)
            for p in EN.PROFILES:
                for st in EN.STRATS:
                    ret = T5["BT"][(r, p, st)]["ret"].values
                    sim = np.prod(1 + ret[:n][ix], axis=1)
                    real = np.prod(1 + ret[fut])
                    lo, hi = np.percentile(sim, [5, 95])
                    cal.append({"region": r, "profile": p, "strategy": EN.STRAT_NAMES[st], "start": str(m),
                                "inside": lo <= real <= hi, "below": real < lo, "above": real > hi})
    t42 = pd.DataFrame(rows).set_index(["region", "profile", "strategy"])
    save(t42, "t42_forward_view", ".1f",
         note=f"Scenario distribution, not a forecast (D45). Block bootstrap (mean block 12) of each strategy's realised monthly net returns 2006-2026, start-month weights conditional on today's P_turb; 5-year horizon; {n_paths} paths.")
    c = pd.DataFrame(cal)
    summ = c.groupby(["region", "profile", "strategy"]).agg(starts=("inside", "size"), coverage_pct=("inside", "mean"),
                                                           below_pct=("below", "mean"), above_pct=("above", "mean"))
    summ[["coverage_pct", "below_pct", "above_pct"]] *= 100
    save(summ, "t42b_mc_calibration", ".1f", note="Target coverage of the 5-95% band: 90%. Starts Jan 2008-Nov 2021 (about 3 independent 5-year windows).")
    return {"t42": t42, "fan": fan, "cal": summ}


def today(S):
    from . import v2_data as V, v2_engine as EN
    d = S["dd"][-1]
    out = {"decision_date": str(d.date()), "holding_month": str(d.to_period("M") + 1), "regions": {}}
    for r in V.REGIONS:
        s1, s2, s3 = S["S1"][r].loc[d], S["S2"][r].loc[d], S["S3"][r].loc[d]
        reg = {"human_phase": s1["phase"], "growth_score": s1["g"], "growth_score_3m_ago": s1["g_3m_ago"],
               "p_inflation_up": s1["q_infl"], "inflation_overlay": s1["infl_overlay"], "stress_override": bool(s1["stress"]),
               "below_10m_sma": bool(s1["below_sma10"]), "P_turb": float(s2["p_turb"]),
               "scores": {k: {"S1": float(s1[k]), "S2": float(s2[k]), "S3": float(s3[k])} for k in EN.combined_scores(S["S1"][r], S["S2"][r]).columns},
               "ai_gate_on": bool(S["probs"][r].xs(d, level="date")["gate_on"].any()), "weights": {}}
        for p in EN.PROFILES:
            W = all_weights(S, r, p, [d])
            reg["weights"][p] = {st: {k: round(float(v), 4) for k, v in W[st].iloc[0].items() if abs(v) > 1e-9} for st in EN.STRATS}
        out["regions"][r] = reg
    DASH.mkdir(parents=True, exist_ok=True)
    (DASH / "today.json").write_text(json.dumps(out, indent=1, default=_js))
    print("  wrote dashboard/today.json")
    return out


def _js(x):
    if isinstance(x, (pd.Timestamp, pd.Period)):
        return str(x)[:10]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return None if np.isnan(x) else round(float(x), 6)
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    return str(x)


# ====================================================================== T9 ADF table
def t43_adf(S):
    from statsmodels.tsa.stattools import adfuller
    from . import v2_data as V, v2_signals as SG
    od = S["od"]
    series = {}
    from .signals import regime_inputs
    ins = regime_inputs(S["B"], own_days=True)       # D52
    for r in V.REGIONS:
        X = ins[r].reindex(S["dd"]).loc[od]
        for c in S["preg"][r]["inputs"]:
            series[(r, "GMM input", c)] = X[c]
        series[(r, "regime", "P_turb")] = S["preg"][r]["p_turb"].loc[od]
        q = S["mac"]["quadrants"][r].loc[od]
        series[(r, "macro axis", "growth_score")] = q["growth_score"]
        series[(r, "macro axis", "inflation_score")] = q["inflation_score"]
        P = S["probs"][r]
        Xf = SG.feats_v2(SG.prob_panel_v2(S["VU"], r, S["dd"], S["mac"], S["preg"]))
        for t in SG.TARGETS:
            x = Xf.xs(t, level="bucket").reindex(od)
            for c in SG.TECH + (["p_turb"] if t == "EQ" else []) + (SG.MK if (r, t) == ("US", "EQ") else []):
                series[(r, f"AI feature ({t})", c)] = x[c]
        vols = S["vols"][r]
        for a in vols.index.get_level_values("series").unique():
            v = vols.xs(a, level="series")["EWMA"].reindex(od)
            series[(r, "vol model (log EWMA vol)", a)] = np.log(v)
    rows = []
    for (r, grp, c), s in series.items():
        s = pd.Series(s).astype(float).dropna()
        row = {"region": r, "group": grp, "input": c, "months": len(s)}
        for lab, x in [("level", s), ("first difference", s.diff().dropna())]:
            if len(x) < 24 or x.std() == 0:
                row[f"ADF stat ({lab})"], row[f"p-value ({lab})"] = np.nan, np.nan
                continue
            st, pv = adfuller(x.values, autolag="AIC")[:2]
            row[f"ADF stat ({lab})"], row[f"p-value ({lab})"] = st, pv
        rows.append(row)
    t43 = pd.DataFrame(rows).set_index(["region", "group", "input"])
    t43["stationary at 5% (level)"] = t43["p-value (level)"] < .05
    save(t43, "t43_adf", ".3f", note="ADF (constant, AIC lag) on every v2 model input sampled at the out-of-sample decision dates.")
    return t43


# ====================================================================== T9 paper numbers and dashboard
def paper_numbers():
    """Key numbers for the paper, read back from the written tables (value, unit, source, key)."""
    out = []

    def take(name, table, idx, col, unit):
        df = pd.read_csv(TAB / f"{table}.csv")
        keys = [c for c in df.columns if c not in df.select_dtypes("number").columns or c in ("year",)]
        m = np.ones(len(df), bool)
        for k, v in idx.items():
            m &= df[k].astype(str) == str(v)
        if m.sum() != 1:
            return
        out.append({"name": name, "value": float(df.loc[m, col].iloc[0]), "unit": unit, "source": f"outputs/v2/tables/{table}.csv",
                    "row": idx, "column": col})
    from .v2_engine import PROFILES, STRAT_NAMES, BENCH
    for r in ["US", "EU", "IN"]:
        for p in PROFILES:
            for st in list(STRAT_NAMES.values()) + [f"Benchmark: {b}" for b in BENCH]:
                if p != "Balanced" and st.startswith("Benchmark"):
                    continue
                for col, unit in [("Sharpe", "ratio"), ("CAGR %", "%/yr"), ("Max DD %", "%"), ("CE at profile gamma %", "%/yr")]:
                    take(f"{r} {p} {st} {col}", "t35_headline", {"region": r, "profile": p, "strategy": st}, col, unit)
            for cmp in ["S2 - S1", "S3 - S1", "S1 - S0", "S2 - S0", "S0 - 60/40", "S0 - Diversified 60/20"]:
                for col, unit in [("Sharpe diff", "ratio"), ("Sharpe 90% CI low", "ratio"), ("Sharpe 90% CI high", "ratio"),
                                  ("CE diff (bp/yr)", "bp/yr"), ("CE 90% CI low", "bp/yr"), ("CE 90% CI high", "bp/yr")]:
                    take(f"{r} {p} {cmp} {col}", "t36_bootstrap_differences", {"region": r, "profile": p, "comparison": cmp}, col, unit)
        for fc in ["Human: phase hit rate", "AI: GMM P_turb", "AI: Markov switching (filtered)"]:
            for col in ["Brier", "Brier skill vs base rate", "hit rate"]:
                take(f"{r} H1 turbulence {fc} {col}", "t34_h1_classification",
                     {"region": r, "target": "next-month turbulence", "forecast": fc}, col, "ratio")
    (V2 / "paper_numbers_v2.json").write_text(json.dumps(out, indent=1, default=_js))
    print(f"  wrote paper_numbers_v2.json ({len(out)} numbers)")


def dashboard(S, T5, T7, T8, t32b):
    from . import v2_data as V, v2_engine as EN
    DASH.mkdir(parents=True, exist_ok=True)
    od = S["od"]
    reg = {r: {"dates": [str(d.date()) for d in od], "P_turb": S["preg"][r]["p_turb"].loc[od].round(4).tolist(),
               "phase": S["S1"][r]["phase"].loc[od].tolist(),
               "S1": S["S1"][r].loc[od, ["s_eq", "s_dur", "s_com", "s_gold", "s_alt"]].round(3).values.tolist(),
               "S2": S["S2"][r].loc[od, ["s_eq", "s_dur", "s_com", "s_gold", "s_alt"]].round(3).values.tolist(),
               "score_columns": ["s_eq", "s_dur", "s_com", "s_gold", "s_alt"]} for r in V.REGIONS}
    files = {"regimes": reg}
    strat = {}
    for (r, p, st), bt in T5["BT"].items():
        strat.setdefault(r, {}).setdefault(p, {})[EN.STRAT_NAMES.get(st, st)] = (1 + bt["ret"]).cumprod().round(5).tolist()
    strat["months"] = [str(m) for m in T5["BT"][("US", "Balanced", "S0")].index]
    files["strategies"] = strat
    files["correlations"] = {f"{r}|{s}": t32b.xs((r, s), level=["region", "state"])["corr"].unstack("b").round(3).to_dict()
                             for r in V.REGIONS for s in ["Calm", "Turbulent"]
                             if (r, s) in t32b.index.droplevel([2, 3])}
    files["montecarlo"] = {"note": "scenario distribution, not a forecast; wealth percentiles 5/25/50/75/95 by month, 5 years",
                           "fans": {k: np.round(v, 4).tolist() for k, v in T8["fan"].items()},
                           "table": json.loads(T8["t42"].reset_index().to_json(orient="records"))}
    tog = {}
    for (tg, c, r, p), res in T7["G"].items():
        for st, bt in res["BT"].items():
            tog.setdefault(tg, {}).setdefault(r, {}).setdefault(p, {})[EN.STRAT_NAMES[st]] = (1 + bt["ret"]).cumprod().round(5).tolist()
    files["toggles"] = tog
    sizes = {}
    for k, v in files.items():
        p = DASH / f"{k}.json"
        p.write_text(json.dumps(v, default=_js, separators=(",", ":")))
        sizes[k] = p.stat().st_size
    sizes["today"] = (DASH / "today.json").stat().st_size
    readme = ["# v2 dashboard data (outputs/v2/dashboard)", "",
              "Generated by `python run_all.py --v2` (src/v2_study.py). Every file is under 5 MB.", "",
              "| File | Size (KB) | Schema |", "|---|---|---|",
              f"| regimes.json | {sizes['regimes'] / 1024:.0f} | {{region: {{dates[], P_turb[], phase[], S1[[s_eq,s_dur,s_com,s_gold,s_alt]], S2[[...]], score_columns[]}}}} |",
              f"| strategies.json | {sizes['strategies'] / 1024:.0f} | {{months[], region: {{profile or 'Benchmark': {{strategy: NAV[] (growth of 1, net of 10 bp)}}}}}} |",
              f"| correlations.json | {sizes['correlations'] / 1024:.0f} | {{'region\\|Calm' or 'region\\|Turbulent': {{asset: {{asset: corr}}}}}} (home-currency monthly returns) |",
              f"| montecarlo.json | {sizes['montecarlo'] / 1024:.0f} | {{note, fans: {{'region \\| profile \\| S#': [5 percentiles][60 months]}}, table: [t42 rows]}} |",
              f"| today.json | {sizes['today'] / 1024:.0f} | {{decision_date, holding_month, regions: {{region: {{human_phase, P_turb, scores{{key:{{S1,S2,S3}}}}, weights{{profile:{{S#:{{asset:w}}}}}}, ...}}}}}} |",
              f"| toggles.json | {sizes['toggles'] / 1024:.0f} | {{toggle b/c: {{region: {{profile: {{strategy: NAV[]}}}}}}}} (months as in strategies.json) |"]
    (DASH / "README.md").write_text("\n".join(readme) + "\n")
    assert max(sizes.values()) < 5 * 2 ** 20
    print("  wrote dashboard JSON:", {k: f"{v / 1024:.0f} KB" for k, v in sizes.items()})


# ====================================================================== run
def run(quick=False):
    """Full v2 study (T1, T3-T9). quick: 200 bootstrap reps / MC paths."""
    from . import v2_figures as F
    t0 = time.time()
    nb = 200 if quick else 2000
    print("== v2: signals")
    S = signals_v2()
    CACHE.mkdir(parents=True, exist_ok=True)
    if not (CACHE / "signals.pkl").exists():                 # the v3 steps read this file; a fresh clone has none (CP8 check)
        (CACHE / "signals.pkl").write_bytes(pickle.dumps(S))
    print("== v2 T1: data audit")
    t1_data(S["B"], S["VU"])
    print("== v2 T3: regimes")
    T3 = t3_regimes(S)
    print("== v2 T4: H1")
    T4 = t4_h1(S)
    print("== v2 T5: backtests")
    T5 = t5_backtests(S, nb)
    print("== v2 T6: duration")
    t6_duration(S)
    print("== v2 T7: toggles")
    T7 = t7_toggles(S)
    t39_dsr(S, T5, T7["trials"])
    print("== v2 T8: forward view")
    T8 = t8_forward(S, T5, nb, nb)
    today(S)
    print("== v2 figures")
    F.f30_timelines(S); F.f31_corr_heatmaps(T3["t32b"]); F.f32_cross_region(T3["P"])
    F.f33_cumulative(T5["BT"]); F.f34_ce_diff(T5["t36"])
    print("== v2 T9: ADF, paper numbers, dashboard")
    t43_adf(S)
    paper_numbers()
    dashboard(S, T5, T7, T8, T3["t32b"])
    print("== v2 Tier 2: T10-T14")
    from . import v2_tier2 as T2
    T2.run(S=S)
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / "v2_state.pkl").write_bytes(pickle.dumps({"BT": T5["BT"], "t35": T5["t35"], "t36": T5["t36"]}))
    print(f"== v2 done in {time.time() - t0:.0f}s")
