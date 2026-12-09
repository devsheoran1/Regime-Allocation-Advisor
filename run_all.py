"""Reproduce every table and figure of the paper from the data snapshot.

    python run_all.py              # CP2/CP2b study (src/study.py), about 10 minutes on a laptop
    python run_all.py --quick      # fewer bootstrap / Monte Carlo draws, for a fast end-to-end check
    python run_all.py --with-cp0   # also re-run the original CP0 study (tables t1-t8, figures f1-f6)
    python run_all.py --rebuild-baseline   # recompute outputs/baseline_v1/returns_daily.csv from CP0 code
    python run_all.py --dashboard  # Part B: rebuild docs/data from the frozen v2.1 outputs (no model runs)
    python run_all.py --v2         # v2 only: regional home investors, human vs AI (outputs/v2); add --quick for 200 draws
    python run_all.py --v3         # v3 only (outputs/v3); add --quick for 200 draws
    python run_all.py --v3-engine  # v3 AI engine and strategies (needs --v3 first); --quick: 200 draws, 10 placebo runs
    python -m tests.test_no_lookahead      # look-ahead unit test (perturbs all data after a date)

Inputs : data/prices_daily.csv (created by 01_download_data.py)
Outputs: outputs/tables/*.csv|.md, outputs/figures/*.png, outputs/results.json
"""
import json
import sys
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance

from src import config as C
from src.data import load_prices, build_panel, month_ends
from src.features import market_state, vol_panel, future_vol
from src.regimes import walk_forward_regimes, bic_table, refit_dates
from src.volmodels import walk_forward_vol, GBM_X
from src.portfolio import target_weights, backtest
from src import evaluation as E
from src.lstm import LSTMForecaster, HAVE_TORCH

warnings.filterwarnings("ignore")
QUICK = "--quick" in sys.argv
NAVY, TEAL, GREY, RED, GOLD = "#1f3a5f", "#2a9d8f", "#9aa5b1", "#c0392b", "#d4a017"
plt.rcParams.update({"figure.dpi": 130, "axes.grid": True, "grid.alpha": .3,
                     "axes.spines.top": False, "axes.spines.right": False, "font.size": 9})


def save(df, name, fmt="{:.2f}"):
    C.TAB.mkdir(parents=True, exist_ok=True)
    df.to_csv(C.TAB / f"{name}.csv")
    (C.TAB / f"{name}.md").write_text(df.to_markdown(floatfmt=".2f"))
    print(f"\n== {name}\n{df.round(3).to_string()}")


def run_universe(px, assets, label, results, full=True):
    rets, rf, state = build_panel(px, assets)
    days = rets.index
    first_oos = days[0] + pd.DateOffset(years=C.MIN_TRAIN_YEARS)
    first_oos = days[days >= pd.Timestamp(first_oos.year + 1, 1, 1)][0]
    rebal = [d for d in month_ends(days) if d >= first_oos and d < days[-C.EXEC_LAG - 1]]
    print(f"[{label}] data {days[0].date()} to {days[-1].date()}, out-of-sample from {first_oos.date()}, "
          f"{len(rebal)} rebalances")

    # 1. regimes
    inputs = market_state(rets, state)
    prob, hist, reg_log = walk_forward_regimes(inputs, first_oos)
    refits = refit_dates(inputs.dropna().index, first_oos)

    # 2. volatility forecasts
    panel = vol_panel(rets, state)
    lstm = LSTMForecaster(rets, state) if HAVE_TORCH else None
    if lstm is None:
        print("PyTorch not installed: the LSTM forecaster is skipped")
    vols, tuning, imp = walk_forward_vol(panel, days, rebal, first_oos, hist, lstm)

    # 3. portfolios
    strategies = {
        "60/40": "60/40",
        "1/N": "1/N",
        "Risk parity (no target)": ("EWMA", "static", False),
        "VT: EWMA": ("EWMA", "static", True),
        "VT: HAR": ("HAR", "static", True),
        "VT: GBM": ("GBM", "static", True),
        **({"VT: LSTM": ("LSTM", "static", True)} if HAVE_TORCH else {}),
        "VT: EWMA + regimes": ("EWMA", "regime", True),
        "VT: GBM + regimes": ("GBM", "regime", True),
    }
    W, R, T, G = {}, {}, {}, {}
    for name, m in strategies.items():
        W[name] = target_weights(rets, rebal, vols, m, prob, hist, refits)
        R[name], T[name], G[name] = backtest(rets, rf, W[name])
    start = max(r.index[0] for r in R.values())
    R = {k: v.loc[start:] for k, v in R.items()}
    rf_ = rf.loc[start:]
    out = dict(rets=rets, rf=rf, rf_=rf_, prob=prob, vols=vols, W=W, R=R, T=T, G=G,
               reg_log=reg_log, tuning=tuning, imp=imp, inputs=inputs, first_oos=first_oos,
               strategies=strategies, rebal=rebal, hist=hist, refits=refits)
    return out


