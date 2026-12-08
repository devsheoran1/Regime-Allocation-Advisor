"""v2 Tier 2 (T10-T14): descriptive labs, placebo and robustness. DECISIONS D50 (provisional choices).

Reads the cached Tier 1 signals (outputs/v2/cache/signals.pkl); writes t44-t48 to outputs/v2/tables.
"""
import time

import numpy as np
import pandas as pd

from . import config as C
from .v2_study import CACHE, DASH, TAB, _ai_state, _hold, cache_get, save, signals_v2

OOS = (pd.Period("2006-01", "M"), pd.Period("2026-11", "M"))


def _sig():
    return cache_get("signals", signals_v2)


def _me_ret(s):
    s = s.dropna()
    m = s.resample("ME").last().pct_change(fill_method=None)
    m.index = m.index.to_period("M")
    return m


def _stats(x, rf):
    x = x.dropna()
    rf = rf.reindex(x.index).fillna(0)
    n = len(x)
    wealth = (1 + x).cumprod()
    cagr = wealth.iloc[-1] ** (12 / n) - 1
    vol = x.std() * np.sqrt(12)
    ex = x - rf
    return {"first": str(x.index[0]), "last": str(x.index[-1]), "months": n, "CAGR %": 100 * cagr, "vol %": 100 * vol,
            "Sharpe": ex.mean() * 12 / vol, "MaxDD %": 100 * (wealth / wealth.cummax() - 1).min(), "skew": x.skew()}


def _regime_labels(S, index):
    od = S["od"]
    return {r: _hold(_ai_state(S["preg"][r]["p_turb"].loc[od]), index) for r in ("US", "EU", "IN")}


# ====================================================================== T10
def alt_series(S):
    """Monthly USD total returns of the alternatives (D50a)."""
    from . import sources as SR
    dl = S["B"]["daily"]
    rf = S["VU"].R["US"]["CASH"]
    out = {k: _me_ret(dl[k]) for k in ("MERFX", "ARBFX", "CVSIX")}
    out["ALT sleeve (25/25/50)"] = S["VU"].glob_usd["ALT"]
    ts = SR.aqr_tsmom()["TSMOM"]
    ts.index = ts.index.to_period("M")
    out["AQR TSMOM (+T-bill)"] = ts + rf.reindex(ts.index)
    cf = pd.read_excel(C.ROOT / "data" / "aqr" / "century_factor_premia_monthly.xlsx", "Century of Factor Premia", header=18)
    cf["Date"] = pd.to_datetime(cf["Date"], errors="coerce")
    cf = cf.dropna(subset=["Date"]).set_index("Date")
    cf.index = cf.index.to_period("M")
    for col, name in [("All asset classes Multi-style", "AQR style premia multi-style (+T-bill)"),
                      ("All asset classes Carry", "AQR carry, all asset classes (+T-bill)")]:
        out[name] = pd.to_numeric(cf[col], errors="coerce") + rf.reindex(cf.index)
    for t in ("BXM", "PUT"):
        out[f"Cboe {t}"] = _me_ret(SR.cboe(t))
    df = pd.DataFrame(out)
    return df[(df.index >= OOS[0]) & (df.index <= OOS[1])], rf


