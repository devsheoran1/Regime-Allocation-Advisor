"""CP2 / CP2b study: signals, regimes, models and the ML gate (CP2), then portfolios, Allocation Lab,
Monte Carlo, guardrails and robustness (CP2b). Called by run_all.py.

Tables go to outputs/tables (t10+), figures to outputs/figures (f10+), dashboard data to
outputs/dashboard/*.json. Every decision behind a number is in DECISIONS.md (D18-D32+).
"""
import json
import time
import warnings

import numpy as np
import pandas as pd

from . import config as C
from . import engine as E
from . import lab as L
from . import guardrails as G
from .bundle import load_bundle
from .universe import Universe, decision_dates, BUCKETS, NAMES
from .macro import macro_panel, QUADS, PLAIN
from .signals import tech_features, regimes, turbulent_event
from .models import prob_panel, prob_models, vol_series, vol_models, Chronos, brier, qlike
from .evaluation import diebold_mariano

warnings.filterwarnings("ignore")
OOS_FIRST, OOS_LAST = pd.Timestamp("2005-12-01"), pd.Timestamp("2026-10-31")
DASH = C.OUT / "dashboard"
REGIONS = ["US", "EU", "IN"]


def save(df, name, floatfmt=".3f"):
    C.TAB.mkdir(parents=True, exist_ok=True)
    df.to_csv(C.TAB / f"{name}.csv")
    (C.TAB / f"{name}.md").write_text(df.to_markdown(floatfmt=floatfmt))
    print(f"  wrote {name} {df.shape}")


def dump(name, obj):
    DASH.mkdir(parents=True, exist_ok=True)
    (DASH / f"{name}.json").write_text(json.dumps(obj, indent=1, default=_js))


def _js(x):
    if isinstance(x, (pd.Timestamp, pd.Period)):
        return str(x)[:10]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return None if np.isnan(x) else round(float(x), 6)
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    return str(x)


def rnd(df, k=4):
    df = df.copy()
    if isinstance(df, pd.Series):
        df = df.to_frame()
    if isinstance(df.index, pd.PeriodIndex):
        df.index = df.index.astype(str)
    for c in df.columns:
        if df[c].dtype == object or isinstance(df[c].dtype, pd.PeriodDtype):
            df[c] = df[c].map(lambda x: x if isinstance(x, (str, bool, int, float, type(None))) else str(x))
    return json.loads(df.round(k).to_json(orient="split", date_format="iso"))


# ====================================================================== CP2 pipeline
def signals_and_models(offset=2, chronos=True, B=None):
    t0 = time.time()
    B = B or load_bundle()
    U = Universe(B)
    dd = decision_dates(U.cal, offset)
    mac = macro_panel(B, dd)
    tech = tech_features(U, dd)
    reg = regimes(B, dd)
    P = prob_panel(U, dd, tech, mac, reg)
    probs, pgate = prob_models(P, dd)
    ch = Chronos(C.OUT / "cache" / "chronos_vol.pkl") if chronos else None
    vols, vgate = vol_models(U, vol_series(U), dd, reg["US"]["daily_prob"], ch)
    if ch is not None:
        ch.save()
    print(f"[signals+models, offset {offset}] {time.time() - t0:.0f}s")
    return dict(B=B, U=U, dd=dd, mac=mac, tech=tech, reg=reg, P=P, probs=probs, pgate=pgate,
                vols=vols, vgate=vgate)


def oos(dd):
    return dd[(dd >= OOS_FIRST) & (dd <= OOS_LAST)]


