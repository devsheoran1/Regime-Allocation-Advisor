# t85 VIX against local turbulence (exploratory, D88 item 6)

Exploratory, added after the v3 freeze (D88 item 6). Target: next-month turbulence of the study (D43). Descriptive, in-sample: no strategy and no threshold is tuned. The VIX above 25 rule is the study's rule with its fixed threshold. AUC = area under the curve (0.5 is no skill). Logistic models use standardised predictors. Sample: the months with a complete turbulence target and both predictors. For Europe and the United States this is the same 251 months as the frozen table; for India it is 251 months against the 232 in the frozen turbulence table, which also drops months without a phase reading, so the India rows are not the frozen rows.

|                                                  |      US |      EU |      IN |
|:-------------------------------------------------|--------:|--------:|--------:|
| months                                           | 251.000 | 251.000 | 251.000 |
| turbulent months (%)                             |  26.693 |  20.319 |  23.108 |
| VIX above 25 rule: precision (%)                 |  59.524 |  45.238 |  45.238 |
| VIX above 25 rule: recall (%)                    |  37.313 |  37.255 |  32.759 |
| VIX above 25 rule: false-alarm rate (%)          |   9.239 |  11.500 |  11.917 |
| VIX above 25 rule: AUC                           |   0.736 |   0.705 |   0.669 |
| logistic, VIX only: AUC                          |   0.736 |   0.705 |   0.669 |
| logistic, local realised volatility only: AUC    |   0.738 |   0.692 |   0.659 |
| logistic, both together: AUC                     |   0.744 |   0.711 |   0.683 |
| logistic, both: coef VIX (per s.d.)              |   0.510 |   0.552 |   0.504 |
| logistic, both: coef local volatility (per s.d.) |   0.725 |   0.421 |   0.365 |
