Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0), D69. Descriptive, full sample, no look-ahead claim: not used by any strategy. Holding months 2006-01 to 2026-11; labels are the real-time D27 quadrants at the decision date, outcome = next-month return minus home cash in home currency (percent per month). Stationary block bootstrap, mean block 12 months, 2000 draws, seeds 6000+100*region+asset. India months with a stale axis excluded (US 0, EU 0, IN 18). 'diff' = cell mean minus the asset's unconditional mean over the same months (for a contrast: mean with the axis up minus mean with it down).

**Verdict rule (D69i, 90% interval, hard label, full sample).** holds: interval excludes zero in the claimed direction. partly: right sign, interval includes zero. not supported: wrong sign, interval includes zero. fails: wrong sign, interval excludes zero. insufficient: fewer than 36 months or 3 spells. 'robust' = holds and also holds without the 2008-09 and 2020 crisis months and probability-weighted (output-gap claims: crisis-excluded only).

Verdict counts: {'partly': 32, 'not supported': 19, 'holds': 9, 'insufficient': 6, 'fails': 3}

## Verdicts by region

| id   | framework              | claim                                                                  | US             | EU             | IN            |
|:-----|:-----------------------|:-----------------------------------------------------------------------|:---------------|:---------------|:--------------|
| C1   | Investment Clock       | Recovery: home equity above its average                                | partly         | partly         | not supported |
| C2   | Investment Clock       | Expansion: commodities above its average                               | partly         | partly         | holds         |
| C3   | Investment Clock       | Peak: cash does better than the risky assets                           | holds (robust) | holds (robust) | not supported |
| C4   | Investment Clock       | Recession: home bonds above its average                                | partly         | partly         | partly        |
| B1   | All Weather            | Home equity: stronger when growth is rising than when it is falling    | not supported  | not supported  | not supported |
| B2   | All Weather            | Commodities: stronger when growth is rising than when it is falling    | partly         | partly         | partly        |
| B3   | All Weather            | Home bonds: stronger when growth is falling than when it is rising     | not supported  | partly         | partly        |
| B4   | All Weather            | Commodities: stronger when inflation is rising than when it is falling | fails          | fails          | partly        |
| B5   | All Weather            | Gold: stronger when inflation is rising than when it is falling        | fails          | not supported  | partly        |
| B6   | All Weather            | Home equity: stronger when inflation is falling than when it is rising | holds (robust) | holds (robust) | not supported |
| B7   | All Weather            | Home bonds: stronger when inflation is falling than when it is rising  | partly         | not supported  | partly        |
| O1   | Output-gap cycle rules | OG cycle: Recovery: home equity above its average                      | partly         | holds (robust) | partly        |
| O2   | Output-gap cycle rules | OG cycle: Expansion: home equity above its average                     | not supported  | partly         | holds         |
| O3   | Output-gap cycle rules | OG cycle: Expansion: long minus short bonds below its average          | not supported  | partly         | partly        |
| O4   | Output-gap cycle rules | OG cycle: Expansion: commodities above its average                     | partly         | not supported  | partly        |
| O5   | Output-gap cycle rules | OG cycle: Slowdown: home equity below its average                      | insufficient   | holds (robust) | insufficient  |
| O6   | Output-gap cycle rules | OG cycle: Slowdown: long minus short bonds above its average           | insufficient   | not supported  | insufficient  |
| O7   | Output-gap cycle rules | OG cycle: Slowdown: gold above its average                             | insufficient   | partly         | insufficient  |
| O8   | Output-gap cycle rules | OG cycle: Downturn: home equity below its average                      | not supported  | partly         | partly        |
| O9   | Output-gap cycle rules | OG cycle: Downturn: long minus short bonds above its average           | not supported  | partly         | partly        |
| O10  | Output-gap cycle rules | OG cycle: Downturn: commodities below its average                      | not supported  | partly         | partly        |
| O11  | Output-gap cycle rules | OG cycle: Downturn: gold above its average                             | partly         | holds          | not supported |
| O12  | Output-gap cycle rules | OG cycle: Downturn: alternatives below its average                     | partly         | not supported  | not supported |