def cp2_tables(S):
    """Spec 3-5 outputs: quadrants, regimes, probabilities, vol models, gate."""
    dd, mac, reg, probs, vols, U = S["dd"], S["mac"], S["reg"], S["probs"], S["vols"], S["U"]
    od = oos(dd)
    # ---- t10 quadrants
    rows, rows_b = [], []
    for r, q in mac["quadrants"].items():
        qq = q.loc[od]
        v = qq[qq["valid"]]
        row = {"region": r, "first valid": q.index[q["valid"]][0].date(), "months (OOS)": len(qq)}
        for x in QUADS + ["Neutral"]:
            row[f"% {x}"] = 100 * (v["label"] == x).mean()
        row["avg max quadrant prob"] = v["p_max"].mean()
        row["% low confidence (<0.60)"] = 100 * (v["p_max"] < .6).mean()
        row["% label flips"] = 100 * (v["label"] != v["label"].shift()).iloc[1:].mean()
        row["% growth axis stale (D20)"] = 100 * qq["growth_stale"].mean()
        row["% inflation axis stale (D20)"] = 100 * qq["inflation_stale"].mean()
        rows.append(row)
    save(pd.DataFrame(rows).set_index("region"), "t10a_quadrants")
    # next-month excess return by the region's real-time quadrant (descriptive)
    pr = probs.loc[od]
    for b in BUCKETS:
        r = {"US": "US", "EU": "EU", "IN": "IN"}[{"EQ_EU": "EU", "BD_EU": "EU", "EQ_IN": "IN", "BD_IN": "IN"}.get(b, "US")]
        x = pr.xs(b, level="bucket")
        lab = mac["quadrants"][r]["label"].reindex(x.index)
        ex = (x["ret_next"] - x["cash_next"]) * 1200
        row = {"bucket": NAMES[b], "quadrant source": r}
        for qn in QUADS:
            row[f"{qn} (ann. excess %)"] = ex[lab == qn].mean()
            row[f"{qn} n"] = int((lab == qn).sum())
        rows_b.append(row)
    save(pd.DataFrame(rows_b).set_index("bucket"), "t10b_quadrant_excess_returns", ".1f")
    # ---- t11 regimes: GMM vs VIX > 25 vs survey rule
    ev = turbulent_event(S["B"], dd)
    usrec = None
    try:
        from . import sources as Src
        usrec = Src.fred("USREC")
    except Exception:
        pass
    rows = []
    for r in REGIONS:
        y = ev[r].loc[od]
        sig = {"GMM P(turbulent)": reg[r]["p_turb"], "VIX > 25": reg[r]["vix25"],
               "Survey rule (z3 < -1.0)": mac["survey"][r]["elevated"].astype(float)}
        for name, s in sig.items():
            s = s.reindex(dd)
            # map each signal to a probability with its expanding hit rate (D28); the GMM is already one
            if name.startswith("GMM"):
                pp = s
            else:
                pp = _expanding_hit(s, ev[r], dd)
            ok = y.notna() & pp.loc[od].notna()
            fl = (s.loc[od] > .5)
            rows.append({"region": r, "signal": name, "months": int(ok.sum()),
                         "% months flagged": 100 * fl.mean(),
                         "Brier": brier(pp.loc[od][ok], y[ok]),
                         "Brier (climatology)": brier(np.full(ok.sum(), y[ok].mean()), y[ok]),
                         "hit rate when flagged": y[fl & ok].mean(), "event rate when not flagged": y[~fl & ok].mean()})
    t11 = pd.DataFrame(rows).set_index(["region", "signal"])
    save(t11, "t11a_regime_signals")
    if usrec is not None:
        rec = usrec.reindex(pd.DatetimeIndex([d.to_period("M").to_timestamp() for d in od])).values
        p = reg["US"]["p_turb"].loc[od].values
        save(pd.DataFrame({"avg P(turbulent) in NBER recession months": [np.nanmean(p[rec == 1])],
                           "avg P(turbulent) other months": [np.nanmean(p[rec == 0])],
                           "recession months": [int(np.nansum(rec))]}, index=["US GMM"]), "t11b_regime_vs_nber")
    save(pd.concat([reg[r]["log"].assign(region=r) for r in REGIONS]).set_index(["region", "refit"]), "t11c_gmm_refits")
    # ---- t12 probabilities
    pr = probs.loc[od]
    pr = pr[pr["y"].notna()]
    known = probs[probs["y"].notna()]
    clim = []
    for (d, b) in pr.index:
        k = known.xs(b, level="bucket")
        k = k[k["close"] < d]
        clim.append((k["y"].sum() + 1) / (len(k) + 2))
    pr = pr.assign(climatology=clim)
    cols = ["climatology", "tw_mom", "tw_faber", "tw_quad", "twin", "LR", "GBM", "ensemble_raw", "p_final"]
    acc = {}
    for c in cols:
        acc[c] = {"Brier": brier(pr[c], pr["y"]),
                  "Brier skill vs climatology": 1 - brier(pr[c], pr["y"]) / brier(pr["climatology"], pr["y"]),
                  "hit rate (p>0.5 vs outcome)": ((pr[c] > .5) == (pr["y"] == 1)).mean()}
    names = {"climatology": "Climatology (expanding base rate)", "tw_mom": "Twin: 12-1 momentum", "tw_faber": "Twin: Faber 10m SMA",
             "tw_quad": "Twin: quadrant hit rate", "twin": "Twin composite (gate benchmark)", "LR": "ML: L2 logistic (always on)",
             "GBM": "ML: GBM classifier (always on)", "ensemble_raw": "Gated ensemble (before shrinkage)",
             "p_final": "Gated ensemble, shrunk (used)"}
    t12a = pd.DataFrame(acc).T.rename(index=names)
    t12a.loc[:, "rows"] = len(pr)
    save(t12a, "t12a_probability_accuracy")
    byb = {NAMES[b]: {c: brier(g[c], g["y"]) for c in ["climatology", "twin", "LR", "GBM", "p_final"]}
           for b, g in pr.groupby(level="bucket")}
    save(pd.DataFrame(byb).T, "t12b_brier_by_bucket")
    save(S["pgate"].set_index("year"), "t12c_probability_gate")
    bins = np.linspace(0.25, 0.75, 11)
    pr["bin"] = pd.cut(pr["p_final"], bins)
    rel = pr.groupby("bin", observed=True).agg(mean_p=("p_final", "mean"), observed=("y", "mean"), n=("y", "size"))
    rel.index = rel.index.astype(str)
    save(rel, "t12d_reliability")
    # ---- t13 vol models (weekly target, D18/D30)
    v = vols.loc[[d for d in od if d in vols.index.get_level_values("date")]]
    v = v[v["real"].notna() & (v["tclose"] <= pd.Timestamp("2026-11-30"))]
    models = ["EWMA", "HAR", "GBM", "Chronos", "ML_gated"]
    acc = {}
    for m in models:
        x = v[v[m].notna()]
        acc[m] = {"QLIKE": qlike(x["real"], x[m]).mean(),
                  "QLIKE (same rows) EWMA": qlike(x["real"], x["EWMA"]).mean(),
                  "RMSE log vol": np.sqrt(np.mean((np.log(x[m]) - np.log(x["real"])) ** 2)),
                  "Bias (forecast - real), vol pts": 100 * (x[m] - x["real"]).mean(), "rows": len(x)}
    save(pd.DataFrame(acc).T, "t13a_vol_accuracy_weekly")
    ql = {m: qlike(v["real"], v[m]).groupby(level="date").mean() for m in models if v[m].notna().all()}
    ql["Chronos"] = qlike(v["real"], v["Chronos"]).groupby(level="date").mean()
    dm = []
    for m in ["HAR", "GBM", "Chronos", "ML_gated"]:
        a, b = ql["EWMA"].align(ql[m], join="inner")
        st, pv = diebold_mariano(a, b)
        dm.append({"comparison": f"{m} vs EWMA", "DM stat (+ = model better)": st, "p-value": pv, "months": len(a)})
    save(pd.DataFrame(dm).set_index("comparison"), "t13b_vol_diebold_mariano")
    save(S["vgate"].set_index("year"), "t13c_vol_gate")
    # daily-realised target on non-smoothed assets only (D18)
    dl = S["B"]["daily"]
    dproxy = {"EQ_US": dl["VFINX"], "EQ_EU": dl["IEV"], "EQ_IN": dl["NIFTY_TRI"] / dl["INRUSD"],
              "GOV_US": dl["VFITX"], "COMM": dl["PCRIX"], "RE": dl["VGSIX"]}
    rows = []
    for s_, px in dproxy.items():
        r = px.pct_change(fill_method=None)
        fut = np.sqrt(252 * (r ** 2)[::-1].rolling(21).mean()[::-1].shift(-1))
        x = v.xs(s_, level="series")
        real = fut.reindex(x.index)
        for m in models:
            ok = real.notna() & x[m].notna()
            rows.append({"asset": NAMES[s_], "model": m, "QLIKE (daily realised)": qlike(real[ok], x.loc[ok, m]).mean()})
    t13d = pd.DataFrame(rows).pivot(index="asset", columns="model", values="QLIKE (daily realised)")[models]
    t13d.loc["Average"] = t13d.mean()
    save(t13d, "t13d_vol_accuracy_daily_nonsmoothed")
    clean = v[v.index.get_level_values("date") >= pd.Timestamp("2024-12-01")]
    cl = {m: {"QLIKE": qlike(clean["real"], clean[m]).mean(), "rows": int(clean[m].notna().sum())} for m in models}
    save(pd.DataFrame(cl).T, "t13e_chronos_clean_window")
    by = {}
    for m in models:
        by[m] = qlike(v["real"], v[m]).groupby(level="series").mean()
    save(pd.DataFrame(by), "t13f_vol_qlike_by_series")
    # ---- t14 gate summary
    pg, vg = S["pgate"], S["vgate"]
    rows = []
    for m in ["LR", "GBM"]:
        rows.append({"job": "P(beats cash)", "model": m, "twin": "twin composite", "years on": int(pg[f"{m} on"].sum()),
                     "years": len(pg), "% years on": 100 * pg[f"{m} on"].mean(),
                     "OOS loss gated system": acc_p(pr, "p_final"), "OOS loss twin only": acc_p(pr, "twin_s"),
                     "OOS loss always-on ML": acc_p(pr, m + "_s")})
    for m in ["HAR", "GBM", "Chronos"]:
        x = v[v[m].notna()]
        rows.append({"job": "Volatility", "model": m, "twin": "EWMA", "years on": int(vg[f"{m} on"].sum()),
                     "years": len(vg), "% years on": 100 * vg[f"{m} on"].mean(),
                     "OOS loss gated system": qlike(x["real"], x["ML_gated"]).mean(),
                     "OOS loss twin only": qlike(x["real"], x["EWMA"]).mean(),
                     "OOS loss always-on ML": qlike(x["real"], x[m]).mean()})
    save(pd.DataFrame(rows).set_index(["job", "model"]), "t14_ml_gate_summary")
    return {"prob_oos": pr, "vol_oos": v, "reliability": rel, "regime_table": t11}