def t44_alternatives(S):
    U, VU = S["U"], S["VU"]
    A, rf = alt_series(S)
    labs = _regime_labels(S, A.index)
    home_eq = {"US": VU.R["US"]["EQ"], "EU": VU.R["EU"]["EQ"], "IN": VU.R["IN"]["EQ"]}
    rows, reg_rows, worst = [], [], []
    for a in A.columns:
        x = A[a].dropna()
        row = {"series": a, **_stats(x, rf)}
        for r, ccy in (("US", "USD"), ("EU", "EUR"), ("IN", "INR")):
            xr = U.convert(x.to_frame(), ccy)[a]                         # investor's view: alt in home currency
            row[f"corr {r} equity"] = xr.corr(home_eq[r].reindex(xr.index))
        rows.append(row)
        for i, (p, v) in enumerate(x.nsmallest(5).items()):
            worst.append({"series": a, "rank": i + 1, "month": str(p), "return %": 100 * v,
                          **{f"{r} AI regime": labs[r].get(p) for r in labs}})
        ex = (x - rf.reindex(x.index)) * 12 * 100
        for r in labs:
            for st in ("Calm", "Turbulent"):
                m = labs[r].reindex(x.index) == st
                reg_rows.append({"series": a, "region regime": r, "state": st, "months": int(m.sum()),
                                 "excess ret % ann": ex[m].mean(), "vol % ann": 100 * x[m].std() * np.sqrt(12),
                                 "worst month %": 100 * x[m].min() if m.any() else np.nan})
    note = ("T10 alternatives lab (descriptive). Monthly USD total returns, holding months 2006-01 to 2026-11 or each "
            "series' own sample (first/last columns). AQR TSMOM and Century factors are excess returns: the 3-month "
            "T-bill is added back. Correlations: the alternative converted to the home currency vs the home equity. "
            "Regime = that region's AI regime (P_turb > 0.5 at the decision date) for the holding month.")
    t44 = pd.DataFrame(rows).set_index("series")
    save(t44, "t44_alternatives", ".2f", note=note)
    save(pd.DataFrame(reg_rows).set_index(["series", "region regime", "state"]), "t44b_alternatives_by_regime", ".2f",
         note=note)
    save(pd.DataFrame(worst).set_index(["series", "rank"]), "t44c_alternatives_worst5", ".2f", note=note)
    return t44


# ====================================================================== T11
def _kf(fname, section=0):
    """Monthly block (section 0 = first table) of a Ken French zip, in decimals, PeriodIndex."""
    import io
    import zipfile
    z = zipfile.ZipFile(C.ROOT / "data" / "kenfrench" / fname)
    lines = z.read(z.namelist()[0]).decode("latin1").splitlines()
    heads = [i for i, l in enumerate(lines) if l.strip().startswith(",")]
    h = heads[section]
    body = []
    for l in lines[h + 1:]:
        k = l.split(",")[0].strip()
        if not (k.isdigit() and len(k) == 6):
            break
        body.append(l)
    df = pd.read_csv(io.StringIO("\n".join([lines[h]] + body)), index_col=0)
    df.columns = [c.strip() for c in df.columns]
    df.index = pd.PeriodIndex([f"{str(i).strip()[:4]}-{str(i).strip()[4:]}" for i in df.index], freq="M")
    return df.apply(pd.to_numeric, errors="coerce").replace([-99.99, -999], np.nan) / 100


def factor_panels(S):
    """Monthly excess returns per region (D50b): US/EU in USD (Ken French), India in INR (IIMA, Nifty sectors)."""
    import json
    f5 = _kf("F-F_Research_Data_5_Factors_2x3_CSV.zip")
    mom = _kf("F-F_Momentum_Factor_CSV.zip")
    ind = _kf("12_Industry_Portfolios_CSV.zip")                   # first block = value-weighted monthly
    us = f5.drop(columns="RF").join(mom.rename(columns=lambda c: "Mom"))
    us = us.join(ind.sub(f5["RF"], axis=0).add_prefix("Ind "), how="left")
    e5 = _kf("Europe_5_Factors_CSV.zip")
    em = _kf("Europe_Mom_Factor_CSV.zip")
    eu = e5.drop(columns="RF").join(em.rename(columns={"WML": "Mom"}))
    ii = pd.read_csv(sorted((C.ROOT / "data" / "iima").glob("*Monthly*.csv"))[-1], index_col=0, na_values="NA")
    ii.index = pd.PeriodIndex(ii.index, freq="M")
    inn = (ii[["MF", "SMB", "HML", "WML"]] / 100).rename(columns={"MF": "Mkt-RF", "WML": "Mom"})
    cash = S["VU"].R["IN"]["CASH"]
    sec = {}
    for f in sorted((C.ROOT / "data" / "nifty_sectors").glob("*_tri_raw.json")):
        js = pd.DataFrame(json.loads(f.read_text()))
        s = pd.Series(pd.to_numeric(js["TotalReturnsIndex"].astype(str).str.replace(",", ""), errors="coerce").values,
                      index=pd.to_datetime(js["Date"], format="%d %b %Y")).sort_index()
        s = s[~s.index.duplicated()]
        name = js["Index Name"].iloc[0].replace("Nifty ", "Sector ")
        sec[name] = _me_ret(s) - cash.reindex(_me_ret(s).index)
    inn = pd.concat([inn, pd.DataFrame(sec)], axis=1)
    return {"US": us, "EU": eu, "IN": inn}


