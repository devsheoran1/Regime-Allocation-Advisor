# Fact sheet (numbers only; generated from the frozen outputs, 8 Dec 2026)

Public names used on the site (9 Dec 2026): base portfolio (was strategic mix / buy-and-hold), cycle-based tilt (was Clock rules), AI-guided tilt record-checked / always on (was AI ranking with safety gate / always on). Numbers and table names are unchanged.

Table names are files in `code/outputs/v2/tables/`. S0 = Base portfolio, S1 = Human analyst, S2 = AI model, S3 = Human + AI. Intervals are 90% unless labelled.

## 1. Data and sample
- Home investors: US (USD), Europe (EUR), India (INR) [D37]
- Holding months: 2006-01 to 2026-11 (251 months); decision dates Dec 2005 to Oct 2026 [strategies.json; CHECKPOINTS 2d]
- Decision date: second-to-last US trading day; trade at month-end close; hold next calendar month [D25]
- Transaction cost: 10 bp per unit of turnover; 25 and 50 bp as robustness [D41]
- Equity: MSCI USA / Europe / India net TR [D38]
- Government bonds: US VFISX, VFITX, VUSTX; Europe 2y/5y/10y Bund yield-built TR; India short = cash-like 3-month rate, long = Nifty 10y G-Sec TRI (yield proxy before 2011-02), no medium [D38, D24]
- Global sleeves, unhedged: PCRIX, GLD, alternatives = 25% MERFX + 25% ARBFX + 50% CVSIX [D38]
- Cash: ^IRX (USD); 3-month German interbank (EUR); 3-month interbank rate (OECD, via FRED INDIR3TIB01STM), call money before (INR) [D24, relabelled by D75]
- India cash series: INDIR3TIB01STM is the OECD 3-month interbank rate for India, not a 91-day T-bill; D24, D38 and D50 say "91-day T-bill" and D75 supersedes that label (numbers unchanged). RBI DBIE is not a data source (D12, D20, D75).
- Forward fill at most 3 days, no backfill; holiday fix for 21-day windows [D52]
- ADF at 5% (levels): 206 of 226 inputs reject a unit root [t43_adf]

First and last month by held asset [t30d_regional_coverage]

| region   | asset   | what                              | first month   | last month   | months   |
|:---------|:--------|:----------------------------------|:--------------|:-------------|:---------|
| US       | EQ      | Home equity                       | 2001-01       | 2026-11      | 311      |
| US       | BD_S    | Short govt bond                   | 1995-02       | 2026-11      | 382      |
| US       | BD_M    | Medium govt bond                  | 1995-02       | 2026-11      | 382      |
| US       | BD_L    | Long govt bond                    | 1995-02       | 2026-11      | 382      |
| US       | COMM    | Commodities (PCRIX)               | 2002-08       | 2026-11      | 292      |
| US       | GOLD    | Gold (GLD)                        | 2004-12       | 2026-11      | 264      |
| US       | ALT     | Alternatives (arb blend)          | 2000-10       | 2026-11      | 314      |
| US       | CASH    | Home cash                         | 1995-02       | 2026-11      | 382      |
| US       | ALL     | first month with every held asset | 2004-12       | –            | –        |
| EU       | EQ      | Home equity                       | 2001-01       | 2026-11      | 311      |
| EU       | BD_S    | Short govt bond                   | 1997-09       | 2026-11      | 351      |
| EU       | BD_M    | Medium govt bond                  | 1997-09       | 2026-11      | 351      |
| EU       | BD_L    | Long govt bond                    | 1997-09       | 2026-11      | 351      |
| EU       | COMM    | Commodities (PCRIX)               | 2002-08       | 2026-11      | 292      |
| EU       | GOLD    | Gold (GLD)                        | 2004-12       | 2026-11      | 264      |
| EU       | ALT     | Alternatives (arb blend)          | 2000-10       | 2026-11      | 314      |
| EU       | CASH    | Home cash                         | 1995-02       | 2026-11      | 382      |
| EU       | ALL     | first month with every held asset | 2004-12       | –            | –        |
| IN       | EQ      | Home equity                       | 2001-01       | 2026-11      | 311      |
| IN       | BD_S    | Short govt bond                   | 1995-02       | 2026-11      | 382      |
| IN       | BD_M    | Medium govt bond                  | –             | –            | 0        |
| IN       | BD_L    | Long govt bond                    | 2005-01       | 2026-11      | 263      |
| IN       | COMM    | Commodities (PCRIX)               | 2002-08       | 2026-11      | 292      |
| IN       | GOLD    | Gold (GLD)                        | 2004-12       | 2026-11      | 264      |
| IN       | ALT     | Alternatives (arb blend)          | 2000-10       | 2026-11      | 314      |
| IN       | CASH    | Home cash                         | 1995-02       | 2026-11      | 382      |
| IN       | ALL     | first month with every held asset | 2005-01       | –            | –        |

## 2. Profiles [D39]

| profile      | target vol   | equity range   | tactical band   | cash   | gamma   | max drawdown limit   |
|:-------------|:-------------|:---------------|:----------------|:-------|:--------|:---------------------|
| Conservative | 7%           | 10–40%         | ±10 pp          | 10%    | 10      | −12%                 |
| Balanced     | 10%          | 30–60%         | ±15 pp          | 5%     | 6       | −22%                 |
| Growth       | 13%          | 50–80%         | ±15 pp          | 5%     | 4       | −32%                 |
| Aggressive   | 16%          | 65–85%         | ±20 pp          | 0%     | 2       | −42%                 |

- Commodities, gold, alternatives: strategic 5% each, tactical range 0–10% each [D39]
- Base portfolio reviewed each December [D40]

## 3. Strategies and benchmarks
- S0 Base portfolio: annual base portfolio, rebalanced monthly, no tilts [D40]
- S1 Human analyst: Lumholdt four phases + inflation overlay + stress override + trend filter + risk check [D41]
- S2 AI model: regional Gaussian mixture + gated logistic/GBM return models + gated ML volatility; equity and alternatives capped at neutral if P_turb > 0.5 [D41]
- S3 Human + AI: average of S1 and S2 scores [D41]
- 60/40: home equity / home medium bond (India long) [D41]
- Diversified 60/20: 60 equity, 20 medium bond, 5 each commodities, gold, alternatives, cash [D41]
- Permanent (All-weather): 25 each equity, long bond, gold, cash [D41]
- 1/N: equal weight over equity, bond buckets, commodities, gold, alternatives [D41]
- Risk parity: equal risk contribution over the same assets [D41, D48i]

Regime and phase shares [t31a_regime_phase_summary]

| region   | classifier   | state           | months   | % of months   | avg duration (months)   |
|:---------|:-------------|:----------------|:---------|:--------------|:------------------------|
| US       | AI regime    | Calm            | 193      | 76.9          | 9.7                     |
| US       | AI regime    | Turbulent       | 58       | 23.1          | 3.1                     |
| US       | Human phase  | Recovery        | 54       | 21.5          | 2.1                     |
| US       | Human phase  | Expansion       | 78       | 31.1          | 2.8                     |
| US       | Human phase  | Slowdown        | 33       | 13.1          | 1.7                     |
| US       | Human phase  | Downturn        | 86       | 34.3          | 2.5                     |
| EU       | AI regime    | Calm            | 185      | 73.7          | 4.1                     |
| EU       | AI regime    | Turbulent       | 66       | 26.3          | 1.5                     |
| EU       | Human phase  | Recovery        | 60       | 23.9          | 3.8                     |
| EU       | Human phase  | Expansion       | 70       | 27.9          | 6.4                     |
| EU       | Human phase  | Slowdown        | 59       | 23.5          | 5.9                     |
| EU       | Human phase  | Downturn        | 62       | 24.7          | 3.9                     |
| IN       | AI regime    | Calm            | 197      | 78.5          | 5.6                     |
| IN       | AI regime    | Turbulent       | 54       | 21.5          | 1.5                     |
| IN       | Human phase  | Recovery        | 59       | 23.5          | 2.1                     |
| IN       | Human phase  | Expansion       | 59       | 23.5          | 1.7                     |
| IN       | Human phase  | Slowdown        | 32       | 12.7          | 2.1                     |
| IN       | Human phase  | Downturn        | 83       | 33.1          | 2.2                     |
| IN       | Human phase  | Neutral (stale) | 18       | 7.2           | 18.0                    |

## 4. H1: turbulence forecasts

All forecasts and targets [t34_h1_classification]

| region   | target                                  | forecast                               | months   | event rate   | Brier   | Brier (base rate)   | Brier skill vs base rate   | hit rate   |
|:---------|:----------------------------------------|:---------------------------------------|:---------|:-------------|:--------|:--------------------|:---------------------------|:-----------|
| US       | next-month turbulence                   | Human: phase hit rate                  | 250      | 0.268        | 0.207   | 0.205               | -0.010                     | 0.732      |
| US       | next-month turbulence                   | AI: GMM P_turb                         | 250      | 0.268        | 0.209   | 0.205               | -0.020                     | 0.756      |
| US       | next-month turbulence                   | AI: Markov switching (filtered)        | 250      | 0.268        | 0.355   | 0.205               | -0.733                     | 0.536      |
| US       | next-month turbulence                   | Twin: VIX > 25 hit rate (v1)           | 250      | 0.268        | 0.184   | 0.205               | 0.103                      | 0.756      |
| US       | sign of next-month equity excess return | Human: phase hit rate                  | 251      | 0.649        | 0.237   | 0.232               | -0.023                     | 0.598      |
| US       | sign of next-month equity excess return | AI: S2 p_eq (0.5 when gate off)        | 251      | 0.649        | 0.248   | 0.232               | -0.071                     | 0.375      |
| US       | sign of next-month equity excess return | AI: ML always on (LR+GBM mean, shrunk) | 251      | 0.649        | 0.250   | 0.232               | -0.078                     | 0.546      |
| US       | sign of next-month equity excess return | AI: GMM state hit rate                 | 251      | 0.649        | 0.234   | 0.232               | -0.010                     | 0.649      |
| US       | sign of next-month equity excess return | AI: Markov state hit rate              | 225      | 0.658        | 0.231   | 0.230               | -0.006                     | 0.631      |
| EU       | next-month turbulence                   | Human: phase hit rate                  | 250      | 0.204        | 0.166   | 0.168               | 0.012                      | 0.796      |
| EU       | next-month turbulence                   | AI: GMM P_turb                         | 250      | 0.204        | 0.234   | 0.168               | -0.394                     | 0.692      |
| EU       | next-month turbulence                   | AI: Markov switching (filtered)        | 250      | 0.204        | 0.252   | 0.168               | -0.505                     | 0.676      |
| EU       | next-month turbulence                   | Twin: VIX > 25 hit rate (v1)           | 250      | 0.204        | 0.158   | 0.168               | 0.056                      | 0.788      |
| EU       | sign of next-month equity excess return | Human: phase hit rate                  | 251      | 0.594        | 0.246   | 0.243               | -0.011                     | 0.578      |
| EU       | sign of next-month equity excess return | AI: S2 p_eq (0.5 when gate off)        | 251      | 0.594        | 0.250   | 0.243               | -0.028                     | 0.410      |
| EU       | sign of next-month equity excess return | AI: ML always on (LR+GBM mean, shrunk) | 251      | 0.594        | 0.246   | 0.243               | -0.012                     | 0.542      |
| EU       | sign of next-month equity excess return | AI: GMM state hit rate                 | 251      | 0.594        | 0.247   | 0.243               | -0.013                     | 0.590      |
| EU       | sign of next-month equity excess return | AI: Markov state hit rate              | 225      | 0.591        | 0.250   | 0.243               | -0.027                     | 0.578      |
| IN       | next-month turbulence                   | Human: phase hit rate                  | 232      | 0.241        | 0.193   | 0.187               | -0.033                     | 0.759      |
| IN       | next-month turbulence                   | AI: GMM P_turb                         | 250      | 0.232        | 0.215   | 0.181               | -0.186                     | 0.712      |
| IN       | next-month turbulence                   | AI: Markov switching (filtered)        | 250      | 0.232        | 0.214   | 0.181               | -0.180                     | 0.728      |
| IN       | next-month turbulence                   | Twin: VIX > 25 hit rate (v1)           | 250      | 0.232        | 0.175   | 0.181               | 0.035                      | 0.752      |
| IN       | sign of next-month equity excess return | Human: phase hit rate                  | 233      | 0.592        | 0.238   | 0.243               | 0.021                      | 0.622      |
| IN       | sign of next-month equity excess return | AI: S2 p_eq (0.5 when gate off)        | 251      | 0.582        | 0.250   | 0.245               | -0.022                     | 0.418      |
| IN       | sign of next-month equity excess return | AI: ML always on (LR+GBM mean, shrunk) | 251      | 0.582        | 0.250   | 0.245               | -0.020                     | 0.534      |
| IN       | sign of next-month equity excess return | AI: GMM state hit rate                 | 251      | 0.582        | 0.248   | 0.245               | -0.012                     | 0.582      |
| IN       | sign of next-month equity excess return | AI: Markov state hit rate              | 225      | 0.560        | 0.249   | 0.250               | 0.002                      | 0.542      |

Bootstrap differences, negative = first is better [t34e_h1_bootstrap]

| region   | comparison                   | months   | diff   | 90% CI low   | 90% CI high   | P(diff >= 0)   |
|:---------|:-----------------------------|:---------|:-------|:-------------|:--------------|:---------------|
| US       | Brier GMM - Brier Human      | 250      | 0.002  | -0.033       | 0.039         | 0.552          |
| US       | Brier VIX twin - Brier Human | 250      | -0.023 | -0.038       | -0.009        | 0.004          |
| US       | Brier VIX twin - Brier GMM   | 250      | -0.025 | -0.058       | 0.006         | 0.087          |
| EU       | Brier GMM - Brier Human      | 250      | 0.068  | 0.038        | 0.097         | 1.000          |
| EU       | Brier VIX twin - Brier Human | 250      | -0.007 | -0.024       | 0.008         | 0.242          |
| EU       | Brier VIX twin - Brier GMM   | 250      | -0.075 | -0.100       | -0.048        | 0.000          |
| IN       | Brier GMM - Brier Human      | 232      | 0.023  | -0.001       | 0.062         | 0.944          |
| IN       | Brier VIX twin - Brier Human | 232      | -0.013 | -0.029       | 0.003         | 0.103          |
| IN       | Brier VIX twin - Brier GMM   | 232      | -0.036 | -0.069       | -0.017        | 0.002          |

## 5. H2: AI or blend vs human [t36_bootstrap_differences]

| region   | profile      | comparison   | Sharpe diff   | Sharpe 90% CI low   | Sharpe 90% CI high   | CE diff (bp/yr)   | CE 90% CI low   | CE 90% CI high   |
|:---------|:-------------|:-------------|:--------------|:--------------------|:---------------------|:------------------|:----------------|:-----------------|
| US       | Conservative | S2 - S1      | 0.060         | -0.035              | 0.189                | 39                | -31             | 113              |
| US       | Conservative | S3 - S1      | 0.044         | -0.013              | 0.118                | 28                | -13             | 73               |
| US       | Balanced     | S2 - S1      | 0.014         | -0.047              | 0.091                | 20                | -52             | 91               |
| US       | Balanced     | S3 - S1      | 0.013         | -0.021              | 0.056                | 17                | -25             | 59               |
| US       | Growth       | S2 - S1      | 0.002         | -0.045              | 0.054                | 17                | -48             | 80               |
| US       | Growth       | S3 - S1      | 0.002         | -0.031              | 0.041                | 14                | -30             | 60               |
| US       | Aggressive   | S2 - S1      | -0.003        | -0.050              | 0.053                | 52                | -33             | 131              |
| US       | Aggressive   | S3 - S1      | 0.017         | -0.014              | 0.057                | 52                | 1               | 107              |
| EU       | Conservative | S2 - S1      | -0.115        | -0.210              | -0.012               | -66               | -142            | -6               |
| EU       | Conservative | S3 - S1      | -0.039        | -0.101              | 0.024                | -22               | -66             | 15               |
| EU       | Balanced     | S2 - S1      | -0.112        | -0.176              | -0.036               | -85               | -182            | -11              |
| EU       | Balanced     | S3 - S1      | -0.043        | -0.087              | 0.004                | -29               | -88             | 19               |
| EU       | Growth       | S2 - S1      | -0.084        | -0.132              | -0.030               | -82               | -181            | -4               |
| EU       | Growth       | S3 - S1      | -0.030        | -0.067              | 0.009                | -24               | -91             | 30               |
| EU       | Aggressive   | S2 - S1      | -0.081        | -0.132              | -0.021               | -52               | -166            | 37               |
| EU       | Aggressive   | S3 - S1      | -0.041        | -0.079              | -0.001               | -20               | -93             | 36               |
| IN       | Conservative | S2 - S1      | -0.107        | -0.220              | 0.022                | -62               | -150            | 7                |
| IN       | Conservative | S3 - S1      | -0.034        | -0.099              | 0.036                | -19               | -61             | 16               |
| IN       | Balanced     | S2 - S1      | -0.104        | -0.193              | 0.002                | -86               | -207            | 5                |
| IN       | Balanced     | S3 - S1      | -0.030        | -0.085              | 0.028                | -23               | -84             | 22               |
| IN       | Growth       | S2 - S1      | -0.093        | -0.152              | -0.014               | -97               | -219            | -4               |
| IN       | Growth       | S3 - S1      | -0.034        | -0.069              | 0.009                | -32               | -98             | 15               |
| IN       | Aggressive   | S2 - S1      | -0.089        | -0.144              | -0.019               | -88               | -229            | 15               |
| IN       | Aggressive   | S3 - S1      | -0.041        | -0.075              | -0.002               | -32               | -106            | 21               |

## 6. H3: vs buy-and-hold and benchmarks

Differences [t36_bootstrap_differences]

| region   | profile      | comparison             | Sharpe diff   | Sharpe 90% CI low   | Sharpe 90% CI high   | CE diff (bp/yr)   | CE 90% CI low   | CE 90% CI high   |
|:---------|:-------------|:-----------------------|:--------------|:--------------------|:---------------------|:------------------|:----------------|:-----------------|
| US       | Conservative | S1 - S0                | -0.078        | -0.246              | 0.054                | -49               | -164            | 62               |
| US       | Conservative | S2 - S0                | -0.018        | -0.082              | 0.040                | -10               | -60             | 37               |
| US       | Conservative | S0 - 60/40             | 0.001         | -0.091              | 0.094                | 35                | -92             | 164              |
| US       | Conservative | S0 - Diversified 60/20 | 0.011         | -0.100              | 0.131                | 66                | -84             | 245              |
| US       | Balanced     | S1 - S0                | -0.028        | -0.147              | 0.068                | -39               | -167            | 90               |
| US       | Balanced     | S2 - S0                | -0.014        | -0.080              | 0.045                | -19               | -89             | 47               |
| US       | Balanced     | S0 - 60/40             | -0.012        | -0.083              | 0.054                | -6                | -82             | 60               |
| US       | Balanced     | S0 - Diversified 60/20 | -0.001        | -0.022              | 0.026                | -1                | -22             | 20               |
| US       | Growth       | S1 - S0                | -0.014        | -0.126              | 0.069                | -48               | -195            | 98               |
| US       | Growth       | S2 - S0                | -0.013        | -0.085              | 0.049                | -31               | -126            | 60               |
| US       | Growth       | S0 - 60/40             | -0.037        | -0.152              | 0.076                | 30                | -187            | 205              |
| US       | Growth       | S0 - Diversified 60/20 | -0.026        | -0.074              | 0.023                | 21                | -133            | 146              |
| US       | Aggressive   | S1 - S0                | -0.005        | -0.099              | 0.067                | -96               | -233            | 44               |
| US       | Aggressive   | S2 - S0                | -0.008        | -0.063              | 0.042                | -44               | -128            | 32               |
| US       | Aggressive   | S0 - 60/40             | -0.035        | -0.153              | 0.076                | 142               | -82             | 328              |
| US       | Aggressive   | S0 - Diversified 60/20 | -0.025        | -0.077              | 0.029                | 119               | -54             | 264              |
| EU       | Conservative | S1 - S0                | 0.097         | -0.015              | 0.202                | 59                | -11             | 149              |
| EU       | Conservative | S2 - S0                | -0.018        | -0.065              | 0.023                | -7                | -37             | 21               |
| EU       | Conservative | S0 - 60/40             | 0.089         | 0.009               | 0.191                | 128               | 7               | 278              |
| EU       | Conservative | S0 - Diversified 60/20 | 0.026         | -0.050              | 0.102                | 89                | -46             | 268              |
| EU       | Balanced     | S1 - S0                | 0.091         | -0.000              | 0.172                | 70                | -27             | 196              |
| EU       | Balanced     | S2 - S0                | -0.020        | -0.068              | 0.021                | -15               | -58             | 30               |
| EU       | Balanced     | S0 - 60/40             | 0.062         | -0.003              | 0.148                | 51                | -12             | 124              |
| EU       | Balanced     | S0 - Diversified 60/20 | -0.001        | -0.007              | 0.009                | -1                | -6              | 7                |
| EU       | Growth       | S1 - S0                | 0.064         | -0.016              | 0.133                | 58                | -53             | 204              |
| EU       | Growth       | S2 - S0                | -0.021        | -0.069              | 0.021                | -23               | -81             | 37               |
| EU       | Growth       | S0 - 60/40             | 0.042         | -0.043              | 0.152                | 52                | -145            | 227              |
| EU       | Growth       | S0 - Diversified 60/20 | -0.022        | -0.062              | 0.024                | -6                | -162            | 116              |
| EU       | Aggressive   | S1 - S0                | 0.074         | -0.005              | 0.142                | 34                | -80             | 182              |
| EU       | Aggressive   | S2 - S0                | -0.007        | -0.046              | 0.024                | -18               | -66             | 27               |
| EU       | Aggressive   | S0 - 60/40             | 0.044         | -0.041              | 0.151                | 135               | -80             | 318              |
| EU       | Aggressive   | S0 - Diversified 60/20 | -0.019        | -0.064              | 0.025                | 70                | -110            | 204              |
| IN       | Conservative | S1 - S0                | 0.056         | -0.074              | 0.167                | 38                | -34             | 121              |
| IN       | Conservative | S2 - S0                | -0.051        | -0.092              | -0.010               | -24               | -48             | -4               |
| IN       | Conservative | S0 - 60/40             | 0.067         | -0.042              | 0.183                | 450               | 143             | 859              |
| IN       | Conservative | S0 - Diversified 60/20 | 0.027         | -0.056              | 0.111                | 387               | 76              | 800              |
| IN       | Balanced     | S1 - S0                | 0.055         | -0.048              | 0.144                | 50                | -43             | 162              |
| IN       | Balanced     | S2 - S0                | -0.050        | -0.087              | -0.011               | -36               | -69             | -7               |
| IN       | Balanced     | S0 - 60/40             | 0.041         | -0.042              | 0.135                | 165               | 5               | 360              |
| IN       | Balanced     | S0 - Diversified 60/20 | 0.002         | -0.038              | 0.047                | 109               | -33             | 307              |
| IN       | Growth       | S1 - S0                | 0.041         | -0.033              | 0.102                | 44                | -48             | 158              |
| IN       | Growth       | S2 - S0                | -0.052        | -0.092              | -0.010               | -53               | -100            | -9               |
| IN       | Growth       | S0 - 60/40             | 0.040         | -0.035              | 0.119                | 67                | -24             | 160              |
| IN       | Growth       | S0 - Diversified 60/20 | 0.001         | -0.019              | 0.022                | 15                | -26             | 74               |
| IN       | Aggressive   | S1 - S0                | 0.034         | -0.030              | 0.092                | 7                 | -107            | 139              |
| IN       | Aggressive   | S2 - S0                | -0.056        | -0.099              | -0.010               | -81               | -157            | -12              |
| IN       | Aggressive   | S0 - 60/40             | 0.033         | -0.043              | 0.108                | 55                | -78             | 157              |
| IN       | Aggressive   | S0 - Diversified 60/20 | -0.007        | -0.027              | 0.015                | 6                 | -63             | 60               |