def acc_p(pr, col):
    """Brier of a probability column after the D22 shrinkage (so every row is comparable)."""
    base = col[:-2] if col.endswith("_s") else col
    p = pr[base] if col == "p_final" else 0.5 + 0.5 * (pr[base] - 0.5)
    return brier(p, pr["y"])


def _expanding_hit(sig, y, dd):
    """P(event | signal state) from past months only (event of month m known at month m+2)."""
    out = []
    s, yy = sig.reindex(dd), y.reindex(dd)
    for i, d in enumerate(dd):
        past = slice(0, max(i - 1, 0))
        ps, py = s.iloc[past], yy.iloc[past]
        ok = py.notna() & ps.notna()
        if pd.isna(s.iloc[i]) or ok.sum() < 24:
            out.append(np.nan); continue
        same = ok & (ps == s.iloc[i])
        out.append((py[same].sum() + 1) / (same.sum() + 2))
    return pd.Series(out, index=dd)


# ====================================================================== CP2b portfolios
def portfolios(S, trials, kind="GLOBAL", profiles=None, steps=None, extra=True, tag=""):
    U, dd, probs, vols, reg = S["U"], S["dd"], S["probs"], S["vols"], S["reg"]
    ctx = E.Context(U, dd, probs, vols, reg, kind)
    ccy = ctx.cfg["ccy"]
    R, cash = U.monthly(ccy), U.cash_m[ccy]
    od = oos(dd)
    W, BT, K = {}, {}, {}
    profiles = profiles or list(E.PROFILES)
    steps = range(5) if steps is None else steps
    for p in profiles:
        for st in steps:
            name = f"{p} | {E.STEPS[st]}"
            ws = {d: E.profile_weights(ctx, d, p, st) for d in od}
            W[name] = pd.DataFrame({d: x[0] for d, x in ws.items()}).T.fillna(0)
            K[name] = pd.Series({d: x[1] for d, x in ws.items()})
        if extra:
            for nm, kw in [("Full, whole-portfolio VT", dict(vt="whole")), ("Full, no VT", dict(vt="none")),
                           ("Full, no leverage", dict(no_leverage=True))]:
                ws = {d: E.profile_weights(ctx, d, p, 4, **kw) for d in od}
                W[f"{p} | {nm}"] = pd.DataFrame({d: x[0] for d, x in ws.items()}).T.fillna(0)
    if kind == "GLOBAL" and extra:
        for st in range(5):
            ws = {d: E.rp_weights(ctx, d, st) for d in od}
            W[E.RP_STEPS[st]] = pd.DataFrame({d: x[0] for d, x in ws.items()}).T.fillna(0)
        for b in ["60/40", "1/N"]:
            W[b] = pd.DataFrame({d: E.bench_weights(b) for d in od}).T.fillna(0)
    for name, w in W.items():
        BT[name] = E.backtest(w, R, cash)
        trials.add(f"{kind}{tag} | {name}", BT[name]["ret"], BT[name]["cash"])
    return W, BT, K, ctx


def baseline_monthly(cash_usd):
    from .baseline import baseline_returns
    df = baseline_returns()
    r = df["VT: GBM + regimes"].dropna()
    m = (1 + r).groupby(r.index.to_period("M")).prod() - 1
    m = m[(m.index >= pd.Period("2006-01", "M")) & (m.index <= pd.Period("2026-11", "M"))]
    return pd.DataFrame({"ret": m, "turnover": np.nan, "gross": np.nan, "cash": cash_usd.reindex(m.index)})


def headline(BT, trials):
    rows = []
    bench = {k: BT[k] for k in ["60/40", "1/N", "RP", "baseline_v1 (VT: GBM + regimes)"]}
    for p, v in E.PROFILES.items():
        gamma = v[7]
        for s in ["Strategic", "+probability tilt (Full)", "Full, whole-portfolio VT"]:
            bt = BT[f"{p} | {s}"]
            st = E.stats(bt, gamma)
            row = {"profile": p, "strategy": s.replace("+probability tilt (Full)", "Full (main)"),
                   "CAGR %": st["CAGR %"], "Vol %": st["Vol %"], "Sharpe": st["Sharpe"], "Max DD %": st["Max DD %"],
                   "CE at profile gamma %": st["CE (profile gamma) %"]}
            for bn, bb in bench.items():
                row[f"CE fee vs {bn} (bp/yr)"] = 1e4 * (E.ce(bt, gamma) - E.ce(bb, gamma))
            rows.append(row)
    for bn, bb in bench.items():
        st = E.stats(bb, 6)
        rows.append({"profile": "Benchmark", "strategy": bn, "CAGR %": st["CAGR %"], "Vol %": st["Vol %"],
                     "Sharpe": st["Sharpe"], "Max DD %": st["Max DD %"], "CE at profile gamma %": st["CE g=6 %"]})
    return pd.DataFrame(rows).set_index(["profile", "strategy"])


