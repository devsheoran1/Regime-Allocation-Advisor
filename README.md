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
| `04_download_cp1.py` | Checkpoint 1 downloads; one folder per provider under `data/`, each with `SHA256.txt` and `download_log.txt` |
| `05_audit.py` | Data audit (coverage, gaps, stale prices, outliers, cross-source reconciliation, price vs total return) |
| `src/sources.py` | Parsers for every raw file (read-only) |
| `src/audit.py` | The audit checks |
| `data/processed/` | Derived tables rebuilt by code: `macro_catalog.csv` (publication lags), `weo_forecasts.csv` |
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
| Annex: data audit | `t0_data_audit.md` (+ `t0a`...`t0l` CSVs) |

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