Performance, every profile, strategies and benchmarks [t35_headline]

| region   | profile      | strategy                     | CAGR %   | Vol %   | Sharpe   | Sortino   | Max DD %   | CE at profile gamma %   | Turnover /yr   | Cost drag %/yr   |
|:---------|:-------------|:-----------------------------|:---------|:--------|:---------|:----------|:-----------|:------------------------|:---------------|:-----------------|
| US       | Conservative | S0 base portfolio          | 6.34     | 7.14    | 0.66     | 0.85      | -22.44     | 2.16                    | 0.23           | 0.02             |
| US       | Conservative | S1 Human rules               | 5.41     | 6.49    | 0.58     | 0.74      | -15.11     | 1.67                    | 2.87           | 0.29             |
| US       | Conservative | S2 AI                        | 5.87     | 6.60    | 0.64     | 0.80      | -18.14     | 2.05                    | 0.39           | 0.04             |
| US       | Conservative | S3 Man + Machine             | 5.76     | 6.59    | 0.63     | 0.79      | -16.29     | 1.95                    | 1.54           | 0.15             |
| US       | Conservative | Benchmark: 60/40             | 7.62     | 9.24    | 0.66     | 0.87      | -30.54     | 1.81                    | 0.20           | 0.02             |
| US       | Conservative | Benchmark: Diversified 60/20 | 7.93     | 9.94    | 0.65     | 0.85      | -33.90     | 1.50                    | 0.20           | 0.02             |
| US       | Conservative | Benchmark: Permanent         | 6.60     | 7.25    | 0.69     | 1.01      | -16.06     | 2.35                    | 0.24           | 0.02             |
| US       | Conservative | Benchmark: 1/N               | 5.20     | 6.55    | 0.55     | 0.75      | -16.75     | 1.45                    | 0.26           | 0.03             |
| US       | Conservative | Benchmark: Risk parity       | 3.20     | 3.15    | 0.48     | 0.61      | -9.96      | 1.00                    | 2.15           | 0.22             |
| US       | Balanced     | S0 base portfolio          | 7.88     | 9.87    | 0.65     | 0.85      | -34.02     | 3.46                    | 0.22           | 0.02             |
| US       | Balanced     | S1 Human rules               | 6.68     | 8.27    | 0.62     | 0.80      | -24.69     | 3.07                    | 2.34           | 0.23             |
| US       | Balanced     | S2 AI                        | 7.25     | 9.04    | 0.63     | 0.80      | -28.20     | 3.27                    | 0.44           | 0.04             |
| US       | Balanced     | S3 Man + Machine             | 7.13     | 8.84    | 0.63     | 0.81      | -26.65     | 3.24                    | 1.37           | 0.14             |
| US       | Balanced     | Benchmark: 60/40             | 7.62     | 9.24    | 0.66     | 0.87      | -30.54     | 3.52                    | 0.20           | 0.02             |
| US       | Balanced     | Benchmark: Diversified 60/20 | 7.93     | 9.94    | 0.65     | 0.85      | -33.90     | 3.47                    | 0.20           | 0.02             |
| US       | Balanced     | Benchmark: Permanent         | 6.60     | 7.25    | 0.69     | 1.01      | -16.06     | 3.39                    | 0.24           | 0.02             |
| US       | Balanced     | Benchmark: 1/N               | 5.20     | 6.55    | 0.55     | 0.75      | -16.75     | 2.30                    | 0.26           | 0.03             |
| US       | Balanced     | Benchmark: Risk parity       | 3.20     | 3.15    | 0.48     | 0.61      | -9.96      | 1.20                    | 2.15           | 0.22             |
| US       | Growth       | S0 base portfolio          | 9.19     | 12.76   | 0.62     | 0.82      | -44.51     | 4.67                    | 0.14           | 0.01             |
| US       | Growth       | S1 Human rules               | 7.87     | 10.64   | 0.61     | 0.79      | -34.98     | 4.19                    | 1.64           | 0.16             |
| US       | Growth       | S2 AI                        | 8.38     | 11.58   | 0.61     | 0.78      | -37.25     | 4.36                    | 0.49           | 0.05             |
| US       | Growth       | S3 Man + Machine             | 8.28     | 11.36   | 0.61     | 0.78      | -36.32     | 4.34                    | 1.05           | 0.10             |
| US       | Growth       | Benchmark: 60/40             | 7.62     | 9.24    | 0.66     | 0.87      | -30.54     | 4.37                    | 0.20           | 0.02             |
| US       | Growth       | Benchmark: Diversified 60/20 | 7.93     | 9.94    | 0.65     | 0.85      | -33.90     | 4.46                    | 0.20           | 0.02             |
| US       | Growth       | Benchmark: Permanent         | 6.60     | 7.25    | 0.69     | 1.01      | -16.06     | 3.91                    | 0.24           | 0.02             |
| US       | Growth       | Benchmark: 1/N               | 5.20     | 6.55    | 0.55     | 0.75      | -16.75     | 2.73                    | 0.26           | 0.03             |
| US       | Growth       | Benchmark: Risk parity       | 3.20     | 3.15    | 0.48     | 0.61      | -9.96      | 1.30                    | 2.15           | 0.22             |
| US       | Aggressive   | S0 base portfolio          | 9.69     | 13.66   | 0.62     | 0.83      | -46.61     | 6.65                    | 0.11           | 0.01             |
| US       | Aggressive   | S1 Human rules               | 8.33     | 11.25   | 0.62     | 0.82      | -36.84     | 5.69                    | 1.55           | 0.16             |
| US       | Aggressive   | S2 AI                        | 9.07     | 12.72   | 0.61     | 0.80      | -40.63     | 6.20                    | 0.37           | 0.04             |
| US       | Aggressive   | S3 Man + Machine             | 8.99     | 12.08   | 0.63     | 0.84      | -38.83     | 6.21                    | 0.89           | 0.09             |
| US       | Aggressive   | Benchmark: 60/40             | 7.62     | 9.24    | 0.66     | 0.87      | -30.54     | 5.23                    | 0.20           | 0.02             |
| US       | Aggressive   | Benchmark: Diversified 60/20 | 7.93     | 9.94    | 0.65     | 0.85      | -33.90     | 5.45                    | 0.20           | 0.02             |
| US       | Aggressive   | Benchmark: Permanent         | 6.60     | 7.25    | 0.69     | 1.01      | -16.06     | 4.44                    | 0.24           | 0.02             |
| US       | Aggressive   | Benchmark: 1/N               | 5.20     | 6.55    | 0.55     | 0.75      | -16.75     | 3.15                    | 0.26           | 0.03             |
| US       | Aggressive   | Benchmark: Risk parity       | 3.20     | 3.15    | 0.48     | 0.61      | -9.96      | 1.39                    | 2.15           | 0.22             |
| EU       | Conservative | S0 base portfolio          | 4.22     | 6.10    | 0.50     | 0.65      | -22.29     | 1.20                    | 0.21           | 0.02             |
| EU       | Conservative | S1 Human rules               | 4.50     | 5.51    | 0.60     | 0.79      | -12.87     | 1.79                    | 1.66           | 0.17             |
| EU       | Conservative | S2 AI                        | 3.98     | 5.81    | 0.48     | 0.61      | -19.77     | 1.12                    | 0.34           | 0.03             |
| EU       | Conservative | S3 Man + Machine             | 4.39     | 5.73    | 0.56     | 0.73      | -17.26     | 1.57                    | 0.88           | 0.09             |
| EU       | Conservative | Benchmark: 60/40             | 4.47     | 8.41    | 0.41     | 0.56      | -32.75     | -0.09                   | 0.19           | 0.02             |
| EU       | Conservative | Benchmark: Diversified 60/20 | 5.18     | 8.77    | 0.48     | 0.62      | -34.51     | 0.31                    | 0.20           | 0.02             |
| EU       | Conservative | Benchmark: Permanent         | 5.15     | 5.57    | 0.71     | 1.08      | -8.54      | 2.40                    | 0.21           | 0.02             |
| EU       | Conservative | Benchmark: 1/N               | 4.13     | 5.10    | 0.58     | 0.81      | -10.56     | 1.63                    | 0.24           | 0.02             |
| EU       | Conservative | Benchmark: Risk parity       | 1.80     | 2.44    | 0.24     | 0.33      | -6.44      | 0.28                    | 1.85           | 0.19             |
| EU       | Balanced     | S0 base portfolio          | 5.16     | 8.75    | 0.48     | 0.61      | -34.62     | 1.86                    | 0.20           | 0.02             |
| EU       | Balanced     | S1 Human rules               | 5.33     | 7.45    | 0.57     | 0.74      | -22.92     | 2.56                    | 1.44           | 0.14             |
| EU       | Balanced     | S2 AI                        | 4.79     | 8.28    | 0.46     | 0.57      | -31.02     | 1.71                    | 0.39           | 0.04             |
| EU       | Balanced     | S3 Man + Machine             | 5.28     | 8.05    | 0.52     | 0.68      | -28.17     | 2.28                    | 0.82           | 0.08             |
| EU       | Balanced     | Benchmark: 60/40             | 4.47     | 8.41    | 0.41     | 0.56      | -32.75     | 1.35                    | 0.19           | 0.02             |
| EU       | Balanced     | Benchmark: Diversified 60/20 | 5.18     | 8.77    | 0.48     | 0.62      | -34.51     | 1.87                    | 0.20           | 0.02             |
| EU       | Balanced     | Benchmark: Permanent         | 5.15     | 5.57    | 0.71     | 1.08      | -8.54      | 3.02                    | 0.21           | 0.02             |
| EU       | Balanced     | Benchmark: 1/N               | 4.13     | 5.10    | 0.58     | 0.81      | -10.56     | 2.16                    | 0.24           | 0.02             |
| EU       | Balanced     | Benchmark: Risk parity       | 1.80     | 2.44    | 0.24     | 0.33      | -6.44      | 0.40                    | 1.85           | 0.19             |
| EU       | Growth       | S0 base portfolio          | 5.96     | 11.42   | 0.46     | 0.59      | -45.27     | 2.59                    | 0.15           | 0.01             |
| EU       | Growth       | S1 Human rules               | 6.04     | 9.83    | 0.52     | 0.67      | -33.42     | 3.17                    | 1.19           | 0.12             |
| EU       | Growth       | S2 AI                        | 5.50     | 10.80   | 0.43     | 0.55      | -41.02     | 2.36                    | 0.41           | 0.04             |
| EU       | Growth       | S3 Man + Machine             | 6.02     | 10.55   | 0.49     | 0.63      | -38.61     | 2.93                    | 0.67           | 0.07             |
| EU       | Growth       | Benchmark: 60/40             | 4.47     | 8.41    | 0.41     | 0.56      | -32.75     | 2.07                    | 0.19           | 0.02             |
| EU       | Growth       | Benchmark: Diversified 60/20 | 5.18     | 8.77    | 0.48     | 0.62      | -34.51     | 2.65                    | 0.20           | 0.02             |
| EU       | Growth       | Benchmark: Permanent         | 5.15     | 5.57    | 0.71     | 1.08      | -8.54      | 3.33                    | 0.21           | 0.02             |
| EU       | Growth       | Benchmark: 1/N               | 4.13     | 5.10    | 0.58     | 0.81      | -10.56     | 2.42                    | 0.24           | 0.02             |
| EU       | Growth       | Benchmark: Risk parity       | 1.80     | 2.44    | 0.24     | 0.33      | -6.44      | 0.46                    | 1.85           | 0.19             |
| EU       | Aggressive   | S0 base portfolio          | 6.31     | 12.32   | 0.46     | 0.60      | -47.99     | 4.13                    | 0.12           | 0.01             |
| EU       | Aggressive   | S1 Human rules               | 6.45     | 10.44   | 0.53     | 0.70      | -35.23     | 4.47                    | 1.01           | 0.10             |
| EU       | Aggressive   | S2 AI                        | 6.06     | 11.87   | 0.45     | 0.58      | -44.53     | 3.95                    | 0.30           | 0.03             |
| EU       | Aggressive   | S3 Man + Machine             | 6.33     | 11.29   | 0.49     | 0.65      | -41.54     | 4.27                    | 0.52           | 0.05             |
| EU       | Aggressive   | Benchmark: 60/40             | 4.47     | 8.41    | 0.41     | 0.56      | -32.75     | 2.78                    | 0.19           | 0.02             |
| EU       | Aggressive   | Benchmark: Diversified 60/20 | 5.18     | 8.77    | 0.48     | 0.62      | -34.51     | 3.43                    | 0.20           | 0.02             |
| EU       | Aggressive   | Benchmark: Permanent         | 5.15     | 5.57    | 0.71     | 1.08      | -8.54      | 3.64                    | 0.21           | 0.02             |
| EU       | Aggressive   | Benchmark: 1/N               | 4.13     | 5.10    | 0.58     | 0.81      | -10.56     | 2.69                    | 0.24           | 0.02             |
| EU       | Aggressive   | Benchmark: Risk parity       | 1.80     | 2.44    | 0.24     | 0.33      | -6.44      | 0.52                    | 1.85           | 0.19             |
| IN       | Conservative | S0 base portfolio          | 8.75     | 5.72    | 0.40     | 0.57      | -13.53     | 0.65                    | 0.25           | 0.02             |
| IN       | Conservative | S1 Human rules               | 8.79     | 5.04    | 0.46     | 0.74      | -7.59      | 1.03                    | 3.65           | 0.36             |
| IN       | Conservative | S2 AI                        | 8.35     | 5.49    | 0.35     | 0.48      | -13.53     | 0.41                    | 0.31           | 0.03             |
| IN       | Conservative | S3 Man + Machine             | 8.69     | 5.24    | 0.42     | 0.64      | -9.85      | 0.84                    | 1.92           | 0.19             |
| IN       | Conservative | Benchmark: 60/40             | 10.16    | 12.72   | 0.33     | 0.49      | -36.34     | -3.85                   | 0.25           | 0.03             |
| IN       | Conservative | Benchmark: Diversified 60/20 | 10.67    | 12.56   | 0.37     | 0.51      | -37.71     | -3.22                   | 0.27           | 0.03             |
| IN       | Conservative | Benchmark: Permanent         | 10.17    | 6.65    | 0.55     | 0.86      | -12.20     | 1.44                    | 0.25           | 0.02             |
| IN       | Conservative | Benchmark: 1/N               | 9.12     | 6.09    | 0.43     | 0.64      | -12.93     | 0.77                    | 0.30           | 0.03             |
| IN       | Conservative | Benchmark: Risk parity       | 7.70     | 5.06    | 0.25     | 0.38      | -7.52      | 0.01                    | 2.66           | 0.27             |
| IN       | Balanced     | S0 base portfolio          | 9.46     | 8.39    | 0.37     | 0.51      | -24.81     | 1.03                    | 0.29           | 0.03             |
| IN       | Balanced     | S1 Human rules               | 9.33     | 6.75    | 0.43     | 0.63      | -15.12     | 1.53                    | 3.31           | 0.33             |
| IN       | Balanced     | S2 AI                        | 8.93     | 8.07    | 0.33     | 0.42      | -24.82     | 0.67                    | 0.37           | 0.04             |
| IN       | Balanced     | S3 Man + Machine             | 9.39     | 7.53    | 0.40     | 0.56      | -20.33     | 1.30                    | 1.86           | 0.19             |
| IN       | Balanced     | Benchmark: 60/40             | 10.16    | 12.72   | 0.33     | 0.49      | -36.34     | -0.62                   | 0.25           | 0.03             |
| IN       | Balanced     | Benchmark: Diversified 60/20 | 10.67    | 12.56   | 0.37     | 0.51      | -37.71     | -0.06                   | 0.27           | 0.03             |
| IN       | Balanced     | Benchmark: Permanent         | 10.17    | 6.65    | 0.55     | 0.86      | -12.20     | 2.33                    | 0.25           | 0.02             |
| IN       | Balanced     | Benchmark: 1/N               | 9.12     | 6.09    | 0.43     | 0.64      | -12.93     | 1.53                    | 0.30           | 0.03             |
| IN       | Balanced     | Benchmark: Risk parity       | 7.70     | 5.06    | 0.25     | 0.38      | -7.52      | 0.52                    | 2.66           | 0.27             |
| IN       | Growth       | S0 base portfolio          | 10.29    | 11.16   | 0.37     | 0.50      | -33.79     | 1.68                    | 0.28           | 0.03             |
| IN       | Growth       | S1 Human rules               | 10.12    | 9.23    | 0.41     | 0.59      | -23.96     | 2.12                    | 2.74           | 0.27             |
| IN       | Growth       | S2 AI                        | 9.53     | 10.66   | 0.32     | 0.41      | -33.80     | 1.15                    | 0.38           | 0.04             |
| IN       | Growth       | S3 Man + Machine             | 10.07    | 10.14   | 0.38     | 0.52      | -29.73     | 1.80                    | 1.59           | 0.16             |
| IN       | Growth       | Benchmark: 60/40             | 10.16    | 12.72   | 0.33     | 0.49      | -36.34     | 1.00                    | 0.25           | 0.03             |
| IN       | Growth       | Benchmark: Diversified 60/20 | 10.67    | 12.56   | 0.37     | 0.51      | -37.71     | 1.53                    | 0.27           | 0.03             |
| IN       | Growth       | Benchmark: Permanent         | 10.17    | 6.65    | 0.55     | 0.86      | -12.20     | 2.78                    | 0.25           | 0.02             |
| IN       | Growth       | Benchmark: 1/N               | 9.12     | 6.09    | 0.43     | 0.64      | -12.93     | 1.91                    | 0.30           | 0.03             |
| IN       | Growth       | Benchmark: Risk parity       | 7.70     | 5.06    | 0.25     | 0.38      | -7.52      | 0.78                    | 2.66           | 0.27             |
| IN       | Aggressive   | S0 base portfolio          | 10.95    | 14.05   | 0.37     | 0.49      | -42.41     | 3.17                    | 0.27           | 0.03             |
| IN       | Aggressive   | S1 Human rules               | 10.64    | 11.27   | 0.40     | 0.55      | -31.22     | 3.24                    | 2.36           | 0.24             |
| IN       | Aggressive   | S2 AI                        | 9.95     | 13.33   | 0.31     | 0.39      | -42.41     | 2.36                    | 0.40           | 0.04             |
| IN       | Aggressive   | S3 Man + Machine             | 10.44    | 12.47   | 0.36     | 0.48      | -37.97     | 2.91                    | 1.31           | 0.13             |
| IN       | Aggressive   | Benchmark: 60/40             | 10.16    | 12.72   | 0.33     | 0.49      | -36.34     | 2.62                    | 0.25           | 0.03             |
| IN       | Aggressive   | Benchmark: Diversified 60/20 | 10.67    | 12.56   | 0.37     | 0.51      | -37.71     | 3.11                    | 0.27           | 0.03             |
| IN       | Aggressive   | Benchmark: Permanent         | 10.17    | 6.65    | 0.55     | 0.86      | -12.20     | 3.22                    | 0.25           | 0.02             |
| IN       | Aggressive   | Benchmark: 1/N               | 9.12     | 6.09    | 0.43     | 0.64      | -12.93     | 2.29                    | 0.30           | 0.03             |
| IN       | Aggressive   | Benchmark: Risk parity       | 7.70     | 5.06    | 0.25     | 0.38      | -7.52      | 1.03                    | 2.66           | 0.27             |

- Deflated Sharpe: N = 469 trials; expected best unskilled Sharpe 0.352; results above 0.95: 0; highest 0.943 [t39_deflated_sharpe]

Deflated Sharpe, Balanced [t39_deflated_sharpe]

| region   | strategy            | Sharpe   | Deflated Sharpe probability   |
|:---------|:--------------------|:---------|:------------------------------|
| US       | S0 base portfolio | 0.647    | 0.894                         |
| US       | S1 Human rules      | 0.619    | 0.870                         |
| US       | S2 AI               | 0.632    | 0.878                         |
| US       | S3 Man + Machine    | 0.632    | 0.880                         |
| EU       | S0 base portfolio | 0.476    | 0.705                         |
| EU       | S1 Human rules      | 0.567    | 0.824                         |
| EU       | S2 AI               | 0.455    | 0.672                         |
| EU       | S3 Man + Machine    | 0.524    | 0.772                         |
| IN       | S0 base portfolio | 0.375    | 0.540                         |
| IN       | S1 Human rules      | 0.429    | 0.635                         |
| IN       | S2 AI               | 0.325    | 0.452                         |
| IN       | S3 Man + Machine    | 0.399    | 0.583                         |

## 7. Confidence-level robustness (added after results, D58)

Intervals excluding zero [t50b_ci_level_counts]