def sharpe_boot(a, b, n_boot, block=12, seed=C.SEED):
    a, b = a.align(b, join="inner", axis=0)
    ea, eb = (a["ret"] - a["cash"]).values, (b["ret"] - b["cash"]).values
    n = len(ea)
    rng = np.random.default_rng(seed)
    sr = lambda x: x.mean() / x.std() * np.sqrt(12)
    idx = L.stationary_paths(n, n_boot, n, block, rng)
    d = np.array([sr(ea[i]) - sr(eb[i]) for i in idx])
    return sr(ea) - sr(eb), np.percentile(d, 5), np.percentile(d, 95), float((d <= 0).mean())


# ====================================================================== Allocation Lab (spec 7)
def allocation_lab(S, BT, n_boot, rng):
    U, dd, mac, reg = S["U"], S["dd"], S["mac"], S["reg"]
    G_ = L.grid()
    out = {"grid": G_}
    hist = {}
    for ccy in ["USD", "EUR", "INR"]:
        BR = L.bucket_returns(U, ccy)
        R = BR[L.BKT].values
        net = L.simulate(G_, R, BR["cash"].values)
        met = L.metrics(net, BR["cash"].values)
        hist[ccy] = (BR, net, met)
    BR, net, met = hist["USD"]
    out["common_sample"] = (str(BR.index[0]), str(BR.index[-1]))
    cand = L.candidates(G_, met)
    CW = np.array(list(cand.values()))
    cnames = list(cand)
    # ---- history mode, USD, full common sample (hindsight on purpose)
    cnet = L.simulate(CW, BR[L.BKT].values, BR["cash"].values)
    cm = L.metrics(cnet, BR["cash"].values)
    cm.index = cnames
    for i, b in enumerate(L.BKT):
        cm[f"w_{b}"] = CW[:, i]
    save(cm, "t17a_lab_history_candidates")
    # ---- start-year heatmap: rank among candidates of Sharpe from Jan of the start year to Nov 2026
    yrs = range(BR.index[0].year + 1, 2022)
    rank, pct = {}, {}
    for y in yrs:
        sel = (BR.index >= pd.Period(f"{y}-01", "M"))
        m_all = L.metrics(net[sel], BR["cash"].values[sel])["Sharpe"]
        m_c = L.metrics(cnet[sel], BR["cash"].values[sel])["Sharpe"]
        m_c.index = cnames
        rank[y] = m_c.rank(ascending=False)
        pct[y] = pd.Series([(m_all < s).mean() for s in m_c.values], index=cnames)
    rk = pd.DataFrame(rank).T
    save(rk, "t17b_lab_startyear_rank", ".0f")
    top = (pd.DataFrame(pct).T >= 0.9).mean().to_frame("% of start years in top decile of 53,130 mixes") * 100
    roll = {}
    for w in (60, 120):
        ret = pd.DataFrame(cnet, index=BR.index, columns=cnames)
        rc = (1 + ret).rolling(w).apply(np.prod, raw=True) ** (12 / w) - 1
        roll[f"rolling {w // 12}y CAGR min %"] = 100 * rc.min()
        roll[f"rolling {w // 12}y CAGR median %"] = 100 * rc.median()
    save(top.join(pd.DataFrame(roll)), "t17c_lab_topdecile_rolling", ".1f")
    # ---- by decade, quadrant and VIX regime (real-time labels)
    lab = L.label_months(BR.index, dd, mac["quadrants"]["US"]["label"].where(mac["quadrants"]["US"]["valid"]))
    vix = L.label_months(BR.index, dd, (S["B"]["daily"]["VIX"].reindex(dd) > 25).map({True: "VIX > 25", False: "VIX <= 25"}))
    dec = pd.Series([f"{(m.year // 10) * 10}s" for m in BR.index], index=BR.index)
    rows = []
    for kind_, labs in [("quadrant", lab), ("VIX regime", vix), ("decade", dec)]:
        for st in sorted(labs.dropna().unique()):
            sel = (labs == st).values
            ex = cnet[sel] - BR["cash"].values[sel][:, None]
            for j, c in enumerate(cnames):
                rows.append({"state type": kind_, "state": st, "mix": c, "months": int(sel.sum()),
                             "ann. excess return %": 1200 * ex[:, j].mean(),
                             "ann. vol %": 100 * np.sqrt(12) * cnet[sel][:, j].std()})
    by_state = pd.DataFrame(rows)
    save(by_state.pivot_table(index=["state type", "state"], columns="mix", values="ann. excess return %"),
         "t17d_lab_by_state_excess", ".1f")
    # ---- investor-archetype heatmap with block-bootstrap CIs and max-DD hatching
    rows = []
    for ccy in ["USD", "EUR", "INR"]:
        BRc = hist[ccy][0]
        Rc, cc = BRc[L.BKT].values, BRc["cash"].values
        for H in (5, 10, 20):
            idx = L.stationary_paths(len(Rc), n_boot, 12 * H, 12, rng)
            paths = Rc[idx]                              # boot x months x 6
            port = np.einsum("bmk,ck->cbm", paths, CW)   # mixes x boot x months (gross of costs)
            cpaths = cc[idx]
            for prof, v in E.PROFILES.items():
                gamma, tol = v[7], v[8]
                for j, c in enumerate(cnames):
                    ce_, dd_, _ = L.path_stats(port[j], cpaths, gamma)
                    rows.append({"profile": prof, "horizon (y)": H, "currency": ccy, "mix": c,
                                 "CE mean %": 100 * ce_.mean(), "CE p5 %": 100 * np.percentile(ce_, 5),
                                 "CE p95 %": 100 * np.percentile(ce_, 95),
                                 "median MaxDD %": 100 * np.median(dd_), "hatched (breaches tolerance)": bool(np.median(dd_) < tol)})
    arche = pd.DataFrame(rows)
    save(arche.set_index(["profile", "horizon (y)", "currency", "mix"]), "t17e_lab_archetypes", ".2f")
    # ---- second heatmap: archetype x state, excess CE of the Full strategy over its strategic mix
    rows = []
    for p, v in E.PROFILES.items():
        gamma = v[7]
        for ccy in ["USD", "EUR", "INR"]:
            f, s = BT[f"{p} | +probability tilt (Full)"], BT[f"{p} | Strategic"]
            if ccy != "USD":
                f, s = BT[f"{ccy}:{p} | +probability tilt (Full)"], BT[f"{ccy}:{p} | Strategic"]
            labs = {"quadrant": L.label_months(f.index, dd, mac["quadrants"]["US"]["label"].where(mac["quadrants"]["US"]["valid"])),
                    "decade": pd.Series([f"{(m.year // 10) * 10}s" for m in f.index], index=f.index)}
            for kind_, lb in labs.items():
                for st in sorted(lb.dropna().unique()):
                    sel = lb == st
                    rows.append({"profile": p, "currency": ccy, "state": f"{kind_}: {st}", "months": int(sel.sum()),
                                 "excess CE vs strategic (bp/yr)": 1e4 * (E.ce(f[sel], gamma) - E.ce(s[sel], gamma))})
    save(pd.DataFrame(rows).pivot_table(index=["profile", "currency"], columns="state",
                                        values="excess CE vs strategic (bp/yr)"), "t17f_lab_archetype_by_state", ".0f")
    # ---- strategy mode (walk-forward): choose a mix each January with past data only
    sm = strategy_mode(S, BR, G_, BT)
    out.update(dict(hist=hist, cand=cand, cnames=cnames, cnet=cnet, rank=rk, arche=arche, by_state=by_state, strategy=sm))
    return out


