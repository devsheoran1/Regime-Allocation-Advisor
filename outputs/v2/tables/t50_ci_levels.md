Confidence-level robustness (D58, added after results). Same bootstrap draws as t34e/t36 (stationary block, mean block 12, 2,000 reps, same seeds); only the percentiles change: 90% = [5, 95] (primary, pre-registered D44), 95% = [2.5, 97.5], 99% = [0.5, 99.5]. Sanity gate: every recomputed 90% bound equals t34e/t36. H1 rows: Brier(first) - Brier(second), negative = first better; H2/H3 rows: Sharpe and CE (bp/yr, profile gamma) differences. 'H1 (info)' rows (VIX twin) are not counted in the summary.

**90% → 95%: 11 of 27 verdicts that exclude zero at 90% include zero at 95% (no verdict can flip the other way).**

**90% → 99%: 23 of 27 verdicts that exclude zero at 90% include zero at 99% (no verdict can flip the other way).**

Rows whose CI excludes zero at 90%, and the strictest level at which it still does:

| hypothesis           | region   | profile      | comparison              | metric          |   point | holds at   |
|:---------------------|:---------|:-------------|:------------------------|:----------------|--------:|:-----------|
| H1                   | EU       | -            | Brier GMM - Brier Human | Brier diff      |   0.068 | 99%        |
| H2                   | US       | Aggressive   | S3 - S1                 | CE diff (bp/yr) |  51.971 | 90% only   |
| H2                   | EU       | Conservative | S2 - S1                 | Sharpe diff     |  -0.115 | 90% only   |
| H2                   | EU       | Conservative | S2 - S1                 | CE diff (bp/yr) | -66.279 | 90% only   |
| H3 (S0 vs benchmark) | EU       | Conservative | S0 - 60/40              | Sharpe diff     |   0.089 | 90% only   |
| H3 (S0 vs benchmark) | EU       | Conservative | S0 - 60/40              | CE diff (bp/yr) | 128.440 | 90% only   |
| H2                   | EU       | Balanced     | S2 - S1                 | Sharpe diff     |  -0.112 | 99%        |
| H2                   | EU       | Balanced     | S2 - S1                 | CE diff (bp/yr) | -85.314 | 90% only   |
| H2                   | EU       | Growth       | S2 - S1                 | Sharpe diff     |  -0.084 | 99%        |
| H2                   | EU       | Growth       | S2 - S1                 | CE diff (bp/yr) | -81.565 | 90% only   |
| H2                   | EU       | Aggressive   | S2 - S1                 | Sharpe diff     |  -0.081 | 95%        |
| H2                   | EU       | Aggressive   | S3 - S1                 | Sharpe diff     |  -0.041 | 90% only   |
| H3                   | IN       | Conservative | S2 - S0                 | Sharpe diff     |  -0.051 | 95%        |
| H3                   | IN       | Conservative | S2 - S0                 | CE diff (bp/yr) | -24.341 | 95%        |
| H3 (S0 vs benchmark) | IN       | Conservative | S0 - 60/40              | CE diff (bp/yr) | 450.334 | 99%        |
| H3 (S0 vs benchmark) | IN       | Conservative | S0 - Diversified 60/20  | CE diff (bp/yr) | 386.683 | 95%        |
| H3                   | IN       | Balanced     | S2 - S0                 | Sharpe diff     |  -0.050 | 95%        |
| H3                   | IN       | Balanced     | S2 - S0                 | CE diff (bp/yr) | -36.203 | 95%        |
| H3 (S0 vs benchmark) | IN       | Balanced     | S0 - 60/40              | CE diff (bp/yr) | 164.530 | 90% only   |
| H2                   | IN       | Growth       | S2 - S1                 | Sharpe diff     |  -0.093 | 95%        |
| H2                   | IN       | Growth       | S2 - S1                 | CE diff (bp/yr) | -97.042 | 90% only   |
| H3                   | IN       | Growth       | S2 - S0                 | Sharpe diff     |  -0.052 | 95%        |
| H3                   | IN       | Growth       | S2 - S0                 | CE diff (bp/yr) | -52.543 | 95%        |
| H2                   | IN       | Aggressive   | S2 - S1                 | Sharpe diff     |  -0.089 | 95%        |
| H2                   | IN       | Aggressive   | S3 - S1                 | Sharpe diff     |  -0.041 | 90% only   |
| H3                   | IN       | Aggressive   | S2 - S0                 | Sharpe diff     |  -0.056 | 95%        |
| H3                   | IN       | Aggressive   | S2 - S0                 | CE diff (bp/yr) | -80.829 | 95%        |

Count of rows whose CI excludes zero, by hypothesis and region:

|                                |   excl. zero at 90% |   excl. zero at 95% |   excl. zero at 99% |   rows |
|:-------------------------------|--------------------:|--------------------:|--------------------:|-------:|
| ('H1', 'US')                   |                   0 |                   0 |                   0 |      1 |
| ('H1', 'EU')                   |                   1 |                   1 |                   1 |      1 |
| ('H1', 'IN')                   |                   0 |                   0 |                   0 |      1 |
| ('H2', 'US')                   |                   1 |                   0 |                   0 |     16 |
| ('H2', 'EU')                   |                   8 |                   3 |                   2 |     16 |
| ('H2', 'IN')                   |                   4 |                   2 |                   0 |     16 |
| ('H3', 'US')                   |                   0 |                   0 |                   0 |     16 |
| ('H3', 'EU')                   |                   0 |                   0 |                   0 |     16 |
| ('H3', 'IN')                   |                   8 |                   8 |                   0 |     16 |
| ('H3 (S0 vs benchmark)', 'US') |                   0 |                   0 |                   0 |     16 |
| ('H3 (S0 vs benchmark)', 'EU') |                   2 |                   0 |                   0 |     16 |
| ('H3 (S0 vs benchmark)', 'IN') |                   3 |                   2 |                   1 |     16 |

