---
title: "Man vs Machine in Regime-Aware Asset Allocation: Evidence for US, European and Indian Investors"
author: "Dev Sheoran, IE Master in Finance"
date: "December 2026"
---

**Code:** REPO_URL · **Dashboard:** DASHBOARD_URL · AI for Finance capstone (Prof. Josep Gisbert), Type A (free application).

## Abstract

An adviser who runs an investment-policy statement (IPS) must decide whether to tilt the strategic asset allocation (SAA) around the business cycle, and whether the tilt should come from a human macro framework or from machine learning. I test this for three home investors (United States in USD, euro area in EUR, India in INR) at four risk profiles, over holding months January 2006 to November 2026, using MSCI equity, government bond, commodity, gold, arbitrage-fund and cash returns in home currency. The human strategy codifies Lumholdt's four business-cycle phases with inflation, stress and trend overlays. The AI strategy combines a regional Gaussian-mixture turbulence model, gated L2-logistic and gradient-boosting return classifiers and gated HAR and gradient-boosting volatility forecasts. Both tilt inside the same bands with the same data and 10 bp costs. The AI turbulence probability was no better than the human phase read in the US and India and worse in Europe (Brier difference +0.068, 90% CI +0.038 to +0.097). AI tilts never beat human tilts; in Europe they trailed in all four profiles (Balanced Sharpe difference −0.112, 90% CI −0.176 to −0.036). The human rules cut the Balanced maximum drawdown versus buy-and-hold from −34.0% to −24.7% (US), −34.6% to −22.9% (Europe) and −24.8% to −15.1% (India), with no statistically clear Sharpe gain. No strategy passed the Deflated Sharpe test over 469 trials. For a cycle-aware adviser, a transparent human framework used for protection beat AI regime models used for return.

## 1. Introduction and business problem