def strategy_mode(S, BR, G_, BT):
    dd, mac = S["dd"], S["mac"]
    R, cash = BR[L.BKT].values, BR["cash"].values
    idx = BR.index
    lab = L.label_months(idx, dd, mac["quadrants"]["US"]["label"].where(mac["quadrants"]["US"]["valid"]))
    ctx = E.Context(S["U"], dd, S["probs"], S["vols"], S["reg"], "GLOBAL")
    res, picks = {}, []
    years = range(2008, 2027)
    for p, v in E.PROFILES.items():
        s = np.array(v[:6]); band, gamma = v[6], v[7]
        ok = ((np.abs(G_[:, 0] - s[0]) <= band + 1e-9) & (np.abs(G_[:, 1] - s[1]) <= band + 1e-9)
              & (G_[:, 2] <= .10 + 1e-9) & (G_[:, 3] <= .10 + 1e-9) & (G_[:, 4] <= .10 + 1e-9) & (G_[:, 5] <= .20 + 1e-9))
        Gp = G_[ok]
        rules = {"Best trailing 5y Sharpe": [], "Best past mix for current quadrant": [], "ML tilt (held 12m)": [], "Strategic": []}
        for y in years:
            d = dd[(dd.year == y - 1) & (dd.month == 12)][0]
            past = idx <= pd.Period(f"{y - 1}-11", "M")
            hold = (idx >= pd.Period(f"{y}-01", "M")) & (idx <= pd.Period(f"{y}-12", "M"))
            if hold.sum() == 0:
                continue
            tr = L.simulate(Gp, R[past][-60:], cash[past][-60:])
            ex = tr - cash[past][-60:, None]
            w1 = Gp[np.argmax(ex.mean(0) / ex.std(0))]
            q = mac["quadrants"]["US"]["label"].get(d)
            same = past & (lab == q).values
            if same.sum() >= 12:
                tq = L.simulate(Gp, R[same], cash[same])
                exq = tq - cash[same][:, None]
                w2 = Gp[np.argmax(12 * exq.mean(0) - gamma / 2 * 12 * exq.var(0))]
            else:
                w2 = s
            wt, _ = E.profile_weights(ctx, d, p, 0, use_tilt=True)
            w3 = np.array([sum(wt.get(k, 0) for k in ["EQ_US", "EQ_EU", "EQ_IN"]),
                           sum(wt.get(k, 0) for k in ["GOV_US", "CR_US"]), wt["COMM"], wt["RE"], wt["ALT"], 0])
            w3[5] = 1 - w3[:5].sum()
            for rn, w in zip(rules, [w1, w2, w3, s]):
                rules[rn].append(pd.Series(L.simulate(w[None, :], R[hold], cash[hold])[:, 0], index=idx[hold]))
                picks.append({"profile": p, "year": y, "rule": rn, **{f"w_{b}": x for b, x in zip(L.BKT, w)}})
        for rn, parts in rules.items():
            r = pd.concat(parts)
            res[f"{p} | {rn}"] = pd.DataFrame({"ret": r, "cash": BR["cash"].reindex(r.index), "turnover": 0.0, "gross": 1.0})
    start = pd.Period("2008-01", "M")
    for b in ["60/40", "1/N", "RP"]:
        res[b] = BT[b].loc[start:]
    rows = []
    for k, bt in res.items():
        st = E.stats(bt, 6)
        rows.append({"strategy": k, "CAGR %": st["CAGR %"], "Vol %": st["Vol %"], "Sharpe": st["Sharpe"],
                     "Max DD %": st["Max DD %"], "CE g=6 %": st["CE g=6 %"]})
    save(pd.DataFrame(rows).set_index("strategy"), "t17g_lab_strategy_mode")
    save(pd.DataFrame(picks).set_index(["profile", "year", "rule"]), "t17h_lab_strategy_picks", ".2f")
    return res


