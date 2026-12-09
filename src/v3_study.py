"""v3 study (DECISIONS D67-D81): the AI engine, the strategies, decision power, bootstrap, placebo and the decision log.
One window for everything: holding months Jan 2006 - Nov 2026 (D76). Post-v2 study, pre-registered in commit 11e0545
(amended in 15f4ee0).

    python run_all.py --v3-engine            # full (2,000 bootstrap draws, 100 placebo runs)
    python run_all.py --v3-engine --quick    # 200 draws, 10 placebo runs

Tables: outputs/v3/tables/t63-t70 ; cache: outputs/v3/cache ; dashboard data: docs/data/v3_*.json (CP6e).
"""
import pickle
import sys
import time
import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from . import config as C
from . import v3_engine as E
from . import v3_strategies as ST
from .v2_study import boot_diff
from .v3_engine import ASSETS5, ASSET_COLS
from .v3_names import ASSET, STRATEGY, dq
from .v3_quadrants import QUADS, REGIONS, build_region

warnings.filterwarnings("ignore")
OUT = C.OUT / "v3"
TAB, CACHE = OUT / "tables", OUT / "cache"
NOTE = ("Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0; D76 window). Holding months Jan 2006 to Nov 2026, "
        "home currency, net of 10 bp per unit of turnover.")
MODELS_A = ["ridge", "gbm"]                    # Tier A (D72a)
MODELS_B = ["rf", "mlp"]                       # Tier B
PROFILE_NAMES = list(ST.PROFILES)


SUFFIX = {"tag": "", "prefix": ""}          # corrected run (stale India months, D85) writes t80_* and never touches the frozen names


def _save(df, name, note=NOTE, floatfmt=".3f"):
    TAB.mkdir(parents=True, exist_ok=True)
    name = SUFFIX["prefix"] + name
    df.to_csv(TAB / f"{name}.csv")
    (TAB / f"{name}.md").write_text(note.strip() + "\n\n" + df.to_markdown(floatfmt=floatfmt) + "\n")
    print(f"  wrote {name} {df.shape}")


def _od(S):
    dd = S["dd"]
    return [i for i, d in enumerate(dd) if d in set(S["od"])]


def _job(S_, FE_, r, kind, ri, mi, od, frozen=None, shuffle=None):
    P = E.Panel(S_, FE_, r, 3)
    return (r, kind), E.walk_forward(P, kind, ri, mi, od, frozen_cfg=frozen, shuffle_seed=shuffle)


# ============================================================================ 1. models
def fit_models(S, FE, od, kinds, n_jobs=6):
    jobs = [delayed(_job)(S, FE, r, k, ri, mi, od) for ri, r in enumerate(REGIONS) for mi, k in enumerate(kinds)]
    res = Parallel(n_jobs=n_jobs, backend="loky")(jobs)
    out = {}
    for (r, k), (S_, logs, oofs, models) in res:
        out[(r, k)] = {"scores": S_, "logs": logs, "models": models}
    return out


def ensemble_of(models, r, kinds):
    return E.ensemble([models[(r, k)]["scores"] for k in kinds])


# ============================================================================ 2. decision power (t64, D73k)
def decision_power(S, FE, models, kinds, od):
    rows, gate_rows = [], []
    for r in REGIONS:
        P = E.Panel(S, FE, r, 3)
        ens = ensemble_of(models, r, kinds)
        series = {k: models[(r, k)]["scores"] for k in kinds}
        series["ensemble"] = ens
        for name, sc in series.items():
            ic = E.ic_series(P, sc, od).dropna()
            if len(ic) < 12:
                continue
            m = pd.Series(ic.values)
            import statsmodels.api as sm
            t = sm.OLS(m.values, np.ones(len(m))).fit(cov_type="HAC", cov_kwds={"maxlags": 2}).tvalues[0]
            top_hit = []
            for i in od:
                if P.dd[i] not in ic.index:
                    continue
                elig = np.isfinite(sc[i]) & np.isfinite(P.Y[i])
                if elig.sum() >= 2:
                    top_hit.append(np.nanargmax(np.where(elig, sc[i], -np.inf)) == np.nanargmax(np.where(elig, P.Y[i], -np.inf)))
            rows.append({"region": r, "model": name, "months": len(ic), "mean rank IC": ic.mean(), "NW t (lag 2)": t,
                         "IC hit rate %": 100 * (ic > 0).mean(), "top-asset hit rate %": 100 * np.mean(top_hit) if top_hit else np.nan,
                         "|t| >= 3": bool(abs(t) >= 3)})
    _save(pd.DataFrame(rows).set_index(["region", "model"]), "t64a_ic_by_model",
          note=NOTE + " Rank IC of the 3-month cross-asset ranking against realised excess returns (D71, D73). NW t uses lag 2 (h - 1). "
          "Brier skill for P(top half) (D73j) is not in this table: the probability calibration (Tier B) was not built.")
    # gate by year
    return


