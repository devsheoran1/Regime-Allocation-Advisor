# t86 VIX rule in four episodes (exploratory, D88 item 6)

Exploratory, added after the v3 freeze (D88 item 6). Target: next-month turbulence of the study (D43). Descriptive, in-sample: no strategy and no threshold is tuned. The VIX above 25 rule is the study's rule with its fixed threshold. AUC = area under the curve (0.5 is no skill). Logistic models use standardised predictors. Sample: the months with a complete turbulence target and both predictors. For Europe and the United States this is the same 251 months as the frozen table; for India it is 251 months against the 232 in the frozen turbulence table, which also drops months without a phase reading, so the India rows are not the frozen rows.

| country   | episode                  |   months |   turbulent months |   turbulent months flagged by VIX above 25 |   months flagged by VIX above 25 |
|:----------|:-------------------------|---------:|-------------------:|-------------------------------------------:|---------------------------------:|
| US        | 2008-09 financial crisis |       18 |                 15 |                                          8 |                                9 |
| US        | 2011 euro-area crisis    |        6 |                  4 |                                          2 |                                3 |
| US        | 2020 pandemic            |        3 |                  3 |                                          3 |                                3 |
| US        | 2022                     |       12 |                 10 |                                          7 |                                8 |
| EU        | 2008-09 financial crisis |       18 |                 12 |                                          7 |                                9 |
| EU        | 2011 euro-area crisis    |        6 |                  4 |                                          2 |                                3 |
| EU        | 2020 pandemic            |        3 |                  3 |                                          3 |                                3 |
| EU        | 2022                     |       12 |                  6 |                                          4 |                                8 |
| IN        | 2008-09 financial crisis |       18 |                 14 |                                          8 |                                9 |
| IN        | 2011 euro-area crisis    |        6 |                  2 |                                          0 |                                3 |
| IN        | 2020 pandemic            |        3 |                  3 |                                          3 |                                3 |
| IN        | 2022                     |       12 |                  6 |                                          4 |                                8 |