| hypothesis           | region   | excl. zero at 90%   | excl. zero at 95%   | excl. zero at 99%   | rows   |
|:---------------------|:---------|:--------------------|:--------------------|:--------------------|:-------|
| H1                   | US       | 0                   | 0                   | 0                   | 1      |
| H1                   | EU       | 1                   | 1                   | 1                   | 1      |
| H1                   | IN       | 0                   | 0                   | 0                   | 1      |
| H2                   | US       | 1                   | 0                   | 0                   | 16     |
| H2                   | EU       | 8                   | 3                   | 2                   | 16     |
| H2                   | IN       | 4                   | 2                   | 0                   | 16     |
| H3                   | US       | 0                   | 0                   | 0                   | 16     |
| H3                   | EU       | 0                   | 0                   | 0                   | 16     |
| H3                   | IN       | 8                   | 8                   | 0                   | 16     |
| H3 (S0 vs benchmark) | US       | 0                   | 0                   | 0                   | 16     |
| H3 (S0 vs benchmark) | EU       | 2                   | 0                   | 0                   | 16     |
| H3 (S0 vs benchmark) | IN       | 3                   | 2                   | 1                   | 16     |

- Totals 90 / 95 / 99%: 27 / 16 / 4 [t50_ci_levels]

Still excluding zero at 99% [t50_ci_levels]

| hypothesis           | region   | profile      | comparison              | metric          | point   | 99% low   | 99% high   |
|:---------------------|:---------|:-------------|:------------------------|:----------------|:--------|:----------|:-----------|
| H1                   | EU       | -            | Brier GMM - Brier Human | Brier diff      | 0.068   | 0.024     | 0.116      |
| H2                   | EU       | Balanced     | S2 - S1                 | Sharpe diff     | -0.112  | -0.216    | -0.001     |
| H2                   | EU       | Growth       | S2 - S1                 | Sharpe diff     | -0.084  | -0.160    | -0.005     |
| H3 (S0 vs benchmark) | IN       | Conservative | S0 - 60/40              | CE diff (bp/yr) | 450.334 | 19.436    | 1070.904   |

## 8. Error analysis facts

Return-model gate: share of years open, real data vs placebo noise [t47_placebo]

| region   | real data LR on %   | real data GBM on %   | LR gate on % (mean)   | GBM gate on % (mean)   | any gate on % (mean)   |
|:---------|:--------------------|:---------------------|:----------------------|:-----------------------|:-----------------------|
| EU       | 0.0                 | 4.8                  | 5.2                   | 3.6                    | 8.1                    |
| IN       | 0.0                 | 0.0                  | 3.1                   | 8.6                    | 11.7                   |
| US       | 4.8                 | 0.0                  | 4.3                   | 1.9                    | 6.2                    |

Uncertain-phase months (either axis probability 0.35–0.65) and badge rates [t48b_badge_fixes]

| badge                                  | months   | fire % v1 table (t19b)   | fire % v1 rule, recomputed   | fire % re-derived rule   |
|:---------------------------------------|:---------|:-------------------------|:-----------------------------|:-------------------------|
| Tilt edge below 25 bp (Avramov et al.) | 190      | 0.5                      | 0.5                          | 0.5                      |
| Low-confidence phase US                | 251      | 84.5                     | 84.5                         | 72.1                     |
| Low-confidence phase EU                | 251      | 62.5                     | 62.5                         | 45.8                     |
| Low-confidence phase IN                | 251      | 87.6                     | 87.6                         | 77.3                     |

AI regime agreement and lead-lag [t33a_cross_region_regimes]

| index                        | 0                    | 1                   | 2                     |
|:-----------------------------|:---------------------|:--------------------|:----------------------|
| pair                         | US-EU                | US-IN               | EU-IN                 |
| % months same AI regime      | 76.89243027888446    | 74.5019920318725    | 79.2828685258964      |
| Cohen's kappa                | 0.3796659280722686   | 0.2647381911387773  | 0.4323242867084203    |
| corr P_turb US(t) vs EU(t-3) | 0.14832976057775338  | –                   | –                     |
| corr P_turb US(t) vs EU(t-2) | 0.17123402257092948  | –                   | –                     |
| corr P_turb US(t) vs EU(t-1) | 0.3658845999345141   | –                   | –                     |
| corr P_turb US(t) vs EU(t+0) | 0.452978870696015    | –                   | –                     |
| corr P_turb US(t) vs EU(t+1) | 0.12204991969101864  | –                   | –                     |
| corr P_turb US(t) vs EU(t+2) | 0.043299031283943426 | –                   | –                     |
| corr P_turb US(t) vs EU(t+3) | 0.12179430457930325  | –                   | –                     |
| corr P_turb US(t) vs IN(t-3) | –                    | 0.11451117975726527 | –                     |
| corr P_turb US(t) vs IN(t-2) | –                    | 0.15381829652220128 | –                     |
| corr P_turb US(t) vs IN(t-1) | –                    | 0.26866146287533227 | –                     |
| corr P_turb US(t) vs IN(t+0) | –                    | 0.2611158706466444  | –                     |
| corr P_turb US(t) vs IN(t+1) | –                    | 0.0345288578799328  | –                     |
| corr P_turb US(t) vs IN(t+2) | –                    | 0.02166735561605369 | –                     |
| corr P_turb US(t) vs IN(t+3) | –                    | 0.04959545385699858 | –                     |
| corr P_turb EU(t) vs IN(t-3) | –                    | –                   | 0.029430831953953136  |
| corr P_turb EU(t) vs IN(t-2) | –                    | –                   | -0.03295788665225956  |
| corr P_turb EU(t) vs IN(t-1) | –                    | –                   | 0.17448504169379192   |
| corr P_turb EU(t) vs IN(t+0) | –                    | –                   | 0.5510355298743095    |
| corr P_turb EU(t) vs IN(t+1) | –                    | –                   | -0.009040706284310703 |
| corr P_turb EU(t) vs IN(t+2) | –                    | –                   | -0.007879196720129432 |
| corr P_turb EU(t) vs IN(t+3) | –                    | –                   | 0.006916928119586618  |

Cross-region correlations by joint state [t33b_cross_region_correlations]

| pair   | asset     | joint state    | months   | corr (USD)   |
|:-------|:----------|:---------------|:---------|:-------------|
| US-EU  | equity    | both calm      | 160      | 0.753        |
| US-EU  | equity    | both turbulent | 33       | 0.928        |
| US-EU  | equity    | all months     | 251      | 0.845        |
| US-EU  | long bond | both calm      | 160      | 0.608        |
| US-EU  | long bond | both turbulent | 33       | 0.523        |
| US-EU  | long bond | all months     | 251      | 0.528        |
| US-IN  | equity    | both calm      | 163      | 0.441        |
| US-IN  | equity    | both turbulent | 24       | 0.831        |
| US-IN  | equity    | all months     | 251      | 0.594        |
| US-IN  | long bond | both calm      | 163      | 0.142        |
| US-IN  | long bond | both turbulent | 24       | 0.188        |
| US-IN  | long bond | all months     | 251      | 0.153        |
| EU-IN  | equity    | both calm      | 165      | 0.548        |
| EU-IN  | equity    | both turbulent | 34       | 0.800        |
| EU-IN  | equity    | all months     | 251      | 0.650        |
| EU-IN  | long bond | both calm      | 165      | 0.325        |
| EU-IN  | long bond | both turbulent | 34       | 0.502        |
| EU-IN  | long bond | all months     | 251      | 0.368        |

Long minus short bonds by state, % a year [t40_duration_by_state]

| region   | classifier                | state                       | months   | BD_S excess % ann.   | BD_M excess % ann.   | BD_L excess % ann.   | long minus short % ann.   |
|:---------|:--------------------------|:----------------------------|:---------|:---------------------|:---------------------|:---------------------|:--------------------------|
| US       | phase x inflation overlay | Downturn | infl high        | 22       | -1.36                | -2.65                | -12.53               | -11.17                    |
| US       | phase x inflation overlay | Downturn | infl low         | 37       | 1.55                 | 4.73                 | 9.77                 | 8.22                      |
| US       | phase x inflation overlay | Downturn | infl none        | 27       | -0.84                | -1.10                | -2.67                | -1.83                     |
| US       | phase x inflation overlay | Expansion | infl high       | 29       | -0.40                | 0.82                 | 1.64                 | 2.04                      |
| US       | phase x inflation overlay | Expansion | infl low        | 14       | 1.05                 | 2.35                 | 3.26                 | 2.21                      |
| US       | phase x inflation overlay | Expansion | infl none       | 35       | 0.65                 | 0.53                 | 1.85                 | 1.20                      |
| US       | phase x inflation overlay | Recovery | infl high        | 12       | 0.41                 | 3.20                 | 12.91                | 12.50                     |
| US       | phase x inflation overlay | Recovery | infl low         | 22       | 0.50                 | 0.40                 | -3.48                | -3.98                     |
| US       | phase x inflation overlay | Recovery | infl none        | 20       | 1.31                 | 0.97                 | 0.55                 | -0.75                     |
| US       | phase x inflation overlay | Slowdown | infl high        | 9        | -1.52                | -1.85                | 0.44                 | 1.96                      |
| US       | phase x inflation overlay | Slowdown | infl low         | 7        | 0.63                 | 3.10                 | 5.67                 | 5.04                      |
| US       | phase x inflation overlay | Slowdown | infl none        | 17       | 1.82                 | 5.66                 | 9.75                 | 7.93                      |
| US       | human phase               | Downturn                    | 86       | 0.06                 | 1.01                 | 0.16                 | 0.10                      |
| US       | human phase               | Expansion                   | 78       | 0.33                 | 0.97                 | 2.03                 | 1.69                      |
| US       | human phase               | Recovery                    | 54       | 0.78                 | 1.24                 | 1.66                 | 0.88                      |
| US       | human phase               | Slowdown                    | 33       | 0.66                 | 3.07                 | 6.34                 | 5.69                      |
| US       | AI regime                 | Calm                        | 193      | -0.02                | 0.46                 | 0.80                 | 0.82                      |
| US       | AI regime                 | Turbulent                   | 58       | 1.70                 | 4.16                 | 5.46                 | 3.76                      |
| EU       | phase x inflation overlay | Downturn | infl high        | 31       | 1.77                 | 4.74                 | 6.50                 | 4.74                      |
| EU       | phase x inflation overlay | Downturn | infl low         | 24       | 0.03                 | -1.30                | -2.24                | -2.27                     |
| EU       | phase x inflation overlay | Downturn | infl none        | 7        | -2.05                | -3.48                | -3.14                | -1.09                     |
| EU       | phase x inflation overlay | Expansion | infl high       | 21       | -0.46                | -0.56                | -0.72                | -0.26                     |
| EU       | phase x inflation overlay | Expansion | infl low        | 20       | -0.14                | 0.12                 | -1.06                | -0.93                     |
| EU       | phase x inflation overlay | Expansion | infl none       | 29       | -1.32                | -2.24                | -1.37                | -0.05                     |
| EU       | phase x inflation overlay | Recovery | infl high        | 6        | -0.54                | -1.47                | -3.90                | -3.35                     |
| EU       | phase x inflation overlay | Recovery | infl low         | 47       | 0.01                 | 1.23                 | 3.47                 | 3.45                      |
| EU       | phase x inflation overlay | Recovery | infl none        | 7        | -0.04                | 0.61                 | 1.17                 | 1.21                      |
| EU       | phase x inflation overlay | Slowdown | infl high        | 27       | -2.56                | -4.20                | -5.50                | -2.94                     |
| EU       | phase x inflation overlay | Slowdown | infl low         | 17       | -0.27                | -0.69                | -1.18                | -0.91                     |
| EU       | phase x inflation overlay | Slowdown | infl none        | 15       | 1.24                 | 4.79                 | 9.66                 | 8.42                      |
| EU       | human phase               | Downturn                    | 62       | 0.66                 | 1.47                 | 2.03                 | 1.37                      |
| EU       | human phase               | Expansion                   | 70       | -0.72                | -1.06                | -1.08                | -0.36                     |
| EU       | human phase               | Recovery                    | 60       | -0.05                | 0.89                 | 2.46                 | 2.51                      |
| EU       | human phase               | Slowdown                    | 59       | -0.94                | -0.90                | -0.40                | 0.54                      |
| EU       | AI regime                 | Calm                        | 185      | -0.41                | -0.50                | -0.41                | 0.00                      |
| EU       | AI regime                 | Turbulent                   | 66       | 0.13                 | 1.65                 | 3.79                 | 3.66                      |
| IN       | phase x inflation overlay | Downturn | infl high        | 24       | 0.00                 | –                    | 10.52                | 10.52                     |
| IN       | phase x inflation overlay | Downturn | infl low         | 24       | 0.00                 | –                    | 2.03                 | 2.03                      |
| IN       | phase x inflation overlay | Downturn | infl none        | 35       | 0.00                 | –                    | -3.23                | -3.23                     |
| IN       | phase x inflation overlay | Expansion | infl high       | 33       | 0.00                 | –                    | 0.73                 | 0.73                      |
| IN       | phase x inflation overlay | Expansion | infl low        | 11       | 0.00                 | –                    | 1.84                 | 1.84                      |
| IN       | phase x inflation overlay | Expansion | infl none       | 15       | 0.00                 | –                    | -2.19                | -2.19                     |
| IN       | phase x inflation overlay | Neutral (stale) | infl none | 18       | 0.00                 | –                    | -4.26                | -4.26                     |
| IN       | phase x inflation overlay | Recovery | infl high        | 18       | 0.00                 | –                    | -8.97                | -8.97                     |
| IN       | phase x inflation overlay | Recovery | infl low         | 15       | 0.00                 | –                    | 4.92                 | 4.92                      |
| IN       | phase x inflation overlay | Recovery | infl none        | 26       | 0.00                 | –                    | -0.08                | -0.08                     |
| IN       | phase x inflation overlay | Slowdown | infl high        | 3        | 0.00                 | –                    | -0.91                | -0.91                     |
| IN       | phase x inflation overlay | Slowdown | infl low         | 12       | 0.00                 | –                    | -2.42                | -2.42                     |
| IN       | phase x inflation overlay | Slowdown | infl none        | 17       | 0.00                 | –                    | 0.43                 | 0.43                      |
| IN       | human phase               | Downturn                    | 83       | 0.00                 | –                    | 2.27                 | 2.27                      |
| IN       | human phase               | Expansion                   | 59       | 0.00                 | –                    | 0.20                 | 0.20                      |
| IN       | human phase               | Neutral (stale)             | 18       | 0.00                 | –                    | -4.26                | -4.26                     |
| IN       | human phase               | Recovery                    | 59       | 0.00                 | –                    | -1.52                | -1.52                     |
| IN       | human phase               | Slowdown                    | 32       | 0.00                 | –                    | -0.76                | -0.76                     |
| IN       | AI regime                 | Calm                        | 197      | 0.00                 | –                    | -1.25                | -1.25                     |
| IN       | AI regime                 | Turbulent                   | 54       | 0.00                 | –                    | 4.71                 | 4.71                      |

Turnover and cost drag, Balanced [t35_headline]

| region   | strategy                     | Turnover /yr   | Cost drag %/yr   |
|:---------|:-----------------------------|:---------------|:-----------------|
| US       | S0 base portfolio          | 0.22           | 0.02             |
| US       | S1 Human rules               | 2.34           | 0.23             |
| US       | S2 AI                        | 0.44           | 0.04             |
| US       | S3 Man + Machine             | 1.37           | 0.14             |
| US       | Benchmark: 60/40             | 0.20           | 0.02             |
| US       | Benchmark: Diversified 60/20 | 0.20           | 0.02             |
| US       | Benchmark: Permanent         | 0.24           | 0.02             |
| US       | Benchmark: 1/N               | 0.26           | 0.03             |
| US       | Benchmark: Risk parity       | 2.15           | 0.22             |
| EU       | S0 base portfolio          | 0.20           | 0.02             |
| EU       | S1 Human rules               | 1.44           | 0.14             |
| EU       | S2 AI                        | 0.39           | 0.04             |
| EU       | S3 Man + Machine             | 0.82           | 0.08             |
| EU       | Benchmark: 60/40             | 0.19           | 0.02             |
| EU       | Benchmark: Diversified 60/20 | 0.20           | 0.02             |
| EU       | Benchmark: Permanent         | 0.21           | 0.02             |
| EU       | Benchmark: 1/N               | 0.24           | 0.02             |
| EU       | Benchmark: Risk parity       | 1.85           | 0.19             |
| IN       | S0 base portfolio          | 0.29           | 0.03             |
| IN       | S1 Human rules               | 3.31           | 0.33             |
| IN       | S2 AI                        | 0.37           | 0.04             |
| IN       | S3 Man + Machine             | 1.86           | 0.19             |
| IN       | Benchmark: 60/40             | 0.25           | 0.03             |
| IN       | Benchmark: Diversified 60/20 | 0.27           | 0.03             |
| IN       | Benchmark: Permanent         | 0.25           | 0.02             |
| IN       | Benchmark: 1/N               | 0.30           | 0.03             |
| IN       | Benchmark: Risk parity       | 2.66           | 0.27             |

Subperiods, Balanced strategies and benchmarks [t37_subperiods]

