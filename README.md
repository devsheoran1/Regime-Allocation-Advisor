# Regime-Aware Volatility Targeting for Multi-Asset Portfolios

AI for Finance capstone (Type A), IE Business School, Prof. Josep Gisbert. Author: Dev Sheoran.

**Question.** Can machine-learning volatility forecasts and a market-regime model improve a
volatility-targeted, risk-parity portfolio of nine asset classes, net of costs, against
60/40, 1/N, plain risk parity and RiskMetrics (EWMA) volatility targeting?

## Reproduce everything

```bash
pip install -r requirements.txt
python 01_download_data.py      # once, needs internet: writes data/prices_daily.csv
python run_all.py               # about 5-10 minutes on a laptop, fully offline
```

Checkpoint 1 data upgrades and audit (needs `FRED_API_KEY` in `.env`; see DECISIONS.md):

```bash
python 04_download_cp1.py       # NSE, ALFRED, AQR, Nareit, Eurostat, ECB, OECD, MSCI, Bundesbank, Cboe, Fed surveys...
python 05_audit.py              # writes outputs/tables/t0_data_audit.md (spec 2c) and t0a..t0l CSVs
```

CP2/CP2b study (regime-aware multi-asset allocation for US, Europe and India; see `../CAPSTONE_SPEC.md`):

```bash
python run_all.py --quick       # end-to-end check (~6 min cold: Chronos-Bolt forecasts are cached afterwards)
python run_all.py               # full run (more bootstrap and Monte Carlo draws)
python -m tests.test_no_lookahead   # perturbs every input after 15 Jun 2016; nothing dated before may move
```

`run_all.py --with-cp0` also re-runs the original CP0 study (tables t1-t8, figures f1-f6).
`run_all.py --quick` uses fewer bootstrap draws for a fast check. Every table and figure
in the paper is written to `outputs/tables` and `outputs/figures`. Check the data snapshot
against `data/SHA256.txt`: Yahoo Finance revises history, so a new download can differ slightly.

## Structure

| Path | What it does |
| --- | --- |
| `01_download_data.py` | Downloads the daily price snapshot (Yahoo Finance via yfinance) |
| `run_all.py` | Runs the whole study and writes every table and figure |
| `src/config.py` | Every setting: universe, horizon, embargo, target vol, costs, lags |
| `src/data.py` | Returns, risk-free rate, state variables; no backfilling |
| `src/features.py` | HAR-type features and the 21-day-ahead volatility target |
| `src/regimes.py` | Walk-forward two-component Gaussian mixture (calm vs turbulent) |
| `src/lstm.py` | LSTM volatility forecaster (PyTorch, optional) |
| `src/volmodels.py` | EWMA, HAR, gradient-boosting and LSTM forecasts, walk-forward with embargo and inner tuning |
| `src/portfolio.py` | Equal-risk-contribution weights, vol targeting, regime correlations, daily backtest |
| `src/evaluation.py` | Performance metrics, QLIKE, Diebold-Mariano, block-bootstrap Sharpe tests |
| `02_download_extension.py`, `03_download_more.py` | Extension downloads (Europe, India, FX, macro, factors; more assets, ISM, forecasts, Chronos weights) into `data/extension/` and `data/more/` |
| `08_download_macro.py` | Public series for the dashboard macro table into `data/macro_snapshot/` (display only) |
| `04_download_cp1.py` | Checkpoint 1 downloads; one folder per provider under `data/`, each with `SHA256.txt` and `download_log.txt` |
| `05_audit.py` | Data audit (coverage, gaps, stale prices, outliers, cross-source reconciliation, price vs total return) |
| `src/sources.py` | Parsers for every raw file (read-only) |
| `src/audit.py` | The audit checks |
| `data/processed/` | Derived tables rebuilt by code: `macro_catalog.csv` (publication lags), `weo_forecasts.csv` |
| `src/bundle.py` | CP2 raw-data bundle (daily, monthly, point-in-time macro, ALFRED vintages) and the look-ahead perturbation |
| `src/universe.py` | Buckets and sub-assets (D24), monthly holding returns, weekly risk proxies (D18), decision dates (D25) |
| `src/macro.py` | First-release US macro, growth x inflation surprise quadrants with probabilities, survey rule (D19, D20, D27) |
| `src/signals.py` | Technical signals per bucket; filtered GMM regimes per region and their twins (D28) |
| `src/models.py` | P(bucket beats cash): twins, logistic, GBM; vol: EWMA, HAR, GBM, Chronos-Bolt; the ML gate (D22, D29, D30) |
| `src/engine.py` | Investor profiles, VT on the risky sleeve, high-VIX rule, ablation ladders, benchmarks, monthly backtest (D31, D32) |
| `src/lab.py` | Allocation Lab grid (53,130 mixes), bootstrap tools, Monte Carlo helpers |
| `src/guardrails.py` | Research guardrails (spec 8) and the Deflated Sharpe ratio |
| `src/study.py` | Runs CP2/CP2b and writes tables t10-t19, figures f10-f20, `outputs/dashboard/*.json` |
| `src/figures.py`, `src/dashboard.py` | Paper figures; dashboard data |
| `src/baseline.py` | Monthly returns of the original strategy (baseline_v1), cached in `outputs/baseline_v1/returns_daily.csv` |
| `tests/test_no_lookahead.py` | Look-ahead unit test for every feature, model and weight |
| `outputs/baseline_v1/` | Original results (untouched code and data, commit `6fc36e9`), kept for comparison |

