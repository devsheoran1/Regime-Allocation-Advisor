H1 (D43, D48h). Out-of-sample decision dates Dec 2005-Oct 2026. Base rate = Laplace-smoothed expanding event rate (past months only). Hit rate = share of months where (forecast > 0.5) matches the outcome.

|                                                                                             |   months |   event rate |   Brier |   Brier (base rate) |   Brier skill vs base rate |   hit rate |
|:--------------------------------------------------------------------------------------------|---------:|-------------:|--------:|--------------------:|---------------------------:|-----------:|
| ('US', 'next-month turbulence', 'Human: phase hit rate')                                    |  250.000 |        0.268 |   0.207 |               0.205 |                     -0.010 |      0.732 |
| ('US', 'next-month turbulence', 'AI: GMM P_turb')                                           |  250.000 |        0.268 |   0.209 |               0.205 |                     -0.020 |      0.756 |
| ('US', 'next-month turbulence', 'AI: Markov switching (filtered)')                          |  250.000 |        0.268 |   0.355 |               0.205 |                     -0.733 |      0.536 |
| ('US', 'next-month turbulence', 'Twin: VIX > 25 hit rate (v1)')                             |  250.000 |        0.268 |   0.184 |               0.205 |                      0.103 |      0.756 |
| ('US', 'sign of next-month equity excess return', 'Human: phase hit rate')                  |  251.000 |        0.649 |   0.237 |               0.232 |                     -0.023 |      0.598 |
| ('US', 'sign of next-month equity excess return', 'AI: S2 p_eq (0.5 when gate off)')        |  251.000 |        0.649 |   0.248 |               0.232 |                     -0.071 |      0.375 |
| ('US', 'sign of next-month equity excess return', 'AI: ML always on (LR+GBM mean, shrunk)') |  251.000 |        0.649 |   0.250 |               0.232 |                     -0.078 |      0.546 |
| ('US', 'sign of next-month equity excess return', 'AI: GMM state hit rate')                 |  251.000 |        0.649 |   0.234 |               0.232 |                     -0.010 |      0.649 |
| ('US', 'sign of next-month equity excess return', 'AI: Markov state hit rate')              |  225.000 |        0.658 |   0.231 |               0.230 |                     -0.006 |      0.631 |
| ('EU', 'next-month turbulence', 'Human: phase hit rate')                                    |  250.000 |        0.204 |   0.166 |               0.168 |                      0.012 |      0.796 |
| ('EU', 'next-month turbulence', 'AI: GMM P_turb')                                           |  250.000 |        0.204 |   0.234 |               0.168 |                     -0.394 |      0.692 |
| ('EU', 'next-month turbulence', 'AI: Markov switching (filtered)')                          |  250.000 |        0.204 |   0.252 |               0.168 |                     -0.505 |      0.676 |
| ('EU', 'next-month turbulence', 'Twin: VIX > 25 hit rate (v1)')                             |  250.000 |        0.204 |   0.158 |               0.168 |                      0.056 |      0.788 |
| ('EU', 'sign of next-month equity excess return', 'Human: phase hit rate')                  |  251.000 |        0.594 |   0.246 |               0.243 |                     -0.011 |      0.578 |
| ('EU', 'sign of next-month equity excess return', 'AI: S2 p_eq (0.5 when gate off)')        |  251.000 |        0.594 |   0.250 |               0.243 |                     -0.028 |      0.410 |
| ('EU', 'sign of next-month equity excess return', 'AI: ML always on (LR+GBM mean, shrunk)') |  251.000 |        0.594 |   0.246 |               0.243 |                     -0.012 |      0.542 |
| ('EU', 'sign of next-month equity excess return', 'AI: GMM state hit rate')                 |  251.000 |        0.594 |   0.247 |               0.243 |                     -0.013 |      0.590 |
| ('EU', 'sign of next-month equity excess return', 'AI: Markov state hit rate')              |  225.000 |        0.591 |   0.250 |               0.243 |                     -0.027 |      0.578 |
| ('IN', 'next-month turbulence', 'Human: phase hit rate')                                    |  232.000 |        0.241 |   0.193 |               0.187 |                     -0.033 |      0.759 |
| ('IN', 'next-month turbulence', 'AI: GMM P_turb')                                           |  250.000 |        0.232 |   0.215 |               0.181 |                     -0.186 |      0.712 |
| ('IN', 'next-month turbulence', 'AI: Markov switching (filtered)')                          |  250.000 |        0.232 |   0.214 |               0.181 |                     -0.180 |      0.728 |
| ('IN', 'next-month turbulence', 'Twin: VIX > 25 hit rate (v1)')                             |  250.000 |        0.232 |   0.175 |               0.181 |                      0.035 |      0.752 |
| ('IN', 'sign of next-month equity excess return', 'Human: phase hit rate')                  |  233.000 |        0.592 |   0.238 |               0.243 |                      0.021 |      0.622 |
| ('IN', 'sign of next-month equity excess return', 'AI: S2 p_eq (0.5 when gate off)')        |  251.000 |        0.582 |   0.250 |               0.245 |                     -0.022 |      0.418 |
| ('IN', 'sign of next-month equity excess return', 'AI: ML always on (LR+GBM mean, shrunk)') |  251.000 |        0.582 |   0.250 |               0.245 |                     -0.020 |      0.534 |
| ('IN', 'sign of next-month equity excess return', 'AI: GMM state hit rate')                 |  251.000 |        0.582 |   0.248 |               0.245 |                     -0.012 |      0.582 |
| ('IN', 'sign of next-month equity excess return', 'AI: Markov state hit rate')              |  225.000 |        0.560 |   0.249 |               0.250 |                      0.002 |      0.542 |