| region   | strategy            | period             | months   | total return %   | Sharpe   | Max DD %   |
|:---------|:--------------------|:-------------------|:---------|:-----------------|:---------|:-----------|
| US       | S0 base portfolio | 2006-07            | 24       | 20.16            | 0.95     | -2.50      |
| US       | S0 base portfolio | GFC Oct07-Mar09    | 18       | -28.69           | -1.52    | -34.02     |
| US       | S0 base portfolio | 2009-19            | 132      | 175.71           | 1.08     | -8.26      |
| US       | S0 base portfolio | COVID Feb-Apr 2020 | 3        | -4.78            | –        | -8.09      |
| US       | S0 base portfolio | 2022               | 12       | -14.52           | -1.02    | -16.20     |
| US       | S0 base portfolio | 2023-26            | 47       | 66.58            | 1.03     | -6.29      |
| US       | S1 Human rules      | 2006-07            | 24       | 21.19            | 1.13     | -2.17      |
| US       | S1 Human rules      | GFC Oct07-Mar09    | 18       | -20.69           | -1.42    | -24.69     |
| US       | S1 Human rules      | 2009-19            | 132      | 144.09           | 1.11     | -8.24      |
| US       | S1 Human rules      | COVID Feb-Apr 2020 | 3        | -10.29           | –        | -7.28      |
| US       | S1 Human rules      | 2022               | 12       | -12.96           | -1.41    | -13.51     |
| US       | S1 Human rules      | 2023-26            | 47       | 52.30            | 0.82     | -6.24      |
| US       | S2 AI               | 2006-07            | 24       | 20.06            | 0.94     | -2.50      |
| US       | S2 AI               | GFC Oct07-Mar09    | 18       | -24.48           | -1.47    | -28.20     |
| US       | S2 AI               | 2009-19            | 132      | 162.96           | 1.16     | -8.04      |
| US       | S2 AI               | COVID Feb-Apr 2020 | 3        | -8.61            | –        | -8.09      |
| US       | S2 AI               | 2022               | 12       | -14.98           | -1.22    | -15.42     |
| US       | S2 AI               | 2023-26            | 47       | 65.15            | 1.00     | -6.29      |
| US       | S3 Man + Machine    | 2006-07            | 24       | 20.71            | 1.04     | -2.15      |
| US       | S3 Man + Machine    | GFC Oct07-Mar09    | 18       | -22.76           | -1.46    | -26.65     |
| US       | S3 Man + Machine    | 2009-19            | 132      | 155.44           | 1.12     | -8.92      |
| US       | S3 Man + Machine    | COVID Feb-Apr 2020 | 3        | -8.76            | –        | -7.68      |
| US       | S3 Man + Machine    | 2022               | 12       | -13.93           | -1.18    | -14.73     |
| US       | S3 Man + Machine    | 2023-26            | 47       | 59.37            | 0.92     | -6.34      |
| EU       | S0 base portfolio | 2006-07            | 24       | 14.82            | 0.66     | -3.23      |
| EU       | S0 base portfolio | GFC Oct07-Mar09    | 18       | -32.33           | -2.48    | -34.62     |
| EU       | S0 base portfolio | 2009-19            | 132      | 116.93           | 0.90     | -10.35     |
| EU       | S0 base portfolio | COVID Feb-Apr 2020 | 3        | -10.72           | –        | -9.83      |
| EU       | S0 base portfolio | 2022               | 12       | -7.14            | -0.54    | -9.76      |
| EU       | S0 base portfolio | 2023-26            | 47       | 48.36            | 1.15     | -4.66      |
| EU       | S1 Human rules      | 2006-07            | 24       | 14.52            | 0.64     | -3.02      |
| EU       | S1 Human rules      | GFC Oct07-Mar09    | 18       | -20.81           | -2.12    | -22.92     |
| EU       | S1 Human rules      | 2009-19            | 132      | 103.55           | 0.96     | -8.98      |
| EU       | S1 Human rules      | COVID Feb-Apr 2020 | 3        | -10.35           | –        | -7.99      |
| EU       | S1 Human rules      | 2022               | 12       | -7.10            | -0.65    | -9.47      |
| EU       | S1 Human rules      | 2023-26            | 47       | 46.00            | 1.18     | -5.11      |
| EU       | S2 AI               | 2006-07            | 24       | 14.82            | 0.66     | -3.23      |
| EU       | S2 AI               | GFC Oct07-Mar09    | 18       | -28.83           | -2.29    | -31.02     |
| EU       | S2 AI               | 2009-19            | 132      | 106.84           | 0.92     | -10.06     |
| EU       | S2 AI               | COVID Feb-Apr 2020 | 3        | -12.86           | –        | -9.83      |
| EU       | S2 AI               | 2022               | 12       | -7.65            | -0.62    | -9.95      |
| EU       | S2 AI               | 2023-26            | 47       | 47.68            | 1.14     | -4.66      |
| EU       | S3 Man + Machine    | 2006-07            | 24       | 15.09            | 0.68     | -3.01      |
| EU       | S3 Man + Machine    | GFC Oct07-Mar09    | 18       | -26.00           | -2.32    | -28.17     |
| EU       | S3 Man + Machine    | 2009-19            | 132      | 109.21           | 0.93     | -10.46     |
| EU       | S3 Man + Machine    | COVID Feb-Apr 2020 | 3        | -11.26           | –        | -8.91      |
| EU       | S3 Man + Machine    | 2022               | 12       | -6.81            | -0.56    | -9.43      |
| EU       | S3 Man + Machine    | 2023-26            | 47       | 48.39            | 1.18     | -5.08      |
| IN       | S0 base portfolio | 2006-07            | 24       | 50.10            | 1.69     | -4.39      |
| IN       | S0 base portfolio | GFC Oct07-Mar09    | 18       | -12.29           | -0.84    | -24.81     |
| IN       | S0 base portfolio | 2009-19            | 132      | 176.65           | 0.38     | -4.55      |
| IN       | S0 base portfolio | COVID Feb-Apr 2020 | 3        | -5.06            | –        | -9.48      |
| IN       | S0 base portfolio | 2022               | 12       | 4.60             | -0.00    | -4.88      |
| IN       | S0 base portfolio | 2023-26            | 47       | 46.29            | 0.55     | -5.87      |
| IN       | S1 Human rules      | 2006-07            | 24       | 40.71            | 1.49     | -3.89      |
| IN       | S1 Human rules      | GFC Oct07-Mar09    | 18       | -2.13            | -0.60    | -15.12     |
| IN       | S1 Human rules      | 2009-19            | 132      | 157.41           | 0.33     | -3.41      |
| IN       | S1 Human rules      | COVID Feb-Apr 2020 | 3        | -5.45            | –        | -5.61      |
| IN       | S1 Human rules      | 2022               | 12       | 5.87             | 0.15     | -3.71      |
| IN       | S1 Human rules      | 2023-26            | 47       | 46.30            | 0.58     | -5.04      |
| IN       | S2 AI               | 2006-07            | 24       | 46.91            | 1.68     | -3.89      |
| IN       | S2 AI               | GFC Oct07-Mar09    | 18       | -12.79           | -0.88    | -24.82     |
| IN       | S2 AI               | 2009-19            | 132      | 167.39           | 0.34     | -4.55      |
| IN       | S2 AI               | COVID Feb-Apr 2020 | 3        | -7.57            | –        | -9.48      |
| IN       | S2 AI               | 2022               | 12       | 4.60             | -0.00    | -4.88      |
| IN       | S2 AI               | 2023-26            | 47       | 46.29            | 0.55     | -5.87      |
| IN       | S3 Man + Machine    | 2006-07            | 24       | 47.06            | 1.62     | -3.88      |
| IN       | S3 Man + Machine    | GFC Oct07-Mar09    | 18       | -6.43            | -0.67    | -20.33     |
| IN       | S3 Man + Machine    | 2009-19            | 132      | 166.60           | 0.36     | -3.99      |
| IN       | S3 Man + Machine    | COVID Feb-Apr 2020 | 3        | -6.17            | –        | -7.54      |
| IN       | S3 Man + Machine    | 2022               | 12       | 5.13             | 0.06     | -4.29      |
| IN       | S3 Man + Machine    | 2023-26            | 47       | 46.83            | 0.57     | -5.45      |
| US       | 60/40               | 2006-07            | 24       | 18.02            | 0.89     | -2.23      |
| US       | 60/40               | GFC Oct07-Mar09    | 18       | -25.13           | -1.44    | -30.54     |
| US       | 60/40               | 2009-19            | 132      | 175.49           | 1.14     | -7.58      |
| US       | 60/40               | COVID Feb-Apr 2020 | 3        | -3.34            | –        | -6.73      |
| US       | 60/40               | 2022               | 12       | -15.84           | -1.15    | -16.18     |
| US       | 60/40               | 2023-26            | 47       | 59.34            | 0.91     | -6.35      |
| US       | Diversified 60/20   | 2006-07            | 24       | 20.42            | 0.97     | -2.48      |
| US       | Diversified 60/20   | GFC Oct07-Mar09    | 18       | -28.56           | -1.52    | -33.90     |
| US       | Diversified 60/20   | 2009-19            | 132      | 174.28           | 1.04     | -9.78      |
| US       | Diversified 60/20   | COVID Feb-Apr 2020 | 3        | -5.22            | –        | -8.23      |
| US       | Diversified 60/20   | 2022               | 12       | -13.53           | -0.96    | -15.52     |
| US       | Diversified 60/20   | 2023-26            | 47       | 67.67            | 1.08     | -5.71      |
| US       | Permanent           | 2006-07            | 24       | 24.59            | 1.38     | -1.87      |
| US       | Permanent           | GFC Oct07-Mar09    | 18       | -2.53            | -0.26    | -13.77     |
| US       | Permanent           | 2009-19            | 132      | 99.66            | 0.99     | -7.72      |
| US       | Permanent           | COVID Feb-Apr 2020 | 3        | 3.09             | –        | -1.80      |
| US       | Permanent           | 2022               | 12       | -12.52           | -1.44    | -14.03     |
| US       | Permanent           | 2023-26            | 47       | 49.34            | 0.75     | -7.75      |
| US       | 1/N                 | 2006-07            | 24       | 21.41            | 1.09     | -1.55      |
| US       | 1/N                 | GFC Oct07-Mar09    | 18       | -4.52            | -0.35    | -16.75     |
| US       | 1/N                 | 2009-19            | 132      | 69.44            | 0.80     | -8.24      |
| US       | 1/N                 | COVID Feb-Apr 2020 | 3        | -0.55            | –        | -3.54      |
| US       | 1/N                 | 2022               | 12       | -8.55            | -1.09    | -12.02     |
| US       | 1/N                 | 2023-26            | 47       | 37.91            | 0.61     | -4.87      |
| US       | Risk parity         | 2006-07            | 24       | 14.32            | 0.94     | -0.75      |
| US       | Risk parity         | GFC Oct07-Mar09    | 18       | 3.55             | 0.16     | -6.35      |
| US       | Risk parity         | 2009-19            | 132      | 41.58            | 1.14     | -2.78      |
| US       | Risk parity         | COVID Feb-Apr 2020 | 3        | -0.77            | –        | -1.75      |
| US       | Risk parity         | 2022               | 12       | -8.19            | -1.89    | -9.06      |
| US       | Risk parity         | 2023-26            | 47       | 23.37            | 0.28     | -1.76      |
| EU       | 60/40               | 2006-07            | 24       | 14.48            | 0.68     | -3.44      |
| EU       | 60/40               | GFC Oct07-Mar09    | 18       | -30.33           | -2.57    | -32.75     |
| EU       | 60/40               | 2009-19            | 132      | 105.48           | 0.86     | -9.29      |
| EU       | 60/40               | COVID Feb-Apr 2020 | 3        | -10.04           | –        | -8.82      |
| EU       | 60/40               | 2022               | 12       | -10.57           | -0.84    | -12.70     |
| EU       | 60/40               | 2023-26            | 47       | 40.52            | 0.90     | -5.39      |
| EU       | Diversified 60/20   | 2006-07            | 24       | 15.33            | 0.70     | -3.19      |
| EU       | Diversified 60/20   | GFC Oct07-Mar09    | 18       | -32.24           | -2.49    | -34.51     |
| EU       | Diversified 60/20   | 2009-19            | 132      | 116.05           | 0.88     | -10.42     |
| EU       | Diversified 60/20   | COVID Feb-Apr 2020 | 3        | -10.74           | –        | -9.79      |
| EU       | Diversified 60/20   | 2022               | 12       | -6.91            | -0.53    | -9.54      |
| EU       | Diversified 60/20   | 2023-26            | 47       | 48.44            | 1.16     | -4.68      |
| EU       | Permanent           | 2006-07            | 24       | 14.47            | 0.86     | -2.65      |
| EU       | Permanent           | GFC Oct07-Mar09    | 18       | -4.02            | -1.08    | -8.54      |
| EU       | Permanent           | 2009-19            | 132      | 83.90            | 1.02     | -7.62      |
| EU       | Permanent           | COVID Feb-Apr 2020 | 3        | -2.22            | –        | -4.06      |
| EU       | Permanent           | 2022               | 12       | -6.89            | -0.92    | -7.37      |
| EU       | Permanent           | 2023-26            | 47       | 40.62            | 1.05     | -6.05      |
| EU       | 1/N                 | 2006-07            | 24       | 6.74             | -0.09    | -1.97      |
| EU       | 1/N                 | GFC Oct07-Mar09    | 18       | -4.57            | -1.03    | -10.56     |
| EU       | 1/N                 | 2009-19            | 132      | 67.58            | 0.90     | -7.88      |
| EU       | 1/N                 | COVID Feb-Apr 2020 | 3        | -4.15            | –        | -5.42      |
| EU       | 1/N                 | 2022               | 12       | -3.90            | -0.46    | -7.41      |
| EU       | 1/N                 | 2023-26            | 47       | 32.00            | 1.06     | -2.79      |
| EU       | Risk parity         | 2006-07            | 24       | 4.13             | -1.07    | -0.86      |
| EU       | Risk parity         | GFC Oct07-Mar09    | 18       | 3.65             | -0.57    | -2.76      |
| EU       | Risk parity         | 2009-19            | 132      | 26.45            | 0.91     | -3.14      |
| EU       | Risk parity         | COVID Feb-Apr 2020 | 3        | -0.54            | –        | -1.23      |
| EU       | Risk parity         | 2022               | 12       | -6.44            | -1.20    | -6.25      |
| EU       | Risk parity         | 2023-26            | 47       | 15.26            | 0.34     | -1.38      |
| IN       | 60/40               | 2006-07            | 24       | 72.70            | 1.69     | -7.47      |
| IN       | 60/40               | GFC Oct07-Mar09    | 18       | -22.48           | -0.85    | -36.34     |
| IN       | 60/40               | 2009-19            | 132      | 214.67           | 0.36     | -14.49     |
| IN       | 60/40               | COVID Feb-Apr 2020 | 3        | -6.51            | –        | -12.05     |
| IN       | 60/40               | 2022               | 12       | 1.83             | -0.22    | -7.03      |
| IN       | 60/40               | 2023-26            | 47       | 43.40            | 0.36     | -10.03     |
| IN       | Diversified 60/20   | 2006-07            | 24       | 74.15            | 1.75     | -6.72      |
| IN       | Diversified 60/20   | GFC Oct07-Mar09    | 18       | -23.12           | -0.87    | -37.71     |
| IN       | Diversified 60/20   | 2009-19            | 132      | 229.79           | 0.41     | -12.13     |
| IN       | Diversified 60/20   | COVID Feb-Apr 2020 | 3        | -7.67            | –        | -12.96     |
| IN       | Diversified 60/20   | 2022               | 12       | 4.07             | -0.03    | -6.79      |
| IN       | Diversified 60/20   | 2023-26            | 47       | 50.55            | 0.51     | -9.08      |
| IN       | Permanent           | 2006-07            | 24       | 43.07            | 1.58     | -4.06      |
| IN       | Permanent           | GFC Oct07-Mar09    | 18       | 6.63             | -0.09    | -12.20     |
| IN       | Permanent           | 2009-19            | 132      | 167.87           | 0.37     | -3.73      |
| IN       | Permanent           | COVID Feb-Apr 2020 | 3        | 1.03             | –        | -3.80      |
| IN       | Permanent           | 2022               | 12       | 4.82             | 0.01     | -3.63      |
| IN       | Permanent           | 2023-26            | 47       | 56.17            | 0.87     | -6.86      |
| IN       | 1/N                 | 2006-07            | 24       | 28.58            | 1.01     | -2.54      |
| IN       | 1/N                 | GFC Oct07-Mar09    | 18       | 4.61             | -0.21    | -12.93     |
| IN       | 1/N                 | 2009-19            | 132      | 140.34           | 0.22     | -3.92      |
| IN       | 1/N                 | COVID Feb-Apr 2020 | 3        | -1.66            | –        | -4.82      |
| IN       | 1/N                 | 2022               | 12       | 8.38             | 0.53     | -3.07      |
| IN       | 1/N                 | 2023-26            | 47       | 54.29            | 0.97     | -4.75      |
| IN       | Risk parity         | 2006-07            | 24       | 15.17            | 0.21     | -5.33      |
| IN       | Risk parity         | GFC Oct07-Mar09    | 18       | 11.37            | 0.16     | -7.52      |
| IN       | Risk parity         | 2009-19            | 132      | 139.89           | 0.26     | -2.32      |
| IN       | Risk parity         | COVID Feb-Apr 2020 | 3        | -3.96            | –        | -5.08      |
| IN       | Risk parity         | 2022               | 12       | 5.48             | 0.13     | -2.79      |
| IN       | Risk parity         | 2023-26            | 47       | 35.12            | 0.47     | -3.01      |

By AI regime and human phase, Balanced and benchmarks [t38_by_regime_phase]

| region   | profile   | strategy            | classifier   | state           | months   | mean excess % ann.   | Sharpe   |
|:---------|:----------|:--------------------|:-------------|:----------------|:---------|:---------------------|:---------|
| US       | Balanced  | S0 base portfolio | AI regime    | Calm            | 193      | 4.64                 | 0.59     |
| US       | Balanced  | S0 base portfolio | AI regime    | Turbulent       | 58       | 12.20                | 0.83     |
| US       | Balanced  | S0 base portfolio | Human phase  | Downturn        | 86       | 6.50                 | 0.66     |
| US       | Balanced  | S0 base portfolio | Human phase  | Expansion       | 78       | 4.06                 | 0.43     |
| US       | Balanced  | S0 base portfolio | Human phase  | Recovery        | 54       | 7.04                 | 0.62     |
| US       | Balanced  | S0 base portfolio | Human phase  | Slowdown        | 33       | 10.53                | 1.24     |
| US       | Balanced  | S1 Human rules      | AI regime    | Calm            | 193      | 4.62                 | 0.63     |
| US       | Balanced  | S1 Human rules      | AI regime    | Turbulent       | 58       | 6.79                 | 0.62     |
| US       | Balanced  | S1 Human rules      | Human phase  | Downturn        | 86       | 4.58                 | 0.67     |
| US       | Balanced  | S1 Human rules      | Human phase  | Expansion       | 78       | 3.34                 | 0.39     |
| US       | Balanced  | S1 Human rules      | Human phase  | Recovery        | 54       | 6.00                 | 0.57     |
| US       | Balanced  | S1 Human rules      | Human phase  | Slowdown        | 33       | 9.29                 | 1.37     |
| US       | Balanced  | S2 AI               | AI regime    | Calm            | 193      | 4.84                 | 0.63     |
| US       | Balanced  | S2 AI               | AI regime    | Turbulent       | 58       | 8.65                 | 0.69     |
| US       | Balanced  | S2 AI               | Human phase  | Downturn        | 86       | 5.87                 | 0.72     |
| US       | Balanced  | S2 AI               | Human phase  | Expansion       | 78       | 3.21                 | 0.36     |
| US       | Balanced  | S2 AI               | Human phase  | Recovery        | 54       | 6.13                 | 0.55     |
| US       | Balanced  | S2 AI               | Human phase  | Slowdown        | 33       | 10.56                | 1.31     |
| US       | Balanced  | S3 Man + Machine    | AI regime    | Calm            | 193      | 4.71                 | 0.61     |
| US       | Balanced  | S3 Man + Machine    | AI regime    | Turbulent       | 58       | 8.50                 | 0.71     |
| US       | Balanced  | S3 Man + Machine    | Human phase  | Downturn        | 86       | 5.42                 | 0.71     |
| US       | Balanced  | S3 Man + Machine    | Human phase  | Expansion       | 78       | 3.48                 | 0.39     |
| US       | Balanced  | S3 Man + Machine    | Human phase  | Recovery        | 54       | 6.23                 | 0.57     |
| US       | Balanced  | S3 Man + Machine    | Human phase  | Slowdown        | 33       | 9.91                 | 1.28     |
| EU       | Balanced  | S0 base portfolio | AI regime    | Calm            | 185      | 2.80                 | 0.37     |
| EU       | Balanced  | S0 base portfolio | AI regime    | Turbulent       | 66       | 8.10                 | 0.69     |
| EU       | Balanced  | S0 base portfolio | Human phase  | Expansion       | 70       | 3.94                 | 0.60     |
| EU       | Balanced  | S0 base portfolio | Human phase  | Slowdown        | 59       | -0.37                | -0.04    |
| EU       | Balanced  | S0 base portfolio | Human phase  | Downturn        | 62       | 1.43                 | 0.15     |
| EU       | Balanced  | S0 base portfolio | Human phase  | Recovery        | 60       | 11.83                | 1.34     |
| EU       | Balanced  | S1 Human rules      | AI regime    | Calm            | 185      | 2.71                 | 0.42     |
| EU       | Balanced  | S1 Human rules      | AI regime    | Turbulent       | 66       | 8.57                 | 0.88     |
| EU       | Balanced  | S1 Human rules      | Human phase  | Expansion       | 70       | 3.65                 | 0.58     |
| EU       | Balanced  | S1 Human rules      | Human phase  | Slowdown        | 59       | -0.49                | -0.06    |
| EU       | Balanced  | S1 Human rules      | Human phase  | Downturn        | 62       | 2.36                 | 0.34     |
| EU       | Balanced  | S1 Human rules      | Human phase  | Recovery        | 60       | 11.57                | 1.38     |
| EU       | Balanced  | S2 AI               | AI regime    | Calm            | 185      | 2.39                 | 0.33     |
| EU       | Balanced  | S2 AI               | AI regime    | Turbulent       | 66       | 7.75                 | 0.71     |
| EU       | Balanced  | S2 AI               | Human phase  | Expansion       | 70       | 3.40                 | 0.55     |
| EU       | Balanced  | S2 AI               | Human phase  | Slowdown        | 59       | -1.00                | -0.11    |
| EU       | Balanced  | S2 AI               | Human phase  | Downturn        | 62       | 1.42                 | 0.16     |
| EU       | Balanced  | S2 AI               | Human phase  | Recovery        | 60       | 11.43                | 1.32     |
| EU       | Balanced  | S3 Man + Machine    | AI regime    | Calm            | 185      | 2.81                 | 0.40     |
| EU       | Balanced  | S3 Man + Machine    | AI regime    | Turbulent       | 66       | 8.28                 | 0.78     |
| EU       | Balanced  | S3 Man + Machine    | Human phase  | Expansion       | 70       | 3.61                 | 0.55     |
| EU       | Balanced  | S3 Man + Machine    | Human phase  | Slowdown        | 59       | -0.59                | -0.07    |
| EU       | Balanced  | S3 Man + Machine    | Human phase  | Downturn        | 62       | 1.89                 | 0.23     |
| EU       | Balanced  | S3 Man + Machine    | Human phase  | Recovery        | 60       | 12.19                | 1.39     |
| IN       | Balanced  | S0 base portfolio | AI regime    | Calm            | 197      | 3.89                 | 0.55     |
| IN       | Balanced  | S0 base portfolio | AI regime    | Turbulent       | 54       | 0.46                 | 0.04     |
| IN       | Balanced  | S0 base portfolio | Human phase  | Downturn        | 83       | 1.18                 | 0.12     |
| IN       | Balanced  | S0 base portfolio | Human phase  | Recovery        | 59       | 5.51                 | 0.82     |
| IN       | Balanced  | S0 base portfolio | Human phase  | Expansion       | 59       | 9.22                 | 1.12     |
| IN       | Balanced  | S0 base portfolio | Human phase  | Slowdown        | 32       | -6.28                | -0.80    |
| IN       | Balanced  | S0 base portfolio | Human phase  | Neutral (stale) | 18       | 1.34                 | 0.16     |
| IN       | Balanced  | S1 Human rules      | AI regime    | Calm            | 197      | 3.17                 | 0.53     |
| IN       | Balanced  | S1 Human rules      | AI regime    | Turbulent       | 54       | 1.92                 | 0.21     |
| IN       | Balanced  | S1 Human rules      | Human phase  | Downturn        | 83       | 0.79                 | 0.13     |
| IN       | Balanced  | S1 Human rules      | Human phase  | Recovery        | 59       | 6.05                 | 0.86     |
| IN       | Balanced  | S1 Human rules      | Human phase  | Expansion       | 59       | 7.75                 | 1.06     |
| IN       | Balanced  | S1 Human rules      | Human phase  | Slowdown        | 32       | -4.95                | -0.87    |
| IN       | Balanced  | S1 Human rules      | Human phase  | Neutral (stale) | 18       | 0.38                 | 0.05     |
| IN       | Balanced  | S2 AI               | AI regime    | Calm            | 197      | 3.42                 | 0.51     |
| IN       | Balanced  | S2 AI               | AI regime    | Turbulent       | 54       | -0.26                | -0.02    |
| IN       | Balanced  | S2 AI               | Human phase  | Downturn        | 83       | 0.18                 | 0.02     |
| IN       | Balanced  | S2 AI               | Human phase  | Recovery        | 59       | 5.57                 | 0.84     |
| IN       | Balanced  | S2 AI               | Human phase  | Expansion       | 59       | 8.36                 | 1.08     |
| IN       | Balanced  | S2 AI               | Human phase  | Slowdown        | 32       | -6.28                | -0.80    |
| IN       | Balanced  | S2 AI               | Human phase  | Neutral (stale) | 18       | 1.34                 | 0.16     |
| IN       | Balanced  | S3 Man + Machine    | AI regime    | Calm            | 197      | 3.52                 | 0.54     |
| IN       | Balanced  | S3 Man + Machine    | AI regime    | Turbulent       | 54       | 1.13                 | 0.11     |
| IN       | Balanced  | S3 Man + Machine    | Human phase  | Downturn        | 83       | 0.59                 | 0.08     |
| IN       | Balanced  | S3 Man + Machine    | Human phase  | Recovery        | 59       | 6.08                 | 0.86     |
| IN       | Balanced  | S3 Man + Machine    | Human phase  | Expansion       | 59       | 8.67                 | 1.09     |
| IN       | Balanced  | S3 Man + Machine    | Human phase  | Slowdown        | 32       | -5.63                | -0.84    |
| IN       | Balanced  | S3 Man + Machine    | Human phase  | Neutral (stale) | 18       | 0.86                 | 0.11     |
| US       | Benchmark | 60/40               | AI regime    | Calm            | 193      | 4.27                 | 0.57     |
| US       | Benchmark | 60/40               | AI regime    | Turbulent       | 58       | 12.12                | 0.90     |
| US       | Benchmark | 60/40               | Human phase  | Downturn        | 86       | 5.99                 | 0.63     |
| US       | Benchmark | 60/40               | Human phase  | Expansion       | 78       | 3.55                 | 0.41     |
| US       | Benchmark | 60/40               | Human phase  | Recovery        | 54       | 6.91                 | 0.66     |
| US       | Benchmark | 60/40               | Human phase  | Slowdown        | 33       | 10.97                | 1.39     |
| US       | Benchmark | Diversified 60/20   | AI regime    | Calm            | 193      | 4.69                 | 0.59     |
| US       | Benchmark | Diversified 60/20   | AI regime    | Turbulent       | 58       | 12.27                | 0.83     |
| US       | Benchmark | Diversified 60/20   | Human phase  | Downturn        | 86       | 6.62                 | 0.66     |
| US       | Benchmark | Diversified 60/20   | Human phase  | Expansion       | 78       | 4.10                 | 0.43     |
| US       | Benchmark | Diversified 60/20   | Human phase  | Recovery        | 54       | 7.08                 | 0.62     |
| US       | Benchmark | Diversified 60/20   | Human phase  | Slowdown        | 33       | 10.46                | 1.20     |
| US       | Benchmark | Permanent           | AI regime    | Calm            | 193      | 3.75                 | 0.58     |
| US       | Benchmark | Permanent           | AI regime    | Turbulent       | 58       | 8.98                 | 0.97     |
| US       | Benchmark | Permanent           | Human phase  | Downturn        | 86       | 5.28                 | 0.74     |
| US       | Benchmark | Permanent           | Human phase  | Expansion       | 78       | 3.88                 | 0.56     |
| US       | Benchmark | Permanent           | Human phase  | Recovery        | 54       | 6.18                 | 0.71     |
| US       | Benchmark | Permanent           | Human phase  | Slowdown        | 33       | 4.65                 | 0.85     |
| US       | Benchmark | 1/N                 | AI regime    | Calm            | 193      | 2.60                 | 0.48     |
| US       | Benchmark | 1/N                 | AI regime    | Turbulent       | 58       | 6.86                 | 0.73     |
| US       | Benchmark | 1/N                 | Human phase  | Downturn        | 86       | 3.86                 | 0.60     |
| US       | Benchmark | 1/N                 | Human phase  | Expansion       | 78       | 3.33                 | 0.54     |
| US       | Benchmark | 1/N                 | Human phase  | Recovery        | 54       | 3.22                 | 0.41     |
| US       | Benchmark | 1/N                 | Human phase  | Slowdown        | 33       | 4.06                 | 0.77     |
| US       | Benchmark | Risk parity         | AI regime    | Calm            | 193      | 1.16                 | 0.44     |
| US       | Benchmark | Risk parity         | AI regime    | Turbulent       | 58       | 2.58                 | 0.58     |
| US       | Benchmark | Risk parity         | Human phase  | Downturn        | 86       | 1.37                 | 0.39     |
| US       | Benchmark | Risk parity         | Human phase  | Expansion       | 78       | 1.13                 | 0.41     |
| US       | Benchmark | Risk parity         | Human phase  | Recovery        | 54       | 1.88                 | 0.53     |
| US       | Benchmark | Risk parity         | Human phase  | Slowdown        | 33       | 2.02                 | 0.89     |
| EU       | Benchmark | 60/40               | AI regime    | Calm            | 185      | 1.85                 | 0.25     |
| EU       | Benchmark | 60/40               | AI regime    | Turbulent       | 66       | 8.11                 | 0.75     |
| EU       | Benchmark | 60/40               | Human phase  | Expansion       | 70       | 3.74                 | 0.61     |
| EU       | Benchmark | 60/40               | Human phase  | Slowdown        | 59       | -2.10                | -0.22    |
| EU       | Benchmark | 60/40               | Human phase  | Downturn        | 62       | 0.92                 | 0.10     |
| EU       | Benchmark | 60/40               | Human phase  | Recovery        | 60       | 11.39                | 1.33     |
| EU       | Benchmark | Diversified 60/20   | AI regime    | Calm            | 185      | 2.82                 | 0.38     |
| EU       | Benchmark | Diversified 60/20   | AI regime    | Turbulent       | 66       | 8.13                 | 0.69     |
| EU       | Benchmark | Diversified 60/20   | Human phase  | Expansion       | 70       | 4.02                 | 0.61     |
| EU       | Benchmark | Diversified 60/20   | Human phase  | Slowdown        | 59       | -0.43                | -0.04    |
| EU       | Benchmark | Diversified 60/20   | Human phase  | Downturn        | 62       | 1.48                 | 0.15     |
| EU       | Benchmark | Diversified 60/20   | Human phase  | Recovery        | 60       | 11.82                | 1.34     |
| EU       | Benchmark | Permanent           | AI regime    | Calm            | 185      | 3.35                 | 0.66     |
| EU       | Benchmark | Permanent           | AI regime    | Turbulent       | 66       | 5.64                 | 0.83     |
| EU       | Benchmark | Permanent           | Human phase  | Expansion       | 70       | 2.81                 | 0.63     |
| EU       | Benchmark | Permanent           | Human phase  | Slowdown        | 59       | 2.24                 | 0.40     |
| EU       | Benchmark | Permanent           | Human phase  | Downturn        | 62       | 5.74                 | 0.96     |
| EU       | Benchmark | Permanent           | Human phase  | Recovery        | 60       | 5.12                 | 0.81     |
| EU       | Benchmark | 1/N                 | AI regime    | Calm            | 185      | 2.75                 | 0.62     |
| EU       | Benchmark | 1/N                 | AI regime    | Turbulent       | 66       | 3.52                 | 0.53     |
| EU       | Benchmark | 1/N                 | Human phase  | Expansion       | 70       | 0.76                 | 0.18     |
| EU       | Benchmark | 1/N                 | Human phase  | Slowdown        | 59       | 3.49                 | 0.64     |
| EU       | Benchmark | 1/N                 | Human phase  | Downturn        | 62       | 3.09                 | 0.57     |
| EU       | Benchmark | 1/N                 | Human phase  | Recovery        | 60       | 4.83                 | 0.87     |
| EU       | Benchmark | Risk parity         | AI regime    | Calm            | 185      | 0.30                 | 0.13     |
| EU       | Benchmark | Risk parity         | AI regime    | Turbulent       | 66       | 1.34                 | 0.49     |
| EU       | Benchmark | Risk parity         | Human phase  | Expansion       | 70       | -0.08                | -0.04    |
| EU       | Benchmark | Risk parity         | Human phase  | Slowdown        | 59       | -0.37                | -0.12    |
| EU       | Benchmark | Risk parity         | Human phase  | Downturn        | 62       | 1.01                 | 0.45     |
| EU       | Benchmark | Risk parity         | Human phase  | Recovery        | 60       | 1.82                 | 0.73     |
| IN       | Benchmark | 60/40               | AI regime    | Calm            | 197      | 4.60                 | 0.41     |
| IN       | Benchmark | 60/40               | AI regime    | Turbulent       | 54       | 2.95                 | 0.17     |
| IN       | Benchmark | 60/40               | Human phase  | Downturn        | 83       | 2.67                 | 0.19     |
| IN       | Benchmark | 60/40               | Human phase  | Recovery        | 59       | 8.49                 | 0.82     |
| IN       | Benchmark | 60/40               | Human phase  | Expansion       | 59       | 12.72                | 1.01     |
| IN       | Benchmark | 60/40               | Human phase  | Slowdown        | 32       | -11.95               | -0.90    |
| IN       | Benchmark | 60/40               | Human phase  | Neutral (stale) | 18       | -1.43                | -0.12    |
| IN       | Benchmark | Diversified 60/20   | AI regime    | Calm            | 197      | 5.63                 | 0.52     |
| IN       | Benchmark | Diversified 60/20   | AI regime    | Turbulent       | 54       | 1.24                 | 0.07     |
| IN       | Benchmark | Diversified 60/20   | Human phase  | Downturn        | 83       | 2.30                 | 0.16     |
| IN       | Benchmark | Diversified 60/20   | Human phase  | Recovery        | 59       | 8.45                 | 0.86     |
| IN       | Benchmark | Diversified 60/20   | Human phase  | Expansion       | 59       | 13.60                | 1.12     |
| IN       | Benchmark | Diversified 60/20   | Human phase  | Slowdown        | 32       | -10.60               | -0.83    |
| IN       | Benchmark | Diversified 60/20   | Human phase  | Neutral (stale) | 18       | 1.31                 | 0.12     |
| IN       | Benchmark | Permanent           | AI regime    | Calm            | 197      | 4.21                 | 0.71     |
| IN       | Benchmark | Permanent           | AI regime    | Turbulent       | 54       | 1.68                 | 0.19     |
| IN       | Benchmark | Permanent           | Human phase  | Downturn        | 83       | 2.50                 | 0.35     |
| IN       | Benchmark | Permanent           | Human phase  | Recovery        | 59       | 4.64                 | 0.82     |
| IN       | Benchmark | Permanent           | Human phase  | Expansion       | 59       | 7.86                 | 1.16     |
| IN       | Benchmark | Permanent           | Human phase  | Slowdown        | 32       | -1.56                | -0.25    |
| IN       | Benchmark | Permanent           | Human phase  | Neutral (stale) | 18       | 1.40                 | 0.17     |
| IN       | Benchmark | 1/N                 | AI regime    | Calm            | 197      | 3.81                 | 0.74     |
| IN       | Benchmark | 1/N                 | AI regime    | Turbulent       | 54       | -1.52                | -0.17    |
| IN       | Benchmark | 1/N                 | Human phase  | Downturn        | 83       | 1.12                 | 0.16     |
| IN       | Benchmark | 1/N                 | Human phase  | Recovery        | 59       | 1.10                 | 0.21     |
| IN       | Benchmark | 1/N                 | Human phase  | Expansion       | 59       | 6.61                 | 1.19     |
| IN       | Benchmark | 1/N                 | Human phase  | Slowdown        | 32       | 0.61                 | 0.10     |
| IN       | Benchmark | 1/N                 | Human phase  | Neutral (stale) | 18       | 5.64                 | 0.80     |
| IN       | Benchmark | Risk parity         | AI regime    | Calm            | 197      | 1.90                 | 0.47     |
| IN       | Benchmark | Risk parity         | AI regime    | Turbulent       | 54       | -0.94                | -0.12    |
| IN       | Benchmark | Risk parity         | Human phase  | Downturn        | 83       | 0.01                 | 0.00     |
| IN       | Benchmark | Risk parity         | Human phase  | Recovery        | 59       | 1.31                 | 0.27     |
| IN       | Benchmark | Risk parity         | Human phase  | Expansion       | 59       | 3.69                 | 0.87     |
| IN       | Benchmark | Risk parity         | Human phase  | Slowdown        | 32       | 1.62                 | 0.32     |
| IN       | Benchmark | Risk parity         | Human phase  | Neutral (stale) | 18       | -1.32                | -0.31    |