def gate_table(S, FE, models, kinds, od):
    rows = []
    for r in REGIONS:
        P = E.Panel(S, FE, r, 3)
        ens = ensemble_of(models, r, kinds)
        ic = E.ic_series(P, ens, od).dropna()
        g = {}
        for d in P.dd[od]:
            g[d] = ST.gate_open(ic, d, P.dd)
        g = pd.Series(g)
        for y, x in g.groupby(g.index.year):
            rows.append({"region": r, "year": y, "gate open (share of decision dates)": x.mean(), "decision dates": len(x)})
    df = pd.DataFrame(rows).set_index(["region", "year"])
    _save(df, "t64b_gate_by_year", note=NOTE + " Safety gate (D73f): open when the trailing 36 realised rank ICs of the ensemble (targets closed before the decision date) have a positive mean and Newey-West t above 1. Closed until 36 ICs exist.")
    return df


# ============================================================================ 3. strategies and backtests
def build_strategy_set(S, FE, models, kinds, od, profile_list=PROFILE_NAMES, stale_rule=False):
    dd = S["dd"]
    od_dates = dd[od]
    out = {}
    gates = {}
    for r in REGIONS:
        P = E.Panel(S, FE, r, 3)
        ens = ensemble_of(models, r, kinds)
        ic = E.ic_series(P, ens, od).dropna()
        gates[r] = pd.Series({d: ST.gate_open(ic, d, dd) for d in od_dates})
    for r in REGIONS:
        P = E.Panel(S, FE, r, 3)
        ens = ensemble_of(models, r, kinds)
        D, X = build_region(S, r)
        quad = S["mac"]["quadrants"][r]
        cv = ST.ClockVerdicts(S, r)
        dd_idx = {d: i for i, d in zip(od, od_dates)}
        lab_real = D["lab"]        # D index = holding month = decision month + 1; the label at decision month k sits at index k + 1

        def pr(d):
            return {q: float(quad.loc[d, f"p_{q}"]) for q in QUADS}

        def off(d):
            return {q for q, v in cv.at(d).items() if v == "fails"}

        def stale(d):
            return bool(quad.loc[d, "growth_stale"]) or bool(quad.loc[d, "inflation_stale"])

        def clock(d):
            # D73d (corrected run, D85 only): in stale India months no Clock tilt (D20). The frozen run had no such rule.
            if stale_rule and stale(d):
                return {a: 0.0 for a in ST.ASSETS5}
            return ST.clock_score(pr(d), off(d))

        def ai_dict(d):
            i = dd_idx[d]
            row = ens[i]
            if not np.isfinite(row).any():
                return None
            return ST.ai_score(row, np.isfinite(row))

        def perfect(d):
            # D73g: the quadrant that prevails in holding month m+1 = the label computed at decision month m+1 (end of that month)
            m = d.to_period("M") + 2
            q = lab_real.get(m, "Neutral")
            p = {k: 1.0 if k == q else 0.0 for k in QUADS}
            return ST.clock_score(p, set())

        rng_base = 8000 + 100 * REGIONS.index(r)

        for profile in profile_list:
            pidx = PROFILE_NAMES.index(profile)
            s = {}
            s["Buy-and-hold"] = ST.weights_frame(S, r, profile, od_dates, lambda d: None)
            s["Clock rules"] = ST.weights_frame(S, r, profile, od_dates, clock)
            s["AI ranking, always on"] = ST.weights_frame(S, r, profile, od_dates, ai_dict)
            g = gates[r]
            s["AI ranking, with safety gate"] = ST.weights_frame(S, r, profile, od_dates,
                                                               lambda d: ai_dict(d) if g[d] else None)
            s["Perfect foresight (upper bound)"] = ST.weights_frame(S, r, profile, od_dates, perfect)
            # half foresight: perfect label in a random half of months, Clock rules in the other half; 100 draws averaged
            half_bt = []
            for k in range(100):
                rng = np.random.default_rng(rng_base + pidx * 0 + k)
                use_perfect = rng.random(len(od_dates)) < 0.5
                mp = dict(zip(od_dates, use_perfect))
                W_h = ST.weights_frame(S, r, profile, od_dates,
                                       lambda d: perfect(d) if mp[d] else clock(d))
                half_bt.append(ST.run_bt(S, r, W_h))
            ret = pd.concat([b["ret"] for b in half_bt], axis=1).mean(axis=1)
            cash = half_bt[0]["cash"]
            turn = pd.concat([b["turnover"] for b in half_bt], axis=1).mean(axis=1)
            gross = pd.concat([b["gross"] for b in half_bt], axis=1).mean(axis=1)
            s["Half foresight (upper bound)"] = pd.DataFrame({"ret": ret, "cash": cash, "turnover": turn, "gross": gross})
            # All Weather levered and unlevered
            for lev, name in [(True, "All Weather (Bridgewater-style)"), (False, "All Weather (Bridgewater-style), unlevered")]:
                Wa, log = ST.all_weather(S, r, profile, od_dates, levered=lev)
                s[name] = Wa
            out[(r, profile)] = {"P": P, "strategies": s, "gate": g, "clock_off": {d: off(d) for d in od_dates}}
            print(f"  strategies {r} {profile} built")
    return out, gates