Every adviser who manages money against an IPS faces the same monthly question: hold the strategic mix, or lean it towards the phase of the cycle the economy appears to be in. Lumholdt (2018) gives a human answer: four growth phases (recovery, expansion, slowdown, downturn), each with a typical asset ranking. Statistical work gives a machine answer: regimes can be inferred from market data, and dynamic strategies that condition on them have beaten static ones out of sample (Kritzman, Page & Turkington, 2012; Ang & Timmermann, 2012). Yet return prediction is hard out of sample (Welch & Goyal, 2008), signal-to-noise in finance is low (Israel, Kelly & Moskowitz, 2020) and the edge of machine learning shrinks once costs and economic restrictions apply (Avramov, Cheng & Metzker, 2023). Machine learning helps macro forecasts mainly in uncertain periods (Goulet Coulombe et al., 2022). Cao et al. (2024) find that AI beats analysts when information is voluminous and transparent, and robo-advice can help undiversified Indian investors (D'Acunto, Prabhala & Rossi, 2019).

For each investor profile I maximise the certainty-equivalent (CE) return, CE = 12·mean(r − r_f) − (γ/2)·12·var(r − r_f), at the profile's risk aversion γ, subject to the profile's maximum-drawdown limit (Fleming, Kirby & Ostdiek, 2001). The research question is whether AI can identify market regimes from each region's own data and allocate better than a human analyst following an established macro framework, for US, European and Indian investors at four IPS profiles, against buy-and-hold and standard benchmarks. Three hypotheses were pre-registered before any v2 performance number was computed (commit 823c828): H1, the AI regime model predicts next-month turbulence better than the human phase read; H2, AI tactical tilts beat human rule tilts inside the same bands, data and costs; H3, either beats buy-and-hold SAA and the benchmarks.

The contribution is threefold. First, I run a controlled horse race in which the human and the AI differ only in the signal, in three markets with different currencies and data quality. Second, I evaluate both the forecast (Brier scores) and the money (CE and drawdown) with block-bootstrap intervals, a Deflated Sharpe correction and a placebo on synthetic data. Third, the result: a transparent human framework used for protection beat AI regime models used for return. One caveat belongs up front. This study (v2) is a post-hoc redesign of a first, global-portfolio study (v1, commit d727a9e) whose results I had seen; v1 is kept unchanged and reported as a robustness check, and every v2 choice was logged before its results existed.

## 2. Data and methodology

### 2.1 Data

Each home investor holds home equity, home government bonds (short, medium, long), home cash and three global sleeves converted to home currency unhedged: commodities, gold and alternatives. Table 1 lists the series. India has no medium bucket: the NSE tenor indices start in 2018 and the CCIL indices were geo-blocked from the machine that ran the study. The alternatives sleeve is 25% each of two merger-arbitrage funds (MERFX, ARBFX) and 50% of a relative-value fund with convertible-arbitrage heritage (CVSIX) (Mitchell & Pulvino, 2001; Agarwal et al., 2011); commodities follow Gorton & Rouwenhorst (2006) and gold Baur & Lucey (2010). Licensed raw files are not redistributed; their SHA-256 checksums are committed so that a re-download can be verified.

<!-- TABLE:data -->

| Bucket | US (USD) | Europe (EUR) | India (INR) | Source |
|------------------------------------|----------------------------------------------------------|-----------------------------------------------|---------------------------------------------------|---------------------------------------------------------------|
| Equity | MSCI USA net TR | MSCI Europe net TR | MSCI India net TR | MSCI; from 2001-01 |
| Short govt bond | VFISX | 2y Bund, yield-built TR | home cash rate (cash-like) | Yahoo; Deutsche Bundesbank |
| Medium govt bond | VFITX | 5y Bund, yield-built TR | none | Yahoo; Deutsche Bundesbank |
| Long govt bond | VUSTX | 10y Bund, yield-built TR | Nifty 10y G-Sec TRI (yield proxy before 2011-02) | Yahoo; Deutsche Bundesbank; NSE Indices; IMF IFS |
| Commodities | PCRIX | PCRIX in EUR | PCRIX in INR | Yahoo; Fed H.10 FX |
| Gold | GLD | GLD in EUR | GLD in INR | Yahoo; Fed H.10 FX |
| Alternatives | 25% MERFX, 25% ARBFX, 50% CVSIX | same, in EUR | same, in INR | Yahoo; Fed H.10 FX |
| Cash | 13-week T-bill yield | 3-month German interbank | 3-month rate, call money where missing | Yahoo; FRED (OECD) |
| Macro (growth, inflation) | CFNAI, Fed surveys, payrolls, GDP, CPI, core PCE vs SPF | EC ESI, industry confidence, HICP vs ECB SPF | OECD CLI, IP, CPI | ALFRED; Philadelphia Fed; European Commission; ECB; Eurostat; OECD; IMF IFS |
| First month with every held asset | 2004-12 | 2004-12 | 2005-01 | t30d |

Table: Table 1. Assets, series and sources by home investor.

*Note.* Monthly home-currency returns; global sleeves converted unhedged. Backtest holding months Jan 2006 to Nov 2026 (251 decision dates); data quality grades in t30 (repository).

<!-- /TABLE:data -->
### 2.2 Data processing

The decision date is the second-to-last US trading day of each month; every signal uses only data dated on or before it, and weights trade at the month's last close and are held for the next calendar month. Macro series enter at first release with publication lags; series that can be published after the decision date are lagged one more month. Daily gaps are forward-filled for at most three days, never back-filled. A holiday bug found after the first v2 freeze (decision D52) blanked 21-day rolling inputs around European and Indian holidays and left the European turbulence probability missing on 20 decision dates; windows now use each series' own trading days. Daily moves above 15% were checked against a second source; two unconfirmed ARBFX moves in 2001 predate the backtest. All model inputs are returns, log volatilities, spreads or expanding z-scores; full-sample z-scores are never used because they leak. An augmented Dickey-Fuller test on every input at the decision dates rejected a unit root at 5% for 206 of 226 series. A look-ahead test replaces all data after a cut-off with noise; nothing dated before it moves.

### 2.3 Investor profiles and strategic allocation

Table 2 shows the four IPS profiles, identical across regions. At each annual review (December decision date) the SAA puts 5% each in commodities, gold and alternatives, the profile's cash, and chooses the equity share in 1-pp steps inside the profile range so that the ex-ante volatility, from an expanding sample covariance, is closest to the risk target σ\*; bonds take the rest in equal thirds (halves in India). The σ\* values are round conventional bands that I set after v1; they were not optimised.

<!-- TABLE:ips -->

| Profile | Risk target σ\* | Equity range | Tactical band | Cash | Risk aversion γ | Max drawdown limit |
|---------------|-----------------:|---------------:|----------------|-------:|------------------:|---------------------:|
| Conservative | 7% | 10–40% | ±10 pp | 10% | 10 | −12% |
| Balanced | 10% | 30–60% | ±15 pp | 5% | 6 | −22% |
| Growth | 13% | 50–80% | ±15 pp | 5% | 4 | −32% |
| Aggressive | 16% | 65–85% | ±20 pp | 0% | 2 | −42% |

Table: Table 2. Investment-policy profiles (decision D39), identical in every region.

*Note.* Commodities, gold and alternatives: SAA 5% each, tactical range 0–10% each. Annual SAA review each December.

<!-- /TABLE:ips -->
### 2.4 Human strategy (S1)

S1 reads the phase from each region's real-time growth score g, the mean of expanding z-scores of growth surprises: recovery when g < 0 and rising over three months, expansion when g ≥ 0 and rising, slowdown when g ≥ 0 and falling, downturn when g < 0 and falling. Each phase maps to scores in [−1, 1] for equity, duration, commodities, gold and alternatives; for example, downturn is (−1, +1, −1, +1, −0.5). An inflation overlay shortens duration and adds commodities when the probability of rising inflation exceeds 0.65. A stress override sets equity and alternatives to −1 when local 21-day realised volatility is in the top 20% of its history, because merger arbitrage behaves like a short put in crashes (Mitchell & Pulvino, 2001). A trend filter caps equity at neutral below its 10-month average (Faber, 2007). The weight of each asset is its SAA weight plus band × score, with cash absorbing the difference, no leverage and no shorting. Finally, if ex-ante volatility exceeds 1.1·σ\*, risky sleeves are scaled down into cash.

### 2.5 AI strategy (S2) and the blend (S3)

S2 replaces each human signal with a learned one. Unsupervised learning: a two-component Gaussian mixture on local 21-day returns and log realised volatility (plus log VIX in the US), refitted each January, gives a filtered probability P_turb of the turbulent state; a two-state Markov-switching model is a second unsupervised row in the H1 test (Ang & Bekaert, 2002). Supervised learning: an L2-logistic regression and a gradient-boosting classifier, with fixed hyperparameters and no tuning, predict whether each asset beats cash next month (and long bonds beat short bonds) from technical signals (Moskowitz, Ooi & Pedersen, 2012; Faber, 2007), macro axis scores, spreads and P_turb (Gu, Kelly & Xiu, 2020). Time series: HAR and gradient-boosting models forecast four-week volatility against an EWMA twin; deep-learning Chronos-Bolt forecasts (Ansari et al., 2024) were evaluated in v1 and not rerun for v2.

Every model faces a pre-registered gate. Each January an inner fit on data that closed 36 months earlier predicts the last 36 months; the model is used for the next year only if its Brier score (or QLIKE for volatility) is at least 2% lower than that of a simple twin built from momentum, trend and phase hit rates; otherwise the AI return tilt is zero. Passing probabilities are shrunk halfway to 0.5 (Campbell & Thompson, 2008) and turned into scores 2p − 1. If P_turb > 0.5, equity and alternatives are capped at neutral. Validation is therefore walk-forward with annual expanding refits, and the gate is the model-selection step. S3, man plus machine, averages the S1 and S2 scores.

### 2.6 Evaluation

All strategies and five benchmarks (60/40, a diversified 60/20, the Permanent Portfolio of 25% each in equity, long bonds, gold and cash, 1/N (DeMiguel, Garlappi & Uppal, 2009) and equal-risk-contribution risk parity) are rebalanced monthly, net of 10 bp per unit of turnover. Differences in Sharpe and CE use a stationary block bootstrap (mean block 12 months, 2,000 resamples) of paired monthly excess returns with 90% intervals, the level pre-registered in decision D44. The Deflated Sharpe ratio (Bailey & López de Prado, 2014) counts N = 469 trials, every v1 and v2 variant run on real data. A placebo replaces asset returns with regime-switching GARCH noise in 20 datasets per region, so that any apparent skill is luck by construction. Subperiods include the global financial crisis (October 2007 to March 2009), the COVID crash (February to April 2020) and 2022.

## 3. Empirical results

### 3.1 H1: identifying turbulence

Table 3 compares next-month turbulence forecasts. The event (local equity return in its bottom 20% or realised volatility in its top 20%, both on expanding history) occurred in 26.8% of US months, 20.4% of European months and 23.2% of Indian months. The GMM was no better than the human read in the US (+0.002, 90% CI −0.033 to +0.039) and India (+0.023, 90% CI −0.001 to +0.062), and worse in Europe (+0.068, 90% CI +0.038 to +0.097). The Markov-switching model was worse still (US Brier skill versus the base rate −0.733). A plain rule did best: the VIX-above-25 twin beat the human read in the US by 0.023 Brier points (90% CI −0.038 to −0.009). H1 is rejected in all three regions. Figure 1 shows why Europe failed: its GMM flipped state often, calling 26% of months turbulent in spells averaging 1.5 months, against 3.05 months in the US.

<!-- TABLE:h1 -->

| Region | Months (common) | Event rate | Brier human | Brier GMM | Brier Markov | Brier VIX > 25 | GMM − human | 90% CI | Verdict |
|---------|------------------:|-------------:|--------------:|------------:|---------------:|-----------------:|--------------:|-------------------:|---------------|
| US | 250 | 0.268 | 0.207 | 0.209 | 0.355 | 0.184 | +0.002 | −0.033 to +0.039 | AI no better |
| Europe | 250 | 0.204 | 0.166 | 0.234 | 0.252 | 0.158 | +0.068 | +0.038 to +0.097 | AI worse |
| India | 232 | 0.232 | 0.193 | 0.215 | 0.214 | 0.175 | +0.023 | −0.001 to +0.062 | AI no better |

Table: Table 3. H1: next-month turbulence forecasts (Brier score, lower is better).

*Note.* Brier scores from t34 (all months each forecast exists); GMM − human difference and its 90% stationary block-bootstrap CI (2,000 resamples, mean block 12) from t34e on months where all forecasts exist.

<!-- /TABLE:h1 -->
![Figure 1. AI turbulence probability over the human phase, by region (decision dates December 2005 to October 2026).](figures/f30_regime_timelines.png){width=100%}

### 3.2 Strategy performance

Table 4 reports the Balanced profile. In the US, buy-and-hold (Sharpe 0.65) edged all three active strategies (0.62 to 0.63). In Europe the human rules had the highest Sharpe of S0–S3 (0.57 against 0.48 for buy-and-hold and 0.46 for the AI), and in India likewise (0.43 against 0.37 and 0.33). Across all regions the Permanent Portfolio had the highest Sharpe ratio (0.69, 0.71 and 0.55), and drawdowns of −16.1%, −8.5% and −12.2%. I read this as hindsight: gold, a quarter of that portfolio, rallied in the sample, and its long-run hedging record is weaker (Erb & Harvey, 2013). Figure 2 shows cumulative growth. Annex A tells the same story: in Europe and India S1 had the highest Sharpe of S0–S3 in every profile, and in the US the four strategies were close in every profile, with S1 lowest in three of the four.

<!-- TABLE:perf -->

| Region | Strategy | Sharpe | CAGR % | Vol % | Max DD % | CE % (γ = 6) | Turnover /yr |
|---------|--------------------|---------:|---------:|--------:|-----------:|---------------:|---------------:|
| US | S0 Buy-and-hold | 0.65 | 7.9 | 9.9 | −34.0 | 3.46 | 0.22 |
| US | S1 Human | 0.62 | 6.7 | 8.3 | −24.7 | 3.07 | 2.34 |
| US | S2 AI | 0.63 | 7.2 | 9.0 | −28.2 | 3.27 | 0.44 |
| US | S3 Man + Machine | 0.63 | 7.1 | 8.8 | −26.6 | 3.24 | 1.37 |
| US | 60/40 | 0.66 | 7.6 | 9.2 | −30.5 | 3.52 | 0.20 |
| US | Diversified 60/20 | 0.65 | 7.9 | 9.9 | −33.9 | 3.47 | 0.20 |
| US | Permanent | 0.69 | 6.6 | 7.2 | −16.1 | 3.39 | 0.24 |
| US | 1/N | 0.55 | 5.2 | 6.5 | −16.8 | 2.30 | 0.26 |
| US | Risk parity | 0.48 | 3.2 | 3.1 | −10.0 | 1.20 | 2.15 |
| Europe | S0 Buy-and-hold | 0.48 | 5.2 | 8.7 | −34.6 | 1.86 | 0.20 |
| Europe | S1 Human | 0.57 | 5.3 | 7.4 | −22.9 | 2.56 | 1.44 |
| Europe | S2 AI | 0.46 | 4.8 | 8.3 | −31.0 | 1.71 | 0.39 |
| Europe | S3 Man + Machine | 0.52 | 5.3 | 8.0 | −28.2 | 2.28 | 0.82 |
| Europe | 60/40 | 0.41 | 4.5 | 8.4 | −32.7 | 1.35 | 0.19 |
| Europe | Diversified 60/20 | 0.48 | 5.2 | 8.8 | −34.5 | 1.87 | 0.20 |
| Europe | Permanent | 0.71 | 5.1 | 5.6 | −8.5 | 3.02 | 0.21 |
| Europe | 1/N | 0.58 | 4.1 | 5.1 | −10.6 | 2.16 | 0.24 |
| Europe | Risk parity | 0.24 | 1.8 | 2.4 | −6.4 | 0.40 | 1.85 |
| India | S0 Buy-and-hold | 0.37 | 9.5 | 8.4 | −24.8 | 1.03 | 0.29 |
| India | S1 Human | 0.43 | 9.3 | 6.7 | −15.1 | 1.53 | 3.31 |
| India | S2 AI | 0.33 | 8.9 | 8.1 | −24.8 | 0.67 | 0.37 |
| India | S3 Man + Machine | 0.40 | 9.4 | 7.5 | −20.3 | 1.30 | 1.86 |
| India | 60/40 | 0.33 | 10.2 | 12.7 | −36.3 | −0.62 | 0.25 |
| India | Diversified 60/20 | 0.37 | 10.7 | 12.6 | −37.7 | −0.06 | 0.27 |
| India | Permanent | 0.55 | 10.2 | 6.7 | −12.2 | 2.33 | 0.25 |
| India | 1/N | 0.43 | 9.1 | 6.1 | −12.9 | 1.53 | 0.30 |
| India | Risk parity | 0.25 | 7.7 | 5.1 | −7.5 | 0.52 | 2.66 |

Table: Table 4. Balanced profile, holding months Jan 2006 to Nov 2026, home currency, net of 10 bp costs.

*Note.* From t35. CE = certainty-equivalent excess return at γ = 6. Other profiles in Annex A.

<!-- /TABLE:perf -->
![Figure 2. Growth of one unit of home currency, Balanced profile, S0–S3 and benchmarks.](figures/f33_cumulative_balanced.png){width=100%}

### 3.3 H2 and H3: statistical tests

Table 5 and Figure 3 give the bootstrap intervals. H2 is rejected: S2 never beat S1 significantly in any region or profile. In Europe the AI was worse in all four profiles on Sharpe (Balanced −0.112, 90% CI −0.176 to −0.036; CE −85 bp a year, 90% CI −182 to −11), in India in two of four (Growth and Aggressive), and in the US there was no difference. The blend S3 sat between its parents; it beat S1 significantly only once, on CE for the US Aggressive profile (+52 bp a year, 90% CI +1 to +107). H3 is not supported in the strict sense: no Sharpe or CE gain over buy-and-hold was statistically clear for the human rules in any profile, although Europe's Balanced S1 − S0 Sharpe interval touched zero (+0.091, 90% CI −0.000 to +0.172). The AI was worse than buy-and-hold in India in all four profiles (Balanced −0.050, 90% CI −0.087 to −0.011). What the human rules did deliver was protection: the Balanced maximum drawdown fell from −34.0% to −24.7% in the US, −34.6% to −22.9% in Europe and −24.8% to −15.1% in India.

<!-- TABLE:diff -->

| Region | Comparison | Sharpe diff | Sharpe 90% CI | CE diff (bp/yr) | CE 90% CI (bp/yr) |
|---------|-------------|--------------:|-------------------:|------------------:|--------------------:|
| US | S2 − S1 | +0.014 | −0.047 to +0.091 | +20 | −52 to +91 |
| US | S3 − S1 | +0.013 | −0.021 to +0.056 | +17 | −25 to +59 |
| US | S1 − S0 | −0.028 | −0.147 to +0.068 | −39 | −167 to +90 |
| US | S2 − S0 | −0.014 | −0.080 to +0.045 | −19 | −89 to +47 |
| Europe | S2 − S1 | −0.112 | −0.176 to −0.036 | −85 | −182 to −11 |
| Europe | S3 − S1 | −0.043 | −0.087 to +0.004 | −29 | −88 to +19 |
| Europe | S1 − S0 | +0.091 | −0.000 to +0.172 | +70 | −27 to +196 |
| Europe | S2 − S0 | −0.020 | −0.068 to +0.021 | −15 | −58 to +30 |
| India | S2 − S1 | −0.104 | −0.193 to +0.002 | −86 | −207 to +5 |
| India | S3 − S1 | −0.030 | −0.085 to +0.028 | −23 | −84 to +22 |
| India | S1 − S0 | +0.055 | −0.048 to +0.144 | +50 | −43 to +162 |
| India | S2 − S0 | −0.050 | −0.087 to −0.011 | −36 | −69 to −7 |

Table: Table 5. H2 and H3, Balanced profile: differences with 90% block-bootstrap CIs.

*Note.* From t36: stationary block bootstrap of paired monthly excess returns, mean block 12 months, 2,000 resamples. An interval that excludes zero is a statistically clear difference at the pre-registered 90% level.

<!-- /TABLE:diff -->
![Figure 3. Certainty-equivalent difference, S2 AI minus S1 human rules, all regions and profiles (bp a year, 90% block-bootstrap CI).](figures/f34_ce_diff_s2_s1.png){width=100%}

### 3.4 Error analysis

Four findings explain the AI's failure. First, the return models rarely earned the right to trade: on real data the gate opened in 4.8% of out-of-sample years for the US logistic model, 4.8% for the European gradient-boosting model and never in India, close to or below the rate at which it opened on pure noise in the placebo (6.2%, 8.1% and 11.7% of years). With the gate shut every AI score is zero, and the turbulence cap only limits positive equity scores, so in most years S2 held the SAA plus its volatility risk check. The H2 gap is therefore mostly the human overlays' protection in Europe and India, set against an AI that stood still. Second, the European GMM was too jumpy to have helped even with an open gate: spells of 1.5 months mean that a cap applied at the decision date would often bind after the event. Third, the human phase was itself uncertain: either the growth or the inflation axis probability sat between 0.35 and 0.65 in 72.1% of US months, 45.8% of European months and 77.3% of Indian months, so the stress and trend overlays, which read markets directly, did much of S1's work. Fourth, turbulence is global: equity correlations between regions rose from 0.753 to 0.928 (US–Europe), 0.441 to 0.831 (US–India) and 0.548 to 0.800 (Europe–India) when both AI models read turbulent, consistent with Longin & Solnik (2001) and Ang & Bekaert (2002), which limits what any regional signal can add.

The AI helped in two places. Its turbulence signal carried information for duration: long bonds beat short bonds by 3.76% a year after a turbulent US reading versus 0.82% after a calm one, and by 4.71% versus −1.25% in India. S2 also traded little (US Balanced turnover 0.44 a year against 2.34 for S1), so it was cheap to run, and its gated volatility forecasts passed their gate in most years. In the global financial crisis the human rules lost 20.7% (US), 20.8% (Europe) and 2.1% (India) against 28.7%, 32.3% and 12.3% for buy-and-hold. In the fast COVID crash the US human rules lost 10.3% against 4.8% for buy-and-hold; my reading is that the stress override cut equity after the fall and missed the rebound.

### 3.5 Robustness

Real-asset toggles (Annex A) changed levels, not rankings: with 10% gold and no commodities the US Balanced buy-and-hold Sharpe rose to 0.70, with 10% commodities and no gold it fell to 0.58, and in Europe S1 stayed ahead of S2 under both (0.58 against 0.51 and 0.51 against 0.39). Costs matter for the human rules, which trade seven to eleven times as much as buy-and-hold: at 50 bp per unit of turnover the Balanced S1 Sharpe fell to 0.50 in the US and 0.23 in India, below buy-and-hold (0.64 and 0.36). On confidence levels (t50, added after the results and not part of the pre-registered inference), 27 intervals excluded zero at 90%, 16 at 95% and 4 at 99%, from the same bootstrap draws. Europe's H1 result and its Balanced and Growth S2 − S1 Sharpe gaps held at 99%; India's eight S2 − S0 rows held at 95% but not 99%. The v1 global design (Annex B) points the same way: its full ML-tilted Balanced portfolio had a Sharpe of 0.509 against 0.645 for 60/40. The holiday fix softened India's H1 verdict from "worse" to "no better".

## 4. Conclusion and implementation risks

A transparent human framework used for protection beat AI regime models used for return. The AI turbulence model was no better than the human phase read in the US and India and worse in Europe, its return models seldom passed their own gate, and its tilts never beat the human rules, trailing them in Europe in every profile. The human rules did not raise risk-adjusted returns with statistical confidence, but they cut the worst Balanced losses by about ten percentage points in all three regions. A static all-weather mix did better than both on Sharpe, a result I read with the gold rally in mind.

Overfitting is the first risk. I ran 469 backtest variants across v1 and v2; with that many trials an unskilled strategy would be expected to reach a Sharpe of 0.352, and no strategy reached a Deflated Sharpe probability of 0.95 (the highest was the European Permanent Portfolio at 0.943). The v2 design followed v1's results, which is a garden-of-forking-paths risk; pre-registering H1–H3, logging every choice before running it, gating every model and running a placebo are the mitigations, and v1 is reported in full.

Data limitations come second. Several sleeves are proxies: the alternatives sleeve had a 0.82 correlation with US equity, so it diversified less than its label implies, and CVSIX is a relative-value fund rather than pure convertible arbitrage. India lacks a medium-tenor bond, and its macro data were stale in 2025, leaving the human phase neutral in 18 months. Non-US macro series are latest vintage, not first release.

Computational cost was modest. The v2 pipeline runs in about 15 minutes on a laptop CPU; the look-ahead test takes about 10 minutes; Chronos-Bolt forecasts were cached from v1 and no GPU was used.

Regulatory considerations close the list. Advice based on such a tool must pass a suitability assessment under MiFID II (Directive 2014/65/EU), and in India investment advice is governed by the SEBI (Investment Advisers) Regulations, 2013. Regulation (EU) 2024/1689, the EU AI Act, sets transparency duties for AI-generated content, which is why the dashboard labels its Gemini summary and shows its full trace. Deployment would also need model-risk governance and human sign-off. The dashboard and this paper are educational and are not investment advice.

## 5. Use of generative AI

I used Claude (Anthropic) for coding assistance, code review, research-design review and drafting and editing assistance. I used Gemini (Google, model gemini-3.6-flash) only to write a display-only summary on the dashboard; its input is built from the frozen tables, a validator checks every number it writes against that input, and the prompt and trace are published with it. No language-model output enters any data, signal, weight or result. I verified every number in this paper against the frozen outputs and remain responsible for its content.

## References

Agarwal, V., Fung, W., Loon, Y.C. & Naik, N. (2011). Risk and return in convertible arbitrage: Evidence from the convertible bond market. *Journal of Empirical Finance* 18(2), 175–194.

Ang, A. & Bekaert, G. (2002). International asset allocation with regime shifts. *Review of Financial Studies* 15(4), 1137–1187.

Ang, A. & Timmermann, A. (2012). Regime changes and financial markets. *Annual Review of Financial Economics* 4, 313–337.

Ansari, A.F. et al. (2024). Chronos: Learning the language of time series. *Transactions on Machine Learning Research* (10/2024).

Avramov, D., Cheng, S. & Metzker, L. (2023). Machine learning vs. economic restrictions: Evidence from stock return predictability. *Management Science* 69(5), 2587–2619.

Bailey, D. & López de Prado, M. (2014). The deflated Sharpe ratio. *Journal of Portfolio Management* 40(5), 94–107.

Baur, D. & Lucey, B. (2010). Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *Financial Review* 45(2), 217–229.

Campbell, J. & Thompson, S. (2008). Predicting excess stock returns out of sample: Can anything beat the historical average? *Review of Financial Studies* 21(4), 1509–1531.

Cao, S., Jiang, W., Wang, J. & Yang, B. (2024). From man vs. machine to man + machine: The art and AI of stock analyses. *Journal of Financial Economics* 160, 103910.

D'Acunto, F., Prabhala, N. & Rossi, A. (2019). The promises and pitfalls of robo-advising. *Review of Financial Studies* 32(5), 1983–2020.

DeMiguel, V., Garlappi, L. & Uppal, R. (2009). Optimal versus naive diversification. *Review of Financial Studies* 22(5), 1915–1953.

Erb, C. & Harvey, C. (2013). The golden dilemma. *Financial Analysts Journal* 69(4), 10–42.

Faber, M. (2007). A quantitative approach to tactical asset allocation. *Journal of Wealth Management* 9(4), 69–79.

Fleming, J., Kirby, C. & Ostdiek, B. (2001). The economic value of volatility timing. *Journal of Finance* 56(1), 329–352.

Gorton, G. & Rouwenhorst, K.G. (2006). Facts and fantasies about commodity futures. *Financial Analysts Journal* 62(2), 47–68.

Goulet Coulombe, P., Leroux, M., Stevanovic, D. & Surprenant, S. (2022). How is machine learning useful for macroeconomic forecasting? *Journal of Applied Econometrics* 37(5), 920–964.

Gu, S., Kelly, B. & Xiu, D. (2020). Empirical asset pricing via machine learning. *Review of Financial Studies* 33(5), 2223–2273.

Israel, R., Kelly, B. & Moskowitz, T. (2020). Can machines "learn" finance? *Journal of Investment Management* 18(2), 23–36.

Kritzman, M., Page, S. & Turkington, D. (2012). Regime shifts: Implications for dynamic strategies. *Financial Analysts Journal* 68(3), 22–39.

Longin, F. & Solnik, B. (2001). Extreme correlation of international equity markets. *Journal of Finance* 56(2), 649–676.

Lumholdt, H. (2018). *Strategic and Tactical Asset Allocation: An Integrated Approach*. Cham: Palgrave Macmillan.

Mitchell, M. & Pulvino, T. (2001). Characteristics of risk and return in risk arbitrage. *Journal of Finance* 56(6), 2135–2175.

Moskowitz, T., Ooi, Y.H. & Pedersen, L. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250.

Welch, I. & Goyal, A. (2008). A comprehensive look at the empirical performance of equity premium prediction. *Review of Financial Studies* 21(4), 1455–1508.

**Data sources.** FRED and ALFRED (Federal Reserve Bank of St. Louis); Philadelphia Fed Survey of Professional Forecasters; OECD; Eurostat; ECB; RBI DBIE; NSE Indices; Cboe; Ken French Data Library; AQR Data Library (AQR Capital Management, LLC); Nareit; Yahoo Finance. **Legislation.** Directive 2014/65/EU (MiFID II); SEBI (Investment Advisers) Regulations, 2013; Regulation (EU) 2024/1689.

## Annex A. All-profile results

<!-- TABLE:annexA -->

| Region | Profile | S0 | S1 | S2 | S3 |
|---------|---------------|----------------------:|----------------------:|----------------------:|----------------------:|
| US | Conservative | 0.66 / −22.4 / 2.16 | 0.58 / −15.1 / 1.67 | 0.64 / −18.1 / 2.05 | 0.63 / −16.3 / 1.95 |
| US | Balanced | 0.65 / −34.0 / 3.46 | 0.62 / −24.7 / 3.07 | 0.63 / −28.2 / 3.27 | 0.63 / −26.6 / 3.24 |
| US | Growth | 0.62 / −44.5 / 4.67 | 0.61 / −35.0 / 4.19 | 0.61 / −37.3 / 4.36 | 0.61 / −36.3 / 4.34 |
| US | Aggressive | 0.62 / −46.6 / 6.65 | 0.62 / −36.8 / 5.69 | 0.61 / −40.6 / 6.20 | 0.63 / −38.8 / 6.21 |
| Europe | Conservative | 0.50 / −22.3 / 1.20 | 0.60 / −12.9 / 1.79 | 0.48 / −19.8 / 1.12 | 0.56 / −17.3 / 1.57 |
| Europe | Balanced | 0.48 / −34.6 / 1.86 | 0.57 / −22.9 / 2.56 | 0.46 / −31.0 / 1.71 | 0.52 / −28.2 / 2.28 |
| Europe | Growth | 0.46 / −45.3 / 2.59 | 0.52 / −33.4 / 3.17 | 0.43 / −41.0 / 2.36 | 0.49 / −38.6 / 2.93 |
| Europe | Aggressive | 0.46 / −48.0 / 4.13 | 0.53 / −35.2 / 4.47 | 0.45 / −44.5 / 3.95 | 0.49 / −41.5 / 4.27 |
| India | Conservative | 0.40 / −13.5 / 0.65 | 0.46 / −7.6 / 1.03 | 0.35 / −13.5 / 0.41 | 0.42 / −9.8 / 0.84 |
| India | Balanced | 0.37 / −24.8 / 1.03 | 0.43 / −15.1 / 1.53 | 0.33 / −24.8 / 0.67 | 0.40 / −20.3 / 1.30 |
| India | Growth | 0.37 / −33.8 / 1.68 | 0.41 / −24.0 / 2.12 | 0.32 / −33.8 / 1.15 | 0.38 / −29.7 / 1.80 |
| India | Aggressive | 0.37 / −42.4 / 3.17 | 0.40 / −31.2 / 3.24 | 0.31 / −42.4 / 2.36 | 0.36 / −38.0 / 2.91 |

Table: Table A1. All profiles: Sharpe / max drawdown % / CE % at the profile's γ (t35).

*Note.* Net of 10 bp; holding months Jan 2006 to Nov 2026.

| Region | Profile | S2 − S1 | S3 − S1 | S1 − S0 | S2 − S0 |
|---------|---------------|----------------------------:|----------------------------:|----------------------------:|----------------------------:|
| US | Conservative | +0.060 [−0.035 to +0.189] | +0.044 [−0.013 to +0.118] | −0.078 [−0.246 to +0.054] | −0.018 [−0.082 to +0.040] |
| US | Balanced | +0.014 [−0.047 to +0.091] | +0.013 [−0.021 to +0.056] | −0.028 [−0.147 to +0.068] | −0.014 [−0.080 to +0.045] |
| US | Growth | +0.002 [−0.045 to +0.054] | +0.002 [−0.031 to +0.041] | −0.014 [−0.126 to +0.069] | −0.013 [−0.085 to +0.049] |
| US | Aggressive | −0.003 [−0.050 to +0.053] | +0.017 [−0.014 to +0.057] | −0.005 [−0.099 to +0.067] | −0.008 [−0.063 to +0.042] |
| Europe | Conservative | −0.115 [−0.210 to −0.012] | −0.039 [−0.101 to +0.024] | +0.097 [−0.015 to +0.202] | −0.018 [−0.065 to +0.023] |
| Europe | Balanced | −0.112 [−0.176 to −0.036] | −0.043 [−0.087 to +0.004] | +0.091 [−0.000 to +0.172] | −0.020 [−0.068 to +0.021] |
| Europe | Growth | −0.084 [−0.132 to −0.030] | −0.030 [−0.067 to +0.009] | +0.064 [−0.016 to +0.133] | −0.021 [−0.069 to +0.021] |
| Europe | Aggressive | −0.081 [−0.132 to −0.021] | −0.041 [−0.079 to −0.001] | +0.074 [−0.005 to +0.142] | −0.007 [−0.046 to +0.024] |
| India | Conservative | −0.107 [−0.220 to +0.022] | −0.034 [−0.099 to +0.036] | +0.056 [−0.074 to +0.167] | −0.051 [−0.092 to −0.010] |
| India | Balanced | −0.104 [−0.193 to +0.002] | −0.030 [−0.085 to +0.028] | +0.055 [−0.048 to +0.144] | −0.050 [−0.087 to −0.011] |
| India | Growth | −0.093 [−0.152 to −0.014] | −0.034 [−0.069 to +0.009] | +0.041 [−0.033 to +0.102] | −0.052 [−0.092 to −0.010] |
| India | Aggressive | −0.089 [−0.144 to −0.019] | −0.041 [−0.075 to −0.002] | +0.034 [−0.030 to +0.092] | −0.056 [−0.099 to −0.010] |

Table: Table A2. All profiles: Sharpe differences with 90% CIs (t36).

*Note.* CE differences for every row are in t36 and Figure 3.

| Real-asset option | Region | Strategy | Sharpe | Max DD % | CE % |
|------------------------|---------|----------------------|---------:|-----------:|-------:|
| (b) 10% comm, 0% gold | US | S0 Buy-and-hold SAA | 0.58 | −36.5 | 2.82 |
| (b) 10% comm, 0% gold | US | S1 Human rules | 0.56 | −26.3 | 2.58 |
| (b) 10% comm, 0% gold | US | S2 AI | 0.57 | −29.7 | 2.69 |
| (b) 10% comm, 0% gold | US | S3 Man + Machine | 0.57 | −28.1 | 2.71 |
| (b) 10% comm, 0% gold | Europe | S0 Buy-and-hold SAA | 0.41 | −37.0 | 1.27 |
| (b) 10% comm, 0% gold | Europe | S1 Human rules | 0.51 | −25.0 | 2.15 |
| (b) 10% comm, 0% gold | Europe | S2 AI | 0.39 | −32.8 | 1.18 |
| (b) 10% comm, 0% gold | Europe | S3 Man + Machine | 0.46 | −30.2 | 1.78 |
| (b) 10% comm, 0% gold | India | S0 Buy-and-hold SAA | 0.32 | −26.8 | 0.51 |
| (b) 10% comm, 0% gold | India | S1 Human rules | 0.37 | −16.7 | 1.11 |
| (b) 10% comm, 0% gold | India | S2 AI | 0.26 | −26.8 | 0.15 |
| (b) 10% comm, 0% gold | India | S3 Man + Machine | 0.33 | −22.5 | 0.81 |
| (c) 0% comm, 10% gold | US | S0 Buy-and-hold SAA | 0.70 | −31.5 | 3.98 |
| (c) 0% comm, 10% gold | US | S1 Human rules | 0.67 | −22.8 | 3.44 |
| (c) 0% comm, 10% gold | US | S2 AI | 0.69 | −26.7 | 3.72 |
| (c) 0% comm, 10% gold | US | S3 Man + Machine | 0.68 | −24.9 | 3.68 |
| (c) 0% comm, 10% gold | Europe | S0 Buy-and-hold SAA | 0.53 | −32.1 | 2.37 |
| (c) 0% comm, 10% gold | Europe | S1 Human rules | 0.58 | −22.6 | 2.64 |
| (c) 0% comm, 10% gold | Europe | S2 AI | 0.51 | −29.1 | 2.19 |
| (c) 0% comm, 10% gold | Europe | S3 Man + Machine | 0.56 | −26.9 | 2.57 |
| (c) 0% comm, 10% gold | India | S0 Buy-and-hold SAA | 0.43 | −22.0 | 1.54 |
| (c) 0% comm, 10% gold | India | S1 Human rules | 0.48 | −14.6 | 1.87 |
| (c) 0% comm, 10% gold | India | S2 AI | 0.39 | −22.0 | 1.19 |
| (c) 0% comm, 10% gold | India | S3 Man + Machine | 0.46 | −18.4 | 1.74 |

Table: Table A3. Real-asset toggles, Balanced profile (t41).

*Note.* Main specification (a) is 5% commodities and 5% gold (Table 4).

| Hypothesis | Region | Excl. zero at 90% | Excl. zero at 95% | Excl. zero at 99% | Rows |
|-----------------------|---------|--------------------:|--------------------:|--------------------:|-------:|
| H1 | US | 0 | 0 | 0 | 1 |
| H1 | Europe | 1 | 1 | 1 | 1 |
| H1 | India | 0 | 0 | 0 | 1 |
| H2 | US | 1 | 0 | 0 | 16 |
| H2 | Europe | 8 | 3 | 2 | 16 |
| H2 | India | 4 | 2 | 0 | 16 |
| H3 | US | 0 | 0 | 0 | 16 |
| H3 | Europe | 0 | 0 | 0 | 16 |
| H3 | India | 8 | 8 | 0 | 16 |
| H3 (S0 vs benchmark) | US | 0 | 0 | 0 | 16 |
| H3 (S0 vs benchmark) | Europe | 2 | 0 | 0 | 16 |
| H3 (S0 vs benchmark) | India | 3 | 2 | 1 | 16 |

Table: Table A4. Intervals that exclude zero at 90%, 95% and 99% (t50; added after the results, D58).

*Note.* Same 2,000 bootstrap draws as t34e and t36; rows = Sharpe and CE comparisons per profile (H1: one Brier row). The 90% level is the pre-registered primary test.

<!-- /TABLE:annexA -->
## Annex B. v1 global design (robustness)

<!-- TABLE:annexB -->

| Profile | Strategy | Sharpe | CAGR % | Vol % | Max DD % | CE % |
|---------------|----------------------------------|---------:|---------:|--------:|-----------:|-------:|
| Conservative | Strategic | 0.53 | 5.3 | 6.9 | −21.4 | 1.31 |
| Conservative | Full (main) | 0.50 | 5.2 | 7.2 | −17.3 | 1.02 |
| Conservative | Full, whole-portfolio VT | 0.46 | 4.9 | 7.4 | −18.3 | 0.67 |
| Balanced | Strategic | 0.54 | 6.4 | 9.3 | −33.5 | 2.38 |
| Balanced | Full (main) | 0.51 | 6.4 | 9.7 | −28.1 | 2.11 |
| Balanced | Full, whole-portfolio VT | 0.48 | 6.1 | 9.8 | −28.4 | 1.81 |
| Growth | Strategic | 0.52 | 7.5 | 12.0 | −44.4 | 3.38 |
| Growth | Full (main) | 0.49 | 7.8 | 13.7 | −42.2 | 3.00 |
| Growth | Full, whole-portfolio VT | 0.48 | 7.6 | 13.7 | −41.0 | 2.82 |
| Aggressive | Strategic | 0.52 | 8.3 | 14.2 | −51.4 | 5.31 |
| Aggressive | Full (main) | 0.49 | 8.4 | 15.7 | −48.2 | 5.17 |
| Aggressive | Full, whole-portfolio VT | 0.48 | 8.3 | 15.6 | −46.4 | 5.06 |
| Benchmark | 60/40 | 0.64 | 7.8 | 9.8 | −32.6 | 3.44 |
| Benchmark | 1/N | 0.44 | 6.4 | 12.0 | −44.5 | 0.95 |
| Benchmark | RP | 0.46 | 4.2 | 5.8 | −19.5 | 1.63 |
| Benchmark | baseline_v1 (VT: GBM + regimes) | 0.48 | 6.4 | 10.7 | −27.9 | 1.69 |

Table: Table B1. v1 global design (frozen at d727a9e): one USD investor, nine global asset classes, volatility targeting with ML forecasts.

*Note.* From outputs/tables/t15a. Same holding window, 10 bp costs.

<!-- /TABLE:annexB -->
## Annex C. Decision log summary (D27 onward)

<!-- TABLE:annexC -->

| Decision | Summary |
|-----------|---------------------------------------------------------------|
| D27 | Quadrants. Each input → surprise (vs expectation if one exists, else growth rates vs their trailing 36-month mean; survey/diffusion/CLI levels used as … |
| D28 | Regimes. US: existing filtered GMM unchanged. Europe and India: the same GMM code on regional inputs (equity 21-day return and log realised … |
| D29 | P(bucket beats cash next month). Target: next-month return in local currency > local cash (global buckets in USD). Twins = Laplace-smoothed expanding … |
| D30 | Vol models on weekly returns (D18). Target: annualised realised vol over the next 4 weeks. EWMA weekly λ = 0.734 (same 11.2-day … |
| D31 | Profile engine. Equity split 60/25/15 US/EU/IN, tilted by 10 pp·(2p−1) per region, demeaned, clipped ≥ 0. Home bonds and cash (USD investor: … |
| D32 | Evaluation: holding months Jan 2006 → Nov 2026 for every strategy; turnover vs drifted weights; costs on non-cash legs; certainty-equivalent = 12·mean(excess) … |
| D33 | Small choices made while building: India IP and CPI use IMF IFS only (the FRED copies end earlier, so they add nothing); … |
| D34 | Bug fix (numerical, not a method change): The no-look-ahead test flagged 6 GBM vol forecasts (Dec 2005) and 3 gate losses that … |
| D35 | Dev confirms D24–D33 as written (the "provisional" flags on D24–D33 are lifted). Disclosure: in v1, "alternatives" = MERFX only |
| D36 | Post-hoc redesign (v2) after the v1 results, by Dev: regional home investors and a human-vs-AI test. New question: "Can AI identify market … |
| D37 | Investors and currency: Three home investors: US (USD), Europe (EUR), India (INR). Each holds home equity, home government bonds, home cash, plus … |
| D38 | Assets: (monthly holding returns, D25 timing, data ≤ decision date). Equity: EQ_US (MSCI USA net TR, USD); EQ_EU (MSCI Europe net TR, … |
| D39 | Profiles (all regions): Conservative σ\* 7%, equity 10–40%, TAA band ±10 pp, cash 10%, γ 10, max-DD −12%. Balanced σ\* 10%, 30–60%, … |
| D40 | SAA (buy-and-hold): At each annual IPS review (December decision date, effective January; first review Dec 2005), using monthly home-currency returns with all … |
| D41 | Strategies: (each region × profile). Moves only within: equity = SAA ± band (clipped ≥ 0); duration: up to one third of … |
| D42 | Real-asset toggles: (dashboard + robustness, not main): (a) main 5% commodities + 5% gold; (b) 10% commodities + 0% gold; (c) 0% … |
| D43 | H1 classification test: Target: next-month turbulence per region = local equity monthly return in the bottom 20% of its expanding history OR … |
| D44 | Evaluation: Per region × profile × strategy: CAGR, vol, Sharpe, Sortino, MaxDD, CE at profile γ, turnover, cost drag. Block-bootstrap 90% CIs … |
| D45 | Forward view: the v1 block-bootstrap Monte Carlo per region × profile × strategy, conditional on today's regime as in D32, 5-year horizon, … |
| D46 | Today: at the last decision date, per region: human phase, AI P_turb, every score, and S0–S3 weights for each profile (outputs/v2/dashboard/today.json) |
| D47 | Speed choices: no new Chronos runs (v2 ML vol = HAR and GBM, gated against the EWMA twin; "Chronos not rerun for … |
| D48 | Implementation details not settled by D37–D47, chosen as the most conservative on look-ahead and the simplest, before any v2 performance number. (a) … |
| D49 | Bug fix (reproducibility, not a method change), found by the v2 look-ahead test after the first full v2 run: statsmodels `MarkovRegression.fit(search_reps=20)` draws … |
| D50 | Tier 2 implementation choices (T10–T14), logged before each table was run: (a) monthly USD total returns from month-end prices (MERFX, ARBFX, CVSIX, … |
| D51 | Dev confirms D48 (a)–(o), D49, D50 (a)–(f) as written (their "provisional" flags are lifted) |
| D52 | Bug fix (v2 only), logged before the rerun: holiday NaNs propagated through 21-day rolling windows: Cause (checked on the bundle): B["daily"] is … |
| D53 | India medium bond: completes D38, which specified Indian tenor indices as first choice; NSE was tried, CCIL was not: Try the CCIL … |
| D54 | Chronos cache check: Did the v1 Chronos cache (`outputs/cache/chronos_vol.pkl`) change in content when T14 rebuilt v1? The cache is gitignored (not tracked), … |
| D55 | Dashboard (Part B) choices, logged before building; display only, no frozen number changes: (a) the site and the Gemini input show the … |
| D56 | Dashboard choices made while building (display only): (i) in the Gemini validator: it is the name of strategy S0 in DATA, and … |
| D57 | Dev confirms D55 (a)–(h) and D56 (i)–(l) as written |
| D58 | Confidence-level robustness (added after results; does not change pre-registered inference): The 90% CIs (D44) remain the primary test. t50 reports 95% and … |
| D59 | Dashboard design refresh: (presentation only; no data, logic or number changes) |
| D60 | t50 hypothesis mapping, made while building Part A (logged after the t50 run; display grouping only, no number depends on it): H1 … |
| D61 | Paper build (CP4), logged before writing: (a) Word-count rule: whitespace-separated tokens of the body text of sections 2–6 (Introduction to Use of … |

Table: Table C1. Decision log, D27 onward (one line each).

*Note.* Full text in DECISIONS.md (project folder). Earlier provisional decisions were confirmed by the author (D35, D51, D57); D60 and D61 are provisional.

<!-- /TABLE:annexC -->
## Annex D. Reproducibility

Frozen commits: v1 d727a9e; v2 pre-registration 823c828; v2.1 freeze a894a95; dashboard v1 3d71438; t50 2a87703; dashboard v2 design 6c9f4c2. From the repository root: `pip install -r requirements.txt`; the download scripts `01_download_data.py` to `06_download_v2.py` fetch the public data (licensed files must be re-downloaded and checked against `data/SHA256.txt`); `python run_all.py` rebuilds v1 (5 to 13 minutes), `python run_all.py --v2` rebuilds v2 including the placebo (about 15 minutes), `python -m src.v2_ci_levels` rebuilds t50, `python run_all.py --dashboard` rebuilds the dashboard data, `python -m tests.test_no_lookahead` runs the look-ahead test (about 10 minutes), and `python paper/build_paper.py` rebuilds this paper's tables, .docx and .pdf. Every number in the text is checked against the frozen outputs by `paper/check_paper.py`.

## Annex E. Dashboard

The dashboard (DASHBOARD_URL) is a static site over the frozen v2.1 outputs; it recomputes nothing.

![Figure E1. Dashboard, Today page (1280 × 800).](figures/dashboard_today.png){width=90%}

![Figure E2. Dashboard, Human vs AI page (1280 × 800).](figures/dashboard_strategies.png){width=90%}