## 9. Robustness facts

Costs 25/50 bp and US REIT row, Balanced [t35b_robustness_costs_reit]

| region   | strategy                    | cost bp   | Sharpe   | CAGR %   | Max DD %   |
|:---------|:----------------------------|:----------|:---------|:---------|:-----------|
| US       | S0 base portfolio         | 25        | 0.64     | 7.84     | -34.06     |
| US       | S1 Human rules              | 25        | 0.58     | 6.31     | -25.12     |
| US       | S2 AI                       | 25        | 0.62     | 7.17     | -28.34     |
| US       | S3 Man + Machine            | 25        | 0.61     | 6.90     | -26.91     |
| EU       | S0 base portfolio         | 25        | 0.47     | 5.12     | -34.67     |
| EU       | S1 Human rules              | 25        | 0.54     | 5.10     | -23.12     |
| EU       | S2 AI                       | 25        | 0.45     | 4.72     | -31.09     |
| EU       | S3 Man + Machine            | 25        | 0.51     | 5.15     | -28.27     |
| IN       | S0 base portfolio         | 25        | 0.37     | 9.41     | -24.88     |
| IN       | S1 Human rules              | 25        | 0.36     | 8.79     | -15.52     |
| IN       | S2 AI                       | 25        | 0.32     | 8.86     | -24.89     |
| IN       | S3 Man + Machine            | 25        | 0.36     | 9.08     | -20.56     |
| US       | S0 base portfolio         | 50        | 0.64     | 7.77     | -34.14     |
| US       | S1 Human rules              | 50        | 0.50     | 5.68     | -25.83     |
| US       | S2 AI                       | 50        | 0.61     | 7.04     | -28.57     |
| US       | S3 Man + Machine            | 50        | 0.57     | 6.53     | -27.34     |
| EU       | S0 base portfolio         | 50        | 0.46     | 5.06     | -34.75     |
| EU       | S1 Human rules              | 50        | 0.49     | 4.71     | -23.45     |
| EU       | S2 AI                       | 50        | 0.43     | 4.61     | -31.20     |
| EU       | S3 Man + Machine            | 50        | 0.48     | 4.92     | -28.43     |
| IN       | S0 base portfolio         | 50        | 0.36     | 9.32     | -25.00     |
| IN       | S1 Human rules              | 50        | 0.23     | 7.89     | -16.19     |
| IN       | S2 AI                       | 50        | 0.31     | 8.75     | -25.01     |
| IN       | S3 Man + Machine            | 50        | 0.30     | 8.57     | -20.94     |
| US       | S0 + 5% US REIT from equity | 10        | 0.63     | 7.77     | -34.82     |

Real-asset toggles, Balanced [t41_toggles]

| toggle                | region   | strategy            | Sharpe   | CAGR %   | Max DD %   |
|:----------------------|:---------|:--------------------|:---------|:---------|:-----------|
| (b) 10% comm, 0% gold | US       | S0 base portfolio | 0.58     | 7.34     | -36.47     |
| (b) 10% comm, 0% gold | US       | S1 Human rules      | 0.56     | 6.21     | -26.33     |
| (b) 10% comm, 0% gold | US       | S2 AI               | 0.57     | 6.73     | -29.65     |
| (b) 10% comm, 0% gold | US       | S3 Man + Machine    | 0.57     | 6.62     | -28.14     |
| (b) 10% comm, 0% gold | EU       | S0 base portfolio | 0.41     | 4.69     | -36.95     |
| (b) 10% comm, 0% gold | EU       | S1 Human rules      | 0.51     | 4.97     | -24.99     |
| (b) 10% comm, 0% gold | EU       | S2 AI               | 0.39     | 4.35     | -32.76     |
| (b) 10% comm, 0% gold | EU       | S3 Man + Machine    | 0.46     | 4.85     | -30.23     |
| (b) 10% comm, 0% gold | IN       | S0 base portfolio | 0.32     | 8.94     | -26.83     |
| (b) 10% comm, 0% gold | IN       | S1 Human rules      | 0.37     | 8.89     | -16.74     |
| (b) 10% comm, 0% gold | IN       | S2 AI               | 0.26     | 8.40     | -26.83     |
| (b) 10% comm, 0% gold | IN       | S3 Man + Machine    | 0.33     | 8.88     | -22.54     |
| (c) 0% comm, 10% gold | US       | S0 base portfolio | 0.70     | 8.31     | -31.49     |
| (c) 0% comm, 10% gold | US       | S1 Human rules      | 0.67     | 7.01     | -22.84     |
| (c) 0% comm, 10% gold | US       | S2 AI               | 0.69     | 7.65     | -26.65     |
| (c) 0% comm, 10% gold | US       | S3 Man + Machine    | 0.68     | 7.52     | -24.94     |
| (c) 0% comm, 10% gold | EU       | S0 base portfolio | 0.53     | 5.58     | -32.14     |
| (c) 0% comm, 10% gold | EU       | S1 Human rules      | 0.58     | 5.37     | -22.62     |
| (c) 0% comm, 10% gold | EU       | S2 AI               | 0.51     | 5.20     | -29.15     |
| (c) 0% comm, 10% gold | EU       | S3 Man + Machine    | 0.56     | 5.52     | -26.95     |
| (c) 0% comm, 10% gold | IN       | S0 base portfolio | 0.43     | 9.98     | -22.03     |
| (c) 0% comm, 10% gold | IN       | S1 Human rules      | 0.48     | 9.71     | -14.55     |
| (c) 0% comm, 10% gold | IN       | S2 AI               | 0.39     | 9.45     | -22.03     |
| (c) 0% comm, 10% gold | IN       | S3 Man + Machine    | 0.46     | 9.85     | -18.37     |

EWMA lambda, Balanced [t48_ewma_lambda]

| region   | EWMA lambda (weekly)   | HAR gate on % of years   | GBM gate on % of years   | QLIKE EWMA twin (mean)   | Sharpe S0   | Sharpe S1   | Sharpe S2   | Sharpe S3   | DSR prob S2   |
|:---------|:-----------------------|:-------------------------|:-------------------------|:-------------------------|:------------|:------------|:------------|:------------|:--------------|
| EU       | 0.734                  | 100.000                  | 71.429                   | 0.679                    | 0.476       | 0.567       | 0.455       | 0.524       | 0.673         |
| EU       | 0.940                  | 23.810                   | 4.762                    | 0.486                    | 0.476       | 0.545       | 0.437       | 0.501       | 0.644         |
| EU       | 0.970                  | 42.857                   | 4.762                    | 0.504                    | 0.476       | 0.529       | 0.421       | 0.482       | 0.619         |
| IN       | 0.734                  | 71.429                   | 71.429                   | 0.673                    | 0.375       | 0.429       | 0.325       | 0.399       | 0.454         |
| IN       | 0.940                  | 23.810                   | 9.524                    | 0.499                    | 0.375       | 0.431       | 0.332       | 0.400       | 0.467         |
| IN       | 0.970                  | 42.857                   | 9.524                    | 0.511                    | 0.375       | 0.431       | 0.344       | 0.409       | 0.486         |
| US       | 0.734                  | 71.429                   | 61.905                   | 0.723                    | 0.647       | 0.619       | 0.632       | 0.632       | 0.879         |
| US       | 0.940                  | 42.857                   | 23.810                   | 0.577                    | 0.647       | 0.586       | 0.603       | 0.607       | 0.853         |
| US       | 0.970                  | 42.857                   | 33.333                   | 0.572                    | 0.647       | 0.590       | 0.595       | 0.606       | 0.845         |

Placebo Sharpe gaps vs S0 [t47_placebo]

| region   | datasets   | S1-S0 Sharpe mean   | S1-S0 p5   | S1-S0 p95   | S2-S0 Sharpe mean   | S2-S0 p5   | S2-S0 p95   | S3-S0 Sharpe mean   | S3-S0 p5   | S3-S0 p95   |
|:---------|:-----------|:--------------------|:-----------|:------------|:--------------------|:-----------|:------------|:--------------------|:-----------|:------------|
| EU       | 20         | 0.006               | -0.053     | 0.084       | -0.010              | -0.038     | 0.015       | 0.001               | -0.040     | 0.044       |
| IN       | 20         | -0.042              | -0.106     | 0.044       | -0.003              | -0.030     | 0.020       | -0.020              | -0.066     | 0.026       |
| US       | 20         | -0.027              | -0.106     | 0.050       | -0.016              | -0.046     | 0.024       | -0.018              | -0.068     | 0.044       |

Forward view, Balanced [t42_forward_view]

| region   | profile   | strategy            | P_turb today   | P(loss over 5y) %   | bad (5th pct) ann. %   | median ann. %   | good (95th pct) ann. %   | median max DD %   | P(max DD worse than tolerance) %   |
|:---------|:----------|:--------------------|:---------------|:--------------------|:-----------------------|:----------------|:-------------------------|:------------------|:-----------------------------------|
| US       | Balanced  | S0 base portfolio | 0.64           | 7.25                | -1.14                  | 8.43            | 15.87                    | -12.72            | 27.80                              |
| US       | Balanced  | S1 Human rules      | 0.64           | 5.95                | -0.52                  | 7.02            | 13.03                    | -11.98            | 18.40                              |
| US       | Balanced  | S2 AI               | 0.64           | 7.35                | -0.83                  | 7.65            | 14.30                    | -12.33            | 25.65                              |
| US       | Balanced  | S3 Man + Machine    | 0.64           | 6.65                | -0.54                  | 7.52            | 13.90                    | -12.35            | 22.80                              |
| EU       | Balanced  | S0 base portfolio | 0.55           | 11.65               | -2.63                  | 5.47            | 11.26                    | -12.27            | 21.30                              |
| EU       | Balanced  | S1 Human rules      | 0.55           | 6.45                | -0.49                  | 5.43            | 10.45                    | -10.41            | 8.50                               |
| EU       | Balanced  | S2 AI               | 0.55           | 12.20               | -2.27                  | 5.03            | 10.74                    | -12.13            | 18.90                              |
| EU       | Balanced  | S3 Man + Machine    | 0.55           | 9.90                | -1.30                  | 5.46            | 11.05                    | -11.49            | 16.60                              |
| IN       | Balanced  | S0 base portfolio | 0.00           | 0.70                | 4.15                   | 9.15            | 14.59                    | -5.96             | 11.10                              |
| IN       | Balanced  | S1 Human rules      | 0.00           | 0.10                | 4.99                   | 8.99            | 13.34                    | -5.04             | 0.10                               |
| IN       | Balanced  | S2 AI               | 0.00           | 0.85                | 3.71                   | 8.71            | 13.86                    | -5.89             | 11.15                              |
| IN       | Balanced  | S3 Man + Machine    | 0.00           | 0.25                | 4.58                   | 9.11            | 13.86                    | -5.45             | 0.95                               |

Monte Carlo calibration, Balanced [t42b_mc_calibration]

| region   | profile   | strategy            | starts   | coverage_pct   | below_pct   | above_pct   |
|:---------|:----------|:--------------------|:---------|:---------------|:------------|:------------|
| EU       | Balanced  | S0 base portfolio | 167      | 90.4           | 0.6         | 9.0         |
| EU       | Balanced  | S1 Human rules      | 167      | 91.0           | 0.0         | 9.0         |
| EU       | Balanced  | S2 AI               | 167      | 89.8           | 0.6         | 9.6         |
| EU       | Balanced  | S3 Man + Machine    | 167      | 90.4           | 0.6         | 9.0         |
| IN       | Balanced  | S0 base portfolio | 167      | 93.4           | 3.0         | 3.6         |
| IN       | Balanced  | S1 Human rules      | 167      | 89.2           | 3.0         | 7.8         |
| IN       | Balanced  | S2 AI               | 167      | 92.8           | 3.0         | 4.2         |
| IN       | Balanced  | S3 Man + Machine    | 167      | 93.4           | 3.0         | 3.6         |
| US       | Balanced  | S0 base portfolio | 167      | 82.6           | 0.6         | 16.8        |
| US       | Balanced  | S1 Human rules      | 167      | 88.0           | 0.6         | 11.4        |
| US       | Balanced  | S2 AI               | 167      | 86.2           | 0.6         | 13.2        |
| US       | Balanced  | S3 Man + Machine    | 167      | 86.8           | 0.6         | 12.6        |

Alternatives [t44_alternatives]