## Paper table and figure map

| Paper item | Output file |
| --- | --- |
| Table 1 Data | `t1_data` |
| Table 2 Regimes | `t2a_regime_bic`, `t2b_regime_refits`, `t2c_regime_outofsample` |
| Table 3 Volatility forecasts | `t3a_vol_accuracy`, `t3b_diebold_mariano`, `t3c_qlike_by_asset`, `t3d_gbm_tuning` |
| Table 4 Portfolio performance | `t4_performance` |
| Table 5 Significance | `t5_sharpe_significance`, `t5b_economic_value` |
| Table 6 Sub-periods, tails, regimes | `t6a_subperiods`, `t6b_tail_months`, `t6c_by_regime` |
| Table 7 Robustness | `t7a_robustness_sharpe`, `t7b_breakeven`, `t7c_etf_universe` |
| Figures 1-6 | `outputs/figures/f1_...png` to `f6_...png` |
| CP2: quadrants, regimes | `t10a_quadrants`, `t10b_quadrant_excess_returns`, `t11a_regime_signals`, `t11b_regime_vs_nber`, `t11c_gmm_refits` |
| CP2: probabilities | `t12a_probability_accuracy`, `t12b_brier_by_bucket`, `t12c_probability_gate`, `t12d_reliability` |
| CP2: volatility | `t13a_vol_accuracy_weekly`, `t13b_vol_diebold_mariano`, `t13c_vol_gate`, `t13d_vol_accuracy_daily_nonsmoothed`, `t13e_chronos_clean_window`, `t13f_vol_qlike_by_series` |
| CP2: ML gate | `t14_ml_gate_summary` |
| CP2b: portfolios | `t15a_headline`, `t15b_ablation_ladder`, `t15c_sharpe_bootstrap`, `t15d_all_strategies`, `t15e_vt_scaling_factor` |
| CP2b: robustness | `t16a_robustness`, `t16b_subperiod_total_returns` |
| CP2b: Allocation Lab | `t17a`-`t17h` |
| CP2b: Monte Carlo | `t18a_monte_carlo`, `t18b_mc_calibration` |
| CP2b: guardrails, DSR | `t19a_guardrail_fire_table`, `t19b_guardrails_monthly`, `t19c_deflated_sharpe`, `t19d_does_our_data_agree`, `trials_log` |
| Figures 10-20 | `outputs/figures/f10_...png` to `f20_...png` |
| Annex: data audit | `t0_data_audit.md` (+ `t0a`...`t0l` CSVs) |

## v2: regional home investors, human vs AI (DECISIONS D35-D50)