def t45_factors(S):
    from . import v2_signals as SG
    od = S["od"]
    P = factor_panels(S)
    rows = []
    for r, F in P.items():
        F = F[(F.index >= OOS[0]) & (F.index <= OOS[1])]
        labs = {"AI regime": _hold(_ai_state(S["preg"][r]["p_turb"].loc[od]), F.index),
                "Human phase": _hold(S["S1"][r]["phase"].loc[od], F.index)}
        for c in F.columns:
            x = F[c].dropna()
            row = {"region": r, "series": c, "sample": f"{x.index[0]} to {x.index[-1]}", "all": 1200 * x.mean()}
            for kind, lab in labs.items():
                l = lab.reindex(x.index)
                states = ["Calm", "Turbulent"] if kind == "AI regime" else SG.PHASES
                for st in states:
                    row[st] = 1200 * x[l == st].mean()
            row["Turb-Calm"] = row["Turbulent"] - row["Calm"]
            rows.append(row)
    note = ("T11 factors and sectors by regime: mean monthly excess return x 12, in %, holding months 2006-01 to 2026-11 "
            "within each series' sample (stated). US and EU: Ken French (USD; EU = developed Europe). India: IIMA "
            "four factors and Nifty sector TRIs minus the 91-day T-bill (INR). Regime/phase of each region's own "
            "classifier for the holding month. Descriptive only: no test, no trial counted.")
    t = pd.DataFrame(rows).set_index(["region", "series"])
    save(t, "t45_factors_by_regime", ".1f", note=note)
    return t


# ====================================================================== T12
def grid_n(k, step=0.10):
    import itertools
    n = int(round(1 / step))
    out = [np.diff((-1,) + c + (n + k - 1,)) - 1 for c in itertools.combinations(range(n + k - 1), k - 1)]
    return np.array(out, dtype=float) * step


def simulate_n(W, R, cost_bps=10):
    """v1 lab.simulate for any number of assets; the last column is cash (no cost on cash, D48o)."""
    T, M = R.shape[0], W.shape[0]
    out, drift = np.empty((T, M)), W.copy()
    for t in range(T):
        turn = np.abs(W - drift)[:, :-1].sum(1) if t else np.zeros(M)
        g = W @ R[t]
        out[t] = g - turn * cost_bps / 1e4
        drift = W * (1 + R[t]) / (1 + g)[:, None]
    return out


