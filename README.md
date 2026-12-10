# Regime Allocation Advisor

**Does the Investment Clock Travel? Growth, inflation and machine learning in tactical asset allocation for US, European and Indian investors**

Dev Sheoran · IE Business School, Master in Finance · AI for Finance capstone (Prof. Josep Gisbert), Type A

[**Live dashboard**](https://devsheoran1.github.io/Regime-Allocation-Advisor/) · [60-second demo path](docs/DEMO.md) · [Research log](research/DECISIONS.md)

![Dashboard home page](outputs/v3/figures/dashboard_v4_home_1440.png)

---

## The question

Advisers tilt portfolios toward whatever asset should do best in the current phase of the economy. The maps they use, the Merrill Lynch **Investment Clock**, Bridgewater's **All Weather** and the **Fidelity business cycle**, were built mostly on US data. This project tests them for three home investors, in their own currency, over 251 months (January 2006 to November 2026):

| | United States | Euro area | India |
|---|---|---|---|
| Currency | USD | EUR | INR |
| Equity | MSCI USA | MSCI Europe | MSCI India |
| Government bonds | US Treasuries | German Bunds (2, 5, 10y) | Nifty 10y G-Sec |
| Global sleeves (unhedged) | commodities, gold, global alternatives | same, in EUR | same, in INR |

It asks three things:

1. **Economic validity:** do the frameworks' claims about asset classes hold in each market?
2. **Predictive validity:** can machine learning read the phase and rank asset classes better than the frameworks' own rules?
3. **Economic value:** does better prediction leave an investor better off, after costs and inside the limits of an investment policy statement (IPS)?

## What the data says

| Question | Result (90% block-bootstrap intervals) |
|---|---|
| Do the frameworks hold? | Of 69 claim-by-country tests, **9 hold**, 32 point the right way without statistical support, 19 are not supported, 3 fail, 6 have too little data. The Clock's *Peak → cash* call holds in the US (+1.02% a month vs usual, 0.47% to 1.99%) and Europe (+1.24%, 0.51% to 2.48%) and survives without the 2008 and 2020 crises. In India it does not (−0.06%). |
| Can machine learning rank asset classes? | Ensemble rank information coefficient: **0.079** in the US (Newey-West t 1.74), **−0.008** in Europe, **0.061** in India. It beats 95, 30 and 81 of 100 shuffled-target runs. A ranking by each asset's **historical average** does about as well (0.056, 0.033, 0.049). |
| Does it pay? | No tactical strategy differs from the base portfolio in Sharpe ratio at the 90% level, and none passes the Deflated Sharpe test over 553 variants. **Perfect knowledge of next month's phase** would add at most **0.29 percentage points a year** of certainty-equivalent return for a Balanced investor. Output-gap cycle rules cut the worst Balanced drawdown by about 10 points in every region. |

In this sample, macro information was worth more for limiting losses than for adding return, and a fixed, diversified mix with gold was hard to beat.

## How it works

```mermaid
flowchart LR
    A[Point-in-time data<br/>3 countries, home currency] --> B[Phase nowcast<br/>growth x inflation surprises]
    A --> C[Turbulence<br/>Gaussian mixture, VIX twin]
    B --> D[Framework tests<br/>69 claims, block bootstrap]
    A --> E[AI engine<br/>ridge, random forest,<br/>gradient boosting, neural net]
    B --> E
    C --> E
    E --> F[Strategies inside IPS bands<br/>base, cycle-based tilt,<br/>AI-guided tilt, benchmarks]
    B --> F
    F --> G[Evaluation<br/>CE, Sharpe, drawdown, costs,<br/>placebo, Deflated Sharpe]
    D --> H[Dashboard<br/>research, economy today,<br/>inside the AI, your plan]
    G --> H
```

- **Phases.** Growth and inflation surprises (against survey expectations where they exist, otherwise against trend), standardised on an expanding window of at least 60 months, give the probability of Recovery, Expansion, Peak or Recession each month.
- **AI engine.** Four models rank five asset classes by next-three-month excess return from 23 inputs, each taken from a published study (output gap, yield-curve slopes, Taylor-rule gap, leading indicator, stock-bond correlation, momentum, carry, volatility, phase probabilities). Walk-forward refits every December, a three-month embargo, tuning inside each training window only, fixed seeds.
- **Turning forecasts into weights.** Each asset moves from the base portfolio by its IPS band times a score between −1 and +1; cash absorbs the rest; no leverage, no shorting; 10 bp per unit of turnover. The record-checked AI tilt trades only in years when its past 36 months of ranking skill passed a test.
- **Upper bounds.** Two non-investable strategies that know next month's phase (perfectly, or half the time) measure what any phase forecast could be worth.

## Research integrity

| Control | How |
|---|---|
| Pre-registration | Every design was written down and committed before its results existed ([research log](research/DECISIONS.md), [v3 pre-registration](docs/preregistration_v3.md)). |
| Look-ahead | First-release US macro data (ALFRED vintages), publication lags everywhere, expanding-window scaling, embargo, trades one day after the decision. A perturbation test replaces all data after a cut-off with noise and confirms nothing earlier moves. |
| Luck | Stationary block bootstrap, Newey-West t-statistics, 100-run shuffled-target placebo, Deflated Sharpe ratio over all 553 variants, a separate |t| ≥ 3 flag. |
| Simple baselines | Every model faces a simple twin, and the AI ranking is compared with historical-average, momentum-only, macro-only and phase-only baselines. |
| Reproducibility | A full rerun of the frozen rules reproduces every reported table. |

Frozen versions (never changed after freezing):

| Version | Commit | Content |
|---|---|---|
| v1 | `d727a9e` | Global volatility-targeting design |
| v2 | `823c828` (pre-registration), `a894a95` (freeze) | Regional home investors, rule-based vs AI |
| v3 | `11e0545` (pre-registration, amended `15f4ee0`), `bddf61a` (freeze) | Framework tests, AI ranking engine, strategies |
| Dashboard | `b64c250` and later | Display only; never recomputes a result |

## Reproduce it

### Level 0: look at it (no install)
Open the [live dashboard](https://devsheoran1.github.io/Regime-Allocation-Advisor/), or run it locally:
```bash
cd docs && python3 -m http.server 8765    # then open http://localhost:8765
```

### Level 1: check the paper's numbers against the frozen results (about a minute)
Fastest: Code → Codespaces → Create codespace (Python 3.13 and packages install automatically). Upload the paper (submitted on Blackboard) as `paper.md`, then run `python paper/check_paper.py paper.md`.

Or run it locally:
```bash
python3 -m venv .venv && source .venv/bin/activate     # Python 3.13
pip install -r requirements.txt
python paper/check_paper.py <path-to-paper.md>        # every number in the paper must match a frozen table
```

### Level 2: rebuild everything from raw data
Tested on macOS (Apple M2, 8 cores) with Python 3.13; Linux works the same way. A free [FRED API key](https://fred.stlouisfed.org/docs/api/api_key.html) goes in `.env` as `FRED_API_KEY=...`.

```bash
# 1. Data (needs internet; licensed files are re-downloaded, never committed; check each folder's SHA256.txt)
python 01_download_data.py && python 02_download_extension.py && python 03_download_more.py
python 04_download_cp1.py && python 06_download_v2.py && python 08_download_macro.py

# 2. Studies, in this order (add --quick for fewer bootstrap draws)
python run_all.py --v2 --quick          # regional study; also saves the signals the v3 steps read   (about 15 min)
python run_all.py --v3 --quick          # phase evidence, features, framework tests                  (about 5 min)
python run_all.py --v3-engine --quick   # AI engine, strategies, placebo, Deflated Sharpe            (about 15 min)

# 3. Tests
python -m tests.test_no_lookahead --v3  # look-ahead perturbation test                                (about 10 min)

# 4. Dashboard data
python docs/build_v4.py && python3 docs/check_v4.py
```
Without `--quick` the runs use the full number of bootstrap draws and placebo runs, as in the paper.

## Repository map

| Path | What it holds |
|---|---|
| `src/v3_quadrants.py` | Phase × asset evidence and the framework verdicts |
| `src/v3_features.py` | The 23 real-time inputs and their source studies |
| `src/v3_engine.py`, `src/v3_strategies.py`, `src/v3_study.py` | Models, safety check, strategies, evaluation |
| `src/v3_baselines.py`, `src/v3_permanent.py`, `src/v3_vix.py` | Extra checks run after the freeze (labelled exploratory) |
| `src/v3_tests.py`, `src/v3_cards.py`, `src/v3_names.py` | Research-card tests, card data, public names |
| `outputs/v3/tables/` | Every result table of the current study |
| `docs/` | The dashboard (static site, GitHub Pages) and its build and check scripts |
| `paper/` | Scripts that build the paper and check every number in it against the frozen tables (the paper itself is submitted separately) |
| `research/` | Research log (every design decision, dated), verified references, fact sheet |
| `tests/` | Look-ahead and validator tests |

<details>
<summary>Earlier versions (v1 and v2), kept for reproducibility</summary>

`src/` without the `v3_` prefix holds the v1 and v2 code (`run_all.py`, `run_all.py --v2`); their tables are in `outputs/tables/` and `outputs/v2/tables/`. The older dashboard pages and scripts (`docs/js/app.js`, `docs/js/explore.js`, `docs/build_data.py`, `docs/check_site.py`) belong to v2 and are no longer used by the site.
</details>

## Data and licensing

Public sources: FRED and ALFRED (Federal Reserve Bank of St. Louis), Philadelphia Fed and ECB surveys of professional forecasters, OECD, Eurostat, ECB, European Commission, Deutsche Bundesbank, IMF, BIS, Ken French Data Library, Yahoo Finance. Licensed sources, **not redistributed** (re-download with the scripts above and compare with the committed `SHA256.txt`): MSCI, NSE Indices, FTSE Nareit, AQR Data Library ("AQR Capital Management, LLC"), Cboe, STOXX. The dashboard publishes only derived figures.

## Limitations

Three or four full cycles in 20 years; euro-area and Indian macro data are revised values (with publication lags); Indian growth data are stale from mid-2025; the European bond sleeve is German; the alternatives sleeve is a US fund exposure in every currency; cash is not ranked by the AI; across three designs 553 variants were run, which the Deflated Sharpe ratio accounts for. The most valuable next step is a US-only test from the 1960s, which would cover about eight cycles.

## Use of generative AI

Claude (Anthropic), through Claude Code, wrote and ran the data pipeline, models, backtests, tests and dashboard under research designs and decisions set and logged by the author, checked citations and helped draft the paper, which the author revised. Gemini (Google) writes the display-only market brief on the dashboard, with web sources and a validator that checks every number it uses; it never enters data, signals, weights or results. The author checked every reported number against the frozen outputs.

---

*Educational research, not investment advice.* · [LinkedIn](https://www.linkedin.com/in/dev-sheoran)