def bt_all(S, r, profile, bundle, v2bt):
    res = {}
    for name, W in bundle["strategies"].items():
        if isinstance(W, pd.DataFrame) and "ret" in W.columns:
            res[name] = W
        else:
            res[name] = ST.run_bt(S, r, W)
    # frozen v2 strategies and benchmarks on the same window (D76: already Jan 2006 - Nov 2026)
    res["Buy-and-hold (frozen v2 S0)"] = v2bt[(r, profile, "S0")]
    res["Output-gap cycle rules (frozen v2 S1)"] = v2bt[(r, profile, "S1")]
    res["AI model (frozen v2 S2)"] = v2bt[(r, profile, "S2")]
    for b in ["60/40", "Diversified 60/20", "Permanent", "1/N", "Risk parity"]:
        res[f"Benchmark {b}"] = v2bt[(r, "Benchmark", b)]
    return res


# ============================================================================ 4. tables
def headline(S, results):
    rows = []
    for (r, p), res in results.items():
        g = ST.PROFILES[p][5]
        for name, bt in res.items():
            st = ST.full_stats(bt, p)
            rows.append({"region": r, "profile": p, "strategy": name, "months": len(bt), "CAGR %": st["CAGR %"], "Vol %": st["Vol %"],
                         "Sharpe": st["Sharpe"], "Max DD %": st["Max DD %"], "CE at profile gamma %": st["CE (profile gamma) %"],
                         "Turnover /yr": st["Turnover /yr"], "Loss-limit breach %": st["Loss-limit breach rate %"]})
    df = pd.DataFrame(rows).set_index(["region", "profile", "strategy"])
    _save(df, "t70_headline", note=NOTE + " All strategies on the one window. CE at the profile's gamma (D44). Loss-limit breach = share of months with a drawdown from the running peak worse than the profile's maximum drawdown.")
    return df