| series                                 | first   | last    | months   | CAGR %   | vol %   | Sharpe   | MaxDD %   | skew   | corr US equity   | corr EU equity   | corr IN equity   |
|:---------------------------------------|:--------|:--------|:---------|:---------|:--------|:---------|:----------|:-------|:-----------------|:-----------------|:-----------------|
| MERFX                                  | 2006-01 | 2026-11 | 251      | 3.54     | 3.11    | 0.59     | -7.62     | -0.90  | 0.48             | -0.03            | -0.40            |
| ARBFX                                  | 2006-01 | 2026-11 | 251      | 3.27     | 3.25    | 0.48     | -6.41     | -1.21  | 0.42             | -0.06            | -0.39            |
| CVSIX                                  | 2006-01 | 2026-11 | 251      | 4.00     | 4.39    | 0.53     | -18.32    | -1.23  | 0.89             | 0.21             | -0.19            |
| ALT sleeve (25/25/50)                  | 2006-01 | 2026-11 | 251      | 3.72     | 3.25    | 0.62     | -10.89    | -1.19  | 0.82             | 0.08             | -0.32            |
| AQR TSMOM (+T-bill)                    | 2006-01 | 2026-05 | 245      | 7.18     | 13.11   | 0.47     | -24.77    | 0.16   | -0.19            | -0.21            | -0.37            |
| AQR style premia multi-style (+T-bill) | 2006-01 | 2026-02 | 242      | 3.57     | 1.99    | 0.95     | -3.72     | -1.28  | -0.08            | -0.20            | -0.57            |
| AQR carry, all asset classes (+T-bill) | 2006-01 | 2026-02 | 242      | 2.19     | 3.68    | 0.16     | -10.38    | -1.14  | 0.28             | -0.08            | -0.47            |
| Cboe BXM                               | 2006-01 | 2026-11 | 251      | 6.11     | 10.73   | 0.45     | -35.81    | -1.39  | 0.88             | 0.58             | 0.19             |
| Cboe PUT                               | 2007-02 | 2026-11 | 238      | 6.97     | 10.72   | 0.54     | -32.66    | -1.67  | 0.86             | 0.56             | 0.18             |

v1 global design, all rows [outputs/tables/t15a_headline]

| profile      | strategy                        | CAGR %   | Vol %   | Sharpe   | Max DD %   | CE at profile gamma %   |
|:-------------|:--------------------------------|:---------|:--------|:---------|:-----------|:------------------------|
| Conservative | Strategic                       | 5.27     | 6.86    | 0.53     | -21.42     | 1.31                    |
| Conservative | Full (main)                     | 5.19     | 7.21    | 0.50     | -17.34     | 1.02                    |
| Conservative | Full, whole-portfolio VT        | 4.94     | 7.38    | 0.46     | -18.34     | 0.67                    |
| Balanced     | Strategic                       | 6.42     | 9.27    | 0.54     | -33.51     | 2.38                    |
| Balanced     | Full (main)                     | 6.35     | 9.72    | 0.51     | -28.08     | 2.11                    |
| Balanced     | Full, whole-portfolio VT        | 6.10     | 9.85    | 0.48     | -28.37     | 1.81                    |
| Growth       | Strategic                       | 7.48     | 11.98   | 0.52     | -44.39     | 3.38                    |
| Growth       | Full (main)                     | 7.77     | 13.71   | 0.49     | -42.18     | 3.00                    |
| Growth       | Full, whole-portfolio VT        | 7.59     | 13.71   | 0.48     | -41.03     | 2.82                    |
| Aggressive   | Strategic                       | 8.31     | 14.19   | 0.52     | -51.43     | 5.31                    |
| Aggressive   | Full (main)                     | 8.38     | 15.66   | 0.49     | -48.19     | 5.17                    |
| Aggressive   | Full, whole-portfolio VT        | 8.25     | 15.59   | 0.48     | -46.44     | 5.06                    |
| Benchmark    | 60/40                           | 7.82     | 9.80    | 0.64     | -32.57     | 3.44                    |
| Benchmark    | 1/N                             | 6.42     | 11.99   | 0.44     | -44.52     | 0.95                    |
| Benchmark    | RP                              | 4.25     | 5.76    | 0.46     | -19.54     | 1.63                    |
| Benchmark    | baseline_v1 (VT: GBM + regimes) | 6.42     | 10.68   | 0.48     | -27.87     | 1.69                    |

Figures (`code/outputs/v2/figures/`)
- dashboard_v3_explore_regimes.png
- dashboard_v3_landing.png
- dashboard_v3_mobile_landing.png
- dashboard_v3_options_chart.png
- dashboard_v3_options_forward.png
- dashboard_v3_options_macro.png
- dashboard_v3_options_mood.png
- dashboard_v3_options_top.png
- dashboard_v3_quiz_question.png
- dashboard_v3_quiz_result.png
- dashboard_v3_verdict.png
- f30_regime_timelines.png
- f31_correlations_calm_vs_turbulent.png
- f32_cross_region_pturb.png
- f33_cumulative_balanced.png
- f34_ce_diff_s2_s1.png

## 10. Limitations facts
- v2 designed after v1 results (post hoc), pre-registered before any v2 performance number [D36]
- India: no medium bond; NSE tenor indices from 2018, CCIL geo-blocked [D38, D53]
- India human phase 'Neutral (stale)' months: 18 [t31a]
- Chronos not rerun for v2 [D47, D54]
- ARBFX graded FAIL in the audit (stale run, two unconfirmed 2001 jumps), kept [D38]
- Alternatives sleeve correlation with US equity: 0.82 [t44]
- CVSIX is relative value with convertible-arbitrage heritage [D38]
- OECD CLI and several non-US macro series are latest vintage [data/processed/macro_catalog.csv]
- Dashboard macro table: display only; India output gap, repo rate and Taylor rule not available [D63, D65]

## 11. Run time and reproducibility facts
- Commits: v1 d727a9e; v2 pre-registration 823c828; v2.1 freeze a894a95; t50 2a87703; dashboard v2 6c9f4c2; dashboard v3 12cb025 [git log]
- v1 run 5 to 13 minutes; v2 about 15 minutes; look-ahead test about 10 minutes [CHECKPOINTS]
- Bootstrap: stationary block, mean 12 months, 2,000 resamples [D44, D48k]
- Monte Carlo: 2,000 paths, 5-year horizon [D45, D47]
- Commands: python run_all.py; python run_all.py --v2; python -m src.v2_ci_levels; python run_all.py --dashboard; python -m tests.test_no_lookahead [code/README]
- Licensed raw files not committed; SHA-256 checksums committed [code/.gitignore]

## 12. Citable references (✅ in REFERENCES.md)