# ====================================================================== Monte Carlo (spec 7)
def monte_carlo(S, BT, n_paths, n_cal, rng):
    U, dd, reg = S["U"], S["dd"], S["reg"]
    BR = L.bucket_returns(U, "USD")
    R, cash = BR[L.BKT].values, BR["cash"].values
    cpi = S["B"]["monthly"]["US_CPI_LATEST"].pct_change(fill_method=None).reindex(BR.index).fillna(0).values
    p_hist = L.label_months(BR.index, dd, reg["US"]["p_turb"]).astype(float).values
    p_now = float(reg["US"]["p_turb"].iloc[-1])
    wts = L.regime_weights(p_hist, p_now)
    out, fan = {}, {}
    last = dd[-1]
    ctx = E.Context(U, dd, S["probs"], S["vols"], reg, "GLOBAL")
    for H in (5, 10):
        idx = L.stationary_paths(len(R), n_paths, 12 * H, 12, rng, wts)
        for p, v in E.PROFILES.items():
            mixes = {"strategic": np.array(v[:6])}
            wt, _ = E.profile_weights(ctx, last, p, 4, vt="none")
            m = np.array([sum(wt.get(k, 0) for k in ["EQ_US", "EQ_EU", "EQ_IN"]), sum(wt.get(k, 0) for k in ["GOV_US", "CR_US"]),
                          wt["COMM"], wt["RE"], wt["ALT"], 0])
            m[5] = 1 - m[:5].sum()
            mixes["model (today's tilt)"] = m
            for mn, w in mixes.items():
                port = R[idx] @ w
                wealth = np.cumprod(1 + port, axis=1)
                infl = np.cumprod(1 + cpi[idx], axis=1)[:, -1]
                ann = wealth[:, -1] ** (1 / H) - 1
                out[(p, mn, H)] = {"P(loss) %": 100 * (wealth[:, -1] < 1).mean(),
                                   "P(beat inflation) %": 100 * (wealth[:, -1] > infl).mean(),
                                   "bad (5th pct) ann. %": 100 * np.percentile(ann, 5),
                                   "typical (median) ann. %": 100 * np.median(ann),
                                   "good (95th pct) ann. %": 100 * np.percentile(ann, 95)}
                if H == 10:
                    fan[f"{p} | {mn}"] = np.percentile(wealth, [5, 25, 50, 75, 95], axis=0)
    t18a = pd.DataFrame(out).T
    t18a.index.names = ["profile", "mix", "horizon (y)"]
    save(t18a, "t18a_monte_carlo", ".1f")
    # ---- calibration: from each past month-start, with data before it only
    rows = []
    starts = [m for m in BR.index if pd.Period("2008-01", "M") <= m <= BR.index[-1] - 60]
    for m in starts:
        past = BR.index < m
        Rp, ph = R[past], p_hist[past]
        d_prev = [d for d in dd if d.to_period("M") == m - 1]
        pn = float(reg["US"]["p_turb"].get(d_prev[0], 0.5)) if d_prev else 0.5
        pn = 0.5 if np.isnan(pn) else pn
        idx = L.stationary_paths(len(Rp), n_cal, 60, 12, rng, L.regime_weights(ph, pn))
        fut = (BR.index >= m) & (BR.index < m + 60)
        for p, v in E.PROFILES.items():
            w = np.array(v[:6])
            sim = np.prod(1 + Rp[idx] @ w, axis=1)
            real = np.prod(1 + R[fut] @ w)
            lo, hi = np.percentile(sim, [5, 95])
            rows.append({"start": str(m), "profile": p, "p5": lo, "p95": hi, "realised": real, "inside": lo <= real <= hi,
                         "below": real < lo, "above": real > hi})
    cal = pd.DataFrame(rows)
    summ = cal.groupby("profile").agg(starts=("inside", "size"), coverage_pct=("inside", "mean"),
                                       below_pct=("below", "mean"), above_pct=("above", "mean"))
    summ[["coverage_pct", "below_pct", "above_pct"]] *= 100
    summ["independent 5y windows (approx.)"] = len(starts) / 60
    save(summ, "t18b_mc_calibration", ".1f")
    return {"table": t18a, "fan": fan, "cal": cal, "p_now": p_now}


# ====================================================================== robustness (spec 9)
def robustness(S, S3, BT, W, trials, quick):
    U = S["U"]
    rows = []
    R, cash = U.monthly("USD"), U.cash_m["USD"]

    def add(variant, name, bt, gamma):
        st = E.stats(bt, gamma)
        rows.append({"variant": variant, "strategy": name, "CAGR %": st["CAGR %"], "Vol %": st["Vol %"],
                     "Sharpe": st["Sharpe"], "Max DD %": st["Max DD %"], "CE profile gamma %": st["CE (profile gamma) %"],
                     "months": len(bt)})
        trials.add(f"robustness | {variant} | {name}", bt["ret"], bt["cash"])

    keys = [f"{p} | {s}" for p in E.PROFILES for s in ["Strategic", "+probability tilt (Full)"]] + ["60/40", "1/N", "RP"]
    gam = lambda k: E.PROFILES[k.split(" | ")[0]][7] if " | " in k else 6
    for k in keys:
        add("main (10 bp, 1-day lag)", k, BT[k], gam(k))
    for bps in (0, 25, 50):
        for k in keys:
            add(f"costs {bps} bp", k, E.backtest(W[k], R, cash, cost_bps=bps), gam(k))
    # 2-day lag: every signal recomputed on the third-to-last trading day
    W3, BT3, _, _ = portfolios(S3, trials, "GLOBAL", steps=[0, 4], extra=False, tag=" lag2")
    for k in BT3:
        add("2-day lag", k, BT3[k], gam(k))
    for p in E.PROFILES:
        add("no leverage (gross <= 1)", f"{p} | Full", BT[f"{p} | Full, no leverage"], gam(p + " | x"))
    # sub-periods
    periods = {"GFC Oct07-Mar09": ("2007-10", "2009-03"), "Covid Feb-Apr 2020": ("2020-02", "2020-04"),
               "2022": ("2022-01", "2022-12"), "2023-Nov 2026": ("2023-01", "2026-11")}
    sub = {}
    for k in keys + ["baseline_v1 (VT: GBM + regimes)"]:
        b = BT[k]
        sub[k] = {pn: 100 * ((1 + b.loc[a:z, "ret"]).prod() - 1) for pn, (a, z) in periods.items()}
    save(pd.DataFrame(sub).T, "t16b_subperiod_total_returns", ".1f")
    # each region alone (local currency, own signals)
    for kind in ["US", "EU", "IN"]:
        _, BTr, _, _ = portfolios(S, trials, kind, steps=[0, 4], extra=False)
        for k, bt in BTr.items():
            add(f"region alone: {kind} ({E.engine_config(kind)['ccy']})", k, bt, gam(k))
    # base currencies (same global portfolio, unhedged)
    for ccy in ["EUR", "INR"]:
        Rc, cc = U.monthly(ccy), U.cash_m[ccy]
        for k in keys:
            bt = E.backtest(W[k], Rc, cc)
            BT[f"{ccy}:{k}"] = bt
            add(f"base currency {ccy}", k, bt, gam(k))
    # alternative series (D24 robustness rows)
    for col, alt in [("COMM", "COMM_GSG"), ("RE", "RE_VNQ"), ("ALT", "ALT_TSMOM")]:
        Ra = R.copy()
        Ra[col] = R[alt]
        ok = R[alt].dropna().index
        for k in ["Balanced | Strategic", "Balanced | +probability tilt (Full)"]:
            w = W[k][[(d.to_period("M") + 1) in ok for d in W[k].index]]
            add(f"series swap {col} -> {alt}", k, E.backtest(w, Ra, cash), 6)
    t16 = pd.DataFrame(rows).set_index(["variant", "strategy"])
    save(t16, "t16a_robustness")
    return t16