def bootstrap_table(results, S):
    rows = []
    for ri, r in enumerate(REGIONS):
        for pi, p in enumerate(PROFILE_NAMES):
            res = results[(r, p)]
            g = ST.PROFILES[p][5]
            seed = 7000 + 100 * ri + pi
            pairs = [("AI ranking, always on", "Buy-and-hold (frozen v2 S0)"), ("AI ranking, with safety gate", "Buy-and-hold (frozen v2 S0)"),
                     ("Clock rules", "Buy-and-hold (frozen v2 S0)"), ("Clock rules", "Output-gap cycle rules (frozen v2 S1)"),
                     ("AI ranking, with safety gate", "AI ranking, always on")]
            for a, b in pairs:
                d = boot_diff(res[a], res[b], g, 2000 if not QUICK else 200, seed)
                rows.append({"region": r, "profile": p, "comparison": f"{a} minus {b}", "Sharpe diff": d["Sharpe diff"],
                             "Sharpe 90% low": d["Sharpe 90% CI low"], "Sharpe 90% high": d["Sharpe 90% CI high"],
                             "CE diff (bp/yr)": d["CE diff (bp/yr)"], "CE 90% low": d["CE 90% CI low"], "CE 90% high": d["CE 90% CI high"],
                             "P(Sharpe diff <= 0)": d["P(Sharpe diff <= 0)"]})
    df = pd.DataFrame(rows).set_index(["region", "profile", "comparison"])
    _save(df, "t71_bootstrap", note=NOTE + " Stationary block bootstrap (mean block 12 months), same resampled months for both strategies. 90% intervals only (D73k asks for 95 and 99% as well; not computed in this run, so not reported).")
    return df


QUICK = "--quick" in sys.argv


def run(quick=False, stale_rule=False):
    global QUICK
    QUICK = quick
    SUFFIX["prefix"] = "t80_" if stale_rule else ""
    t0 = time.time()
    S = pickle.loads((C.OUT / "v2" / "cache" / "signals.pkl").read_bytes())
    FE = pickle.loads((CACHE / "features.pkl").read_bytes())
    v2 = pickle.loads((C.OUT / "v2" / "cache" / "v2_state.pkl").read_bytes())
    v2bt = v2["BT"]
    od = _od(S)
    print(f"[v3 engine] decision dates {len(od)}, first {S['dd'][od[0]].date()}, last {S['dd'][od[-1]].date()}")
    kinds = MODELS_A + MODELS_B                 # D72a: ensemble of the models built (Tier A ridge+GBM, Tier B RF+MLP)
    mcache = CACHE / "v3_models.pkl"
    if mcache.exists() and "--refit" not in sys.argv:
        models = pickle.loads(mcache.read_bytes())
        print(f"  models loaded from cache [{time.time() - t0:.0f}s]")
    else:
        models = fit_models(S, FE, od, kinds)
        CACHE.mkdir(parents=True, exist_ok=True)
        mcache.write_bytes(pickle.dumps(models))
        print(f"  models fitted and cached [{time.time() - t0:.0f}s]")
    # config and tuning log (t63)
    rows = []
    for (r, k), v in models.items():
        for lg in v["logs"]:
            rows.append({"date": str(lg["date"].date()), "region": r, "model": k, **{kk: vv for kk, vv in lg.items() if kk not in ("date", "region", "model")}})
    T63 = pd.DataFrame(rows)
    _save(T63, "t63_tuning_log", note=NOTE + " Inner walk-forward CV choice at every December refit (D72d); 'model not yet trained' when the core assets lack 36 rows.", floatfmt=".4f")
    gt = gate_table(S, FE, models, kinds, od)
    decision_power(S, FE, models, kinds, od)
    strat, gates = build_strategy_set(S, FE, models, kinds, od, stale_rule=stale_rule)
    print(f"  strategies built [{time.time() - t0:.0f}s]")
    results = {}
    for (r, p), bundle in strat.items():
        results[(r, p)] = bt_all(S, r, p, bundle, v2bt)
    tag = "stale" if stale_rule else "frozen"
    CACHE.mkdir(parents=True, exist_ok=True)
    keep = {(r, p): {k: v[["ret", "cash", "turnover", "gross"]] for k, v in res.items()} for (r, p), res in results.items()}
    (CACHE / f"bt_{tag}.pkl").write_bytes(pickle.dumps(keep))
    T70 = headline(S, results)
    T71 = bootstrap_table(results, S)
    print(f"  headline and bootstrap written [{time.time() - t0:.0f}s]")
    gates_s = {r: gates[r] for r in REGIONS}
    decision_log(S, FE, models, kinds, od, gates_s)
    names = ["Clock rules", "AI ranking, always on", "AI ranking, with safety gate", "Perfect foresight (upper bound)",
             "Half foresight (upper bound)", "All Weather (Bridgewater-style)", "All Weather (Bridgewater-style), unlevered"]
    T73 = deflated_sharpe_table(results, names)
    print(f"  Deflated Sharpe written [{time.time() - t0:.0f}s]")
    T72 = placebo(S, FE, models, od, n_runs=10 if quick else 100) if not stale_rule else None
    print(f"[v3 engine] done in {time.time() - t0:.0f}s")
    return {"S": S, "FE": FE, "models": models, "strat": strat, "results": results, "gates": gates, "t63": T63, "t70": T70,
            "t71": T71, "t72": T72, "t73": T73}