- Agarwal, V., Fung, W., Loon, Y.C. & Naik, N. (2011). Risk and return in convertible arbitrage: Evidence from the convertible bond market. *Journal of Empirical Finance* 18(2), 175–194.
  - supports: Convertible arbitrage = long CB, hedged equity; supply and crisis risk [REFERENCES.md #38]
- Ang, A. & Bekaert, G. (2002). International asset allocation with regime shifts. *RFS* 15(4), 1137–1187.
  - supports: Regimes across countries: bear regime = higher correlations and vol; diversification still has value [REFERENCES.md #33]
- Ang, A. & Timmermann, A. (2012). Regime changes and financial markets. *Annual Review of Financial Economics* 4, 313–337.
  - supports: Survey of regime-switching models; justifies Markov switching / HMM [REFERENCES.md #35]
- Ansari, A.F. et al. (2024). Chronos: Learning the language of time series. *Transactions on Machine Learning Research* (10/2024).
  - supports: Chronos-Bolt forecaster; zero-shot [REFERENCES.md #29]
- Asness, C., Moskowitz, T. & Pedersen, L. (2013). Value and momentum everywhere. *JF* 68(3), 929–985.
  - supports: Momentum across asset classes [REFERENCES.md #23]
- Avramov, D., Cheng, S. & Metzker, L. (2023). Machine learning vs. economic restrictions: Evidence from stock return predictability. *Management Science* 69(5), 2587–2619.
  - supports: ML edge shrinks with costs and economic restrictions [REFERENCES.md #16]
- Bailey, D. & López de Prado, M. (2014). The deflated Sharpe ratio. *Journal of Portfolio Management* 40(5), 94–107.
  - supports: Multiple-testing correction [REFERENCES.md #17]
- Baur, D. & Lucey, B. (2010). Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *Financial Review* 45(2), 217–229.
  - supports: Gold: hedge on average, short-lived safe haven in crashes [REFERENCES.md #43]
- Bianchi, D., Büchner, M. & Tamoni, A. (2021). Bond risk premiums with machine learning. *RFS* 34, 1046–1089.
  - supports: ML for bond premia
  - note: via JFQA reference list [REFERENCES.md #21]
- Bollerslev, T., Tauchen, G. & Zhou, H. (2009). Expected stock returns and variance risk premia. *RFS* 22(11), 4463–4492.
  - supports: Volatility premium behind the PutWrite sleeve [REFERENCES.md #30]
- Bridgewater Associates (2012). *The All Weather Story*.
  - supports: Growth × inflation quadrants; equal risk per environment
  - type: practitioner [REFERENCES.md #2]
- Brock, W., Lakonishok, J. & LeBaron, B. (1992). Simple technical trading rules and the stochastic properties of stock returns. *JF* 47(5), 1731–1764.
  - supports: Moving-average rules; bootstrap tests [REFERENCES.md #25]
- Campbell, J. & Thompson, S. (2008). Predicting excess stock returns out of sample: Can anything beat the historical average? *RFS* 21(4), 1509–1531.
  - supports: Sign/shrinkage restrictions help [REFERENCES.md #12]
- Campbell, J., Pflueger, C. & Viceira, L. (2020). Macroeconomic drivers of bond and equity risks. *Journal of Political Economy* 128(8), 3148–3185.
  - supports: Stock-bond correlation flipped sign around 2001 [REFERENCES.md #9]
- Cao, S., Jiang, W., Wang, J. & Yang, B. (2024). From man vs. machine to man + machine: The art and AI of stock analyses. *JFE* 160, 103910.
  - supports: Human vs AI framing: AI wins when information is transparent and voluminous [REFERENCES.md #36]
- Cederburg, S., O'Doherty, M., Wang, F. & Yan, X. (2020). On the performance of volatility-managed portfolios. *Journal of Financial Economics* 138(1), 95–117.
  - supports: Out-of-sample, managed doesn't systematically beat unmanaged [REFERENCES.md #7]
- D'Acunto, F., Prabhala, N. & Rossi, A. (2019). The promises and pitfalls of robo-advising. *RFS* 32(5), 1983–2020.
  - supports: Indian robo-advisor: helps undiversified investors, cuts biases [REFERENCES.md #27]
- DeMiguel, V., Garlappi, L. & Uppal, R. (2009). Optimal versus naive diversification. *RFS* 22(5), 1915–1953.
  - supports: 1/N benchmark [REFERENCES.md #13]
- Drobetz, W., Hollstein, F., Otto, T. & Prokopczuk, M. (2025). Estimating stock market betas via machine learning. *JFQA* 60(3), 1074–1110 (online 2024).
  - supports: ML for risk estimates beats benchmarks; course list #29 [REFERENCES.md #20]
- Erb, C. & Harvey, C. (2013). The golden dilemma. *Financial Analysts Journal* 69(4), 10–42.
  - supports: Gold unreliable inflation hedge over practical horizons; valuation caveat [REFERENCES.md #44]
- Faber, M. (2007). A quantitative approach to tactical asset allocation. *Journal of Wealth Management* 9(4), 69–79.
  - supports: 10-month SMA rule
  - note: vol 9(4), starts p. 69 (end page: check [REFERENCES.md #24]
- Fidelity Asset Allocation Research Team. *The Business Cycle Approach to Asset Allocation*.
  - supports: Probabilistic phases (early/mid/late/recession); course reference
  - type: practitioner [REFERENCES.md #4]
- Fleming, J., Kirby, C. & Ostdiek, B. (2001). The economic value of volatility timing. *JF* 56(1), 329–352.
  - supports: Certainty-equivalent fee; vol timing beats static, robust to costs [REFERENCES.md #28]
- George, T. & Hwang, C.Y. (2004). The 52-week high and momentum investing. *JF* 59(5), 2145–2176.
  - supports: Distance to 52-week high. **Caveat: stock-level evidence; index-level use is our extension** [REFERENCES.md #26]
- Gorton, G. & Rouwenhorst, K.G. (2006). Facts and fantasies about commodity futures. *Financial Analysts Journal* 62(2), 47–68.
  - supports: Commodity futures: equity-like premium, negative correlation over the cycle, inflation-linked [REFERENCES.md #45]
- Goulet Coulombe, P., Leroux, M., Stevanovic, D. & Surprenant, S. (2022). How is machine learning useful for macroeconomic forecasting? *Journal of Applied Econometrics* 37(5), 920–964.
  - supports: ML gains come from nonlinearity, mainly in high-uncertainty periods [REFERENCES.md #15]
- Greetham, T. & Hartnell, M. (2004). *The Investment Clock*. Merrill Lynch.
  - supports: Phase names: Reflation, Recovery, Overheat, Stagflation
  - type: practitioner [REFERENCES.md #3]
- Gu, S., Kelly, B. & Xiu, D. (2020). Empirical asset pricing via machine learning. *RFS* 33(5), 2223–2273.
  - supports: ML in asset pricing (course list #21); gains come from nonlinear interactions; momentum, liquidity, volatility dominate [REFERENCES.md #18]
- Harvey, C., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. & Van Hemert, O. (2018). The impact of volatility targeting. *Journal of Portfolio Management* 45(1), 14–33.
  - supports: Helps equity and credit only; cuts tails [REFERENCES.md #8]
- Hurst, B., Ooi, Y.H. & Pedersen, L.H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* (Fall 2017).
  - supports: Trend following since 1880; crisis behaviour
  - note: journal and issue date confirmed; add volume/pages only after checking the PDF [REFERENCES.md #40]
- Ilmanen, A., Israel, R., Lee, R., Moskowitz, T. & Thapar, A. (2021). How do factor premia vary over time? A century of evidence. *Journal of Investment Management* 19(4), 15–57.
  - supports: Value, momentum, carry, defensive across 6 asset classes; timing hard after costs; source of the AQR dataset we use [REFERENCES.md #41]
- Israel, R., Kelly, B. & Moskowitz, T. (2020). Can machines "learn" finance? *Journal of Investment Management* 18(2), 23–36.
  - supports: Small data, low signal-to-noise: ML is evolutionary [REFERENCES.md #14]
- Koijen, R., Moskowitz, T., Pedersen, L.H. & Vrugt, E. (2018). Carry. *JFE* 127(2), 197–225.
  - supports: Carry across asset classes; carry crashes in global recessions [REFERENCES.md #39]
- Kozak, S., Nagel, S. & Santosh, S. (2020). Shrinking the cross-section. *Journal of Financial Economics* 135(2), 271–292.
  - supports: Shrinkage; course list #23 [REFERENCES.md #19]
- Kritzman, M., Page, S. & Turkington, D. (2012). Regime shifts: Implications for dynamic strategies. *Financial Analysts Journal* 68(3), 22–39.
  - supports: Statistical regimes (turbulence, inflation, growth); dynamic beats static OOS [REFERENCES.md #1]
- Longin, F. & Solnik, B. (2001). Extreme correlation of international equity markets. *JF* 56(2), 649–676.
  - supports: Cross-region correlation rises in bear markets, not bull markets [REFERENCES.md #34]
- Lumholdt, H. (2018). *Strategic and Tactical Asset Allocation: An Integrated Approach*. Cham: Palgrave Macmillan. doi:10.1007/978-3-319-89554-3
  - supports: The "human" benchmark: four-phase framework for tactical macro-drivers; SAA vs TAA
  - type: book [REFERENCES.md #5b]
- Mitchell, M. & Pulvino, T. (2001). Characteristics of risk and return in risk arbitrage. *JF* 56(6), 2135–2175.
  - supports: Merger arbitrage behaves like selling index puts; ~4%/yr excess [REFERENCES.md #37]
- Moreira, A. & Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4), 1611–1644.
  - supports: Scale by inverse past variance; replication test [REFERENCES.md #6]
- Moskowitz, T., Ooi, Y.H. & Pedersen, L. (2012). Time series momentum. *JFE* 104(2), 228–250.
  - supports: 12-month trend, all 58 assets [REFERENCES.md #22]
- Neville, H., Draaisma, T., Funnell, B., Harvey, C. & Van Hemert, O. (2021). The best strategies for inflationary times. *Journal of Portfolio Management* 47(8), 8–37.
  - supports: Inflation regime rule; 60/40 weak, trend and commodities strong [REFERENCES.md #10]
- Welch, I. & Goyal, A. (2008). A comprehensive look at the empirical performance of equity premium prediction. *Review of Financial Studies* 21(4), 1455–1508.
  - supports: Predictors fail OOS [REFERENCES.md #11]
- Whaley, R. (2002). Return and risk of CBOE Buy Write Monthly Index. *Journal of Derivatives* 10(2), 35–42.
  - supports: Covered-call (BXM) premium [REFERENCES.md #42]

## 13. v3 quadrant evidence (CP6b; post-v2 study, pre-registered in commit 11e0545, amended in 15f4ee0)

Table names are files in `code/outputs/v3/tables/`. Full-sample and descriptive only (D69): nothing here is used by a strategy. Generated from the tables by `src/v3_quadrants.py`; 2,000 bootstrap draws, mean block 12 months, seeds 6000 + 100·region + asset [D69d]. Units: percent per month, next-month return minus home cash, home currency. 'Estimate' = the asset's mean in that phase minus its mean over all labelled months (for an axis contrast: mean with the axis up minus mean with it down). Intervals are 90% unless labelled.

- Phase names shown to users: Recovery (Investment Clock: Recovery); Expansion (Investment Clock: Overheat); Peak (Investment Clock: Stagflation); Recession (Investment Clock: Reflation) [D68, `src/v3_names.py`]
- Window: holding months 2006-01 to 2026-11 (251 months) in every region [D76, t60_quadrant_evidence]
- India: 18 months (2025-06 to 2026-11) have a stale growth axis and are excluded from every version; US and EU: 0 [t60_quadrant_evidence, D20]
- India refresh attempt (D69l): CPI can be chain-linked from OECD KEI (18 overlapping months, ratio sd/mean 0.65%); industrial production cannot (year-on-year correlation 0.70 with the best match, mean gap 1.9 pp over 10 months). The growth axis needs IP and D27 may not be redefined, so the stale months stay Neutral with a badge [t60c_india_refresh]
- Cells tested: 4 phases × (7 assets + cash-versus-risky row) × 3 regions, plus US REITs (US only, no verdict) [t60_quadrant_evidence]
- Every quadrant cell of the main version has at least 36 months and 3 spells; the six 'insufficient' verdicts (O5, O6, O7 in the US and India) all come from the output-gap 'Slowdown' phase, which has 33 US and 32 India months [t61_framework_verdicts]

### Verdicts [t61_framework_verdicts]

All 69 claim × region verdicts: partly 32, not supported 19, holds 9, insufficient 6, fails 3

Verdicts by framework and region

| framework              | region   |   holds |   partly |   not supported |   fails |   insufficient |
|:-----------------------|:---------|--------:|---------:|----------------:|--------:|---------------:|
| All Weather            | EU       |       1 |        2 |               3 |       1 |              0 |
| All Weather            | IN       |       0 |        5 |               2 |       0 |              0 |
| All Weather            | US       |       1 |        2 |               2 |       2 |              0 |
| Investment Clock       | EU       |       1 |        3 |               0 |       0 |              0 |
| Investment Clock       | IN       |       1 |        1 |               2 |       0 |              0 |
| Investment Clock       | US       |       1 |        3 |               0 |       0 |              0 |
| Output-gap cycle rules | EU       |       3 |        6 |               3 |       0 |              0 |
| Output-gap cycle rules | IN       |       1 |        6 |               2 |       0 |              3 |
| Output-gap cycle rules | US       |       0 |        4 |               5 |       0 |              3 |

Claims marked robust (holds, also without 2008-09 and 2020, and probability-weighted; output-gap claims: crisis-excluded only): C3 US; C3 EU; B6 US; B6 EU; O1 EU; O5 EU

Verdict by claim and region [t61_framework_verdicts]

| id | claim | US | EU | IN |
|:--|:--|:--|:--|:--|
| C1 | Recovery: home equity above its average | partly | partly | not supported |
| C2 | Expansion: commodities above its average | partly | partly | holds |
| C3 | Peak: cash does better than the risky assets | holds (robust) | holds (robust) | not supported |
| C4 | Recession: home bonds above its average | partly | partly | partly |
| B1 | Home equity: stronger when growth is rising than when it is falling | not supported | not supported | not supported |
| B2 | Commodities: stronger when growth is rising than when it is falling | partly | partly | partly |
| B3 | Home bonds: stronger when growth is falling than when it is rising | not supported | partly | partly |
| B4 | Commodities: stronger when inflation is rising than when it is falling | fails | fails | partly |
| B5 | Gold: stronger when inflation is rising than when it is falling | fails | not supported | partly |
| B6 | Home equity: stronger when inflation is falling than when it is rising | holds (robust) | holds (robust) | not supported |
| B7 | Home bonds: stronger when inflation is falling than when it is rising | partly | not supported | partly |
| O1 | OG cycle: Recovery: home equity above its average | partly | holds (robust) | partly |
| O2 | OG cycle: Expansion: home equity above its average | not supported | partly | holds |
| O3 | OG cycle: Expansion: long minus short bonds below its average | not supported | partly | partly |
| O4 | OG cycle: Expansion: commodities above its average | partly | not supported | partly |
| O5 | OG cycle: Slowdown: home equity below its average | insufficient | holds (robust) | insufficient |
| O6 | OG cycle: Slowdown: long minus short bonds above its average | insufficient | not supported | insufficient |
| O7 | OG cycle: Slowdown: gold above its average | insufficient | partly | insufficient |
| O8 | OG cycle: Downturn: home equity below its average | not supported | partly | partly |
| O9 | OG cycle: Downturn: long minus short bonds above its average | not supported | partly | partly |
| O10 | OG cycle: Downturn: commodities below its average | not supported | partly | partly |
| O11 | OG cycle: Downturn: gold above its average | partly | holds | not supported |
| O12 | OG cycle: Downturn: alternatives below its average | partly | not supported | not supported |

Numbers behind each verdict [t61_framework_verdicts]: estimate, 90% interval, 95% and 99% intervals, months, spells, Newey-West t (3 lags)

| id | region | tested asset | months | spells | estimate | 90% | 95% | 99% | t | verdict |
|:--|:--|:--|--:|--:|--:|:--|:--|:--|--:|:--|
| C1 | US | Home equity | 51 | 18 | 0.31 | [-0.34, 0.90] | [-0.46, 1.05] | [-0.73, 1.34] | 0.76 | partly |
| C1 | EU | Home equity | 54 | 16 | 0.03 | [-0.54, 0.55] | [-0.63, 0.66] | [-0.86, 0.84] | 0.10 | partly |
| C1 | IN | Home equity | 39 | 18 | -0.30 | [-1.38, 1.07] | [-1.57, 1.32] | [-1.95, 1.80] | -0.43 | not supported |
| C2 | US | Commodities | 60 | 18 | 0.13 | [-0.88, 1.08] | [-1.08, 1.26] | [-1.52, 1.83] | 0.24 | partly |
| C2 | EU | Commodities | 75 | 18 | 0.34 | [-0.58, 1.21] | [-0.77, 1.43] | [-1.02, 1.85] | 0.68 | partly |
| C2 | IN | Commodities | 52 | 15 | 1.07 | [0.01, 2.13] | [-0.16, 2.39] | [-0.53, 2.92] | 1.83 | holds |
| C3 | US | Cash versus risky assets | 60 | 23 | 1.02 | [0.47, 1.99] | [0.40, 2.22] | [0.26, 2.70] | 2.85 | holds |
| C3 | EU | Cash versus risky assets | 43 | 7 | 1.24 | [0.51, 2.48] | [0.39, 2.75] | [0.23, 3.20] | 2.70 | holds |
| C3 | IN | Cash versus risky assets | 66 | 21 | -0.06 | [-0.50, 0.52] | [-0.61, 0.63] | [-0.85, 0.88] | -0.17 | not supported |
| C4 | US | Medium government bonds | 80 | 21 | 0.08 | [-0.07, 0.27] | [-0.09, 0.31] | [-0.14, 0.38] | 0.65 | partly |
| C4 | EU | Medium government bonds | 79 | 7 | 0.00 | [-0.15, 0.13] | [-0.17, 0.16] | [-0.21, 0.23] | 0.00 | partly |
| C4 | IN | Long government bonds | 76 | 22 | 0.04 | [-0.20, 0.22] | [-0.25, 0.25] | [-0.38, 0.36] | 0.28 | partly |
| B1 | US | Home equity | 111 | 23 | -0.11 | [-0.89, 0.68] | [-1.00, 0.92] | [-1.28, 1.22] | -0.22 | not supported |
| B1 | EU | Home equity | 122 | 8 | -0.57 | [-1.45, 0.25] | [-1.58, 0.43] | [-1.89, 0.75] | -1.03 | not supported |
| B1 | IN | Home equity | 91 | 28 | -0.10 | [-1.19, 1.10] | [-1.40, 1.28] | [-1.79, 1.76] | -0.12 | not supported |
| B2 | US | Commodities | 111 | 23 | 0.39 | [-0.88, 1.61] | [-1.07, 1.81] | [-1.45, 2.23] | 0.54 | partly |
| B2 | EU | Commodities | 122 | 8 | 0.36 | [-0.68, 1.69] | [-0.87, 1.97] | [-1.29, 2.40] | 0.50 | partly |
| B2 | IN | Commodities | 91 | 28 | 1.25 | [-0.01, 2.50] | [-0.19, 2.85] | [-0.73, 3.35] | 1.80 | partly |
| B3 | US | Medium government bonds | 111 | 23 | 0.04 | [-0.18, 0.25] | [-0.21, 0.29] | [-0.27, 0.38] | 0.27 | not supported |
| B3 | EU | Medium government bonds | 122 | 8 | -0.18 | [-0.41, 0.06] | [-0.45, 0.09] | [-0.52, 0.16] | -1.43 | partly |
| B3 | IN | Long government bonds | 91 | 28 | -0.07 | [-0.38, 0.15] | [-0.43, 0.21] | [-0.55, 0.31] | -0.33 | partly |
| B4 | US | Commodities | 120 | 21 | -1.72 | [-3.07, -0.86] | [-3.30, -0.68] | [-3.93, -0.33] | -2.54 | fails |
| B4 | EU | Commodities | 118 | 17 | -1.57 | [-2.82, -0.59] | [-3.10, -0.39] | [-3.67, 0.09] | -2.32 | fails |
| B4 | IN | Commodities | 115 | 12 | 0.31 | [-0.65, 1.29] | [-0.81, 1.48] | [-1.21, 1.79] | 0.43 | partly |
| B5 | US | Gold | 120 | 21 | -1.87 | [-2.89, -1.22] | [-3.03, -1.08] | [-3.28, -0.82] | -3.33 | fails |
| B5 | EU | Gold | 118 | 17 | -0.47 | [-1.39, 0.31] | [-1.57, 0.48] | [-1.94, 0.85] | -0.82 | not supported |
| B5 | IN | Gold | 115 | 12 | 0.18 | [-0.89, 0.96] | [-1.12, 1.14] | [-1.47, 1.45] | 0.30 | partly |
| B6 | US | Home equity | 120 | 21 | -0.85 | [-1.50, -0.31] | [-1.68, -0.22] | [-1.96, -0.03] | -1.86 | holds |
| B6 | EU | Home equity | 118 | 17 | -1.61 | [-2.81, -0.72] | [-3.09, -0.59] | [-3.47, -0.41] | -3.06 | holds |
| B6 | IN | Home equity | 115 | 12 | 0.80 | [-0.56, 1.98] | [-0.80, 2.24] | [-1.21, 2.64] | 0.98 | not supported |
| B7 | US | Medium government bonds | 120 | 21 | -0.09 | [-0.37, 0.17] | [-0.43, 0.22] | [-0.52, 0.29] | -0.56 | partly |
| B7 | EU | Medium government bonds | 118 | 17 | 0.04 | [-0.22, 0.32] | [-0.26, 0.37] | [-0.37, 0.46] | 0.29 | not supported |
| B7 | IN | Long government bonds | 115 | 12 | -0.04 | [-0.31, 0.31] | [-0.37, 0.38] | [-0.48, 0.49] | -0.16 | partly |
| O1 | US | Home equity | 54 | 26 | 0.12 | [-0.62, 0.83] | [-0.76, 0.99] | [-1.16, 1.30] | 0.21 | partly |
| O1 | EU | Home equity | 60 | 16 | 1.05 | [0.42, 1.70] | [0.28, 1.90] | [-0.22, 2.26] | 2.68 | holds |
| O1 | IN | Home equity | 59 | 28 | 0.63 | [-0.22, 1.51] | [-0.38, 1.70] | [-0.65, 2.06] | 1.15 | partly |
| O2 | US | Home equity | 78 | 28 | -0.33 | [-0.94, 0.25] | [-1.06, 0.41] | [-1.40, 0.66] | -0.90 | not supported |
| O2 | EU | Home equity | 70 | 11 | 0.10 | [-0.71, 0.80] | [-0.89, 0.91] | [-1.14, 1.16] | 0.26 | partly |
| O2 | IN | Home equity | 59 | 34 | 1.13 | [0.23, 2.20] | [0.02, 2.38] | [-0.41, 2.78] | 1.63 | holds |
| O3 | US | Long minus short bonds | 78 | 28 | 0.02 | [-0.32, 0.43] | [-0.39, 0.49] | [-0.53, 0.66] | 0.06 | not supported |
| O3 | EU | Long minus short bonds | 70 | 11 | -0.11 | [-0.35, 0.19] | [-0.40, 0.24] | [-0.52, 0.31] | -0.77 | partly |
| O3 | IN | Long minus short bonds | 59 | 34 | -0.01 | [-0.24, 0.15] | [-0.28, 0.20] | [-0.35, 0.29] | -0.10 | partly |
| O4 | US | Commodities | 78 | 28 | 0.27 | [-0.70, 1.22] | [-0.84, 1.40] | [-1.16, 1.85] | 0.53 | partly |
| O4 | EU | Commodities | 70 | 11 | -0.27 | [-0.86, 0.60] | [-1.02, 0.77] | [-1.25, 1.03] | -0.60 | not supported |
| O4 | IN | Commodities | 59 | 34 | 0.78 | [-0.11, 1.48] | [-0.27, 1.59] | [-0.67, 1.95] | 1.49 | partly |
| O5 | US | Home equity | 33 | 19 | 0.58 | [-0.29, 1.30] | [-0.50, 1.47] | [-1.03, 1.77] | 0.97 | insufficient |
| O5 | EU | Home equity | 59 | 10 | -0.72 | [-1.57, -0.01] | [-1.76, 0.09] | [-2.23, 0.40] | -1.54 | holds |
| O5 | IN | Home equity | 32 | 15 | -2.25 | [-3.31, -1.03] | [-3.54, -0.80] | [-4.07, -0.27] | -2.59 | insufficient |
| O6 | US | Long minus short bonds | 33 | 19 | 0.35 | [-0.36, 1.00] | [-0.50, 1.15] | [-0.72, 1.44] | 0.76 | insufficient |
| O6 | EU | Long minus short bonds | 59 | 10 | -0.04 | [-0.44, 0.35] | [-0.53, 0.42] | [-0.67, 0.57] | -0.17 | not supported |
| O6 | IN | Long minus short bonds | 32 | 15 | -0.09 | [-0.42, 0.25] | [-0.49, 0.30] | [-0.61, 0.47] | -0.47 | insufficient |
| O7 | US | Gold | 33 | 19 | -1.06 | [-1.98, -0.09] | [-2.18, 0.17] | [-2.71, 0.54] | -1.87 | insufficient |
| O7 | EU | Gold | 59 | 10 | 0.24 | [-0.44, 0.97] | [-0.57, 1.14] | [-0.89, 1.50] | 0.51 | partly |
| O7 | IN | Gold | 32 | 15 | 0.54 | [-0.69, 1.69] | [-0.89, 1.93] | [-1.30, 2.36] | 0.68 | insufficient |
| O8 | US | Home equity | 86 | 34 | 0.01 | [-0.47, 0.49] | [-0.58, 0.58] | [-0.77, 0.78] | 0.02 | not supported |
| O8 | EU | Home equity | 62 | 16 | -0.44 | [-1.21, 0.35] | [-1.40, 0.50] | [-1.89, 0.92] | -0.79 | partly |
| O8 | IN | Home equity | 83 | 38 | -0.38 | [-1.23, 0.53] | [-1.37, 0.78] | [-1.62, 1.27] | -0.58 | partly |
| O9 | US | Long minus short bonds | 86 | 34 | -0.12 | [-0.62, 0.35] | [-0.73, 0.46] | [-0.91, 0.66] | -0.39 | not supported |
| O9 | EU | Long minus short bonds | 62 | 16 | 0.03 | [-0.30, 0.31] | [-0.37, 0.36] | [-0.53, 0.48] | 0.17 | partly |
| O9 | IN | Long minus short bonds | 83 | 38 | 0.16 | [-0.16, 0.53] | [-0.19, 0.61] | [-0.27, 0.80] | 0.68 | partly |
| O10 | US | Commodities | 86 | 34 | 0.15 | [-0.46, 0.87] | [-0.59, 1.01] | [-0.92, 1.32] | 0.35 | not supported |
| O10 | EU | Commodities | 62 | 16 | -0.87 | [-2.18, 0.23] | [-2.60, 0.46] | [-3.26, 0.73] | -1.15 | partly |
| O10 | IN | Commodities | 83 | 38 | -0.34 | [-1.41, 0.60] | [-1.62, 0.76] | [-2.12, 1.10] | -0.60 | partly |
| O11 | US | Gold | 86 | 34 | 0.25 | [-0.52, 1.04] | [-0.65, 1.23] | [-0.92, 1.56] | 0.55 | partly |
| O11 | EU | Gold | 62 | 16 | 0.92 | [0.17, 1.90] | [0.07, 2.14] | [-0.21, 2.75] | 1.84 | holds |
| O11 | IN | Gold | 83 | 38 | -0.22 | [-0.77, 0.27] | [-0.91, 0.33] | [-1.12, 0.50] | -0.63 | not supported |
| O12 | US | Alternatives | 86 | 34 | -0.04 | [-0.14, 0.03] | [-0.16, 0.05] | [-0.21, 0.08] | -0.67 | partly |
| O12 | EU | Alternatives | 62 | 16 | 0.16 | [-0.31, 0.65] | [-0.39, 0.75] | [-0.62, 1.03] | 0.55 | not supported |
| O12 | IN | Alternatives | 83 | 38 | 0.13 | [-0.05, 0.38] | [-0.09, 0.43] | [-0.19, 0.53] | 0.80 | not supported |

### Quadrant cells whose 90% interval excludes zero (main version) [t60_quadrant_evidence]: 17 of 104

| region | asset | phase | months | spells | mean | minus average | 90% interval | t (NW 3) |
|:--|:--|:--|--:|--:|--:|--:|:--|--:|
| US | Home equity | Recession | 80 | 21 | 1.25 | 0.47 | [0.08, 0.97] | 1.31 |
| US | Commodities | Peak | 60 | 23 | -1.79 | -1.93 | [-3.67, -0.95] | -2.70 |
| US | Commodities | Recession | 80 | 21 | 1.28 | 1.14 | [0.57, 1.97] | 2.47 |
| US | Gold | Peak | 60 | 23 | -0.77 | -1.50 | [-2.73, -0.71] | -2.86 |
| US | Gold | Recession | 80 | 21 | 2.33 | 1.60 | [1.05, 2.40] | 3.64 |
| US | Alternatives | Peak | 60 | 23 | -0.03 | -0.20 | [-0.48, -0.05] | -1.78 |
| US | Alternatives | Recession | 80 | 21 | 0.30 | 0.13 | [0.03, 0.28] | 1.67 |
| US | Cash versus risky assets | Peak | 60 | 23 | 0.59 | 1.02 | [0.47, 1.99] | 2.85 |
| US | Cash versus risky assets | Recession | 80 | 21 | -1.25 | -0.81 | [-1.26, -0.56] | -3.58 |
| US | US real estate (REITs) | Peak | 60 | 23 | -0.40 | -1.03 | [-2.19, -0.20] | -1.72 |
| EU | Home equity | Recession | 79 | 7 | 1.74 | 1.25 | [0.56, 2.16] | 3.65 |
| EU | Commodities | Peak | 43 | 7 | -2.70 | -2.87 | [-5.76, -1.04] | -2.66 |
| EU | Commodities | Recession | 79 | 7 | 1.44 | 1.28 | [0.61, 1.85] | 3.10 |
| EU | Cash versus risky assets | Peak | 43 | 7 | 0.88 | 1.24 | [0.51, 2.48] | 2.70 |
| EU | Cash versus risky assets | Recession | 79 | 7 | -1.14 | -0.78 | [-1.09, -0.49] | -4.30 |
| IN | Commodities | Expansion | 52 | 15 | 0.95 | 1.07 | [0.01, 2.13] | 1.83 |
| IN | Cash versus risky assets | Recession | 76 | 22 | 0.07 | 0.36 | [0.02, 0.66] | 1.67 |

Cells with |t| ≥ 3 (Harvey, Liu & Zhu hurdle, Newey-West 3 lags) [t60_quadrant_evidence, column t_nw3]: 5: US gold in Recession (t 3.64); US cash versus risky assets in Recession (t -3.58); EU home equity in Recession (t 3.65); EU commodities in Recession (t 3.10); EU cash versus risky assets in Recession (t -4.30)

### Axis contrasts whose 90% interval excludes zero [t60_quadrant_evidence, kind = contrast]: 8 of 52

| region | asset | axis | up minus down | 90% interval | t (NW 3) |
|:--|:--|:--|--:|:--|--:|
| US | Home equity | inflation | -0.85 | [-1.50, -0.31] | -1.86 |
| US | Commodities | inflation | -1.72 | [-3.07, -0.86] | -2.54 |
| US | Gold | inflation | -1.87 | [-2.89, -1.22] | -3.33 |
| US | Alternatives | inflation | -0.27 | [-0.50, -0.10] | -2.49 |
| US | Cash versus risky assets | inflation | 1.12 | [0.70, 1.78] | 3.38 |
| EU | Home equity | inflation | -1.61 | [-2.81, -0.72] | -3.06 |
| EU | Commodities | inflation | -1.57 | [-2.82, -0.59] | -2.32 |
| EU | Cash versus risky assets | inflation | 0.91 | [0.52, 1.49] | 3.18 |

### Growth and inflation sensitivities [t60b_sensitivities]: next-month excess return on the D27 growth and inflation scores, Newey-West 3 lags, percent per month per unit of score

| region | asset | months | growth coef | growth t | inflation coef | inflation t | R² |
|:--|:--|--:|--:|--:|--:|--:|--:|
| US | Home equity | 251 | -0.08 | -0.24 | -0.34 | -1.15 | 0.009 |
| US | Short government bonds | 251 | 0.01 | 0.64 | -0.10 | -2.73 | 0.042 |
| US | Medium government bonds | 251 | 0.07 | 0.98 | -0.18 | -2.22 | 0.021 |
| US | Long government bonds | 251 | 0.17 | 0.89 | -0.33 | -1.37 | 0.010 |
| US | Long minus short bonds | 251 | 0.16 | 0.89 | -0.23 | -1.09 | 0.007 |
| US | Commodities | 251 | -0.15 | -0.32 | -0.17 | -0.42 | 0.003 |
| US | Gold | 251 | -0.21 | -0.83 | -0.64 | -2.57 | 0.026 |
| US | Alternatives | 251 | -0.02 | -0.30 | -0.13 | -2.48 | 0.025 |
| US | Cash versus risky assets | 251 | 0.09 | 0.38 | 0.34 | 1.83 | 0.021 |
| US | US real estate (REITs) | 251 | 0.14 | 0.33 | -0.06 | -0.13 | 0.000 |
| EU | Home equity | 251 | -0.19 | -0.63 | -0.43 | -1.85 | 0.039 |
| EU | Short government bonds | 251 | -0.04 | -1.56 | -0.02 | -0.81 | 0.028 |
| EU | Medium government bonds | 251 | -0.07 | -1.33 | -0.05 | -0.87 | 0.018 |
| EU | Long government bonds | 251 | -0.09 | -1.02 | -0.10 | -1.20 | 0.014 |
| EU | Long minus short bonds | 251 | -0.05 | -0.72 | -0.08 | -1.22 | 0.010 |
| EU | Commodities | 251 | 0.18 | 0.54 | -0.46 | -1.58 | 0.025 |
| EU | Gold | 251 | -0.05 | -0.21 | -0.09 | -0.67 | 0.001 |
| EU | Alternatives | 251 | 0.02 | 0.18 | -0.02 | -0.22 | 0.000 |
| EU | Cash versus risky assets | 251 | 0.03 | 0.25 | 0.26 | 2.37 | 0.038 |
| IN | Home equity | 233 | -0.55 | -1.29 | 0.78 | 1.45 | 0.018 |
| IN | Long government bonds | 233 | 0.06 | 0.65 | 0.09 | 0.52 | 0.002 |
| IN | Long minus short bonds | 233 | 0.06 | 0.65 | 0.09 | 0.52 | 0.002 |
| IN | Commodities | 233 | -0.03 | -0.07 | 0.24 | 0.49 | 0.001 |
| IN | Gold | 233 | 0.11 | 0.35 | 0.36 | 1.03 | 0.004 |
| IN | Alternatives | 233 | 0.01 | 0.14 | -0.20 | -1.37 | 0.007 |
| IN | Cash versus risky assets | 233 | 0.11 | 0.62 | -0.36 | -1.62 | 0.013 |

Notes for the writer
- The signs in t60b are compared with Ilmanen, Maloney & Ross (2014) only after that paper's table is checked (CP6c); no comparison is claimed here.
- 'not supported' means the estimate has the wrong sign but the interval includes zero (a fifth word added in D69i and confirmed in D77); only 'fails' (wrong sign, interval excludes zero) would switch a Clock tilt off in the trading engine.
- Hard-label, probability-weighted, confident-only, crisis-excluded and US-keyed versions of every cell are in `t60_quadrant_evidence.csv` (column `version`); US-keyed exists for commodities, gold and alternatives in Europe and India only.

### 13b. v3 research-card tests (CP6c; methods D81, set before the numbers existed; descriptive, full sample, 90% interval; table names in brackets)

Slope and next-year growth, Harvey 1988/1989 [t66_slope_growth]: next-four-quarter real GDP growth on the slope, 1997Q4 to 2025Q3, Newey-West 4 lags; claim: coefficient above zero

| region | slope | quarters | coefficient | NW t | R² | 90% interval | verdict |
|:--|:--|--:|--:|--:|--:|:--|:--|
| US | 10y-3m | 112 | 0.015 | 0.08 | 0.000 | [-0.28, 0.31] | partly |
| US | 10y-2y | 112 | -0.043 | -0.18 | 0.000 | [-0.43, 0.34] | not supported |
| EU | 10y-3m | 112 | 0.521 | 1.33 | 0.034 | [-0.12, 1.17] | partly |
| EU | 10y-2y | 112 | 0.162 | 0.33 | 0.002 | [-0.64, 0.97] | partly |
- India not tested: no long quarterly GDP series [t66_slope_growth]

Stock-bond correlation by inflation state, Ilmanen 2003 [t67_stock_bond_corr]; claim: lower when inflation is falling

| region | bond | corr inflation down | corr inflation up | difference | 90% interval | 95% interval | 99% interval | verdict |
|:--|:--|--:|--:|--:|:--|:--|:--|:--|
| US | Medium government bonds | -0.18 | 0.13 | -0.31 | [-0.53, -0.02] | [-0.58, 0.03] | [-0.65, 0.11] | holds |
| EU | Medium government bonds | -0.10 | -0.11 | 0.01 | [-0.31, 0.35] | [-0.39, 0.41] | [-0.50, 0.54] | not supported |
| IN | Long government bonds | 0.05 | -0.05 | 0.10 | [-0.16, 0.28] | [-0.21, 0.31] | [-0.29, 0.39] | not supported |

Tail correlations, Page & Panariello 2018 [t68_tail_correlations]: correlation in the worst 20% of months minus the best 20% (simple tail split); claim: higher in the left tail

| pair | against | months per tail | all months | left tail | right tail | left minus right | 90% interval | verdict |
|:--|:--|--:|--:|--:|--:|--:|:--|:--|
| US home equity | Home bonds | 51 | -0.03 | 0.01 | 0.04 | -0.03 | [-0.34, 0.23] | not supported |
| US home equity | Commodities | 51 | 0.49 | 0.62 | 0.16 | 0.46 | [0.06, 0.71] | holds |
| US home equity | Gold | 51 | 0.09 | 0.18 | -0.14 | 0.33 | [-0.03, 0.61] | partly |
| US home equity | Alternatives | 51 | 0.82 | 0.76 | 0.65 | 0.11 | [-0.06, 0.26] | partly |
| EU home equity | Home bonds | 51 | -0.11 | -0.24 | 0.00 | -0.24 | [-0.49, 0.04] | not supported |
| EU home equity | Commodities | 51 | 0.36 | 0.34 | 0.22 | 0.12 | [-0.32, 0.46] | partly |
| EU home equity | Gold | 51 | -0.10 | -0.10 | -0.12 | 0.02 | [-0.34, 0.37] | partly |
| EU home equity | Alternatives | 51 | 0.09 | 0.15 | 0.19 | -0.05 | [-0.30, 0.29] | not supported |
| IN home equity | Home bonds | 47 | -0.03 | -0.29 | -0.07 | -0.22 | [-0.62, 0.10] | not supported |
| IN home equity | Commodities | 47 | 0.22 | 0.32 | 0.37 | -0.05 | [-0.57, 0.38] | not supported |
| IN home equity | Gold | 47 | -0.09 | 0.04 | 0.12 | -0.08 | [-0.47, 0.23] | not supported |
| IN home equity | Alternatives | 47 | -0.30 | 0.08 | -0.15 | 0.22 | [-0.20, 0.49] | partly |
| US and EU equity (USD) | EU equity | 51 | 0.85 | 0.69 | 0.43 | 0.26 | [-0.08, 0.46] | partly |
| US and IN equity (USD) | IN equity | 51 | 0.59 | 0.32 | -0.03 | 0.35 | [-0.06, 0.67] | partly |
| EU and IN equity (USD) | IN equity | 51 | 0.65 | 0.50 | 0.07 | 0.43 | [0.10, 0.94] | holds |

Crisis months [t69_crisis_months]: mean next-month excess return (percent) in the 13 crisis months (Sep 2008–Jun 2009, Feb–Apr 2020) against all other months; with 13 months every verdict is 'insufficient' (D69f, D82)

| region | asset | crisis | other months | difference | 90% interval |
|:--|:--|--:|--:|--:|:--|
| US | Home equity | -2.76 | 0.97 | -3.73 | [-8.18, 0.41] |
| US | Medium government bonds | 0.75 | 0.07 | 0.67 | [-0.09, 1.59] |
| US | Commodities | -4.77 | 0.41 | -5.18 | [-11.44, 0.23] |
| US | Gold | 1.56 | 0.68 | 0.87 | [-0.76, 2.41] |
| EU | Home equity | -3.56 | 0.71 | -4.27 | [-8.89, -0.51] |
| EU | Medium government bonds | 0.49 | -0.02 | 0.51 | [-0.09, 1.07] |
| EU | Commodities | -4.78 | 0.44 | -5.22 | [-10.94, -0.86] |
| EU | Gold | 1.81 | 0.73 | 1.09 | [-1.11, 3.31] |
| IN | Home equity | -0.74 | 0.71 | -1.45 | [-10.39, 5.49] |
| IN | Long government bonds | 1.37 | -0.05 | 1.41 | [-0.42, 3.47] |
| IN | Commodities | -4.41 | 0.14 | -4.55 | [-10.40, -0.14] |
| IN | Gold | 2.21 | 0.53 | 1.68 | [-0.30, 3.97] |

### 13c. Feature table and research cards (CP6c)

- Feature set frozen on 9 Dec 2026: 23 features (19 date-level, 4 asset-level) built; CAPE and the real earnings-yield gap dropped because Shiller's public file ends Sep 2023 [t62_features, D80]
- US Hamilton output gap at selected dates (percent of GDP, real-time): 2006-06 +2.17; 2009-03 −3.67; 2014-06 −1.48; 2020-05 −1.15; 2023-06 +3.27; 2026-10 +0.56 [src/v3_features.py check, not a table]
- Research cards: 21 (9 Tier A, 12 Tier B) in `code/docs/data/research_cards.json`; 14 results 'holds', 53 'partly', 36 'not supported', 7 'fails', 9 'insufficient'; 21 'pending' until the AI engine runs (CP6d) [research_cards.json]
- Citation checks (Crossref, 9 Dec 2026): Hamilton 2018, Ilmanen, Maloney & Ross 2014 (JPM 40(3) 87–99), Cooper & Priestley 2009, Harvey 1988 and 1989, Page & Panariello 2018, Ilmanen 2003 (Journal of Fixed Income 13(2), 55–66), Biswas 2014, Taylor 1993, Chua, Kritzman & Page 2009, Asness, Frazzini & Pedersen 2012, Anderson, Bianchi & Goldberg 2012, Campbell & Shiller 1998, Asness 2003, Rouwenhorst 1998, Conover et al. 2008, Laubach & Williams 2003, Sheikh & Sun 2012 (Journal of Investing 21(3), 36–54, now verified), Harvey, Liu & Zhu 2016, Hou, Xue & Zhang 2020, Brinson et al. 1986 and 1991, Perold & Sharpe 1988, Bodie 1995 [REFERENCES.md #46–67]

## 14. v3 engine (CP6d; post-v2 study, pre-registered in commit 11e0545, amended in 15f4ee0; results frozen after the look-ahead test passed)

Table names are files in `code/outputs/v3/tables/`; every number is also in `paper_numbers_v3.json` with its table and row. One evaluation window for all strategies: holding months Jan 2006 to Nov 2026 (D76), home currency, net of 10 bp per unit of turnover. The Balanced profile is the headline; the other profiles are in t70. Intervals are 90% (95 and 99% not computed, D83d).

- Models: ridge, gradient boosting, random forest and MLP (Tier B built), each on 3-month cross-asset ranking; primary = equal-weight ensemble of the four (D72a). Inner walk-forward CV at each December refit, fixed seeds [t63_tuning_log].
- Rank IC, 3-month, 249 months (India 213) [t64a_ic_by_model]: US ensemble 0.079 (NW t 1.74); Europe ensemble −0.008 (t −0.19); India ensemble 0.061 (t 1.27). No model reaches |t| ≥ 3 in any region.
- Safety gate [t64b_gate_by_year]: open on about 20% of region-year decision dates on average; closed in the first years until 36 realised ICs exist (D73f).
- Placebo, 100 runs per region, targets shuffled within date, frozen configurations [t72_placebo]: placebo mean IC is between −0.012 and +0.006 in every region (within ±0.02 of zero, pre-registered check passed). The real ridge+GBM IC sits at the 95th placebo percentile in the US, 81st in India and 30th in Europe. The placebo spread is wide (standard deviation about 0.05), so this is weak evidence, not a test.
- Deflated Sharpe [t73_deflated_sharpe]: N = 553 (469 v2 + 84 v3 variants; D84). No v3 strategy reaches 0.95 in any region.
- Bootstrap, 90% intervals, Balanced [t71_bootstrap]: no Sharpe difference between the AI strategies and Base portfolio, and no Clock-rules difference, excludes zero in any region.

### Balanced profile, all strategies (holding months Jan 2006 – Nov 2026) [t70_headline]

| region | strategy | CAGR % | vol % | Sharpe | max DD % | CE at γ=6 % | turnover /yr |
|:--|:--|--:|--:|--:|--:|--:|--:|
| US | Base portfolio | 7.88 | 9.87 | 0.647 | -34.0 | 3.46 | 0.22 |
| US | Cycle-based tilt | 8.01 | 9.74 | 0.666 | -32.4 | 3.64 | 0.42 |
| US | AI-guided tilt (always on) | 8.12 | 10.22 | 0.650 | -33.7 | 3.51 | 1.29 |
| US | AI-guided tilt (record-checked) | 8.13 | 10.07 | 0.660 | -34.0 | 3.60 | 0.58 |
| US | Perfect foresight (upper bound) | 8.04 | 9.59 | 0.678 | -32.0 | 3.75 | 0.77 |
| US | Half foresight (upper bound) | 7.99 | 9.65 | 0.670 | -32.2 | 3.67 | 0.78 |
| US | All Weather (Bridgewater-style) | 5.89 | 9.23 | 0.484 | -21.5 | 1.91 | 0.90 |
| US | All Weather (Bridgewater-style), unlevered | 5.29 | 6.77 | 0.546 | -15.1 | 2.32 | 0.61 |
| US | Base portfolio (frozen v2 S0) | 7.88 | 9.87 | 0.647 | -34.0 | 3.46 | 0.22 |
| US | Output-gap cycle rules (frozen v2 S1) | 6.68 | 8.27 | 0.619 | -24.7 | 3.07 | 2.34 |
| US | AI model (frozen v2 S2) | 7.25 | 9.04 | 0.632 | -28.2 | 3.27 | 0.44 |
| US | Benchmark 60/40 | 7.62 | 9.24 | 0.658 | -30.5 | 3.52 | 0.20 |
| US | Benchmark Diversified 60/20 | 7.93 | 9.94 | 0.648 | -33.9 | 3.47 | 0.20 |
| US | Benchmark Permanent | 6.60 | 7.25 | 0.686 | -16.1 | 3.39 | 0.24 |
| US | Benchmark 1/N | 5.20 | 6.55 | 0.548 | -16.8 | 2.30 | 0.26 |
| US | Benchmark Risk parity | 3.20 | 3.15 | 0.477 | -10.0 | 1.20 | 2.15 |
| EU | Base portfolio | 5.16 | 8.75 | 0.476 | -34.6 | 1.86 | 0.20 |
| EU | Cycle-based tilt | 5.48 | 8.58 | 0.519 | -30.7 | 2.24 | 0.32 |
| EU | AI-guided tilt (always on) | 5.46 | 8.28 | 0.532 | -31.5 | 2.35 | 1.51 |
| EU | AI-guided tilt (record-checked) | 5.17 | 8.80 | 0.475 | -34.6 | 1.85 | 0.38 |
| EU | Perfect foresight (upper bound) | 5.29 | 8.56 | 0.499 | -28.7 | 2.07 | 0.48 |
| EU | Half foresight (upper bound) | 5.38 | 8.56 | 0.508 | -29.7 | 2.15 | 0.54 |
| EU | All Weather (Bridgewater-style) | 3.46 | 6.03 | 0.391 | -14.7 | 1.26 | 0.65 |
| EU | All Weather (Bridgewater-style), unlevered | 2.93 | 4.03 | 0.432 | -9.8 | 1.25 | 0.42 |
| EU | Base portfolio (frozen v2 S0) | 5.16 | 8.75 | 0.476 | -34.6 | 1.86 | 0.20 |
| EU | Output-gap cycle rules (frozen v2 S1) | 5.33 | 7.45 | 0.567 | -22.9 | 2.56 | 1.44 |
| EU | AI model (frozen v2 S2) | 4.79 | 8.28 | 0.455 | -31.0 | 1.71 | 0.39 |
| EU | Benchmark 60/40 | 4.47 | 8.41 | 0.413 | -32.7 | 1.35 | 0.19 |
| EU | Benchmark Diversified 60/20 | 5.18 | 8.77 | 0.477 | -34.5 | 1.87 | 0.20 |
| EU | Benchmark Permanent | 5.15 | 5.57 | 0.710 | -8.5 | 3.02 | 0.21 |
| EU | Benchmark 1/N | 4.13 | 5.10 | 0.575 | -10.6 | 2.16 | 0.24 |
| EU | Benchmark Risk parity | 1.80 | 2.44 | 0.238 | -6.4 | 0.40 | 1.85 |
| IN | Base portfolio | 9.46 | 8.39 | 0.375 | -24.8 | 1.03 | 0.29 |
| IN | Cycle-based tilt | 8.98 | 7.79 | 0.340 | -23.0 | 0.82 | 0.43 |
| IN | AI-guided tilt (always on) | 9.83 | 9.43 | 0.379 | -24.8 | 0.90 | 1.08 |
| IN | AI-guided tilt (record-checked) | 9.36 | 8.62 | 0.356 | -24.8 | 0.84 | 0.49 |
| IN | Perfect foresight (upper bound) | 9.18 | 7.55 | 0.373 | -16.1 | 1.10 | 0.78 |
| IN | Half foresight (upper bound) | 9.08 | 7.63 | 0.358 | -19.6 | 0.98 | 0.78 |
| IN | All Weather (Bridgewater-style) | 8.99 | 6.63 | 0.386 | -9.3 | 1.24 | 0.71 |
| IN | All Weather (Bridgewater-style), unlevered | 8.75 | 5.03 | 0.447 | -5.7 | 1.50 | 0.49 |
| IN | Base portfolio (frozen v2 S0) | 9.46 | 8.39 | 0.375 | -24.8 | 1.03 | 0.29 |
| IN | Output-gap cycle rules (frozen v2 S1) | 9.33 | 6.75 | 0.429 | -15.1 | 1.53 | 3.31 |
| IN | AI model (frozen v2 S2) | 8.93 | 8.07 | 0.325 | -24.8 | 0.67 | 0.37 |
| IN | Benchmark 60/40 | 10.16 | 12.72 | 0.333 | -36.3 | -0.62 | 0.25 |
| IN | Benchmark Diversified 60/20 | 10.67 | 12.56 | 0.373 | -37.7 | -0.06 | 0.27 |
| IN | Benchmark Permanent | 10.17 | 6.65 | 0.550 | -12.2 | 2.33 | 0.25 |
| IN | Benchmark 1/N | 9.12 | 6.09 | 0.433 | -12.9 | 1.53 | 0.30 |
| IN | Benchmark Risk parity | 7.70 | 5.06 | 0.255 | -7.5 | 0.52 | 2.66 |

- Base portfolio in t70 equals the frozen v2 S0 exactly, which checks the strategy wiring against v2 [t70_headline].
- Perfect and half foresight are upper bounds, never investable; their edge over Cycle-based tilt is small because the Clock mapping only tilts by ±5 to 15 pp (D73g).
- Cycle-based tilt and the AI ranking were built on the D27 real-time quadrants and the frozen features (D80); no LLM output enters any of them (D8, CP6 rule).
- Look-ahead: `tests/test_no_lookahead.py --v3` passed (features, ridge and GBM scores, ensemble, Clock verdicts, Clock and All Weather weights, gate states; perturbation after 15 Jun 2016). Not covered by that test: RF and MLP scores, the foresight bounds and the half-foresight draws.
- Decision log: 717 monthly rows (region, date, predicted ranking, top-3 drivers from the ridge model, gate state) [t65_decision_log]; drivers are ridge coefficient × standardised feature because SHAP is not installed; GBM drivers are not logged.
- Cut and not done (Tier B and C, CP6 §7): 12-month target (IC-only, not built, D76d); Brier skill for P(top half) (not built); SHAP importance by quadrant (not built, SHAP not installed); levered risk parity (Tier C); horizon-module extras (Tier C); linear-vs-nonlinear table (not built).

### Footnote (added 9 Dec 2026, after the v3 freeze)

- India stale-month fix: a corrected run zeroes the Clock tilt in months where India's growth or inflation reading is stale. It changes India's Balanced Clock Sharpe only in the fourth decimal (0.33975 to 0.33976). The frozen numbers are the ones quoted in this fact sheet; the corrected outputs are kept separately as `outputs/v3/tables/t80_*` [D85].

## 15. Part B extra checks (exploratory, after the v3 freeze; decided in D87 and D88; frozen numbers unchanged)

Table names are files in `code/outputs/v3/tables/`. Outputs t81 to t86 are new files; no frozen table was touched.

### 15a. Point-in-time audit [t81_pit_audit]
- United States: GDP, prices, payrolls, unemployment, industrial output and the activity index use the first release from the vintage archive. Other US series are latest values with publication lags applied.
- Euro area and India: latest revised values, with publication lags applied. A value revised later is used in its revised form. This is a real look-ahead risk for those two countries and is stated as such in the paper.
- Timeline figure for the paper: `outputs/v3/figures/fig_timeline.png` (no numbers).

### 15b. Baselines for the AI ranking, ridge only [t82_baselines]
Same walk-forward, 3-month embargo, inner grid and seeds as the frozen model. Placebo: 100 runs per country with targets shuffled within date. The placebo draws here use their own seeds, so percentiles differ from the frozen placebo table (for example, US 82 here against 95 frozen); the difference is sampling, and the frozen figure stays primary.

| country | baseline | rank IC | NW t | percentile against placebo |
|:--|:--|--:|--:|--:|
| US | all features (frozen ridge model) | 0.046 | 0.97 | 82 |
| EU | all features (frozen ridge model) | -0.006 | -0.14 | 34 |
| IN | all features (frozen ridge model) | 0.088 | 1.80 | 97 |
| US | phase probabilities only | 0.053 | 1.00 | 83 |
| EU | phase probabilities only | 0.042 | 0.86 | 78 |
| IN | phase probabilities only | 0.065 | 1.41 | 85 |
| US | macro only | 0.015 | 0.32 | 65 |
| EU | macro only | -0.021 | -0.45 | 38 |
| IN | macro only | 0.085 | 1.83 | 95 |
| US | momentum and bond carry only | 0.035 | 0.75 | 77 |
| EU | momentum and bond carry only | -0.007 | -0.17 | 37 |
| IN | momentum and bond carry only | 0.050 | 1.05 | 80 |
| US | historical mean only | 0.056 | 1.08 |  |
| EU | historical mean only | 0.033 | 0.69 |  |
| IN | historical mean only | 0.049 | 1.08 |  |

- The historical-average baseline is above the ridge model in the United States (0.056 against 0.046) and in Europe (0.033 against −0.006), and below it in India (0.049 against 0.088). Against the frozen ensemble (US 0.079, Europe −0.008, India 0.061), the historical average is close in the United States and India and above it in Europe. Part of the measured skill is therefore not specific to the model.

### 15c. Permanent Portfolio decomposition, Balanced profile [t83_permanent_decomposition]
| country | variant | months | Sharpe | certainty-equivalent % a year | minus base portfolio (same months) |
|:--|:--|--:|--:|--:|--:|
| US | as is (10 bp) | 251 | 0.686 | 3.39 | -0.07 |
| US | gold to cash | 251 | 0.583 | 2.10 | -1.36 |
| US | long bonds to cash | 251 | 0.742 | 3.39 | -0.07 |
| US | excluding Sep 2008 to Jun 2009 | 241 | 0.774 | 3.87 | -1.20 |
| US | excluding Feb to Apr 2020 | 248 | 0.681 | 3.34 | -0.62 |
| US | only years the policy rate rose | 95 | 0.048 | -1.36 | -1.05 |
| US | 50 bp costs | 251 | 0.671 | 3.28 | -0.18 |
| US | base portfolio (frozen, reference) | 251 | 0.647 | 3.46 | 0.00 |
| EU | as is (10 bp) | 251 | 0.710 | 3.02 | 1.16 |
| EU | gold to cash | 251 | 0.421 | 1.17 | -0.69 |
| EU | long bonds to cash | 251 | 0.742 | 3.00 | 1.14 |
| EU | excluding Sep 2008 to Jun 2009 | 241 | 0.774 | 3.33 | 0.08 |
| EU | excluding Feb to Apr 2020 | 248 | 0.751 | 3.20 | 0.59 |
| EU | only years the policy rate rose | 59 | 0.142 | -0.24 | -1.16 |
| EU | 50 bp costs | 251 | 0.693 | 2.92 | 1.06 |
| EU | base portfolio (frozen, reference) | 251 | 0.476 | 1.86 | 0.00 |
| IN | as is (10 bp) | 251 | 0.550 | 2.33 | 1.30 |
| IN | gold to cash | 251 | 0.325 | 0.88 | -0.15 |
| IN | long bonds to cash | 251 | 0.563 | 2.39 | 1.36 |
| IN | excluding Sep 2008 to Jun 2009 | 241 | 0.546 | 2.22 | 0.70 |
| IN | excluding Feb to Apr 2020 | 248 | 0.568 | 2.43 | 0.88 |
| IN | only years the policy rate rose | 84 | 0.744 | 3.47 | 1.17 |
| IN | 50 bp costs | 251 | 0.533 | 2.22 | 1.19 |
| IN | base portfolio (frozen, reference) | 251 | 0.375 | 1.03 | 0.00 |

- Highest Sharpe ratio of the strategies tested in the United States, but a certainty-equivalent return slightly below the base portfolio over the full period, so the best Sharpe ratio is not the best return for the investor.
- Replacing gold with cash cuts the result sharply in every country. Long-bond-to-cash changes little. The result is therefore about gold, not about bonds.
- The subset that keeps only policy-rate-rising years has few months and a poor result; that is reported as found.

### 15d. Explanation stability [t84_explanation_stability]
| country | share of months the top driver changes (%) | most frequent top driver | share of months (%) |
|:--|--:|:--|--:|
| US | 46.2 | 12-month momentum | 12.1 |
| EU | 49.6 | Yield curve 10y minus 3m for gold | 12.2 |
| IN | 44.3 | Yield curve 10y minus 3m for gold | 27.7 |

- Caution: the top-ranked asset can change between months, so a changed driver can reflect a changed asset. A 'fixed effect' entry identifies an asset, not a driver.

### 15e. VIX against local turbulence [t85_vix_vs_turbulence, t86_vix_episodes]
| country | turbulent months (%) | VIX above 25: precision (%) | recall (%) | false alarms (%) | AUC, VIX | AUC, local volatility | AUC, both |
|:--|--:|--:|--:|--:|--:|--:|--:|
| US | 26.7 | 59.5 | 37.3 | 9.2 | 0.736 | 0.738 | 0.744 |
| EU | 20.3 | 45.2 | 37.3 | 11.5 | 0.705 | 0.692 | 0.711 |
| IN | 23.1 | 45.2 | 32.8 | 11.9 | 0.669 | 0.659 | 0.683 |

Episodes (turbulent months flagged by the VIX rule / turbulent months; [t86_vix_episodes]):
- US, 2008-09 financial crisis: 8 of 15 turbulent months flagged, 9 months flagged in total.
- US, 2011 euro-area crisis: 2 of 4 turbulent months flagged, 3 months flagged in total.
- US, 2020 pandemic: 3 of 3 turbulent months flagged, 3 months flagged in total.
- US, 2022: 7 of 10 turbulent months flagged, 8 months flagged in total.
- EU, 2008-09 financial crisis: 7 of 12 turbulent months flagged, 9 months flagged in total.
- EU, 2011 euro-area crisis: 2 of 4 turbulent months flagged, 3 months flagged in total.
- EU, 2020 pandemic: 3 of 3 turbulent months flagged, 3 months flagged in total.
- EU, 2022: 4 of 6 turbulent months flagged, 8 months flagged in total.
- IN, 2008-09 financial crisis: 8 of 14 turbulent months flagged, 9 months flagged in total.
- IN, 2011 euro-area crisis: 0 of 2 turbulent months flagged, 3 months flagged in total.
- IN, 2020 pandemic: 3 of 3 turbulent months flagged, 3 months flagged in total.
- IN, 2022: 4 of 6 turbulent months flagged, 8 months flagged in total.

- The rule separates turbulent from calm months modestly in every country; a measure of local volatility does about as well. The India rows use 251 months, against 232 in the frozen turbulence table (see the table note).
