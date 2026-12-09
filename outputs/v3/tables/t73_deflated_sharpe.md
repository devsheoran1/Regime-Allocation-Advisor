Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0; D76 window). Holding months Jan 2006 to Nov 2026, home currency, net of 10 bp per unit of turnover. Deflated Sharpe (Bailey & Lopez de Prado 2014) with N = 553 trials: the 469 v2 trials (t39) plus the 84 v3 variants in trials_log_v3.csv. Placebo runs are not counted. Variance of the trial Sharpe ratios taken over all of them.

|                                                                      |   Sharpe (monthly) |   trial count N |   Deflated Sharpe probability | |DSR| < 0.95 flag   |
|:---------------------------------------------------------------------|-------------------:|----------------:|------------------------------:|:--------------------|
| ('US', 'Conservative', 'Clock rules')                                |              0.196 |             553 |                         0.892 | True                |
| ('US', 'Conservative', 'AI ranking, always on')                      |              0.192 |             553 |                         0.879 | True                |
| ('US', 'Conservative', 'AI ranking, with safety gate')               |              0.194 |             553 |                         0.886 | True                |
| ('US', 'Conservative', 'Perfect foresight (upper bound)')            |              0.198 |             553 |                         0.897 | True                |
| ('US', 'Conservative', 'Half foresight (upper bound)')               |              0.196 |             553 |                         0.892 | True                |
| ('US', 'Conservative', 'All Weather (Bridgewater-style)')            |              0.134 |             553 |                         0.628 | True                |
| ('US', 'Conservative', 'All Weather (Bridgewater-style), unlevered') |              0.148 |             553 |                         0.705 | True                |
| ('US', 'Conservative', 'Buy-and-hold (frozen v2 S0)')                |              0.190 |             553 |                         0.875 | True                |
| ('US', 'Balanced', 'Clock rules')                                    |              0.192 |             553 |                         0.884 | True                |
| ('US', 'Balanced', 'AI ranking, always on')                          |              0.188 |             553 |                         0.869 | True                |
| ('US', 'Balanced', 'AI ranking, with safety gate')                   |              0.190 |             553 |                         0.878 | True                |
| ('US', 'Balanced', 'Perfect foresight (upper bound)')                |              0.196 |             553 |                         0.892 | True                |
| ('US', 'Balanced', 'Half foresight (upper bound)')                   |              0.193 |             553 |                         0.886 | True                |
| ('US', 'Balanced', 'All Weather (Bridgewater-style)')                |              0.140 |             553 |                         0.663 | True                |
| ('US', 'Balanced', 'All Weather (Bridgewater-style), unlevered')     |              0.158 |             553 |                         0.754 | True                |
| ('US', 'Balanced', 'Buy-and-hold (frozen v2 S0)')                    |              0.187 |             553 |                         0.866 | True                |
| ('US', 'Growth', 'Clock rules')                                      |              0.184 |             553 |                         0.859 | True                |
| ('US', 'Growth', 'AI ranking, always on')                            |              0.180 |             553 |                         0.844 | True                |
| ('US', 'Growth', 'AI ranking, with safety gate')                     |              0.180 |             553 |                         0.845 | True                |
| ('US', 'Growth', 'Perfect foresight (upper bound)')                  |              0.186 |             553 |                         0.866 | True                |
| ('US', 'Growth', 'Half foresight (upper bound)')                     |              0.184 |             553 |                         0.860 | True                |
| ('US', 'Growth', 'All Weather (Bridgewater-style)')                  |              0.148 |             553 |                         0.710 | True                |
| ('US', 'Growth', 'All Weather (Bridgewater-style), unlevered')       |              0.158 |             553 |                         0.754 | True                |
| ('US', 'Growth', 'Buy-and-hold (frozen v2 S0)')                      |              0.179 |             553 |                         0.843 | True                |
| ('US', 'Aggressive', 'Clock rules')                                  |              0.184 |             553 |                         0.860 | True                |
| ('US', 'Aggressive', 'AI ranking, always on')                        |              0.178 |             553 |                         0.839 | True                |
| ('US', 'Aggressive', 'AI ranking, with safety gate')                 |              0.178 |             553 |                         0.839 | True                |
| ('US', 'Aggressive', 'Perfect foresight (upper bound)')              |              0.187 |             553 |                         0.869 | True                |
| ('US', 'Aggressive', 'Half foresight (upper bound)')                 |              0.185 |             553 |                         0.862 | True                |
| ('US', 'Aggressive', 'All Weather (Bridgewater-style)')              |              0.150 |             553 |                         0.720 | True                |
| ('US', 'Aggressive', 'All Weather (Bridgewater-style), unlevered')   |              0.158 |             553 |                         0.754 | True                |
| ('US', 'Aggressive', 'Buy-and-hold (frozen v2 S0)')                  |              0.180 |             553 |                         0.845 | True                |
| ('EU', 'Conservative', 'Clock rules')                                |              0.159 |             553 |                         0.763 | True                |
| ('EU', 'Conservative', 'AI ranking, always on')                      |              0.158 |             553 |                         0.760 | True                |
| ('EU', 'Conservative', 'AI ranking, with safety gate')               |              0.144 |             553 |                         0.691 | True                |
| ('EU', 'Conservative', 'Perfect foresight (upper bound)')            |              0.149 |             553 |                         0.713 | True                |
| ('EU', 'Conservative', 'Half foresight (upper bound)')               |              0.153 |             553 |                         0.737 | True                |
| ('EU', 'Conservative', 'All Weather (Bridgewater-style)')            |              0.112 |             553 |                         0.503 | True                |
| ('EU', 'Conservative', 'All Weather (Bridgewater-style), unlevered') |              0.125 |             553 |                         0.583 | True                |
| ('EU', 'Conservative', 'Buy-and-hold (frozen v2 S0)')                |              0.145 |             553 |                         0.695 | True                |
| ('EU', 'Balanced', 'Clock rules')                                    |              0.150 |             553 |                         0.720 | True                |
| ('EU', 'Balanced', 'AI ranking, always on')                          |              0.154 |             553 |                         0.742 | True                |
| ('EU', 'Balanced', 'AI ranking, with safety gate')                   |              0.137 |             553 |                         0.651 | True                |
| ('EU', 'Balanced', 'Perfect foresight (upper bound)')                |              0.144 |             553 |                         0.689 | True                |
| ('EU', 'Balanced', 'Half foresight (upper bound)')                   |              0.147 |             553 |                         0.704 | True                |
| ('EU', 'Balanced', 'All Weather (Bridgewater-style)')                |              0.113 |             553 |                         0.509 | True                |
| ('EU', 'Balanced', 'All Weather (Bridgewater-style), unlevered')     |              0.125 |             553 |                         0.583 | True                |
| ('EU', 'Balanced', 'Buy-and-hold (frozen v2 S0)')                    |              0.137 |             553 |                         0.653 | True                |
| ('EU', 'Growth', 'Clock rules')                                      |              0.141 |             553 |                         0.674 | True                |
| ('EU', 'Growth', 'AI ranking, always on')                            |              0.144 |             553 |                         0.689 | True                |
| ('EU', 'Growth', 'AI ranking, with safety gate')                     |              0.130 |             553 |                         0.615 | True                |
| ('EU', 'Growth', 'Perfect foresight (upper bound)')                  |              0.137 |             553 |                         0.650 | True                |
| ('EU', 'Growth', 'Half foresight (upper bound)')                     |              0.139 |             553 |                         0.661 | True                |
| ('EU', 'Growth', 'All Weather (Bridgewater-style)')                  |              0.113 |             553 |                         0.509 | True                |
| ('EU', 'Growth', 'All Weather (Bridgewater-style), unlevered')       |              0.125 |             553 |                         0.583 | True                |
| ('EU', 'Growth', 'Buy-and-hold (frozen v2 S0)')                      |              0.131 |             553 |                         0.620 | True                |
| ('EU', 'Aggressive', 'Clock rules')                                  |              0.142 |             553 |                         0.679 | True                |
| ('EU', 'Aggressive', 'AI ranking, always on')                        |              0.146 |             553 |                         0.702 | True                |
| ('EU', 'Aggressive', 'AI ranking, with safety gate')                 |              0.130 |             553 |                         0.613 | True                |
| ('EU', 'Aggressive', 'Perfect foresight (upper bound)')              |              0.141 |             553 |                         0.674 | True                |
| ('EU', 'Aggressive', 'Half foresight (upper bound)')                 |              0.141 |             553 |                         0.675 | True                |
| ('EU', 'Aggressive', 'All Weather (Bridgewater-style)')              |              0.113 |             553 |                         0.509 | True                |
| ('EU', 'Aggressive', 'All Weather (Bridgewater-style), unlevered')   |              0.125 |             553 |                         0.583 | True                |
| ('EU', 'Aggressive', 'Buy-and-hold (frozen v2 S0)')                  |              0.132 |             553 |                         0.624 | True                |
| ('IN', 'Conservative', 'Clock rules')                                |              0.103 |             553 |                         0.451 | True                |
| ('IN', 'Conservative', 'AI ranking, always on')                      |              0.116 |             553 |                         0.530 | True                |
| ('IN', 'Conservative', 'AI ranking, with safety gate')               |              0.108 |             553 |                         0.480 | True                |
| ('IN', 'Conservative', 'Perfect foresight (upper bound)')            |              0.102 |             553 |                         0.446 | True                |
| ('IN', 'Conservative', 'Half foresight (upper bound)')               |              0.103 |             553 |                         0.450 | True                |
| ('IN', 'Conservative', 'All Weather (Bridgewater-style)')            |              0.094 |             553 |                         0.390 | True                |
| ('IN', 'Conservative', 'All Weather (Bridgewater-style), unlevered') |              0.123 |             553 |                         0.573 | True                |
| ('IN', 'Conservative', 'Buy-and-hold (frozen v2 S0)')                |              0.116 |             553 |                         0.526 | True                |
| ('IN', 'Balanced', 'Clock rules')                                    |              0.098 |             553 |                         0.419 | True                |
| ('IN', 'Balanced', 'AI ranking, always on')                          |              0.109 |             553 |                         0.488 | True                |
| ('IN', 'Balanced', 'AI ranking, with safety gate')                   |              0.103 |             553 |                         0.448 | True                |
| ('IN', 'Balanced', 'Perfect foresight (upper bound)')                |              0.108 |             553 |                         0.478 | True                |
| ('IN', 'Balanced', 'Half foresight (upper bound)')                   |              0.103 |             553 |                         0.451 | True                |
| ('IN', 'Balanced', 'All Weather (Bridgewater-style)')                |              0.111 |             553 |                         0.501 | True                |
| ('IN', 'Balanced', 'All Weather (Bridgewater-style), unlevered')     |              0.129 |             553 |                         0.619 | True                |
| ('IN', 'Balanced', 'Buy-and-hold (frozen v2 S0)')                    |              0.108 |             553 |                         0.481 | True                |
| ('IN', 'Growth', 'Clock rules')                                      |              0.101 |             553 |                         0.436 | True                |
| ('IN', 'Growth', 'AI ranking, always on')                            |              0.109 |             553 |                         0.487 | True                |
| ('IN', 'Growth', 'AI ranking, with safety gate')                     |              0.104 |             553 |                         0.454 | True                |
| ('IN', 'Growth', 'Perfect foresight (upper bound)')                  |              0.108 |             553 |                         0.482 | True                |
| ('IN', 'Growth', 'Half foresight (upper bound)')                     |              0.105 |             553 |                         0.460 | True                |
| ('IN', 'Growth', 'All Weather (Bridgewater-style)')                  |              0.118 |             553 |                         0.544 | True                |
| ('IN', 'Growth', 'All Weather (Bridgewater-style), unlevered')       |              0.131 |             553 |                         0.634 | True                |
| ('IN', 'Growth', 'Buy-and-hold (frozen v2 S0)')                      |              0.108 |             553 |                         0.479 | True                |
| ('IN', 'Aggressive', 'Clock rules')                                  |              0.098 |             553 |                         0.422 | True                |
| ('IN', 'Aggressive', 'AI ranking, always on')                        |              0.106 |             553 |                         0.465 | True                |
| ('IN', 'Aggressive', 'AI ranking, with safety gate')                 |              0.103 |             553 |                         0.449 | True                |
| ('IN', 'Aggressive', 'Perfect foresight (upper bound)')              |              0.110 |             553 |                         0.494 | True                |
| ('IN', 'Aggressive', 'Half foresight (upper bound)')                 |              0.104 |             553 |                         0.457 | True                |
| ('IN', 'Aggressive', 'All Weather (Bridgewater-style)')              |              0.121 |             553 |                         0.566 | True                |
| ('IN', 'Aggressive', 'All Weather (Bridgewater-style), unlevered')   |              0.132 |             553 |                         0.640 | True                |
| ('IN', 'Aggressive', 'Buy-and-hold (frozen v2 S0)')                  |              0.106 |             553 |                         0.465 | True                |