# ====================================================================== research panel ("Does our data agree?")
def research_panel(BT, cp2, G_, t16):
    P = list(E.PROFILES)
    s = lambda k: E.stats(BT[k])
    rows = []
    d_vt = [s(f"{p} | +VT risky sleeve")["Sharpe"] - s(f"{p} | Strategic")["Sharpe"] for p in P]
    n = sum(x <= 0 for x in d_vt)
    rows.append(("Moreira & Muir 2017; Cederburg et al. 2020", "Vol-managed beats unmanaged (MM); not reliably out of sample (Cederburg)",
                 "Sharpe of +VT risky sleeve minus Strategic, 4 profiles", f"{np.mean(d_vt):+.2f} avg; VT lower in {n}/4",
                 "agrees with Cederburg" if n >= 3 else ("partly" if n == 2 else "agrees with MM")))
    d_dd = [s(f"{p} | +VT risky sleeve")["Max DD %"] - s(f"{p} | Strategic")["Max DD %"] for p in P]
    k = sum(x > 0 for x in d_dd)
    rows.append(("Harvey et al. 2018", "Vol targeting on risk assets cuts left tails",
                 "Max drawdown change from VT on the risky sleeve", f"{np.mean(d_dd):+.1f} pp avg; better in {k}/4",
                 "agrees" if k >= 3 else ("partly" if k == 2 else "disagrees")))
    br = cp2["prob_oos"]
    bss = 1 - brier(br["p_final"], br["y"]) / brier(br["climatology"], br["y"])
    rows.append(("Welch & Goyal 2008; Israel, Kelly & Moskowitz 2020", "Return predictors fail out of sample; ML gains are small",
                 "Brier skill of the gated probability ensemble vs climatology", f"{bss:+.3f}",
                 "agrees" if bss <= 0.01 else "partly"))
    ml_on = (cp2["pgate_on"])
    rows.append(("Gu, Kelly & Xiu 2020; Goulet Coulombe et al. 2022", "Nonlinear ML adds value, mostly in uncertain times",
                 "Years the GBM / logistic probability models passed the gate", f"{ml_on}",
                 "disagrees (for monthly asset-class timing)" if ml_on.startswith("0/") or ml_on.startswith("GBM 0") else "partly"))
    v = cp2["vol_oos"]
    ql_e, ql_m = qlike(v["real"], v["EWMA"]).mean(), qlike(v["real"], v["ML_gated"]).mean()
    rows.append(("Drobetz et al. 2025 (ML risk estimates); RiskMetrics 1996", "ML improves risk forecasts over simple rules",
                 "QLIKE gated ML vol vs weekly EWMA", f"{ql_m:.3f} vs {ql_e:.3f}", "agrees" if ql_m < 0.98 * ql_e else "disagrees"))
    d_rg = [s(f"{p} | +regimes")["Sharpe"] - s(f"{p} | +VT risky sleeve")["Sharpe"] for p in P]
    rows.append(("Kritzman, Page & Turkington 2012", "Regime-aware dynamic allocation beats static",
                 "Sharpe of +regimes minus +VT step", f"{np.mean(d_rg):+.2f} avg; better in {sum(x > 0 for x in d_rg)}/4",
                 "agrees" if sum(x > 0 for x in d_rg) >= 3 else "partly" if sum(x > 0 for x in d_rg) == 2 else "disagrees"))
    sf, sn = s("Balanced | +probability tilt (Full)")["Sharpe"], s("1/N")["Sharpe"]
    rows.append(("DeMiguel, Garlappi & Uppal 2009", "1/N is hard to beat", "Sharpe Balanced Full vs 1/N",
                 f"{sf:.2f} vs {sn:.2f}", "agrees" if sn >= sf else "disagrees"))
    d_t = [s(f"{p} | +probability tilt (Full)")["Sharpe"] - s(f"{p} | +ML vol")["Sharpe"] for p in P]
    rows.append(("Avramov, Cheng & Metzker 2023; Campbell & Thompson 2008", "Timing edge shrinks after costs and restrictions",
                 "Sharpe of +probability tilt minus +ML vol (net of 10 bp)", f"{np.mean(d_t):+.2f} avg",
                 "agrees" if np.mean(d_t) <= 0.02 else "disagrees"))
    g = G_
    c = g["Bonds not a reliable hedge (Campbell-Pflueger-Viceira)"].astype(float)
    pre, post = c.loc[:"2021-12-31"].mean(), c.loc["2022-01-01":].mean()
    rows.append(("Campbell, Pflueger & Viceira 2020", "Stock-bond correlation turns positive when inflation dominates",
                 "% months bond-hedge guardrail fired, 2006-21 vs 2022-26", f"{100 * pre:.0f}% vs {100 * post:.0f}%",
                 "agrees" if post > pre else "disagrees"))
    infl = g["Inflation regime (Neville et al.)"].astype(bool)
    m = [d.to_period("M") + 1 for d in infl.index[infl]]
    r64 = BT["60/40"]["ret"].reindex(m).mean() * 1200
    U_ = cp2["U"]
    rc = U_.ret_usd["COMM"].reindex(m).mean() * 1200
    rows.append(("Neville et al. 2021", "In inflation regimes 60/40 is weak and commodities strong",
                 "Next-month return in inflation-regime months (ann. %): 60/40 vs commodities",
                 f"{r64:.1f} vs {rc:.1f} (n={len(m)})", "agrees" if rc > r64 else "disagrees"))
    return pd.DataFrame(rows, columns=["paper", "claim", "our test", "our result 2006-2026", "verdict"]).set_index("paper")


