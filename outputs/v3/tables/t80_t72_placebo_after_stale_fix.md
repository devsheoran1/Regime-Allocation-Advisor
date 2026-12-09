Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0; D76 window). Holding months Jan 2006 to Nov 2026, home currency, net of 10 bp per unit of turnover. Placebo (D73l): 100 runs per region, targets shuffled within date, configurations frozen at the real run's choices; ridge + GBM ensemble; statistic = mean rank IC against the real targets.

| region   |    mean |    std |     min |    max |   count |   real ridge+GBM mean rank IC |   real IC percentile in placebo | within +-0.02 of zero   |
|:---------|--------:|-------:|--------:|-------:|--------:|------------------------------:|--------------------------------:|:------------------------|
| EU       |  0.0055 | 0.0491 | -0.1161 | 0.1791 |     100 |                       -0.0189 |                         30.0000 | True                    |
| IN       |  0.0021 | 0.0493 | -0.1451 | 0.1085 |     100 |                        0.0507 |                         81.0000 | True                    |
| US       | -0.0118 | 0.0494 | -0.1100 | 0.1072 |     100 |                        0.0815 |                         95.0000 | True                    |