def t46_lab(S):
    import json
    from . import lab as L, v2_data as V, v2_signals as SG
    VU, dd = S["VU"], S["dd"]
    tabs, by_state, js = [], [], {"hindsight_warning": "History mode uses hindsight on purpose: it describes the past, "
                                                       "it does not choose anything. 10% grid, monthly rebalanced, "
                                                       "10 bp costs on non-cash turnover.", "regions": {}}
    for r in V.REGIONS:
        cols = [a for a in V.ASSETS if not (a == "BD_M" and not VU.has_medium(r))] + ["CASH"]
        if r == "IN":
            cols.remove("BD_S")                # India BD_S is the T-bill itself (D38): a duplicate of cash (D50c)
        BR = VU.R[r][cols].dropna()
        BR = BR[BR.index <= OOS[1]]
        G = grid_n(len(cols))
        net = simulate_n(G, BR.values)
        cash = BR["CASH"].values
        met = L.metrics(net, cash)
        ix = {a: i for i, a in enumerate(cols)}
        bd_mid = "BD_M" if "BD_M" in ix else "BD_L"
        def mix(**kw):
            w = np.zeros(len(cols))
            for a, v in kw.items():
                w[ix[a]] = v
            return w
        cand = {"60/40 (equity / medium bond; IN long)": mix(EQ=.6, **{bd_mid: .4}), "1/N": np.full(len(cols), 1 / len(cols)),
                "All equity": mix(EQ=1.), "Permanent (25 eq / long bd / gold / cash)": mix(EQ=.25, BD_L=.25, GOLD=.25, CASH=.25),
                "Hindsight max Sharpe": G[met["Sharpe"].idxmax()],
                "Hindsight min vol (cash <= 20%)": G[met["Vol %"].where(G[:, -1] <= .2).idxmin()],
                "Hindsight max CAGR with MaxDD > -20%": G[met["CAGR %"].where(met["Max DD %"] > -20).idxmax()]}
        CW = np.array(list(cand.values()))
        cnet = simulate_n(CW, BR.values)
        cm = L.metrics(cnet, cash)
        cm.index = list(cand)
        for a in cols:
            cm[f"w {a}"] = CW[:, ix[a]]
        cm["pct of grid with lower Sharpe"] = [100 * (met["Sharpe"] < s).mean() for s in cm["Sharpe"]]
        cm.insert(0, "region", r)
        tabs.append(cm)
        labs = {"AI regime": _hold(_ai_state(S["preg"][r]["p_turb"].reindex(dd)), BR.index),
                "Human phase": _hold(S["S1"][r]["phase"].reindex(dd), BR.index)}
        for kind, lab in labs.items():
            states = ["Calm", "Turbulent"] if kind == "AI regime" else SG.PHASES
            for st in states:
                sel = (lab == st).values
                for j, c in enumerate(cand):
                    by_state.append({"region": r, "classifier": kind, "state": st, "months": int(sel.sum()), "mix": c,
                                     "excess ret % ann": 1200 * (cnet[sel, j] - cash[sel]).mean()})
        js["regions"][r] = {"sample": [str(BR.index[0]), str(BR.index[-1])], "assets": cols,
                            "grid_weights": (G * 100).round().astype(int).tolist(),
                            "grid_metrics": {c: met[c].round(2).tolist() for c in met},
                            "candidates": {k: np.round(v, 2).tolist() for k, v in cand.items()}}
    note = ("T12 Regional Allocation Lab (history mode, hindsight on purpose; v1 lab rules). Home-currency monthly "
            "returns over each region's common sample (stated in the JSON and t30d), 10% grid over every held asset "
            "including cash (India: no medium bond; its short bond is the T-bill, so it is folded into cash), monthly rebalancing, 10 bp on non-cash turnover. Regime and phase "
            "labels are real-time (known at the decision date) and only describe the mixes.")
    t = pd.concat(tabs).rename_axis("mix").set_index("region", append=True).swaplevel()
    save(t, "t46_lab_candidates", ".2f", note=note)
    bs = pd.DataFrame(by_state).pivot_table(index=["region", "classifier", "state", "months"], columns="mix",
                                            values="excess ret % ann", sort=False)
    save(bs, "t46b_lab_by_state", ".1f", note=note)
    DASH.mkdir(parents=True, exist_ok=True)
    for r, d in js["regions"].items():
        f = DASH / f"lab_{r}.json"
        f.write_text(json.dumps({"hindsight_warning": js["hindsight_warning"], **d}, separators=(",", ":")))
        print(f"  wrote {f.name} {f.stat().st_size / 1e6:.2f} MB")
        rd = DASH / "README.md"
        line = (f"| {f.name} | {f.stat().st_size // 1000} | {{hindsight_warning, sample[2], assets[], grid_weights[[% per "
                f"asset]], grid_metrics{{metric: []}}, candidates{{name: weights[]}}}} (T12 lab, history mode) |")
        txt = [l for l in rd.read_text().splitlines() if not l.startswith(f"| {f.name} ")] if rd.exists() else []
        rd.write_text("\n".join(txt + [line]) + "\n")
    return t


# ====================================================================== T13 placebo
PLACEBO = dict(n=20, seed0=1000, p_calm=0.96, p_turb=0.85, mult_calm=0.8, mult_turb=1.6, alpha=0.08, beta=0.85)


def _psd_corr(R):
    c = R.corr(min_periods=24).fillna(0).to_numpy(copy=True)
    np.fill_diagonal(c, 1.0)
    w, v = np.linalg.eigh(c)
    c = v @ np.diag(np.clip(w, 1e-4, None)) @ v.T
    d = np.sqrt(np.diag(c))
    return c / np.outer(d, d)


