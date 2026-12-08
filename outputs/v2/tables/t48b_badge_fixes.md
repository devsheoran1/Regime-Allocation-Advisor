T14 v1 guardrail badge fixes (post hoc, badge only: no weight or result changes; v1 tables untouched). (a) Tilt edge: re-derived from spec 8 as 'net edge of the tilt at 25 bp per unit turnover <= 0' over the trailing 60 months (Balanced Full vs +ML vol, v1 backtests rebuilt from the frozen code); hand-computed unit test in tests/test_badges.py. Trailing gross edge: mean 1.66 bp/month, extra turnover mean 0.0061/month. (b) Low-confidence phase display rule: either axis probability (growth-up or inflation-up) in [0.35, 0.65], vs v1 (p_max < 0.60 or label flip).

| badge                                  |   months |   fire % v1 table (t19b) |   fire % v1 rule, recomputed |   fire % re-derived rule |
|:---------------------------------------|---------:|-------------------------:|-----------------------------:|-------------------------:|
| Tilt edge below 25 bp (Avramov et al.) |    190.0 |                      0.5 |                          0.5 |                      0.5 |
| Low-confidence phase US                |    251.0 |                     84.5 |                         84.5 |                     72.1 |
| Low-confidence phase EU                |    251.0 |                     62.5 |                         62.5 |                     45.8 |
| Low-confidence phase IN                |    251.0 |                     87.6 |                         87.6 |                     77.3 |