Question: can AI identify market regimes from each region's own data and allocate better than a human
analyst following Lumholdt's four phases, for US, European and Indian investors at four IPS risk
profiles, versus buy-and-hold and standard benchmarks? The v1 global design above is kept unchanged
(commit d727a9e) and reported as "v1, global design (robustness)".

```bash
python 06_download_v2.py            # VFISX, ARBFX, CVSIX, Bund 2y/5y, VSTOXX, NSE G-Sec tenors, Ken French, IIMA, Nifty sectors
python run_all.py --v2              # v2 incl. Tier 2, about 15 minutes (placebo, v1 rebuild); --quick: 200 draws
python -m tests.test_badges         # hand-computed check of the re-derived tilt-edge badge (T14)
python -m tests.test_no_lookahead --v2   # every v2 signal, SAA review and weight dated <= 15 Jun 2016
python -m tests.test_own_days       # D52: one holiday NaN must not blank a 21-day rolling input
python 07_rerun_v2_fix.py           # targeted v2 rerun after the D52 fix (reuses the cache) + t49_fix_impact.md
```

| Path | What it does |
| --- | --- |
| `src/v2_data.py` | v2 raw parsers, the T1 audit (t30), `load_bundle_v2`, `V2Universe` (home-currency returns per region) |
| `src/v2_signals.py` | Regional GMMs on own data, Lumholdt phases and S1 scores, AI return models and S2 scores, ML vol per region, H1 target, Markov switching |
| `src/v2_engine.py` | Profiles (D39), SAA reviews (D40), tactical rules and risk check (D41), benchmarks, toggles (D42) |
| `src/v2_study.py` | Tasks T1-T9: tables t30-t43, dashboard JSON, `paper_numbers_v2.json` |
| `src/v2_figures.py` | Figures f30-f34 |
| `src/v2_ci_levels.py` | t50: 95% and 99% intervals from the same bootstrap draws as the 90% tests (D58) |
| `src/v2_tier2.py` | Tier 2 (T10-T14): alternatives, factors/sectors, regional lab, placebo, EWMA robustness, v1 badge fixes, H1 CIs |

| Output | Content |
| --- | --- |
| `outputs/v2/tables/t30*` | New data audit |
| `t31`-`t33` | Regimes and phases per region, asset statistics by state, cross-region regime agreement and correlations |
| `t34*` | H1: turbulence and equity-sign forecasts (human phase vs GMM vs Markov), gate logs |
| `t35*`-`t39` | Backtest headline, costs/REIT robustness, SAA reviews, bootstrap differences, subperiods, by regime/phase, Deflated Sharpe (`trials_log_v2`) |
| `t40`, `t41`, `t42*`, `t43` | Duration by state, real-asset toggles, forward Monte Carlo and calibration, ADF |
| `t34e`, `t44*`-`t48*` | H1 bootstrap CIs; alternatives lab; factors and sectors by regime; regional Allocation Lab; placebo; EWMA lambda robustness and v1 badge fixes |
| `outputs/v2/figures/f30`-`f34` | Regime timelines, correlation heatmaps, cross-region P_turb, cumulative returns, CE difference S2-S1 |
| `outputs/v2/dashboard/` | regimes, strategies, correlations, montecarlo, today, toggles, lab_US/EU/IN (JSON, each < 5 MB; schema in its README) |
| `t50*` | Confidence-level robustness (D58) |
| `paper/build_paper.py`, `paper/check_paper.py` | Paper build and checks |
| `t49_fix_impact.md` | Internal: before/after of the D52 holiday fix (not a paper table) |
| `outputs/v2/paper_numbers_v2.json` | Every number the paper quotes, with its source table, row and column |

## v3: AI engine, quadrant evidence, research cards (DECISIONS D67-D88)

```bash
python run_all.py --v2 --quick          # first: v3 reads the v2 cache (outputs/v2/cache, not in git)
python run_all.py --v3 --quick          # quadrant evidence, features, card tests (t60-t62, t66-t69); --quick: 200 draws
python run_all.py --v3-engine --quick   # AI engine, strategies, decision power, placebo (t63-t65, t70-t73); --quick: 10 placebo runs
python -m src.v3_baselines              # exploratory (t82); also src.v3_permanent (t83) and src.v3_vix (t85, t86)
python -m tests.test_no_lookahead --v3  # look-ahead test for the v3 features, models and weights
```