# ============================================================================ 5. placebo (D73l)
def placebo(S, FE, models, od, n_runs=100):
    """Targets shuffled across assets within each date; configurations frozen at the real run's choices; the placebo ensemble
    (ridge + GBM) is scored against the real realised targets. Statistic: mean rank IC across runs; must be near zero."""
    kinds = ["ridge", "gbm"]
    jobs = []
    for ri, r in enumerate(REGIONS):
        for run in range(n_runs):
            frozen = {k: {D: m["cfg"] for D, m in models[(r, k)]["models"].items()} for k in kinds}
            for mi, k in enumerate(kinds):
                jobs.append(delayed(_placebo_job)(S, FE, r, k, ri, mi, od, frozen[k], 9000 + run + 1000 * ri))
    res = Parallel(n_jobs=6, backend="loky")(jobs)
    rows = []
    idx = 0
    for ri, r in enumerate(REGIONS):
        P = E.Panel(S, FE, r, 3)
        for run in range(n_runs):
            sc = {}
            for k in kinds:
                sc[k] = res[idx][1]
                idx += 1
            ens = E.ensemble([sc["ridge"], sc["gbm"]])
            rows.append({"region": r, "run": run, "placebo mean rank IC": E.ic_series(P, ens, od).mean()})
    df = pd.DataFrame(rows)
    summ = df.groupby("region")["placebo mean rank IC"].agg(["mean", "std", "min", "max", "count"])
    real = {}
    for r in REGIONS:
        P = E.Panel(S, FE, r, 3)
        ens = ensemble_of(models, r, ["ridge", "gbm"])
        real[r] = E.ic_series(P, ens, od).mean()
    summ["real ridge+GBM mean rank IC"] = pd.Series(real)
    pct = {r: 100 * (df[df.region == r]["placebo mean rank IC"] < real[r]).mean() for r in REGIONS}
    summ["real IC percentile in placebo"] = pd.Series(pct)
    summ["within +-0.02 of zero"] = summ["mean"].abs() <= 0.02
    _save(summ, "t72_placebo", note=NOTE + f" Placebo (D73l): {n_runs} runs per region, targets shuffled within date, configurations frozen at the real run's choices; ridge + GBM ensemble; statistic = mean rank IC against the real targets.", floatfmt=".4f")
    df.to_csv(TAB / "t72_placebo_runs.csv", index=False)
    return summ


def _placebo_job(S_, FE_, r, k, ri, mi, od, frozen, shuffle_seed):
    P = E.Panel(S_, FE_, r, 3)
    sc, *_ = E.walk_forward(P, k, ri, mi, od, frozen_cfg=frozen, shuffle_seed=shuffle_seed)
    return (r, k), sc


# ============================================================================ 6. Deflated Sharpe (D73m)
V2_TRIALS = 469                                             # t39_deflated_sharpe, v2 trial count