def synth_returns(R, seed, prm=PLACEBO):
    """Regime-switching GARCH(1,1) monthly returns with constant means (unpredictable by construction, D50d).
    Same assets, NaN pattern, unconditional means, vols and correlations as the real home-currency data; cash kept real."""
    rng = np.random.default_rng(seed)
    A = [c for c in R.columns if c != "CASH" and R[c].notna().any()]
    X = R[A]
    mu, sd = X.mean().values, X.std().values
    L = np.linalg.cholesky(_psd_corr(X))
    T = len(R)
    st = np.zeros(T, dtype=int)
    for t in range(1, T):
        stay = prm["p_calm"] if st[t - 1] == 0 else prm["p_turb"]
        st[t] = st[t - 1] if rng.random() < stay else 1 - st[t - 1]
    pi_t = (1 - prm["p_calm"]) / (2 - prm["p_calm"] - prm["p_turb"])
    norm = np.sqrt((1 - pi_t) * prm["mult_calm"] ** 2 + pi_t * prm["mult_turb"] ** 2)
    mult = np.where(st == 0, prm["mult_calm"], prm["mult_turb"]) / norm
    a, b = prm["alpha"], prm["beta"]
    h, e_prev = sd ** 2, np.zeros(len(A))
    out = np.empty((T, len(A)))
    for t in range(T):
        target = (sd * mult[t]) ** 2
        h = (1 - a - b) * target + a * e_prev ** 2 + b * h
        z = L @ rng.standard_normal(len(A))
        e_prev = np.sqrt(h) * z
        out[t] = mu + e_prev
    Y = pd.DataFrame(out, index=R.index, columns=A).where(R[A].notna())
    Y["CASH"] = R["CASH"]
    return Y.reindex(columns=R.columns)


def _placebo_one(S, r, i):
    import copy
    from . import engine as E0, v2_engine as EN, v2_signals as SG
    VU = copy.copy(S["VU"])
    VU.R = dict(S["VU"].R)
    VU.R[r] = synth_returns(S["VU"].R[r], PLACEBO["seed0"] + i)
    probs, gate, _ = SG.ai_probs(VU, r, S["dd"], S["mac"], S["preg"])
    s2 = SG.ai_scores(probs, S["preg"][r], S["dd"])
    sc = {"S1": S["S1"][r], "S2": s2, "S3": EN.combined_scores(S["S1"][r], s2)}
    res = EN.run_job(r, "Balanced", S["od"], VU.R[r], S["saa"][(r, "a")]["Balanced"], sc, S["rinp"][r], VU.bonds(r))
    sh = {k: E0.stats(v, EN.PROFILES["Balanced"][5])["Sharpe"] for k, v in res["BT"].items()}
    g = gate[gate["year"] >= 2006]
    return {"region": r, "dataset": i, "LR gate on %": 100 * g["LR on"].mean(), "GBM gate on %": 100 * g["GBM on"].mean(),
            "any gate on %": 100 * (g["LR on"] | g["GBM on"]).mean(), **{f"Sharpe {k}": v for k, v in sh.items()},
            "S1-S0": sh["S1"] - sh["S0"], "S2-S0": sh["S2"] - sh["S0"], "S3-S0": sh["S3"] - sh["S0"]}


def t47_placebo(S, n_jobs=8):
    from joblib import Parallel, delayed
    res = Parallel(n_jobs=n_jobs)(delayed(_placebo_one)(S, r, i) for i in range(PLACEBO["n"]) for r in ("US", "EU", "IN"))
    D = pd.DataFrame(res).set_index(["region", "dataset"])
    D.to_csv(TAB / "t47_placebo_datasets.csv")
    rows = []
    for r, g in D.groupby(level="region"):
        row = {"region": r, "datasets": len(g)}
        for c in ["LR gate on %", "GBM gate on %", "any gate on %"]:
            row[c + " (mean)"] = g[c].mean()
        row["datasets with any gate-on year %"] = 100 * (g["any gate on %"] > 0).mean()
        for c in ["S1-S0", "S2-S0", "S3-S0"]:
            row[f"{c} Sharpe mean"] = g[c].mean()
            row[f"{c} p5"], row[f"{c} p95"] = np.percentile(g[c], 5), np.percentile(g[c], 95)
        rows.append(row)
    real = S["pgate"][S["pgate"]["year"] >= 2006].groupby("region")[["LR on", "GBM on"]].mean() * 100
    T = pd.DataFrame(rows).set_index("region").join(real.rename(columns=lambda c: f"real data {c} %"))
    note = ("T13 placebo (not counted in DSR). " + str(PLACEBO["n"]) + " synthetic datasets per region: home-currency "
            "monthly returns replaced by regime-switching GARCH(1,1) draws with constant means (no predictability), the "
            "real unconditional means/vols/correlations and NaN pattern; cash, features, phases, SAA and risk inputs kept "
            f"real. Parameters: {PLACEBO}. Gate = annual ML return gate (2006-2026 refits). Sharpe differences: Balanced, "
            "Dec 2005-Oct 2026 decisions, 10 bp costs. Per-dataset rows in t47_placebo_datasets.csv.")
    save(T, "t47_placebo", ".3f", note=note)
    return T