## Numbers behind each verdict

| id   | region   | tested asset   |   n |   spells |   estimate (% per month) |   CI90 low |   CI90 high | verdict       |   t (NW 3) | |t| >= 3   | prob: holds   | excrisis: holds   | uskeyed: holds   |
|:-----|:---------|:---------------|----:|---------:|-------------------------:|-----------:|------------:|:--------------|-----------:|:-----------|:--------------|:------------------|:-----------------|
| C1   | US       | EQ             |  51 |       18 |                     0.31 |      -0.34 |        0.90 | partly        |       0.76 | False      | no            | no                |                  |
| C1   | EU       | EQ             |  54 |       16 |                     0.03 |      -0.54 |        0.55 | partly        |       0.10 | False      | no            | no                |                  |
| C1   | IN       | EQ             |  39 |       18 |                    -0.30 |      -1.38 |        1.07 | not supported |      -0.43 | False      | no            | no                |                  |
| C2   | US       | COMM           |  60 |       18 |                     0.13 |      -0.88 |        1.08 | partly        |       0.24 | False      | no            | no                |                  |
| C2   | EU       | COMM           |  75 |       18 |                     0.34 |      -0.58 |        1.21 | partly        |       0.68 | False      | no            | no                | no               |
| C2   | IN       | COMM           |  52 |       15 |                     1.07 |       0.01 |        2.13 | holds         |       1.83 | False      | no            | no                | no               |
| C3   | US       | CASHRISK       |  60 |       23 |                     1.02 |       0.47 |        1.99 | holds         |       2.85 | False      | yes           | yes               |                  |
| C3   | EU       | CASHRISK       |  43 |        7 |                     1.24 |       0.51 |        2.48 | holds         |       2.70 | False      | yes           | yes               |                  |
| C3   | IN       | CASHRISK       |  66 |       21 |                    -0.06 |      -0.50 |        0.52 | not supported |      -0.17 | False      | no            | no                |                  |
| C4   | US       | BD_M           |  80 |       21 |                     0.08 |      -0.07 |        0.27 | partly        |       0.65 | False      | no            | no                |                  |
| C4   | EU       | BD_M           |  79 |        7 |                     0.00 |      -0.15 |        0.13 | partly        |       0.00 | False      | no            | no                |                  |
| C4   | IN       | BD_L           |  76 |       22 |                     0.04 |      -0.20 |        0.22 | partly        |       0.28 | False      | no            | no                |                  |
| B1   | US       | EQ             | 111 |       23 |                    -0.11 |      -0.89 |        0.68 | not supported |      -0.22 | False      | no            | no                |                  |
| B1   | EU       | EQ             | 122 |        8 |                    -0.57 |      -1.45 |        0.25 | not supported |      -1.03 | False      | no            | no                |                  |
| B1   | IN       | EQ             |  91 |       28 |                    -0.10 |      -1.19 |        1.10 | not supported |      -0.12 | False      | no            | no                |                  |
| B2   | US       | COMM           | 111 |       23 |                     0.39 |      -0.88 |        1.61 | partly        |       0.54 | False      | no            | no                |                  |
| B2   | EU       | COMM           | 122 |        8 |                     0.36 |      -0.68 |        1.69 | partly        |       0.50 | False      | no            | no                | no               |
| B2   | IN       | COMM           |  91 |       28 |                     1.25 |      -0.01 |        2.50 | partly        |       1.80 | False      | no            | no                | no               |
| B3   | US       | BD_M           | 111 |       23 |                     0.04 |      -0.18 |        0.25 | not supported |       0.27 | False      | no            | no                |                  |
| B3   | EU       | BD_M           | 122 |        8 |                    -0.18 |      -0.41 |        0.06 | partly        |      -1.43 | False      | no            | no                |                  |
| B3   | IN       | BD_L           |  91 |       28 |                    -0.07 |      -0.38 |        0.15 | partly        |      -0.33 | False      | no            | no                |                  |
| B4   | US       | COMM           | 120 |       21 |                    -1.72 |      -3.07 |       -0.86 | fails         |      -2.54 | False      | no            | no                |                  |
| B4   | EU       | COMM           | 118 |       17 |                    -1.57 |      -2.82 |       -0.59 | fails         |      -2.32 | False      | no            | no                | no               |
| B4   | IN       | COMM           | 115 |       12 |                     0.31 |      -0.65 |        1.29 | partly        |       0.43 | False      | no            | yes               | no               |
| B5   | US       | GOLD           | 120 |       21 |                    -1.87 |      -2.89 |       -1.22 | fails         |      -3.33 | True       | no            | no                |                  |
| B5   | EU       | GOLD           | 118 |       17 |                    -0.47 |      -1.39 |        0.31 | not supported |      -0.82 | False      | no            | no                | no               |
| B5   | IN       | GOLD           | 115 |       12 |                     0.18 |      -0.89 |        0.96 | partly        |       0.30 | False      | no            | no                | no               |
| B6   | US       | EQ             | 120 |       21 |                    -0.85 |      -1.50 |       -0.31 | holds         |      -1.86 | False      | yes           | yes               |                  |
| B6   | EU       | EQ             | 118 |       17 |                    -1.61 |      -2.81 |       -0.72 | holds         |      -3.06 | True       | yes           | yes               |                  |
| B6   | IN       | EQ             | 115 |       12 |                     0.80 |      -0.56 |        1.98 | not supported |       0.98 | False      | no            | no                |                  |
| B7   | US       | BD_M           | 120 |       21 |                    -0.09 |      -0.37 |        0.17 | partly        |      -0.56 | False      | no            | no                |                  |
| B7   | EU       | BD_M           | 118 |       17 |                     0.04 |      -0.22 |        0.32 | not supported |       0.29 | False      | no            | no                |                  |
| B7   | IN       | BD_L           | 115 |       12 |                    -0.04 |      -0.31 |        0.31 | partly        |      -0.16 | False      | no            | no                |                  |
| O1   | US       | EQ             |  54 |       26 |                     0.12 |      -0.62 |        0.83 | partly        |       0.21 | False      |               | yes               |                  |
| O1   | EU       | EQ             |  60 |       16 |                     1.05 |       0.42 |        1.70 | holds         |       2.68 | False      |               | yes               |                  |
| O1   | IN       | EQ             |  59 |       28 |                     0.63 |      -0.22 |        1.51 | partly        |       1.15 | False      |               | yes               |                  |
| O2   | US       | EQ             |  78 |       28 |                    -0.33 |      -0.94 |        0.25 | not supported |      -0.90 | False      |               | no                |                  |
| O2   | EU       | EQ             |  70 |       11 |                     0.10 |      -0.71 |        0.80 | partly        |       0.26 | False      |               | no                |                  |
| O2   | IN       | EQ             |  59 |       34 |                     1.13 |       0.23 |        2.20 | holds         |       1.63 | False      |               | no                |                  |
| O3   | US       | DUR            |  78 |       28 |                     0.02 |      -0.32 |        0.43 | not supported |       0.06 | False      |               | no                |                  |
| O3   | EU       | DUR            |  70 |       11 |                    -0.11 |      -0.35 |        0.19 | partly        |      -0.77 | False      |               | no                |                  |
| O3   | IN       | DUR            |  59 |       34 |                    -0.01 |      -0.24 |        0.15 | partly        |      -0.10 | False      |               | no                |                  |
| O4   | US       | COMM           |  78 |       28 |                     0.27 |      -0.70 |        1.22 | partly        |       0.53 | False      |               | no                |                  |
| O4   | EU       | COMM           |  70 |       11 |                    -0.27 |      -0.86 |        0.60 | not supported |      -0.60 | False      |               | no                |                  |
| O4   | IN       | COMM           |  59 |       34 |                     0.78 |      -0.11 |        1.48 | partly        |       1.49 | False      |               | no                |                  |
| O5   | US       | EQ             |  33 |       19 |                     0.58 |      -0.29 |        1.30 | insufficient  |       0.97 | False      |               | no                |                  |
| O5   | EU       | EQ             |  59 |       10 |                    -0.72 |      -1.57 |       -0.01 | holds         |      -1.54 | False      |               | yes               |                  |
| O5   | IN       | EQ             |  32 |       15 |                    -2.25 |      -3.31 |       -1.03 | insufficient  |      -2.59 | False      |               | yes               |                  |
| O6   | US       | DUR            |  33 |       19 |                     0.35 |      -0.36 |        1.00 | insufficient  |       0.76 | False      |               | no                |                  |
| O6   | EU       | DUR            |  59 |       10 |                    -0.04 |      -0.44 |        0.35 | not supported |      -0.17 | False      |               | no                |                  |
| O6   | IN       | DUR            |  32 |       15 |                    -0.09 |      -0.42 |        0.25 | insufficient  |      -0.47 | False      |               | no                |                  |
| O7   | US       | GOLD           |  33 |       19 |                    -1.06 |      -1.98 |       -0.09 | insufficient  |      -1.87 | False      |               | no                |                  |
| O7   | EU       | GOLD           |  59 |       10 |                     0.24 |      -0.44 |        0.97 | partly        |       0.51 | False      |               | no                |                  |
| O7   | IN       | GOLD           |  32 |       15 |                     0.54 |      -0.69 |        1.69 | insufficient  |       0.68 | False      |               | no                |                  |
| O8   | US       | EQ             |  86 |       34 |                     0.01 |      -0.47 |        0.49 | not supported |       0.02 | False      |               | no                |                  |
| O8   | EU       | EQ             |  62 |       16 |                    -0.44 |      -1.21 |        0.35 | partly        |      -0.79 | False      |               | no                |                  |
| O8   | IN       | EQ             |  83 |       38 |                    -0.38 |      -1.23 |        0.53 | partly        |      -0.58 | False      |               | no                |                  |
| O9   | US       | DUR            |  86 |       34 |                    -0.12 |      -0.62 |        0.35 | not supported |      -0.39 | False      |               | no                |                  |
| O9   | EU       | DUR            |  62 |       16 |                     0.03 |      -0.30 |        0.31 | partly        |       0.17 | False      |               | no                |                  |
| O9   | IN       | DUR            |  83 |       38 |                     0.16 |      -0.16 |        0.53 | partly        |       0.68 | False      |               | no                |                  |
| O10  | US       | COMM           |  86 |       34 |                     0.15 |      -0.46 |        0.87 | not supported |       0.35 | False      |               | no                |                  |
| O10  | EU       | COMM           |  62 |       16 |                    -0.87 |      -2.18 |        0.23 | partly        |      -1.15 | False      |               | no                |                  |
| O10  | IN       | COMM           |  83 |       38 |                    -0.34 |      -1.41 |        0.60 | partly        |      -0.60 | False      |               | no                |                  |
| O11  | US       | GOLD           |  86 |       34 |                     0.25 |      -0.52 |        1.04 | partly        |       0.55 | False      |               | no                |                  |
| O11  | EU       | GOLD           |  62 |       16 |                     0.92 |       0.17 |        1.90 | holds         |       1.84 | False      |               | no                |                  |
| O11  | IN       | GOLD           |  83 |       38 |                    -0.22 |      -0.77 |        0.27 | not supported |      -0.63 | False      |               | no                |                  |
| O12  | US       | ALT            |  86 |       34 |                    -0.04 |      -0.14 |        0.03 | partly        |      -0.67 | False      |               | no                |                  |
| O12  | EU       | ALT            |  62 |       16 |                     0.16 |      -0.31 |        0.65 | not supported |       0.55 | False      |               | no                |                  |
| O12  | IN       | ALT            |  83 |       38 |                     0.13 |      -0.05 |        0.38 | not supported |       0.80 | False      |               | no                |                  |