def cp0_main():
    """The original CP0 study (kept unchanged; its 'VT: GBM + regimes' is baseline_v1)."""
    px = load_prices()
    results = {}
    core = run_universe(px, C.CORE, "core", results)
    rets, rf_, R, T, G = core["rets"], core["rf_"], core["R"], core["T"], core["G"]
    MAIN, BASE = "VT: GBM + regimes", "VT: EWMA"

    # ---------- Table 1: data
    t1 = pd.DataFrame({"Asset class": [C.NAMES[a] for a in C.CORE],
                       "First date": [px[a].first_valid_index().date() for a in C.CORE],
                       "Ann. return %": 100 * ((1 + rets).prod() ** (252 / len(rets)) - 1).values,
                       "Ann. vol %": 100 * (rets.std() * np.sqrt(252)).values},
                      index=C.CORE)
    save(t1, "t1_data")

    # ---------- Table 2: regimes
    save(bic_table(core["inputs"], core["first_oos"]).set_index("components"), "t2a_regime_bic")
    save(core["reg_log"].set_index("refit"), "t2b_regime_refits")
    p = core["prob"].loc[rf_.index[0]:]
    turb = p > 0.5
    reg_stats = pd.DataFrame({
        "Share of days %": [100 * (~turb).mean(), 100 * turb.mean()],
        "US equity ann. return %": [100 * rets[C.EQUITY].loc[p.index][~turb].mean() * 252,
                                    100 * rets[C.EQUITY].loc[p.index][turb].mean() * 252],
        "US equity ann. vol %": [100 * rets[C.EQUITY].loc[p.index][~turb].std() * np.sqrt(252),
                                 100 * rets[C.EQUITY].loc[p.index][turb].std() * np.sqrt(252)],
        "Avg corr equity-Treasury": [rets[[C.EQUITY, "VUSTX"]].loc[p.index][~turb].corr().iloc[0, 1],
                                     rets[[C.EQUITY, "VUSTX"]].loc[p.index][turb].corr().iloc[0, 1]],
    }, index=["Calm (p<0.5)", "Turbulent (p>0.5)"])
    save(reg_stats, "t2c_regime_outofsample")

    # ---------- Table 3: volatility forecast accuracy
    vols = core["vols"]
    fut = pd.concat({a: future_vol(rets[a]) for a in rets.columns}, axis=1).stack()
    fut.index.names = ["date", "asset"]
    v = vols.join(fut.rename("real"), how="inner").dropna()
    MODELS = ["EWMA", "HAR", "GBM"] + (["LSTM"] if "LSTM" in vols else [])
    acc = {}
    for m in MODELS:
        acc[m] = {"RMSE log vol": np.sqrt(np.mean((np.log(v[m]) - np.log(v["real"])) ** 2)),
                  "QLIKE": E.qlike(v["real"], v[m]).mean(),
                  "Bias (forecast - real), vol pts": 100 * (v[m] - v["real"]).mean(),
                  "R2 log vol": 1 - np.sum((np.log(v[m]) - np.log(v["real"])) ** 2)
                  / np.sum((np.log(v["real"]) - np.log(v["real"]).mean()) ** 2)}
    acc = pd.DataFrame(acc).T
    ql = {m: E.qlike(v["real"], v[m]).groupby(level="date").mean() for m in MODELS}
    dm = []
    pairs = [("EWMA", "HAR"), ("HAR", "GBM"), ("EWMA", "GBM")]
    if "LSTM" in MODELS:
        pairs += [("HAR", "LSTM"), ("LSTM", "GBM")]
    for a_, b_ in pairs:
        s, pv = E.diebold_mariano(ql[a_], ql[b_])
        dm.append({"comparison": f"{b_} vs {a_}", "DM stat (+ = 2nd better)": s, "p-value": pv})
    save(acc, "t3a_vol_accuracy")
    save(pd.DataFrame(dm).set_index("comparison"), "t3b_diebold_mariano")
    per_asset = pd.DataFrame({m: E.qlike(v["real"], v[m]).groupby(level="asset").mean()
                              for m in MODELS})
    per_asset.index = [C.NAMES[a] for a in per_asset.index]
    save(per_asset, "t3c_qlike_by_asset")
    save(core["tuning"].set_index("refit"), "t3d_gbm_tuning")

    # ---------- Table 4: portfolio performance
    perf = pd.DataFrame({k: E.perf(R[k], rf_, T[k], G[k]) for k in R}).T
    save(perf, "t4_performance")

    # ---------- Table 5: significance
    nb = 300 if QUICK else 2000
    sig = []
    for other in ["60/40", "Risk parity (no target)", BASE, "VT: GBM"]:
        d, ci, pv = E.sharpe_diff_bootstrap(R[MAIN], R[other], rf_, n_boot=nb)
        sig.append({"vs": other, "Sharpe diff": d, "CI low": ci[0], "CI high": ci[1], "p (one-sided)": pv})
    d, ci, pv = E.sharpe_diff_bootstrap(R["VT: EWMA"], R["60/40"], rf_, n_boot=nb)
    sig.append({"vs": "VT: EWMA vs 60/40", "Sharpe diff": d, "CI low": ci[0], "CI high": ci[1], "p (one-sided)": pv})
    save(pd.DataFrame(sig).set_index("vs"), "t5_sharpe_significance")

    # ---------- Table 5b: economic value (Fleming, Kirby & Ostdiek 2001)
    # Fee (bp a year) a mean-variance investor with risk aversion gamma would pay to switch
    # from a benchmark to the strategy: the gap in certainty-equivalent excess return.
    def ce(r, gamma):
        ex = r - rf_.reindex(r.index)
        return 252 * ex.mean() - gamma / 2 * 252 * ex.var()
    ev = {}
    for k in R:
        row = {}
        for gamma in (3, 6, 10):
            for bmk in ("60/40", BASE):
                row[f"fee vs {bmk}, gamma={gamma} (bp/yr)"] = 1e4 * (ce(R[k], gamma) - ce(R[bmk], gamma))
        row["EUR k per year on EUR 100M vs 60/40 (gamma=6)"] = 100e6 * (ce(R[k], 6) - ce(R["60/40"], 6)) / 1e3
        ev[k] = row
    save(pd.DataFrame(ev).T, "t5b_economic_value")

    # ---------- Table 6: sub-periods and tail months
    save(E.period_table(R, rf_), "t6a_subperiods")
    m = {k: E.monthly(r) for k, r in R.items()}
    bench = m["60/40"]
    worst = bench <= bench.quantile(0.10)
    tail = pd.DataFrame({k: {"Avg in worst 10% of 60/40 months %": 100 * v_[worst].mean(),
                             "Avg in other months %": 100 * v_[~worst].mean()} for k, v_ in m.items()}).T
    save(tail, "t6b_tail_months")
    # regime-conditional
    rc = {}
    pp = core["prob"].reindex(rf_.index)
    for k, r in R.items():
        rc[k] = {"Sharpe calm": E.perf(r[pp <= .5], rf_[pp <= .5])["Sharpe"],
                 "Sharpe turbulent": E.perf(r[pp > .5], rf_[pp > .5])["Sharpe"]}
    save(pd.DataFrame(rc).T, "t6c_by_regime")

    # ---------- Table 7: robustness
    rob = {}
    rets_c, rf_c = core["rets"], core["rf"]
    for bps in [0, 10, 25, 50]:
        for k in ["60/40", BASE, MAIN]:
            r, _, _ = backtest(rets_c, rf_c, core["W"][k], cost_bps=bps)
            rob.setdefault(f"cost {bps}bp", {})[k] = E.perf(r.loc[rf_.index[0]:], rf_)["Sharpe"]
    for lag in [2]:
        for k in ["60/40", BASE, MAIN]:
            r, _, _ = backtest(rets_c, rf_c, core["W"][k], lag=lag)
            rob.setdefault("execution lag 2 days", {})[k] = E.perf(r.loc[rf_.index[0]:], rf_)["Sharpe"]
    for tv in [0.08, 0.12]:
        for k in [BASE, MAIN]:
            Wk = target_weights(rets_c, core["rebal"], core["vols"], core["strategies"][k], core["prob"],
                                core["hist"], core["refits"], target=tv)
            r, _, _ = backtest(rets_c, rf_c, Wk)
            rob.setdefault(f"target vol {int(tv*100)}%", {})[k] = E.perf(r.loc[rf_.index[0]:], rf_)["Sharpe"]
    for k in [BASE, MAIN]:
        Wk = target_weights(rets_c, core["rebal"], core["vols"], core["strategies"][k], core["prob"],
                            core["hist"], core["refits"], max_gross=1.0)
        r, _, _ = backtest(rets_c, rf_c, Wk)
        rob.setdefault("no leverage (gross <= 1)", {})[k] = E.perf(r.loc[rf_.index[0]:], rf_)["Sharpe"]
    # stress: equity-like assets earn 2 pp a year less (the "lower returns" world)
    stress = rets_c.copy()
    for a in ["VFINX", "VGTSX", "VEIEX", "VGSIX"]:
        stress[a] = stress[a] - 0.02 / 252
    for k in ["60/40", "1/N", BASE, MAIN]:
        r, _, _ = backtest(stress, rf_c, core["W"][k])
        rob.setdefault("stress: equities -2pp/yr", {})[k] = E.perf(r.loc[rf_.index[0]:], rf_)["Sharpe"]
    # break-even cost: cost at which MAIN Sharpe falls to the 60/40 Sharpe
    s6040 = E.perf(R["60/40"], rf_)["Sharpe"]
    lo, hi = 0, 1000
    for _ in range(18):
        mid = (lo + hi) / 2
        r, _, _ = backtest(rets_c, rf_c, core["W"][MAIN], cost_bps=mid)
        if E.perf(r.loc[rf_.index[0]:], rf_)["Sharpe"] > s6040:
            lo = mid
        else:
            hi = mid
    rob_df = pd.DataFrame(rob)
    save(rob_df, "t7a_robustness_sharpe")
    save(pd.DataFrame({"break-even cost vs 60/40 (bp per unit turnover)": [lo]}, index=[MAIN]), "t7b_breakeven")

    # ETF universe (shorter history) as an out-of-universe check
    try:
        # same code, ETF prices relabelled with the core names (SPY plays VFINX, etc.)
        px_etf = px.drop(columns=C.CORE).rename(columns={v: k for k, v in C.ETF_MAP.items()})
        etf = run_universe(px_etf, C.CORE, "ETF", results)
        Re = etf["R"]
        etf_tab = pd.DataFrame({k: E.perf(Re[k], etf["rf_"], etf["T"][k], etf["G"][k]) for k in Re}).T
        save(etf_tab, "t7c_etf_universe")
    except Exception as ex:   # the ETF data may be missing for some tickers
        print("ETF universe skipped:", ex)

    # ---------- Figures
    C.FIG.mkdir(parents=True, exist_ok=True)
    show = ["60/40", "1/N", "Risk parity (no target)", BASE, MAIN]
    cols = [GREY, GOLD, TEAL, NAVY, RED]
    fig, ax = plt.subplots(2, 1, figsize=(9, 6.2), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    for k, c in zip(show, cols):
        ax[0].plot((1 + R[k]).cumprod(), label=k, color=c, lw=1.6 if k == MAIN else 1)
        ax[1].plot(100 * E.drawdown(R[k]), color=c, lw=1.6 if k == MAIN else 1)
    ax[0].set_yscale("log"); ax[0].set_title("Growth of 1 (net of costs, log scale)"); ax[0].legend(fontsize=7)
    ax[1].set_title("Drawdown (%)")
    fig.tight_layout(); fig.savefig(C.FIG / "f1_growth_drawdown.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 3))
    pr = core["prob"].loc[rf_.index[0]:]
    ax.fill_between(pr.index, 0, pr.values, color=RED, alpha=.35, lw=0, label="P(turbulent)")
    ax2 = ax.twinx(); ax2.plot(px["^VIX"].reindex(pr.index), color=NAVY, lw=.7, label="VIX")
    ax.set_ylim(0, 1); ax.set_title("Real-time probability of the turbulent regime and the VIX")
    ax2.grid(False); fig.tight_layout(); fig.savefig(C.FIG / "f2_regimes.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 3))
    for k, c in zip(["60/40", BASE, MAIN], [GREY, NAVY, RED]):
        ax.plot(100 * R[k].rolling(63).std() * np.sqrt(252), color=c, lw=1, label=k)
    ax.axhline(100 * C.TARGET_VOL, color="k", ls="--", lw=.8, label="target 10%")
    ax.set_title("Realised volatility, rolling 3 months (%)"); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(C.FIG / "f3_realised_vol.png"); plt.close(fig)

    Wm = core["W"][MAIN].copy(); Wm.columns = [C.NAMES[a] for a in Wm.columns]
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.stackplot(Wm.index, Wm.clip(lower=0).T.values, labels=Wm.columns, alpha=.85)
    ax.set_title(f"Weights of '{MAIN}' (sum above 1 = leverage)"); ax.legend(fontsize=6, ncol=5, loc="upper left")
    fig.tight_layout(); fig.savefig(C.FIG / "f4_weights.png"); plt.close(fig)

    gbm, Xi, yi = core["imp"]
    pi = permutation_importance(gbm, Xi, yi, n_repeats=3 if QUICK else 5, random_state=C.SEED,
                                scoring="neg_mean_squared_error")
    imp = pd.Series(pi.importances_mean, index=GBM_X).sort_values()
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.barh(imp.index, imp.values, color=TEAL); ax.set_title("GBM: permutation importance (last refit)")
    fig.tight_layout(); fig.savefig(C.FIG / "f5_importance.png"); plt.close(fig)
    save(imp.to_frame("increase in MSE"), "t8_importance")

    a = C.EQUITY
    vv = v.xs(a, level="asset")
    fig, ax = plt.subplots(figsize=(9, 3))
    ax.plot(100 * vv["real"], color=GREY, lw=1.6, label="realised next month")
    for mname, c in [("EWMA", NAVY), ("HAR", GOLD), ("GBM", RED), ("LSTM", TEAL)]:
        if mname not in vv:
            continue
        ax.plot(100 * vv[mname], color=c, lw=.9, label=mname)
    ax.set_title("US equity: one-month volatility forecasts vs outcome (%)"); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(C.FIG / "f6_vol_forecasts.png"); plt.close(fig)

    summary = {"period": [str(rf_.index[0].date()), str(rf_.index[-1].date())],
               "performance": perf.round(3).to_dict(orient="index"),
               "vol_accuracy": acc.round(4).to_dict(orient="index")}
    (C.OUT / "results.json").write_text(json.dumps(summary, indent=2, default=str))
    print("\nDone. Tables in outputs/tables, figures in outputs/figures.")


def main():
    if "--dashboard" in sys.argv:           # Part B: copy frozen v2.1 outputs into docs/data (no model runs)
        import runpy
        runpy.run_path(str(C.ROOT / "docs" / "build_data.py"), run_name="__main__")
        return
    if "--with-cp0" in sys.argv:
        cp0_main()
    if "--rebuild-baseline" in sys.argv:
        from src.baseline import baseline_returns
        baseline_returns(rebuild=True)
    if "--v3-engine" in sys.argv:           # v3 AI engine, strategies, decision power, placebo (outputs/v3; needs the v3 features cache)
        from src import v3_study
        v3_study.run(quick=QUICK)
        return
    if "--v3" in sys.argv:                  # v3 only (post-v2 study, DECISIONS D67-D79; outputs/v3), reads the frozen v2 cache
        from src import v3_cards, v3_features, v3_quadrants, v3_tests
        v3_quadrants.run(quick=QUICK)
        v3_features.run()
        v3_tests.run(quick=QUICK)
        v3_cards.run()
        return
    from src import study, v2_study
    if "--v2" in sys.argv:                  # v2 only (regional, human vs AI; DECISIONS D35-D48)
        v2_study.run(quick=QUICK)
        return
    study.run(quick=QUICK)
    if not QUICK:                           # a full run also rebuilds v2 (outputs/v2)
        v2_study.run(quick=False)


if __name__ == "__main__":
    main()