| Path | What it does |
| --- | --- |
| `src/v3_quadrants.py` | Phase x asset evidence per country (t60, t61) |
| `src/v3_features.py` | 23 real-time features (t62) |
| `src/v3_tests.py`, `src/v3_cards.py` | Research-card tests (t66-t69) and `docs/data/research_cards.json` |
| `src/v3_engine.py`, `src/v3_strategies.py`, `src/v3_study.py` | Models, safety gate, strategies, tables t63-t73 |
| `src/v3_names.py` | Public names used on the site |
| `src/v3_baselines.py`, `v3_permanent.py`, `v3_vix.py` | Extra checks added after the freeze (t81-t86); exploratory |
| `outputs/v3/tables/` | All v3 tables (frozen at commit bddf61a; t80-t86 added later) |

## Dashboard v4 (GitHub Pages)

Static site in `docs/` over the frozen v3 outputs. `python docs/build_v4.py` writes `docs/data/v4/*.json`;
`.venv/bin/python docs/market_snapshot.py` refreshes the market tiles and `.venv/bin/python docs/make_brief.py` writes the AI market brief (needs a Gemini key with web-search quota; the box stays hidden without one);
`python3 docs/check_v4.py` runs the headless check and writes screenshots to `outputs/v3/figures/check_v4/` (and the demo fallbacks `outputs/v3/figures/dashboard_v4_*.png`);
`docs/DEMO.md` is the 60-second click path. Display only: it never recomputes a result.

## Dashboard v3 (older, GitHub Pages)

Static site in `docs/` over the frozen v2.1 outputs (no build step, no model runs). See `docs/README.md`.

```bash
python run_all.py --dashboard          # copy frozen outputs into docs/data; licensing whitelist + size checks
python docs/make_commentary.py         # optional Gemini "Today's view" (display only, validated); then --dashboard again
python -m tests.test_commentary_validator
python docs/check_site.py              # headless check + screenshots outputs/v2/figures/dashboard_v3_*.png
cd docs && python -m http.server 8765  # view locally
```

## Leakage controls

- Walk-forward only: models refitted each January on an expanding window, never on later data.
- 21-day embargo: a training row is used only once its forecast window has fully closed.
- Hyper-parameters chosen on the last two years of each training window, never on test data.
- Scalers and mixtures fitted on the training window only; the mixture has no smoothing step.
- Weights decided at the close of t trade at the close of t+1; costs of 10 bp per unit of turnover.
- No backfilling of prices; at most three days of forward fill for holiday mismatches.

## Data sources

Yahoo Finance daily adjusted closes: Vanguard index funds (VFINX, VGTSX, VEIEX, VGSIX, VUSTX,
VFITX, VWESX, VWEHX), gold futures (GC=F), ETFs (SPY, EFA, EEM, VNQ, TLT, IEF, LQD, HYG, GLD),
and the VIX, 10-year yield and 13-week T-bill indices (^VIX, ^TNX, ^IRX).

Checkpoint 1 sources: NSE Indices (Nifty 50 TRI, Nifty 10y G-Sec), FRED/ALFRED (St. Louis Fed),
AQR Data Library ("AQR Capital Management, LLC"), FTSE Nareit, Eurostat, ECB (SPF), OECD (CLI),
Bundesbank (Bund yields), MSCI end-of-day index levels, Cboe (PUT, BXM), Fed H.10 FX, regional Fed
surveys (Philadelphia, New York, Dallas, Richmond), IMF WEO historical forecasts and IMF IFS (via DBnomics),
Ken French Data Library. **Licensed files (MSCI, NSE, Nareit, AQR, Cboe) are not committed**: run
`04_download_cp1.py` and compare with the committed `SHA256.txt` in each folder.

Generative AI (Claude) helped write and debug the code; all design choices and results were checked by the author.