Full table:

|                                                                                             |   point |   90% low |   90% high | 90% verdict   |   95% low |   95% high | 95% verdict   |   99% low |   99% high | 99% verdict   |
|:--------------------------------------------------------------------------------------------|--------:|----------:|-----------:|:--------------|----------:|-----------:|:--------------|----------:|-----------:|:--------------|
| ('H1', 'US', '-', 'Brier GMM - Brier Human', 'Brier diff')                                  |   0.002 |    -0.033 |      0.039 | includes zero |    -0.038 |      0.045 | includes zero |    -0.050 |      0.060 | includes zero |
| ('H1 (info)', 'US', '-', 'Brier VIX twin - Brier Human', 'Brier diff')                      |  -0.023 |    -0.038 |     -0.009 | excludes zero |    -0.042 |     -0.006 | excludes zero |    -0.047 |     -0.002 | excludes zero |
| ('H1 (info)', 'US', '-', 'Brier VIX twin - Brier GMM', 'Brier diff')                        |  -0.025 |    -0.058 |      0.006 | includes zero |    -0.063 |      0.012 | includes zero |    -0.075 |      0.022 | includes zero |
| ('H1', 'EU', '-', 'Brier GMM - Brier Human', 'Brier diff')                                  |   0.068 |     0.038 |      0.097 | excludes zero |     0.032 |      0.103 | excludes zero |     0.024 |      0.116 | excludes zero |
| ('H1 (info)', 'EU', '-', 'Brier VIX twin - Brier Human', 'Brier diff')                      |  -0.007 |    -0.024 |      0.008 | includes zero |    -0.026 |      0.012 | includes zero |    -0.034 |      0.019 | includes zero |
| ('H1 (info)', 'EU', '-', 'Brier VIX twin - Brier GMM', 'Brier diff')                        |  -0.075 |    -0.100 |     -0.048 | excludes zero |    -0.105 |     -0.044 | excludes zero |    -0.114 |     -0.035 | excludes zero |
| ('H1', 'IN', '-', 'Brier GMM - Brier Human', 'Brier diff')                                  |   0.023 |    -0.001 |      0.062 | includes zero |    -0.006 |      0.069 | includes zero |    -0.015 |      0.082 | includes zero |
| ('H1 (info)', 'IN', '-', 'Brier VIX twin - Brier Human', 'Brier diff')                      |  -0.013 |    -0.029 |      0.003 | includes zero |    -0.032 |      0.006 | includes zero |    -0.039 |      0.016 | includes zero |
| ('H1 (info)', 'IN', '-', 'Brier VIX twin - Brier GMM', 'Brier diff')                        |  -0.036 |    -0.069 |     -0.017 | excludes zero |    -0.076 |     -0.013 | excludes zero |    -0.085 |     -0.004 | excludes zero |
| ('H2', 'US', 'Conservative', 'S2 - S1', 'Sharpe diff')                                      |   0.060 |    -0.035 |      0.189 | includes zero |    -0.060 |      0.211 | includes zero |    -0.101 |      0.246 | includes zero |
| ('H2', 'US', 'Conservative', 'S2 - S1', 'CE diff (bp/yr)')                                  |  38.672 |   -30.729 |    113.285 | includes zero |   -47.358 |    126.774 | includes zero |   -76.259 |    149.098 | includes zero |
| ('H2', 'US', 'Conservative', 'S3 - S1', 'Sharpe diff')                                      |   0.044 |    -0.013 |      0.118 | includes zero |    -0.022 |      0.130 | includes zero |    -0.038 |      0.148 | includes zero |
| ('H2', 'US', 'Conservative', 'S3 - S1', 'CE diff (bp/yr)')                                  |  28.478 |   -12.874 |     73.348 | includes zero |   -20.047 |     82.351 | includes zero |   -34.377 |     94.448 | includes zero |
| ('H3', 'US', 'Conservative', 'S1 - S0', 'Sharpe diff')                                      |  -0.078 |    -0.246 |      0.054 | includes zero |    -0.274 |      0.083 | includes zero |    -0.321 |      0.131 | includes zero |
| ('H3', 'US', 'Conservative', 'S1 - S0', 'CE diff (bp/yr)')                                  | -49.001 |  -164.279 |     61.943 | includes zero |  -182.501 |     86.783 | includes zero |  -208.934 |    127.069 | includes zero |
| ('H3', 'US', 'Conservative', 'S2 - S0', 'Sharpe diff')                                      |  -0.018 |    -0.082 |      0.040 | includes zero |    -0.095 |      0.051 | includes zero |    -0.116 |      0.069 | includes zero |
| ('H3', 'US', 'Conservative', 'S2 - S0', 'CE diff (bp/yr)')                                  | -10.328 |   -59.550 |     37.247 | includes zero |   -68.151 |     47.465 | includes zero |   -87.938 |     64.143 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Conservative', 'S0 - 60/40', 'Sharpe diff')                 |   0.001 |    -0.091 |      0.094 | includes zero |    -0.108 |      0.113 | includes zero |    -0.142 |      0.149 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Conservative', 'S0 - 60/40', 'CE diff (bp/yr)')             |  34.587 |   -92.109 |    163.780 | includes zero |  -116.950 |    190.616 | includes zero |  -157.808 |    232.628 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Conservative', 'S0 - Diversified 60/20', 'Sharpe diff')     |   0.011 |    -0.100 |      0.131 | includes zero |    -0.121 |      0.155 | includes zero |    -0.154 |      0.209 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Conservative', 'S0 - Diversified 60/20', 'CE diff (bp/yr)') |  66.110 |   -83.709 |    245.101 | includes zero |  -108.111 |    290.874 | includes zero |  -152.887 |    356.541 | includes zero |
| ('H2', 'US', 'Balanced', 'S2 - S1', 'Sharpe diff')                                          |   0.014 |    -0.047 |      0.091 | includes zero |    -0.060 |      0.104 | includes zero |    -0.087 |      0.123 | includes zero |
| ('H2', 'US', 'Balanced', 'S2 - S1', 'CE diff (bp/yr)')                                      |  19.887 |   -52.285 |     90.978 | includes zero |   -67.208 |    100.195 | includes zero |   -97.508 |    123.140 | includes zero |
| ('H2', 'US', 'Balanced', 'S3 - S1', 'Sharpe diff')                                          |   0.013 |    -0.021 |      0.056 | includes zero |    -0.027 |      0.065 | includes zero |    -0.038 |      0.076 | includes zero |
| ('H2', 'US', 'Balanced', 'S3 - S1', 'CE diff (bp/yr)')                                      |  17.353 |   -24.605 |     58.721 | includes zero |   -33.715 |     68.041 | includes zero |   -51.966 |     80.256 | includes zero |
| ('H3', 'US', 'Balanced', 'S1 - S0', 'Sharpe diff')                                          |  -0.028 |    -0.147 |      0.068 | includes zero |    -0.170 |      0.089 | includes zero |    -0.207 |      0.126 | includes zero |
| ('H3', 'US', 'Balanced', 'S1 - S0', 'CE diff (bp/yr)')                                      | -39.287 |  -166.700 |     90.487 | includes zero |  -189.307 |    121.018 | includes zero |  -222.286 |    168.370 | includes zero |
| ('H3', 'US', 'Balanced', 'S2 - S0', 'Sharpe diff')                                          |  -0.014 |    -0.080 |      0.045 | includes zero |    -0.095 |      0.056 | includes zero |    -0.117 |      0.077 | includes zero |
| ('H3', 'US', 'Balanced', 'S2 - S0', 'CE diff (bp/yr)')                                      | -19.400 |   -89.035 |     47.107 | includes zero |  -103.134 |     63.341 | includes zero |  -130.193 |     88.212 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Balanced', 'S0 - 60/40', 'Sharpe diff')                     |  -0.012 |    -0.083 |      0.054 | includes zero |    -0.096 |      0.066 | includes zero |    -0.124 |      0.084 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Balanced', 'S0 - 60/40', 'CE diff (bp/yr)')                 |  -6.052 |   -82.179 |     59.699 | includes zero |  -102.136 |     70.749 | includes zero |  -122.422 |     90.104 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Balanced', 'S0 - Diversified 60/20', 'Sharpe diff')         |  -0.001 |    -0.022 |      0.026 | includes zero |    -0.026 |      0.032 | includes zero |    -0.033 |      0.046 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Balanced', 'S0 - Diversified 60/20', 'CE diff (bp/yr)')     |  -1.446 |   -21.990 |     19.627 | includes zero |   -26.277 |     23.710 | includes zero |   -32.526 |     31.426 | includes zero |
| ('H2', 'US', 'Growth', 'S2 - S1', 'Sharpe diff')                                            |   0.002 |    -0.045 |      0.054 | includes zero |    -0.054 |      0.061 | includes zero |    -0.073 |      0.081 | includes zero |
| ('H2', 'US', 'Growth', 'S2 - S1', 'CE diff (bp/yr)')                                        |  17.090 |   -48.366 |     79.987 | includes zero |   -65.998 |     91.233 | includes zero |   -87.071 |    115.056 | includes zero |
| ('H2', 'US', 'Growth', 'S3 - S1', 'Sharpe diff')                                            |   0.002 |    -0.031 |      0.041 | includes zero |    -0.037 |      0.047 | includes zero |    -0.050 |      0.060 | includes zero |
| ('H2', 'US', 'Growth', 'S3 - S1', 'CE diff (bp/yr)')                                        |  14.335 |   -30.085 |     60.074 | includes zero |   -39.592 |     68.578 | includes zero |   -58.739 |     86.900 | includes zero |
| ('H3', 'US', 'Growth', 'S1 - S0', 'Sharpe diff')                                            |  -0.014 |    -0.126 |      0.069 | includes zero |    -0.145 |      0.091 | includes zero |    -0.174 |      0.118 | includes zero |
| ('H3', 'US', 'Growth', 'S1 - S0', 'CE diff (bp/yr)')                                        | -47.911 |  -195.409 |     98.271 | includes zero |  -229.879 |    132.682 | includes zero |  -272.006 |    182.909 | includes zero |
| ('H3', 'US', 'Growth', 'S2 - S0', 'Sharpe diff')                                            |  -0.013 |    -0.085 |      0.049 | includes zero |    -0.098 |      0.062 | includes zero |    -0.121 |      0.085 | includes zero |
| ('H3', 'US', 'Growth', 'S2 - S0', 'CE diff (bp/yr)')                                        | -30.821 |  -126.122 |     60.166 | includes zero |  -146.095 |     83.692 | includes zero |  -180.533 |    117.729 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Growth', 'S0 - 60/40', 'Sharpe diff')                       |  -0.037 |    -0.152 |      0.076 | includes zero |    -0.176 |      0.101 | includes zero |    -0.208 |      0.139 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Growth', 'S0 - 60/40', 'CE diff (bp/yr)')                   |  29.705 |  -187.334 |    204.829 | includes zero |  -229.626 |    236.458 | includes zero |  -306.871 |    283.863 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Growth', 'S0 - Diversified 60/20', 'Sharpe diff')           |  -0.026 |    -0.074 |      0.023 | includes zero |    -0.082 |      0.032 | includes zero |    -0.096 |      0.050 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Growth', 'S0 - Diversified 60/20', 'CE diff (bp/yr)')       |  20.854 |  -132.889 |    146.283 | includes zero |  -162.211 |    162.357 | includes zero |  -221.692 |    194.121 | includes zero |
| ('H2', 'US', 'Aggressive', 'S2 - S1', 'Sharpe diff')                                        |  -0.003 |    -0.050 |      0.053 | includes zero |    -0.060 |      0.064 | includes zero |    -0.072 |      0.086 | includes zero |
| ('H2', 'US', 'Aggressive', 'S2 - S1', 'CE diff (bp/yr)')                                    |  51.564 |   -33.112 |    130.526 | includes zero |   -47.944 |    144.036 | includes zero |   -75.601 |    172.722 | includes zero |
| ('H2', 'US', 'Aggressive', 'S3 - S1', 'Sharpe diff')                                        |   0.017 |    -0.014 |      0.057 | includes zero |    -0.019 |      0.064 | includes zero |    -0.028 |      0.075 | includes zero |
| ('H2', 'US', 'Aggressive', 'S3 - S1', 'CE diff (bp/yr)')                                    |  51.971 |     1.124 |    106.928 | excludes zero |    -8.575 |    117.718 | includes zero |   -26.491 |    135.908 | includes zero |
| ('H3', 'US', 'Aggressive', 'S1 - S0', 'Sharpe diff')                                        |  -0.005 |    -0.099 |      0.067 | includes zero |    -0.116 |      0.083 | includes zero |    -0.140 |      0.105 | includes zero |
| ('H3', 'US', 'Aggressive', 'S1 - S0', 'CE diff (bp/yr)')                                    | -95.914 |  -232.947 |     43.542 | includes zero |  -263.642 |     78.849 | includes zero |  -314.111 |    125.990 | includes zero |
| ('H3', 'US', 'Aggressive', 'S2 - S0', 'Sharpe diff')                                        |  -0.008 |    -0.063 |      0.042 | includes zero |    -0.072 |      0.052 | includes zero |    -0.089 |      0.072 | includes zero |
| ('H3', 'US', 'Aggressive', 'S2 - S0', 'CE diff (bp/yr)')                                    | -44.350 |  -128.232 |     31.590 | includes zero |  -141.617 |     45.605 | includes zero |  -168.944 |     73.819 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Aggressive', 'S0 - 60/40', 'Sharpe diff')                   |  -0.035 |    -0.153 |      0.076 | includes zero |    -0.175 |      0.104 | includes zero |    -0.210 |      0.140 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Aggressive', 'S0 - 60/40', 'CE diff (bp/yr)')               | 141.601 |   -81.943 |    327.789 | includes zero |  -126.481 |    365.241 | includes zero |  -210.908 |    411.629 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Aggressive', 'S0 - Diversified 60/20', 'Sharpe diff')       |  -0.025 |    -0.077 |      0.029 | includes zero |    -0.086 |      0.038 | includes zero |    -0.101 |      0.056 | includes zero |
| ('H3 (S0 vs benchmark)', 'US', 'Aggressive', 'S0 - Diversified 60/20', 'CE diff (bp/yr)')   | 119.291 |   -54.299 |    264.021 | includes zero |   -84.425 |    286.078 | includes zero |  -157.100 |    327.295 | includes zero |
| ('H2', 'EU', 'Conservative', 'S2 - S1', 'Sharpe diff')                                      |  -0.115 |    -0.210 |     -0.012 | excludes zero |    -0.226 |      0.005 | includes zero |    -0.261 |      0.035 | includes zero |
| ('H2', 'EU', 'Conservative', 'S2 - S1', 'CE diff (bp/yr)')                                  | -66.279 |  -142.337 |     -6.302 | excludes zero |  -157.325 |      2.797 | includes zero |  -181.799 |     15.693 | includes zero |
| ('H2', 'EU', 'Conservative', 'S3 - S1', 'Sharpe diff')                                      |  -0.039 |    -0.101 |      0.024 | includes zero |    -0.116 |      0.035 | includes zero |    -0.138 |      0.056 | includes zero |
| ('H2', 'EU', 'Conservative', 'S3 - S1', 'CE diff (bp/yr)')                                  | -21.910 |   -65.675 |     14.967 | includes zero |   -78.836 |     20.918 | includes zero |   -97.668 |     31.097 | includes zero |
| ('H3', 'EU', 'Conservative', 'S1 - S0', 'Sharpe diff')                                      |   0.097 |    -0.015 |      0.202 | includes zero |    -0.031 |      0.230 | includes zero |    -0.069 |      0.272 | includes zero |
| ('H3', 'EU', 'Conservative', 'S1 - S0', 'CE diff (bp/yr)')                                  |  58.796 |   -11.470 |    149.437 | includes zero |   -20.332 |    173.006 | includes zero |   -45.663 |    219.096 | includes zero |
| ('H3', 'EU', 'Conservative', 'S2 - S0', 'Sharpe diff')                                      |  -0.018 |    -0.065 |      0.023 | includes zero |    -0.073 |      0.031 | includes zero |    -0.087 |      0.040 | includes zero |
| ('H3', 'EU', 'Conservative', 'S2 - S0', 'CE diff (bp/yr)')                                  |  -7.483 |   -36.558 |     21.319 | includes zero |   -42.398 |     28.028 | includes zero |   -50.837 |     39.186 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Conservative', 'S0 - 60/40', 'Sharpe diff')                 |   0.089 |     0.009 |      0.191 | excludes zero |    -0.008 |      0.205 | includes zero |    -0.043 |      0.246 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Conservative', 'S0 - 60/40', 'CE diff (bp/yr)')             | 128.440 |     7.227 |    278.062 | excludes zero |   -17.700 |    306.413 | includes zero |   -48.609 |    352.931 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Conservative', 'S0 - Diversified 60/20', 'Sharpe diff')     |   0.026 |    -0.050 |      0.102 | includes zero |    -0.064 |      0.117 | includes zero |    -0.093 |      0.148 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Conservative', 'S0 - Diversified 60/20', 'CE diff (bp/yr)') |  88.867 |   -46.417 |    268.066 | includes zero |   -70.455 |    305.373 | includes zero |  -111.359 |    377.225 | includes zero |
| ('H2', 'EU', 'Balanced', 'S2 - S1', 'Sharpe diff')                                          |  -0.112 |    -0.176 |     -0.036 | excludes zero |    -0.189 |     -0.024 | excludes zero |    -0.216 |     -0.001 | excludes zero |
| ('H2', 'EU', 'Balanced', 'S2 - S1', 'CE diff (bp/yr)')                                      | -85.314 |  -182.191 |    -10.728 | excludes zero |  -202.264 |      0.111 | includes zero |  -238.220 |     18.186 | includes zero |
| ('H2', 'EU', 'Balanced', 'S3 - S1', 'Sharpe diff')                                          |  -0.043 |    -0.087 |      0.004 | includes zero |    -0.098 |      0.013 | includes zero |    -0.114 |      0.028 | includes zero |
| ('H2', 'EU', 'Balanced', 'S3 - S1', 'CE diff (bp/yr)')                                      | -28.699 |   -88.148 |     19.205 | includes zero |  -103.646 |     25.909 | includes zero |  -131.300 |     35.802 | includes zero |
| ('H3', 'EU', 'Balanced', 'S1 - S0', 'Sharpe diff')                                          |   0.091 |    -0.000 |      0.172 | includes zero |    -0.012 |      0.190 | includes zero |    -0.036 |      0.225 | includes zero |
| ('H3', 'EU', 'Balanced', 'S1 - S0', 'CE diff (bp/yr)')                                      |  70.166 |   -26.931 |    196.439 | includes zero |   -38.482 |    224.143 | includes zero |   -62.554 |    285.064 | includes zero |
| ('H3', 'EU', 'Balanced', 'S2 - S0', 'Sharpe diff')                                          |  -0.020 |    -0.068 |      0.021 | includes zero |    -0.077 |      0.030 | includes zero |    -0.091 |      0.041 | includes zero |
| ('H3', 'EU', 'Balanced', 'S2 - S0', 'CE diff (bp/yr)')                                      | -15.149 |   -58.340 |     29.508 | includes zero |   -66.734 |     38.913 | includes zero |   -78.422 |     57.154 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Balanced', 'S0 - 60/40', 'Sharpe diff')                     |   0.062 |    -0.003 |      0.148 | includes zero |    -0.013 |      0.163 | includes zero |    -0.037 |      0.190 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Balanced', 'S0 - 60/40', 'CE diff (bp/yr)')                 |  51.459 |   -12.368 |    124.106 | includes zero |   -23.821 |    136.805 | includes zero |   -53.126 |    158.362 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Balanced', 'S0 - Diversified 60/20', 'Sharpe diff')         |  -0.001 |    -0.007 |      0.009 | includes zero |    -0.008 |      0.011 | includes zero |    -0.010 |      0.014 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Balanced', 'S0 - Diversified 60/20', 'CE diff (bp/yr)')     |  -0.798 |    -5.999 |      6.779 | includes zero |    -7.021 |      7.875 | includes zero |    -9.571 |     10.099 | includes zero |
| ('H2', 'EU', 'Growth', 'S2 - S1', 'Sharpe diff')                                            |  -0.084 |    -0.132 |     -0.030 | excludes zero |    -0.143 |     -0.022 | excludes zero |    -0.160 |     -0.005 | excludes zero |
| ('H2', 'EU', 'Growth', 'S2 - S1', 'CE diff (bp/yr)')                                        | -81.565 |  -180.647 |     -3.593 | excludes zero |  -202.102 |      7.261 | includes zero |  -237.283 |     30.607 | includes zero |
| ('H2', 'EU', 'Growth', 'S3 - S1', 'Sharpe diff')                                            |  -0.030 |    -0.067 |      0.009 | includes zero |    -0.076 |      0.017 | includes zero |    -0.090 |      0.029 | includes zero |
| ('H2', 'EU', 'Growth', 'S3 - S1', 'CE diff (bp/yr)')                                        | -24.102 |   -91.423 |     30.274 | includes zero |  -104.488 |     37.348 | includes zero |  -139.139 |     52.699 | includes zero |
| ('H3', 'EU', 'Growth', 'S1 - S0', 'Sharpe diff')                                            |   0.064 |    -0.016 |      0.133 | includes zero |    -0.026 |      0.147 | includes zero |    -0.054 |      0.178 | includes zero |
| ('H3', 'EU', 'Growth', 'S1 - S0', 'CE diff (bp/yr)')                                        |  58.448 |   -52.569 |    204.458 | includes zero |   -67.692 |    235.689 | includes zero |   -99.391 |    303.425 | includes zero |
| ('H3', 'EU', 'Growth', 'S2 - S0', 'Sharpe diff')                                            |  -0.021 |    -0.069 |      0.021 | includes zero |    -0.078 |      0.030 | includes zero |    -0.092 |      0.042 | includes zero |
| ('H3', 'EU', 'Growth', 'S2 - S0', 'CE diff (bp/yr)')                                        | -23.117 |   -80.838 |     37.002 | includes zero |   -90.546 |     49.732 | includes zero |  -110.054 |     75.522 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Growth', 'S0 - 60/40', 'Sharpe diff')                       |   0.042 |    -0.043 |      0.152 | includes zero |    -0.058 |      0.180 | includes zero |    -0.088 |      0.220 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Growth', 'S0 - 60/40', 'CE diff (bp/yr)')                   |  52.344 |  -144.968 |    226.935 | includes zero |  -182.346 |    249.813 | includes zero |  -275.419 |    296.454 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Growth', 'S0 - Diversified 60/20', 'Sharpe diff')           |  -0.022 |    -0.062 |      0.024 | includes zero |    -0.067 |      0.032 | includes zero |    -0.084 |      0.048 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Growth', 'S0 - Diversified 60/20', 'CE diff (bp/yr)')       |  -6.256 |  -162.173 |    115.849 | includes zero |  -198.562 |    136.329 | includes zero |  -263.894 |    170.321 | includes zero |
| ('H2', 'EU', 'Aggressive', 'S2 - S1', 'Sharpe diff')                                        |  -0.081 |    -0.132 |     -0.021 | excludes zero |    -0.143 |     -0.014 | excludes zero |    -0.161 |      0.007 | includes zero |
| ('H2', 'EU', 'Aggressive', 'S2 - S1', 'CE diff (bp/yr)')                                    | -52.397 |  -165.561 |     36.865 | includes zero |  -188.915 |     48.340 | includes zero |  -229.929 |     71.325 | includes zero |
| ('H2', 'EU', 'Aggressive', 'S3 - S1', 'Sharpe diff')                                        |  -0.041 |    -0.079 |     -0.001 | excludes zero |    -0.087 |      0.004 | includes zero |    -0.104 |      0.014 | includes zero |
| ('H2', 'EU', 'Aggressive', 'S3 - S1', 'CE diff (bp/yr)')                                    | -19.961 |   -92.564 |     36.355 | includes zero |  -108.552 |     43.481 | includes zero |  -138.926 |     54.213 | includes zero |
| ('H3', 'EU', 'Aggressive', 'S1 - S0', 'Sharpe diff')                                        |   0.074 |    -0.005 |      0.142 | includes zero |    -0.013 |      0.155 | includes zero |    -0.028 |      0.177 | includes zero |
| ('H3', 'EU', 'Aggressive', 'S1 - S0', 'CE diff (bp/yr)')                                    |  34.265 |   -79.634 |    181.519 | includes zero |   -92.732 |    215.033 | includes zero |  -121.045 |    280.411 | includes zero |
| ('H3', 'EU', 'Aggressive', 'S2 - S0', 'Sharpe diff')                                        |  -0.007 |    -0.046 |      0.024 | includes zero |    -0.051 |      0.031 | includes zero |    -0.060 |      0.041 | includes zero |
| ('H3', 'EU', 'Aggressive', 'S2 - S0', 'CE diff (bp/yr)')                                    | -18.133 |   -66.005 |     26.587 | includes zero |   -72.942 |     37.420 | includes zero |   -86.045 |     55.342 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Aggressive', 'S0 - 60/40', 'Sharpe diff')                   |   0.044 |    -0.041 |      0.151 | includes zero |    -0.052 |      0.175 | includes zero |    -0.080 |      0.217 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Aggressive', 'S0 - 60/40', 'CE diff (bp/yr)')               | 134.796 |   -80.244 |    317.883 | includes zero |  -122.791 |    344.882 | includes zero |  -230.377 |    391.795 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Aggressive', 'S0 - Diversified 60/20', 'Sharpe diff')       |  -0.019 |    -0.064 |      0.025 | includes zero |    -0.071 |      0.034 | includes zero |    -0.092 |      0.051 | includes zero |
| ('H3 (S0 vs benchmark)', 'EU', 'Aggressive', 'S0 - Diversified 60/20', 'CE diff (bp/yr)')   |  69.854 |  -110.435 |    204.190 | includes zero |  -145.837 |    229.926 | includes zero |  -217.785 |    276.578 | includes zero |
| ('H2', 'IN', 'Conservative', 'S2 - S1', 'Sharpe diff')                                      |  -0.107 |    -0.220 |      0.022 | includes zero |    -0.244 |      0.048 | includes zero |    -0.283 |      0.093 | includes zero |
| ('H2', 'IN', 'Conservative', 'S2 - S1', 'CE diff (bp/yr)')                                  | -62.194 |  -149.543 |      7.079 | includes zero |  -168.240 |     20.654 | includes zero |  -200.830 |     42.758 | includes zero |
| ('H2', 'IN', 'Conservative', 'S3 - S1', 'Sharpe diff')                                      |  -0.034 |    -0.099 |      0.036 | includes zero |    -0.111 |      0.047 | includes zero |    -0.137 |      0.069 | includes zero |
| ('H2', 'IN', 'Conservative', 'S3 - S1', 'CE diff (bp/yr)')                                  | -19.071 |   -60.623 |     15.616 | includes zero |   -69.713 |     20.756 | includes zero |   -87.315 |     32.430 | includes zero |
| ('H3', 'IN', 'Conservative', 'S1 - S0', 'Sharpe diff')                                      |   0.056 |    -0.074 |      0.167 | includes zero |    -0.100 |      0.194 | includes zero |    -0.157 |      0.228 | includes zero |
| ('H3', 'IN', 'Conservative', 'S1 - S0', 'CE diff (bp/yr)')                                  |  37.853 |   -33.625 |    120.536 | includes zero |   -46.808 |    134.385 | includes zero |   -71.516 |    173.869 | includes zero |
| ('H3', 'IN', 'Conservative', 'S2 - S0', 'Sharpe diff')                                      |  -0.051 |    -0.092 |     -0.010 | excludes zero |    -0.100 |     -0.004 | excludes zero |    -0.116 |      0.001 | includes zero |
| ('H3', 'IN', 'Conservative', 'S2 - S0', 'CE diff (bp/yr)')                                  | -24.341 |   -47.868 |     -4.251 | excludes zero |   -53.154 |     -1.420 | excludes zero |   -64.409 |      0.790 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Conservative', 'S0 - 60/40', 'Sharpe diff')                 |   0.067 |    -0.042 |      0.183 | includes zero |    -0.064 |      0.205 | includes zero |    -0.115 |      0.250 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Conservative', 'S0 - 60/40', 'CE diff (bp/yr)')             | 450.334 |   142.969 |    858.504 | excludes zero |    94.698 |    921.122 | excludes zero |    19.436 |   1070.904 | excludes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Conservative', 'S0 - Diversified 60/20', 'Sharpe diff')     |   0.027 |    -0.056 |      0.111 | includes zero |    -0.075 |      0.126 | includes zero |    -0.116 |      0.162 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Conservative', 'S0 - Diversified 60/20', 'CE diff (bp/yr)') | 386.683 |    75.627 |    799.935 | excludes zero |    32.939 |    899.561 | excludes zero |   -46.428 |   1050.694 | includes zero |
| ('H2', 'IN', 'Balanced', 'S2 - S1', 'Sharpe diff')                                          |  -0.104 |    -0.193 |      0.002 | includes zero |    -0.209 |      0.022 | includes zero |    -0.240 |      0.062 | includes zero |
| ('H2', 'IN', 'Balanced', 'S2 - S1', 'CE diff (bp/yr)')                                      | -86.309 |  -207.323 |      5.120 | includes zero |  -231.033 |     22.704 | includes zero |  -272.964 |     46.843 | includes zero |
| ('H2', 'IN', 'Balanced', 'S3 - S1', 'Sharpe diff')                                          |  -0.030 |    -0.085 |      0.028 | includes zero |    -0.093 |      0.038 | includes zero |    -0.113 |      0.054 | includes zero |
| ('H2', 'IN', 'Balanced', 'S3 - S1', 'CE diff (bp/yr)')                                      | -22.833 |   -84.087 |     22.394 | includes zero |   -97.355 |     29.973 | includes zero |  -121.538 |     45.880 | includes zero |
| ('H3', 'IN', 'Balanced', 'S1 - S0', 'Sharpe diff')                                          |   0.055 |    -0.048 |      0.144 | includes zero |    -0.070 |      0.163 | includes zero |    -0.116 |      0.193 | includes zero |
| ('H3', 'IN', 'Balanced', 'S1 - S0', 'CE diff (bp/yr)')                                      |  50.106 |   -42.662 |    162.494 | includes zero |   -58.313 |    188.463 | includes zero |   -92.545 |    239.114 | includes zero |
| ('H3', 'IN', 'Balanced', 'S2 - S0', 'Sharpe diff')                                          |  -0.050 |    -0.087 |     -0.011 | excludes zero |    -0.094 |     -0.004 | excludes zero |    -0.110 |      0.000 | includes zero |
| ('H3', 'IN', 'Balanced', 'S2 - S0', 'CE diff (bp/yr)')                                      | -36.203 |   -69.474 |     -7.429 | excludes zero |   -76.659 |     -2.441 | excludes zero |   -93.458 |      0.002 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Balanced', 'S0 - 60/40', 'Sharpe diff')                     |   0.041 |    -0.042 |      0.135 | includes zero |    -0.062 |      0.151 | includes zero |    -0.087 |      0.197 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Balanced', 'S0 - 60/40', 'CE diff (bp/yr)')                 | 164.530 |     5.454 |    360.309 | excludes zero |   -20.049 |    399.589 | includes zero |   -63.721 |    468.563 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Balanced', 'S0 - Diversified 60/20', 'Sharpe diff')         |   0.002 |    -0.038 |      0.047 | includes zero |    -0.045 |      0.059 | includes zero |    -0.056 |      0.071 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Balanced', 'S0 - Diversified 60/20', 'CE diff (bp/yr)')     | 108.537 |   -33.419 |    306.630 | includes zero |   -61.313 |    348.792 | includes zero |  -103.609 |    414.984 | includes zero |
| ('H2', 'IN', 'Growth', 'S2 - S1', 'Sharpe diff')                                            |  -0.093 |    -0.152 |     -0.014 | excludes zero |    -0.163 |     -0.001 | excludes zero |    -0.192 |      0.034 | includes zero |
| ('H2', 'IN', 'Growth', 'S2 - S1', 'CE diff (bp/yr)')                                        | -97.042 |  -219.277 |     -3.774 | excludes zero |  -248.132 |     11.793 | includes zero |  -289.946 |     33.461 | includes zero |
| ('H2', 'IN', 'Growth', 'S3 - S1', 'Sharpe diff')                                            |  -0.034 |    -0.069 |      0.009 | includes zero |    -0.075 |      0.015 | includes zero |    -0.092 |      0.028 | includes zero |
| ('H2', 'IN', 'Growth', 'S3 - S1', 'CE diff (bp/yr)')                                        | -31.682 |   -97.914 |     15.363 | includes zero |  -109.496 |     23.190 | includes zero |  -133.429 |     38.006 | includes zero |
| ('H3', 'IN', 'Growth', 'S1 - S0', 'Sharpe diff')                                            |   0.041 |    -0.033 |      0.102 | includes zero |    -0.046 |      0.115 | includes zero |    -0.074 |      0.140 | includes zero |
| ('H3', 'IN', 'Growth', 'S1 - S0', 'CE diff (bp/yr)')                                        |  44.498 |   -47.971 |    157.974 | includes zero |   -66.192 |    179.422 | includes zero |   -97.448 |    235.926 | includes zero |
| ('H3', 'IN', 'Growth', 'S2 - S0', 'Sharpe diff')                                            |  -0.052 |    -0.092 |     -0.010 | excludes zero |    -0.100 |     -0.002 | excludes zero |    -0.115 |      0.003 | includes zero |
| ('H3', 'IN', 'Growth', 'S2 - S0', 'CE diff (bp/yr)')                                        | -52.543 |  -100.241 |     -8.998 | excludes zero |  -112.572 |     -2.600 | excludes zero |  -139.105 |      2.997 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Growth', 'S0 - 60/40', 'Sharpe diff')                       |   0.040 |    -0.035 |      0.119 | includes zero |    -0.052 |      0.133 | includes zero |    -0.080 |      0.166 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Growth', 'S0 - 60/40', 'CE diff (bp/yr)')                   |  67.242 |   -23.948 |    159.780 | includes zero |   -39.908 |    176.506 | includes zero |   -80.072 |    215.712 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Growth', 'S0 - Diversified 60/20', 'Sharpe diff')           |   0.001 |    -0.019 |      0.022 | includes zero |    -0.022 |      0.026 | includes zero |    -0.029 |      0.035 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Growth', 'S0 - Diversified 60/20', 'CE diff (bp/yr)')       |  15.079 |   -25.683 |     73.993 | includes zero |   -33.512 |     83.039 | includes zero |   -48.023 |    101.658 | includes zero |
| ('H2', 'IN', 'Aggressive', 'S2 - S1', 'Sharpe diff')                                        |  -0.089 |    -0.144 |     -0.019 | excludes zero |    -0.155 |     -0.006 | excludes zero |    -0.176 |      0.024 | includes zero |
| ('H2', 'IN', 'Aggressive', 'S2 - S1', 'CE diff (bp/yr)')                                    | -87.592 |  -228.642 |     15.272 | includes zero |  -251.888 |     34.100 | includes zero |  -300.913 |     64.184 | includes zero |
| ('H2', 'IN', 'Aggressive', 'S3 - S1', 'Sharpe diff')                                        |  -0.041 |    -0.075 |     -0.002 | excludes zero |    -0.082 |      0.006 | includes zero |    -0.095 |      0.018 | includes zero |
| ('H2', 'IN', 'Aggressive', 'S3 - S1', 'CE diff (bp/yr)')                                    | -32.123 |  -105.641 |     20.937 | includes zero |  -118.680 |     32.096 | includes zero |  -150.313 |     51.855 | includes zero |
| ('H3', 'IN', 'Aggressive', 'S1 - S0', 'Sharpe diff')                                        |   0.034 |    -0.030 |      0.092 | includes zero |    -0.041 |      0.103 | includes zero |    -0.066 |      0.123 | includes zero |
| ('H3', 'IN', 'Aggressive', 'S1 - S0', 'CE diff (bp/yr)')                                    |   6.764 |  -106.693 |    139.337 | includes zero |  -128.404 |    167.044 | includes zero |  -171.722 |    217.894 | includes zero |
| ('H3', 'IN', 'Aggressive', 'S2 - S0', 'Sharpe diff')                                        |  -0.056 |    -0.099 |     -0.010 | excludes zero |    -0.109 |     -0.002 | excludes zero |    -0.125 |      0.004 | includes zero |
| ('H3', 'IN', 'Aggressive', 'S2 - S0', 'CE diff (bp/yr)')                                    | -80.829 |  -157.132 |    -12.491 | excludes zero |  -174.528 |     -2.656 | excludes zero |  -211.332 |      4.809 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Aggressive', 'S0 - 60/40', 'Sharpe diff')                   |   0.033 |    -0.043 |      0.108 | includes zero |    -0.059 |      0.120 | includes zero |    -0.081 |      0.150 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Aggressive', 'S0 - 60/40', 'CE diff (bp/yr)')               |  54.522 |   -78.169 |    156.681 | includes zero |  -103.557 |    174.291 | includes zero |  -135.113 |    209.257 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Aggressive', 'S0 - Diversified 60/20', 'Sharpe diff')       |  -0.007 |    -0.027 |      0.015 | includes zero |    -0.030 |      0.021 | includes zero |    -0.037 |      0.030 | includes zero |
| ('H3 (S0 vs benchmark)', 'IN', 'Aggressive', 'S0 - Diversified 60/20', 'CE diff (bp/yr)')   |   6.188 |   -62.881 |     59.567 | includes zero |   -80.341 |     74.365 | includes zero |  -110.343 |     94.846 | includes zero |