# ====================================================================== main
def run(quick=False):
    t0 = time.time()
    rng = np.random.default_rng(C.SEED)
    nb = 200 if quick else 1000
    print("== CP2: signals, regimes, models, ML gate")
    S = signals_and_models(offset=2)
    cp2 = cp2_tables(S)
    pg = S["pgate"]
    cp2["pgate_on"] = f"LR {int(pg['LR on'].sum())}/{len(pg)}, GBM {int(pg['GBM on'].sum())}/{len(pg)}"
    cp2["U"] = S["U"]
    print("== CP2b: portfolios")
    trials = G.Trials()
    W, BT, K, ctx = portfolios(S, trials, "GLOBAL")
    BT["RP"] = BT[E.RP_STEPS[0]]
    W["RP"] = W[E.RP_STEPS[0]]
    BT["baseline_v1 (VT: GBM + regimes)"] = baseline_monthly(S["U"].cash_m["USD"])
    trials.add("baseline_v1", BT["baseline_v1 (VT: GBM + regimes)"]["ret"], BT["baseline_v1 (VT: GBM + regimes)"]["cash"])
    # ---- ladders and full stats
    rows = []
    for name, bt in BT.items():
        if ":" in name:
            continue
        p = name.split(" | ")[0]
        gamma = E.PROFILES[p][7] if p in E.PROFILES else 6
        rows.append({"strategy": name, **E.stats(bt, gamma)})
    t15d = pd.DataFrame(rows).set_index("strategy")
    save(t15d, "t15d_all_strategies")
    lad = []
    for p in E.PROFILES:
        for st in E.STEPS:
            x = t15d.loc[f"{p} | {st}"]
            lad.append({"ladder": p, "step": st, **x[["CAGR %", "Vol %", "Sharpe", "Max DD %", "CE (profile gamma) %", "Turnover /yr", "Avg gross"]].to_dict()})
    for st in E.RP_STEPS:
        x = t15d.loc[st]
        lad.append({"ladder": "Risk parity", "step": st, **x[["CAGR %", "Vol %", "Sharpe", "Max DD %", "CE (profile gamma) %", "Turnover /yr", "Avg gross"]].to_dict()})
    save(pd.DataFrame(lad).set_index(["ladder", "step"]), "t15b_ablation_ladder")
    vt_k = pd.DataFrame({k: v for k, v in K.items() if "+VT" in k or "Full" in k}).describe().T[["mean", "min", "max"]]
    save(vt_k, "t15e_vt_scaling_factor")
    sig = []
    for p in E.PROFILES:
        for other in [f"{p} | Strategic", "60/40", "1/N", "RP", "baseline_v1 (VT: GBM + regimes)"]:
            d, lo, hi, pv = sharpe_boot(BT[f"{p} | +probability tilt (Full)"], BT[other], nb)
            sig.append({"strategy": f"{p} Full", "vs": other, "Sharpe diff": d, "90% CI low": lo, "90% CI high": hi,
                        "p (diff <= 0)": pv})
    save(pd.DataFrame(sig).set_index(["strategy", "vs"]), "t15c_sharpe_bootstrap")
    print("== CP2b: robustness (2-day lag reruns every signal)")
    S3 = signals_and_models(offset=3, B=S["B"])
    t16 = robustness(S, S3, BT, W, trials, quick)
    t15a = headline(BT, trials)
    save(t15a, "t15a_headline")
    print("== CP2b: Allocation Lab")
    lab = allocation_lab(S, BT, nb, rng)
    print("== CP2b: Monte Carlo")
    mc = monte_carlo(S, BT, 500 if quick else 5000, 100 if quick else 500, rng)
    print("== CP2b: guardrails and Deflated Sharpe")
    tri = trials.frame()
    save(tri, "trials_log")
    main = {"full": "Balanced | +probability tilt (Full)", "full_novt": "Balanced | Full, no VT",
            "notilt": "Balanced | +ML vol"}
    od = oos(S["dd"])
    Gd = G.compute(od, BT, S["mac"], S["probs"], S["U"], tri, main)
    save(Gd.astype(object), "t19b_guardrails_monthly")
    ft = G.fire_table(Gd)
    save(ft, "t19a_guardrail_fire_table", ".1f")
    dsr = []
    for p in E.PROFILES:
        for k in [f"{p} | +probability tilt (Full)", f"{p} | Strategic"]:
            ex = (BT[k]["ret"] - BT[k]["cash"]).values
            pr_, sr0 = G.deflated_sharpe(ex, len(tri), tri["SR monthly"].var())
            dsr.append({"strategy": k, "Sharpe": E.stats(BT[k])["Sharpe"], "trials N": len(tri),
                        "expected max Sharpe of N unskilled trials": sr0, "Deflated Sharpe probability": pr_})
    for k in ["60/40", "1/N", "RP"]:
        ex = (BT[k]["ret"] - BT[k]["cash"]).values
        pr_, sr0 = G.deflated_sharpe(ex, len(tri), tri["SR monthly"].var())
        dsr.append({"strategy": k, "Sharpe": E.stats(BT[k])["Sharpe"], "trials N": len(tri),
                    "expected max Sharpe of N unskilled trials": sr0, "Deflated Sharpe probability": pr_})
    save(pd.DataFrame(dsr).set_index("strategy"), "t19c_deflated_sharpe")
    rp = research_panel(BT, cp2, Gd, t16)
    save(rp, "t19d_does_our_data_agree")
    import pickle
    (C.OUT / "cache").mkdir(parents=True, exist_ok=True)
    state = dict(S=S, cp2=cp2, BT=BT, W=W, K=K, lab=lab, mc=mc, Gd=Gd, ft=ft, rp=rp, t15a=t15a, t16=t16)
    (C.OUT / "cache" / "run_state.pkl").write_bytes(pickle.dumps(state))
    finish(state)
    print(f"== CP2/CP2b done in {time.time() - t0:.0f}s")
    return state


def finish(st):
    """Figures and dashboard JSON from a finished run (outputs/cache/run_state.pkl)."""
    print("== figures and dashboard data")
    from . import figures, dashboard
    figures.make(st["S"], st["cp2"], st["BT"], st["W"], st["lab"], st["mc"], st["Gd"])
    dashboard.write(st["S"], st["cp2"], st["BT"], st["W"], st["K"], st["lab"], st["mc"], st["Gd"], st["ft"], st["rp"],
                    st["t15a"], st["t16"])