# ====================================================================== T14 EWMA lambda robustness of the vol-gate twin
def _vol_lam(S, r, lam):
    from . import engine as E0, models as M, v2_engine as EN, v2_signals as SG
    M.EWMA_W = lam                                     # this worker process only
    vols, gate = SG.vol_region(S["VU"], r, S["dd"], S["preg"])
    rdates = S["od"].union(S["dd"][-1:])
    rinp = EN.risk_inputs(S["VU"], r, rdates, vols)
    res = EN.run_job(r, "Balanced", S["od"], S["VU"].R[r], S["saa"][(r, "a")]["Balanced"],
                     {"S1": S["S1"][r], "S2": S["S2"][r], "S3": S["S3"][r]}, rinp, S["VU"].bonds(r))
    g = gate[gate["year"] >= 2006]
    return r, lam, g, res["BT"]


def t48_ewma(S, lams=(0.734, 0.94, 0.97)):
    from joblib import Parallel, delayed
    from . import engine as E0, v2_engine as EN
    from .guardrails import deflated_sharpe
    out = Parallel(n_jobs=6)(delayed(_vol_lam)(S, r, l) for l in lams for r in ("US", "EU", "IN"))
    v1 = pd.read_csv(C.TAB / "trials_log.csv")["SR monthly"]
    v2 = pd.read_csv(TAB / "trials_log_v2.csv")["SR monthly"]
    new = {}
    for r, lam, g, BT in out:
        if lam != 0.734:
            for st, bt in BT.items():
                ex = bt["ret"] - bt["cash"]
                new[f"T14 lambda {lam} | {r} | Balanced | {st}"] = ex.mean() / ex.std()
    all_sr = pd.concat([v1, v2, pd.Series(new)])
    N, var = len(all_sr), all_sr.var()
    rows = []
    for r, lam, g, BT in out:
        row = {"region": r, "EWMA lambda (weekly)": lam, "HAR gate on % of years": 100 * g["HAR on"].mean(),
               "GBM gate on % of years": 100 * g["GBM on"].mean(), "QLIKE EWMA twin (mean)": g["QLIKE EWMA"].mean()}
        for st, bt in BT.items():
            ex = (bt["ret"] - bt["cash"]).values
            row[f"Sharpe {st}"] = ex.mean() / ex.std(ddof=1) * np.sqrt(12)
        row["DSR prob S2"] = deflated_sharpe((BT["S2"]["ret"] - BT["S2"]["cash"]).values, N, var)[0]
        rows.append(row)
    pd.Series(new, name="SR monthly").rename_axis("variant").to_csv(TAB / "trials_log_v2_t48.csv")
    note = (f"T14 robustness: weekly EWMA twin of the vol gate (and the GBM's EWMA feature) at lambda 0.734 (pre-registered, "
            f"D47) vs 0.94 and 0.97. Balanced profile, S0-S3 re-run with the resulting risk-check vols; signals unchanged. "
            f"{len(new)} extra variants logged in trials_log_v2_t48.csv; DSR trials N = {N}.")
    T = pd.DataFrame(rows).set_index(["region", "EWMA lambda (weekly)"]).sort_index()
    save(T, "t48_ewma_lambda", ".3f", note=note)
    return T


