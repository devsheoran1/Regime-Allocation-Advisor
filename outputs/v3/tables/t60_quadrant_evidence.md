Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0), D69. Descriptive, full sample, no look-ahead claim: not used by any strategy. Holding months 2006-01 to 2026-11; labels are the real-time D27 quadrants at the decision date, outcome = next-month return minus home cash in home currency (percent per month). Stationary block bootstrap, mean block 12 months, 2000 draws, seeds 6000+100*region+asset. India months with a stale axis excluded (US 0, EU 0, IN 18). 'diff' = cell mean minus the asset's unconditional mean over the same months (for a contrast: mean with the axis up minus mean with it down).

Main version (hard label) only; every version, CI level and the output-gap phases are in t60_quadrant_evidence.csv.

| region   | asset                    | phase     |   months |   spells |   mean % per month |   minus average |   90% low |   90% high |   t (NW 3) |
|:---------|:-------------------------|:----------|---------:|---------:|-------------------:|----------------:|----------:|-----------:|-----------:|
| US       | Home equity              | Recovery  |       51 |       18 |               1.08 |            0.31 |     -0.34 |       0.90 |       0.76 |
| US       | Home equity              | Expansion |       60 |       18 |               0.40 |           -0.38 |     -1.03 |       0.22 |      -0.89 |
| US       | Home equity              | Peak      |       60 |       23 |               0.26 |           -0.51 |     -1.51 |       0.14 |      -1.08 |
| US       | Home equity              | Recession |       80 |       21 |               1.25 |            0.47 |      0.08 |       0.97 |       1.31 |
| US       | Home equity              | growth    |      111 |       23 |             nan    |           -0.11 |     -0.89 |       0.68 |      -0.22 |
| US       | Home equity              | inflation |      120 |       21 |             nan    |           -0.85 |     -1.50 |      -0.31 |      -1.86 |
| US       | Short government bonds   | Recovery  |       51 |       18 |               0.08 |            0.04 |     -0.04 |       0.14 |       0.88 |
| US       | Short government bonds   | Expansion |       60 |       18 |               0.00 |           -0.03 |     -0.13 |       0.07 |      -0.52 |
| US       | Short government bonds   | Peak      |       60 |       23 |              -0.03 |           -0.06 |     -0.14 |       0.03 |      -1.07 |
| US       | Short government bonds   | Recession |       80 |       21 |               0.07 |            0.04 |     -0.02 |       0.12 |       0.90 |
| US       | Short government bonds   | growth    |      111 |       23 |             nan    |            0.01 |     -0.08 |       0.10 |       0.13 |
| US       | Short government bonds   | inflation |      120 |       21 |             nan    |           -0.09 |     -0.20 |       0.02 |      -1.38 |
| US       | Medium government bonds  | Recovery  |       51 |       18 |               0.10 |           -0.01 |     -0.27 |       0.25 |      -0.06 |
| US       | Medium government bonds  | Expansion |       60 |       18 |               0.16 |            0.05 |     -0.19 |       0.32 |       0.36 |
| US       | Medium government bonds  | Peak      |       60 |       23 |              -0.04 |           -0.15 |     -0.35 |       0.04 |      -1.07 |
| US       | Medium government bonds  | Recession |       80 |       21 |               0.19 |            0.08 |     -0.07 |       0.27 |       0.65 |
| US       | Medium government bonds  | growth    |      111 |       23 |             nan    |            0.04 |     -0.18 |       0.25 |       0.27 |
| US       | Medium government bonds  | inflation |      120 |       21 |             nan    |           -0.09 |     -0.37 |       0.17 |      -0.56 |
| US       | Long government bonds    | Recovery  |       51 |       18 |               0.04 |           -0.11 |     -0.85 |       0.56 |      -0.24 |
| US       | Long government bonds    | Expansion |       60 |       18 |               0.47 |            0.32 |     -0.16 |       0.86 |       0.88 |
| US       | Long government bonds    | Peak      |       60 |       23 |              -0.09 |           -0.25 |     -0.77 |       0.32 |      -0.64 |
| US       | Long government bonds    | Recession |       80 |       21 |               0.18 |            0.02 |     -0.44 |       0.44 |       0.07 |
| US       | Long government bonds    | growth    |      111 |       23 |             nan    |            0.21 |     -0.28 |       0.75 |       0.52 |
| US       | Long government bonds    | inflation |      120 |       21 |             nan    |            0.06 |     -0.64 |       0.80 |       0.14 |
| US       | Long minus short bonds   | Recovery  |       51 |       18 |              -0.03 |           -0.16 |     -0.90 |       0.43 |      -0.36 |
| US       | Long minus short bonds   | Expansion |       60 |       18 |               0.47 |            0.35 |     -0.08 |       0.84 |       1.08 |
| US       | Long minus short bonds   | Peak      |       60 |       23 |              -0.06 |           -0.19 |     -0.66 |       0.37 |      -0.53 |
| US       | Long minus short bonds   | Recession |       80 |       21 |               0.11 |           -0.02 |     -0.42 |       0.34 |      -0.07 |
| US       | Long minus short bonds   | growth    |      111 |       23 |             nan    |            0.21 |     -0.24 |       0.69 |       0.55 |
| US       | Long minus short bonds   | inflation |      120 |       21 |             nan    |            0.15 |     -0.45 |       0.82 |       0.38 |
| US       | Commodities              | Recovery  |       51 |       18 |               0.46 |            0.32 |     -0.77 |       1.39 |       0.47 |
| US       | Commodities              | Expansion |       60 |       18 |               0.27 |            0.13 |     -0.88 |       1.08 |       0.24 |
| US       | Commodities              | Peak      |       60 |       23 |              -1.79 |           -1.93 |     -3.67 |      -0.95 |      -2.70 |
| US       | Commodities              | Recession |       80 |       21 |               1.28 |            1.14 |      0.57 |       1.97 |       2.47 |
| US       | Commodities              | growth    |      111 |       23 |             nan    |            0.39 |     -0.88 |       1.61 |       0.54 |
| US       | Commodities              | inflation |      120 |       21 |             nan    |           -1.72 |     -3.07 |      -0.86 |      -2.54 |
| US       | Gold                     | Recovery  |       51 |       18 |               0.52 |           -0.21 |     -1.06 |       0.72 |      -0.38 |
| US       | Gold                     | Expansion |       60 |       18 |               0.28 |           -0.45 |     -1.21 |       0.09 |      -1.06 |
| US       | Gold                     | Peak      |       60 |       23 |              -0.77 |           -1.50 |     -2.73 |      -0.71 |      -2.86 |
| US       | Gold                     | Recession |       80 |       21 |               2.33 |            1.60 |      1.05 |       2.40 |       3.64 |
| US       | Gold                     | growth    |      111 |       23 |             nan    |           -0.61 |     -1.59 |       0.29 |      -1.09 |
| US       | Gold                     | inflation |      120 |       21 |             nan    |           -1.87 |     -2.89 |      -1.22 |      -3.33 |
| US       | Alternatives             | Recovery  |       51 |       18 |               0.29 |            0.12 |     -0.02 |       0.26 |       1.33 |
| US       | Alternatives             | Expansion |       60 |       18 |               0.09 |           -0.08 |     -0.21 |       0.04 |      -1.02 |
| US       | Alternatives             | Peak      |       60 |       23 |              -0.03 |           -0.20 |     -0.48 |      -0.05 |      -1.78 |
| US       | Alternatives             | Recession |       80 |       21 |               0.30 |            0.13 |      0.03 |       0.28 |       1.67 |
| US       | Alternatives             | growth    |      111 |       23 |             nan    |            0.02 |     -0.11 |       0.17 |       0.21 |
| US       | Alternatives             | inflation |      120 |       21 |             nan    |           -0.27 |     -0.50 |      -0.10 |      -2.49 |
| US       | Cash versus risky assets | Recovery  |       51 |       18 |              -0.53 |           -0.10 |     -0.59 |       0.45 |      -0.31 |
| US       | Cash versus risky assets | Expansion |       60 |       18 |              -0.29 |            0.15 |     -0.22 |       0.60 |       0.56 |
| US       | Cash versus risky assets | Peak      |       60 |       23 |               0.59 |            1.02 |      0.47 |       1.99 |       2.85 |
| US       | Cash versus risky assets | Recession |       80 |       21 |              -1.25 |           -0.81 |     -1.26 |      -0.56 |      -3.58 |
| US       | Cash versus risky assets | growth    |      111 |       23 |             nan    |            0.06 |     -0.51 |       0.70 |       0.18 |
| US       | Cash versus risky assets | inflation |      120 |       21 |             nan    |            1.12 |      0.70 |       1.78 |       3.38 |
| US       | US real estate (REITs)   | Recovery  |       51 |       18 |               1.08 |            0.46 |     -0.79 |       1.45 |       0.69 |
| US       | US real estate (REITs)   | Expansion |       60 |       18 |               1.01 |            0.38 |     -0.32 |       1.20 |       0.77 |
| US       | US real estate (REITs)   | Peak      |       60 |       23 |              -0.40 |           -1.03 |     -2.19 |      -0.20 |      -1.72 |
| US       | US real estate (REITs)   | Recession |       80 |       21 |               0.82 |            0.19 |     -0.42 |       0.83 |       0.39 |
| US       | US real estate (REITs)   | growth    |      111 |       23 |             nan    |            0.75 |     -0.17 |       1.80 |       1.09 |
| US       | US real estate (REITs)   | inflation |      120 |       21 |             nan    |           -0.62 |     -1.72 |       0.41 |      -0.93 |
| EU       | Home equity              | Recovery  |       54 |       16 |               0.52 |            0.03 |     -0.54 |       0.55 |       0.10 |
| EU       | Home equity              | Expansion |       75 |       18 |              -0.02 |           -0.50 |     -1.16 |       0.00 |      -1.29 |
| EU       | Home equity              | Peak      |       43 |        7 |              -0.98 |           -1.47 |     -4.05 |       0.07 |      -1.66 |
| EU       | Home equity              | Recession |       79 |        7 |               1.74 |            1.25 |      0.56 |       2.16 |       3.65 |
| EU       | Home equity              | growth    |      122 |        8 |             nan    |           -0.57 |     -1.45 |       0.25 |      -1.03 |
| EU       | Home equity              | inflation |      118 |       17 |             nan    |           -1.61 |     -2.81 |      -0.72 |      -3.06 |
| EU       | Short government bonds   | Recovery  |       54 |       16 |              -0.05 |           -0.03 |     -0.12 |       0.06 |      -0.64 |
| EU       | Short government bonds   | Expansion |       75 |       18 |              -0.08 |           -0.06 |     -0.15 |       0.02 |      -1.33 |
| EU       | Short government bonds   | Peak      |       43 |        7 |               0.10 |            0.12 |     -0.01 |       0.31 |       1.52 |
| EU       | Short government bonds   | Recession |       79 |        7 |              -0.01 |            0.01 |     -0.05 |       0.06 |       0.24 |
| EU       | Short government bonds   | growth    |      122 |        8 |             nan    |           -0.09 |     -0.20 |       0.00 |      -1.77 |
| EU       | Short government bonds   | inflation |      118 |       17 |             nan    |            0.01 |     -0.09 |       0.12 |       0.19 |
| EU       | Medium government bonds  | Recovery  |       54 |       16 |              -0.04 |           -0.05 |     -0.29 |       0.23 |      -0.45 |
| EU       | Medium government bonds  | Expansion |       75 |       18 |              -0.11 |           -0.12 |     -0.32 |       0.11 |      -1.07 |
| EU       | Medium government bonds  | Peak      |       43 |        7 |               0.27 |            0.26 |     -0.02 |       0.61 |       1.63 |
| EU       | Medium government bonds  | Recession |       79 |        7 |               0.01 |            0.00 |     -0.15 |       0.13 |       0.00 |
| EU       | Medium government bonds  | growth    |      122 |        8 |             nan    |           -0.18 |     -0.41 |       0.06 |      -1.43 |
| EU       | Medium government bonds  | inflation |      118 |       17 |             nan    |            0.04 |     -0.22 |       0.32 |       0.29 |
| EU       | Long government bonds    | Recovery  |       54 |       16 |               0.01 |           -0.05 |     -0.45 |       0.50 |      -0.22 |
| EU       | Long government bonds    | Expansion |       75 |       18 |              -0.12 |           -0.18 |     -0.50 |       0.17 |      -0.91 |
| EU       | Long government bonds    | Peak      |       43 |        7 |               0.35 |            0.29 |     -0.15 |       0.66 |       1.11 |
| EU       | Long government bonds    | Recession |       79 |        7 |               0.10 |            0.04 |     -0.25 |       0.34 |       0.26 |
| EU       | Long government bonds    | growth    |      122 |        8 |             nan    |           -0.25 |     -0.62 |       0.19 |      -1.07 |
| EU       | Long government bonds    | inflation |      118 |       17 |             nan    |           -0.01 |     -0.46 |       0.42 |      -0.05 |
| EU       | Long minus short bonds   | Recovery  |       54 |       16 |               0.06 |           -0.02 |     -0.36 |       0.44 |      -0.11 |
| EU       | Long minus short bonds   | Expansion |       75 |       18 |              -0.04 |           -0.12 |     -0.37 |       0.17 |      -0.74 |
| EU       | Long minus short bonds   | Peak      |       43 |        7 |               0.25 |            0.17 |     -0.17 |       0.43 |       0.81 |
| EU       | Long minus short bonds   | Recession |       79 |        7 |               0.11 |            0.03 |     -0.22 |       0.30 |       0.24 |
| EU       | Long minus short bonds   | growth    |      122 |        8 |             nan    |           -0.16 |     -0.47 |       0.20 |      -0.78 |
| EU       | Long minus short bonds   | inflation |      118 |       17 |             nan    |           -0.02 |     -0.41 |       0.33 |      -0.12 |
| EU       | Commodities              | Recovery  |       54 |       16 |               0.12 |           -0.05 |     -0.71 |       0.87 |      -0.11 |
| EU       | Commodities              | Expansion |       75 |       18 |               0.51 |            0.34 |     -0.58 |       1.21 |       0.68 |
| EU       | Commodities              | Peak      |       43 |        7 |              -2.70 |           -2.87 |     -5.76 |      -1.04 |      -2.66 |
| EU       | Commodities              | Recession |       79 |        7 |               1.44 |            1.28 |      0.61 |       1.85 |       3.10 |
| EU       | Commodities              | growth    |      122 |        8 |             nan    |            0.36 |     -0.68 |       1.69 |       0.50 |
| EU       | Commodities              | inflation |      118 |       17 |             nan    |           -1.57 |     -2.82 |      -0.59 |      -2.32 |
| EU       | Gold                     | Recovery  |       54 |       16 |               0.50 |           -0.28 |     -0.99 |       0.56 |      -0.60 |
| EU       | Gold                     | Expansion |       75 |       18 |               0.87 |            0.09 |     -0.60 |       0.75 |       0.24 |
| EU       | Gold                     | Peak      |       43 |        7 |              -0.06 |           -0.84 |     -2.01 |       0.45 |      -1.17 |
| EU       | Gold                     | Recession |       79 |        7 |               1.35 |            0.57 |     -0.21 |       1.28 |       1.20 |
| EU       | Gold                     | growth    |      122 |        8 |             nan    |           -0.14 |     -1.16 |       0.83 |      -0.24 |
| EU       | Gold                     | inflation |      118 |       17 |             nan    |           -0.47 |     -1.39 |       0.31 |      -0.82 |
| EU       | Alternatives             | Recovery  |       54 |       16 |               0.31 |            0.05 |     -0.39 |       0.46 |       0.18 |
| EU       | Alternatives             | Expansion |       75 |       18 |               0.02 |           -0.25 |     -0.72 |       0.19 |      -1.12 |
| EU       | Alternatives             | Peak      |       43 |        7 |               0.43 |            0.17 |     -0.55 |       0.79 |       0.47 |
| EU       | Alternatives             | Recession |       79 |        7 |               0.37 |            0.11 |     -0.24 |       0.46 |       0.47 |
| EU       | Alternatives             | growth    |      122 |        8 |             nan    |           -0.25 |     -0.84 |       0.37 |      -0.81 |
| EU       | Alternatives             | inflation |      118 |       17 |             nan    |           -0.18 |     -0.53 |       0.28 |      -0.62 |
| EU       | Cash versus risky assets | Recovery  |       54 |       16 |              -0.28 |            0.09 |     -0.38 |       0.45 |       0.38 |
| EU       | Cash versus risky assets | Expansion |       75 |       18 |              -0.31 |            0.05 |     -0.27 |       0.42 |       0.23 |
| EU       | Cash versus risky assets | Peak      |       43 |        7 |               0.88 |            1.24 |      0.51 |       2.48 |       2.70 |
| EU       | Cash versus risky assets | Recession |       79 |        7 |              -1.14 |           -0.78 |     -1.09 |      -0.49 |      -4.30 |
| EU       | Cash versus risky assets | growth    |      122 |        8 |             nan    |            0.13 |     -0.39 |       0.64 |       0.42 |
| EU       | Cash versus risky assets | inflation |      118 |       17 |             nan    |            0.91 |      0.52 |       1.49 |       3.18 |
| IN       | Home equity              | Recovery  |       39 |       18 |               0.34 |           -0.30 |     -1.38 |       1.07 |      -0.43 |
| IN       | Home equity              | Expansion |       52 |       15 |               0.75 |            0.12 |     -1.12 |       1.34 |       0.14 |
| IN       | Home equity              | Peak      |       66 |       21 |               1.25 |            0.62 |     -0.54 |       1.69 |       0.71 |
| IN       | Home equity              | Recession |       76 |       22 |               0.17 |           -0.46 |     -1.18 |       0.32 |      -0.93 |
| IN       | Home equity              | growth    |       91 |       28 |             nan    |           -0.10 |     -1.19 |       1.10 |      -0.12 |
| IN       | Home equity              | inflation |      115 |       12 |             nan    |            0.80 |     -0.56 |       1.98 |       0.98 |
| IN       | Long government bonds    | Recovery  |       39 |       18 |               0.00 |           -0.03 |     -0.32 |       0.20 |      -0.15 |
| IN       | Long government bonds    | Expansion |       52 |       15 |              -0.02 |           -0.05 |     -0.30 |       0.11 |      -0.34 |
| IN       | Long government bonds    | Peak      |       66 |       21 |               0.04 |            0.01 |     -0.27 |       0.38 |       0.03 |
| IN       | Long government bonds    | Recession |       76 |       22 |               0.07 |            0.04 |     -0.20 |       0.22 |       0.28 |
| IN       | Long government bonds    | growth    |       91 |       28 |             nan    |           -0.07 |     -0.38 |       0.15 |      -0.33 |
| IN       | Long government bonds    | inflation |      115 |       12 |             nan    |           -0.04 |     -0.31 |       0.31 |      -0.16 |
| IN       | Long minus short bonds   | Recovery  |       39 |       18 |               0.00 |           -0.03 |     -0.32 |       0.20 |      -0.15 |
| IN       | Long minus short bonds   | Expansion |       52 |       15 |              -0.02 |           -0.05 |     -0.30 |       0.11 |      -0.34 |
| IN       | Long minus short bonds   | Peak      |       66 |       21 |               0.04 |            0.01 |     -0.27 |       0.38 |       0.03 |
| IN       | Long minus short bonds   | Recession |       76 |       22 |               0.07 |            0.04 |     -0.21 |       0.21 |       0.28 |
| IN       | Long minus short bonds   | growth    |       91 |       28 |             nan    |           -0.07 |     -0.38 |       0.16 |      -0.33 |
| IN       | Long minus short bonds   | inflation |      115 |       12 |             nan    |           -0.04 |     -0.30 |       0.31 |      -0.16 |
| IN       | Commodities              | Recovery  |       39 |       18 |               0.24 |            0.36 |     -0.66 |       1.53 |       0.52 |
| IN       | Commodities              | Expansion |       52 |       15 |               0.95 |            1.07 |      0.01 |       2.13 |       1.83 |
| IN       | Commodities              | Peak      |       66 |       21 |              -0.68 |           -0.57 |     -1.86 |       0.65 |      -0.79 |
| IN       | Commodities              | Recession |       76 |       22 |              -0.54 |           -0.42 |     -1.06 |       0.30 |      -0.91 |
| IN       | Commodities              | growth    |       91 |       28 |             nan    |            1.25 |     -0.01 |       2.50 |       1.80 |
| IN       | Commodities              | inflation |      115 |       12 |             nan    |            0.31 |     -0.65 |       1.29 |       0.43 |
| IN       | Gold                     | Recovery  |       39 |       18 |               1.45 |            0.82 |     -0.09 |       1.90 |       1.22 |
| IN       | Gold                     | Expansion |       52 |       15 |               0.60 |           -0.02 |     -0.82 |       0.84 |      -0.04 |
| IN       | Gold                     | Peak      |       66 |       21 |               0.80 |            0.18 |     -0.95 |       1.03 |       0.33 |
| IN       | Gold                     | Recession |       76 |       22 |               0.07 |           -0.56 |     -1.15 |       0.11 |      -1.24 |
| IN       | Gold                     | growth    |       91 |       28 |             nan    |            0.56 |     -0.41 |       1.73 |       0.90 |
| IN       | Gold                     | inflation |      115 |       12 |             nan    |            0.18 |     -0.89 |       0.96 |       0.30 |
| IN       | Alternatives             | Recovery  |       39 |       18 |              -0.01 |           -0.07 |     -0.65 |       0.43 |      -0.19 |
| IN       | Alternatives             | Expansion |       52 |       15 |               0.16 |            0.10 |     -0.22 |       0.63 |       0.49 |
| IN       | Alternatives             | Peak      |       66 |       21 |              -0.07 |           -0.13 |     -0.49 |       0.10 |      -0.74 |
| IN       | Alternatives             | Recession |       76 |       22 |               0.14 |            0.07 |     -0.21 |       0.39 |       0.38 |
| IN       | Alternatives             | growth    |       91 |       28 |             nan    |            0.05 |     -0.21 |       0.38 |       0.19 |
| IN       | Alternatives             | inflation |      115 |       12 |             nan    |           -0.05 |     -0.60 |       0.47 |      -0.20 |
| IN       | Cash versus risky assets | Recovery  |       39 |       18 |              -0.51 |           -0.22 |     -0.79 |       0.14 |      -0.74 |
| IN       | Cash versus risky assets | Expansion |       52 |       15 |              -0.57 |           -0.28 |     -0.76 |       0.20 |      -0.94 |
| IN       | Cash versus risky assets | Peak      |       66 |       21 |              -0.35 |           -0.06 |     -0.50 |       0.52 |      -0.17 |
| IN       | Cash versus risky assets | Recession |       76 |       22 |               0.07 |            0.36 |      0.02 |       0.66 |       1.67 |
| IN       | Cash versus risky assets | growth    |       91 |       28 |             nan    |           -0.42 |     -0.98 |       0.08 |      -1.27 |
| IN       | Cash versus risky assets | inflation |      115 |       12 |             nan    |           -0.32 |     -0.72 |       0.21 |      -0.94 |