def deflated_sharpe_table(results, v3_variant_names):
    from .guardrails import deflated_sharpe
    v2 = pd.read_csv(C.OUT / "v2" / "tables" / "trials_log_v2.csv")
    v2_sr = v2["SR monthly"].values
    v3_rows = []
    for (r, p), res in results.items():
        for name in v3_variant_names:
            if name in res:
                bt = res[name]
                ex = (bt["ret"] - bt["cash"]).values
                v3_rows.append({"variant": f"v3 | {r} | {p} | {name}", "SR monthly": ex.mean() / ex.std(ddof=1)})
    v3 = pd.DataFrame(v3_rows)
    v3.to_csv(TAB / "trials_log_v3.csv", index=False)
    N = V2_TRIALS + len(v3)
    sr_var = np.var(np.concatenate([v2_sr, v3["SR monthly"].values]), ddof=1)
    rows = []
    for (r, p), res in results.items():
        for name in v3_variant_names + ["Buy-and-hold (frozen v2 S0)"]:
            if name not in res:
                continue
            bt = res[name]
            ex = (bt["ret"] - bt["cash"]).values
            dsr = deflated_sharpe(ex, N, sr_var)[0]
            rows.append({"region": r, "profile": p, "strategy": name, "Sharpe (monthly)": ex.mean() / ex.std(ddof=1),
                         "trial count N": N, "Deflated Sharpe probability": dsr, "|DSR| < 0.95 flag": dsr < 0.95})
    df = pd.DataFrame(rows).set_index(["region", "profile", "strategy"])
    _save(df, "t73_deflated_sharpe", note=NOTE + f" Deflated Sharpe (Bailey & Lopez de Prado 2014) with N = {N} trials: the 469 v2 trials (t39) plus the {len(v3)} v3 variants in trials_log_v3.csv. Placebo runs are not counted. Variance of the trial Sharpe ratios taken over all of them.")
    return df


# ============================================================================ 7. decision log (CP6 section 4)
def _study_of(name):
    from .v3_features import ASSET_FEATURES, DATE_FEATURES
    base = name.split(" x ")[0]
    if base in DATE_FEATURES:
        return DATE_FEATURES[base][1]
    if base in ASSET_FEATURES:
        return ASSET_FEATURES[base][1]
    return "asset dummy" if base.startswith("dummy") else "interaction"


def decision_log(S, FE, models, kinds, od, gates):
    """One row per region and decision date: predicted ranking (ensemble), the top-3 drivers of the top-ranked asset from the
    ridge model of the December refit in force (coefficient x standardised feature), gate state and the realised outcome."""
    from .v3_engine import ASSET_COLS, DATE_COLS
    dd = S["dd"]
    rows = []
    for r in REGIONS:
        P = E.Panel(S, FE, r, 3)
        ridge = models[(r, "ridge")]["models"]
        decs = sorted(ridge.keys())
        ens = ensemble_of(models, r, kinds)
        keep = [DATE_COLS[j] for j in P.keep_d]
        names = keep + ASSET_COLS + [f"dummy {a}" for a in ASSETS5] + \
            [f"{keep[j // 5]} x {ASSETS5[j % 5]}" for j in range(len(keep) * 5)]
        for i in od:
            prev = [D_ for D_ in decs if D_ <= i]
            if not prev:
                continue
            m = ridge[prev[-1]]
            elig = [a for a in range(5) if np.isfinite(ens[i][a])]
            order = sorted(elig, key=lambda a: -ens[i][a])
            rank = " > ".join(ASSETS5[a] for a in order)
            drivers = ""
            if order:
                a = order[0]
                X, _ = E.design(P, [i], [a], "ridge", m["f"].fit)
                c = m["f"].models[0].coef_ * X[0]
                top = np.argsort(-np.abs(c))[:3]
                drivers = "; ".join(f"{names[j]} [{_study_of(names[j])}] {c[j]:+.2f}" for j in top)
            rows.append({"date": dd[i].date(), "region": r, "predicted ranking": rank,
                         "top-3 drivers (top-ranked asset)": drivers, "decision refit": str(prev[-1] and dd[prev[-1]].date()),
                         "model config (ridge)": str(m["cfg"]),
                         "gate open": bool(gates[r].get(dd[i], False))})
    df = pd.DataFrame(rows)
    df.to_csv(TAB / "t65_decision_log.csv", index=False)
    print(f"  wrote t65_decision_log {df.shape}")
    return df


if __name__ == "__main__":
    run(quick="--quick" in sys.argv, stale_rule="--stale-rule" in sys.argv)