# ====================================================================== T14 v1 guardrail badge fixes (post hoc, badge only)
def tilt_edge_fires(a, b, cost_bps=C.COST_BPS, threshold_bp=25):
    """Spec 8 / Avramov et al.: the tilt's edge does not survive `threshold_bp` of costs per unit turnover.
    a = tilted, b = untilted backtest frames (net 'ret', 'turnover') over the same trailing window.
    Gross edge dg = mean(gross_a - gross_b); extra turnover dt = mean(turn_a - turn_b). At cost c the net edge is
    dg - c * dt, so the badge fires iff dg - threshold * dt <= 0. For dt > 0 this is the break-even c* = dg/dt < 25 bp;
    it stays right when the tilt trades less than the base (dt <= 0), where v1 fired whenever dg <= 0 even if the
    turnover saved pays for the gross loss."""
    ga = a["ret"] + a["turnover"] * cost_bps / 1e4
    gb = b["ret"] + b["turnover"] * cost_bps / 1e4
    dg, dt = (ga - gb).mean(), (a["turnover"] - b["turnover"]).mean()
    return bool(dg - threshold_bp / 1e4 * dt <= 0), dg, dt


def tilt_edge_fires_v1(a, b, cost_bps=C.COST_BPS):
    """v1 rule as coded in guardrails.compute (kept for the before/after count)."""
    ga = a["ret"] + a["turnover"] * cost_bps / 1e4
    gb = b["ret"] + b["turnover"] * cost_bps / 1e4
    dg, dt = (ga - gb).mean(), (a["turnover"] - b["turnover"]).mean()
    be = dg / dt * 1e4 if dt > 1e-9 else (np.inf if dg > 0 else -np.inf)
    return bool(be < 25)


def t48b_badges(S):
    """(a) tilt-edge badge before/after on the v1 backtests (rebuilt, v1 files untouched); (b) phase low-confidence
    display rule: either axis probability in [0.35, 0.65] vs the v1 rule (p_max < 0.60 or a label flip)."""
    from . import study as ST
    v1g = pd.read_csv(C.TAB / "t19b_guardrails_monthly.csv", index_col=0, parse_dates=True)
    rows = []
    # ---- (a)
    BT = cache_get("v1_bt_balanced", lambda: _v1_bt())
    full, notilt = BT["Balanced | +probability tilt (Full)"], BT["Balanced | +ML vol"]
    od = ST.oos(S["dd"])
    old, new, dgs = [], [], []
    for d in od:
        m = d.to_period("M")
        a, b = full.loc[:m - 1].iloc[-60:], notilt.loc[:m - 1].iloc[-60:]
        if len(a) < 60:
            continue
        f_new, dg, dt = tilt_edge_fires(a, b)
        old.append(tilt_edge_fires_v1(a, b)); new.append(f_new); dgs.append((d, dg * 1e4, dt))
    col = "Tilt edge below costs (Avramov et al.)"
    rows.append({"badge": "Tilt edge below 25 bp (Avramov et al.)", "months": len(new),
                 "fire % v1 table (t19b)": 100 * v1g[col].dropna().astype(bool).mean(),
                 "fire % v1 rule, recomputed": 100 * np.mean(old), "fire % re-derived rule": 100 * np.mean(new)})
    dg = pd.DataFrame(dgs, columns=["date", "gross edge bp/month", "extra turnover/month"]).set_index("date")
    # ---- (b)
    for reg, q in S["mac"]["quadrants"].items():
        qq = q.reindex(od)
        ok = qq["valid"].astype(bool)
        lo, hi = 0.35, 0.65
        band = qq["p_growth_up"].between(lo, hi) | qq["p_inflation_up"].between(lo, hi)
        c = f"Low-confidence phase {reg}"
        rows.append({"badge": f"Low-confidence phase {reg}", "months": int(ok.sum()),
                     "fire % v1 table (t19b)": 100 * v1g[c].dropna().astype(bool).mean(),
                     "fire % v1 rule, recomputed": 100 * ((qq["p_max"] < 0.60) | (qq["label"] != qq["label"].shift()))[ok].mean(),
                     "fire % re-derived rule": 100 * band[ok].mean()})
    note = ("T14 v1 guardrail badge fixes (post hoc, badge only: no weight or result changes; v1 tables untouched). "
            "(a) Tilt edge: re-derived from spec 8 as 'net edge of the tilt at 25 bp per unit turnover <= 0' over the "
            "trailing 60 months (Balanced Full vs +ML vol, v1 backtests rebuilt from the frozen code); hand-computed unit "
            "test in tests/test_badges.py. Trailing gross edge: mean " + f"{dg.iloc[:, 0].mean():.2f} bp/month, extra "
            f"turnover mean {dg.iloc[:, 1].mean():.4f}/month. (b) Low-confidence phase display rule: either axis "
            "probability (growth-up or inflation-up) in [0.35, 0.65], vs v1 (p_max < 0.60 or label flip).")
    T = pd.DataFrame(rows).set_index("badge")
    save(T, "t48b_badge_fixes", ".1f", note=note)
    dg.to_csv(TAB / "t48c_tilt_edge_monthly.csv")
    return T


def _v1_bt():
    from . import guardrails as G, study as ST
    S1 = ST.signals_and_models(offset=2)
    _, BT, _, _ = ST.portfolios(S1, G.Trials(), "GLOBAL", profiles=["Balanced"])
    return {k: v for k, v in BT.items() if k in ("Balanced | +probability tilt (Full)", "Balanced | +ML vol")}


# ====================================================================== H1 confidence intervals (checkpoint 2d)
def h1_dists(S, n_boot=2000):
    """Yield (region, comparison, months, monthly loss differences d, bootstrap means bd) for t34e (D48h, k)."""
    from . import v2_signals as SG
    from .study import _expanding_hit
    from .v2_study import _boot_idx
    od, dd = S["od"], S["dd"]
    tgt = SG.turbulence_target(S["VU"], dd)
    for r in ("US", "EU", "IN"):
        y = tgt[r]["turb"]
        ph = S["S1"][r]["phase"].where(S["S1"][r]["phase"].isin(SG.PHASES))
        fc = {"Human": _expanding_hit(ph, y, dd), "GMM": S["preg"][r]["p_turb"],
              "VIX twin": _expanding_hit((S["B"]["daily"]["VIX"].reindex(dd) > 25).astype(float), y, dd)}
        df = pd.DataFrame({k: v.reindex(od) for k, v in fc.items()}).assign(y=y.reindex(od)).dropna()
        L = {k: (df[k] - df["y"]).values ** 2 for k in fc}
        idx = _boot_idx(len(df), n_boot, C.SEED)
        for a, b in [("GMM", "Human"), ("VIX twin", "Human"), ("VIX twin", "GMM")]:
            d = L[a] - L[b]
            yield r, f"Brier {a} - Brier {b}", len(df), d, d[idx].mean(1)


def t34e_h1_ci(S, n_boot=2000):
    """Block-bootstrap 90% CI of Brier(AI GMM) - Brier(human phase) on next-month turbulence, common months (D48h, k)."""
    rows = []
    for r, cmp, n, d, bd in h1_dists(S, n_boot):
        rows.append({"region": r, "comparison": cmp, "months": n, "diff": d.mean(),
                     "90% CI low": np.percentile(bd, 5), "90% CI high": np.percentile(bd, 95),
                     "P(diff >= 0)": (bd >= 0).mean()})
    note = ("H1 confidence intervals: stationary block bootstrap (mean block 12, 2,000 reps) of the monthly Brier-loss "
            "difference on next-month turbulence, months where all three forecasts exist. Negative = first forecast better.")
    T = pd.DataFrame(rows).set_index(["region", "comparison"])
    save(T, "t34e_h1_bootstrap", ".4f", note=note)
    return T


ALL_TASKS = ("t34e", "t44", "t45", "t46", "t47", "t48", "t48b")


def run(tasks=ALL_TASKS, S=None):
    t0 = time.time()
    S = S or _sig()
    out = {}
    if "t34e" in tasks:
        out["t34e"] = t34e_h1_ci(S)
    if "t44" in tasks:
        out["t44"] = t44_alternatives(S)
    if "t45" in tasks:
        out["t45"] = t45_factors(S)
    if "t46" in tasks:
        out["t46"] = t46_lab(S)
    if "t47" in tasks:
        out["t47"] = t47_placebo(S)
    if "t48" in tasks:
        out["t48"] = t48_ewma(S)
    if "t48b" in tasks:
        out["t48b"] = t48b_badges(S)
    print(f"== tier2 {tasks} done in {time.time() - t0:.0f}s")
    return out
