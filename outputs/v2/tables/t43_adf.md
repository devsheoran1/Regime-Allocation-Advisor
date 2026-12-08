ADF (constant, AIC lag) on every v2 model input sampled at the out-of-sample decision dates.

|                                            |   months |   ADF stat (level) |   p-value (level) |   ADF stat (first difference) |   p-value (first difference) | stationary at 5% (level)   |
|:-------------------------------------------|---------:|-------------------:|------------------:|------------------------------:|-----------------------------:|:---------------------------|
| ('US', 'GMM input', 'eq_ret_21')           |      251 |             -8.702 |             0.000 |                        -6.905 |                        0.000 | True                       |
| ('US', 'GMM input', 'eq_logvol_21')        |      251 |             -5.875 |             0.000 |                        -9.896 |                        0.000 | True                       |
| ('US', 'GMM input', 'log_vix')             |      251 |             -4.692 |             0.000 |                        -8.905 |                        0.000 | True                       |
| ('US', 'GMM input', 'term')                |      251 |             -1.774 |             0.393 |                        -8.459 |                        0.000 | False                      |
| ('US', 'GMM input', 'credit_63')           |      251 |             -4.094 |             0.001 |                        -7.835 |                        0.000 | True                       |
| ('US', 'regime', 'P_turb')                 |      251 |             -5.837 |             0.000 |                       -10.741 |                        0.000 | True                       |
| ('US', 'macro axis', 'growth_score')       |      251 |             -4.189 |             0.001 |                       -10.560 |                        0.000 | True                       |
| ('US', 'macro axis', 'inflation_score')    |      251 |             -3.511 |             0.008 |                        -7.149 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'mom_1m')        |      251 |             -8.702 |             0.000 |                        -6.905 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'mom_3m')        |      251 |             -4.191 |             0.001 |                        -7.058 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'mom_12m')       |      251 |             -4.199 |             0.001 |                        -6.917 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'mom_12_1x')     |      251 |             -4.203 |             0.001 |                        -7.159 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'sma10_gap')     |      251 |             -5.064 |             0.000 |                        -7.134 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'ma50_200')      |      251 |             -4.442 |             0.000 |                        -8.248 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'dist_52wh')     |      251 |             -3.622 |             0.005 |                       -12.364 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'rsi14')         |      251 |            -13.554 |             0.000 |                       -11.248 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'macd')          |      251 |             -7.361 |             0.000 |                       -10.466 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'bb_pctb')       |      251 |            -17.378 |             0.000 |                        -7.201 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'rv_13w')        |      251 |             -3.134 |             0.024 |                        -6.984 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'volvol')        |      251 |             -4.088 |             0.001 |                        -7.874 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'p_turb')        |      251 |             -5.837 |             0.000 |                       -10.741 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'log_vix')       |      251 |             -4.692 |             0.000 |                        -8.905 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'baa10y')        |      251 |             -2.876 |             0.048 |                       -12.657 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 't10y2y')        |      251 |             -1.723 |             0.419 |                        -8.210 |                        0.000 | False                      |
| ('US', 'AI feature (EQ)', 't10y3m')        |      251 |             -1.894 |             0.335 |                        -8.024 |                        0.000 | False                      |
| ('US', 'AI feature (EQ)', 'nfci')          |      183 |             -2.864 |             0.050 |                        -6.153 |                        0.000 | True                       |
| ('US', 'AI feature (EQ)', 'sahm')          |      251 |             -3.513 |             0.008 |                        -6.518 |                        0.000 | True                       |
| ('US', 'AI feature (DUR)', 'mom_1m')       |      251 |            -15.236 |             0.000 |                        -9.600 |                        0.000 | True                       |
| ('US', 'AI feature (DUR)', 'mom_3m')       |      251 |             -5.418 |             0.000 |                        -7.354 |                        0.000 | True                       |
| ('US', 'AI feature (DUR)', 'mom_12m')      |      251 |             -2.905 |             0.045 |                        -7.921 |                        0.000 | True                       |
| ('US', 'AI feature (DUR)', 'mom_12_1x')    |      251 |             -2.070 |             0.257 |                        -8.550 |                        0.000 | False                      |
| ('US', 'AI feature (DUR)', 'sma10_gap')    |      251 |             -5.618 |             0.000 |                        -7.734 |                        0.000 | True                       |
| ('US', 'AI feature (DUR)', 'ma50_200')     |      251 |             -6.006 |             0.000 |                        -7.784 |                        0.000 | True                       |
| ('US', 'AI feature (DUR)', 'dist_52wh')    |      251 |             -4.020 |             0.001 |                        -7.559 |                        0.000 | True                       |
| ('US', 'AI feature (DUR)', 'rsi14')        |      251 |            -14.152 |             0.000 |                        -9.428 |                        0.000 | True                       |
| ('US', 'AI feature (DUR)', 'macd')         |      251 |             -5.702 |             0.000 |                        -7.444 |                        0.000 | True                       |
| ('US', 'AI feature (DUR)', 'bb_pctb')      |      251 |            -18.648 |             0.000 |                        -9.016 |                        0.000 | True                       |
| ('US', 'AI feature (DUR)', 'rv_13w')       |      251 |             -3.943 |             0.002 |                        -9.487 |                        0.000 | True                       |
| ('US', 'AI feature (DUR)', 'volvol')       |      251 |             -3.767 |             0.003 |                        -8.087 |                        0.000 | True                       |
| ('US', 'AI feature (COMM)', 'mom_1m')      |      251 |             -9.309 |             0.000 |                        -8.082 |                        0.000 | True                       |
| ('US', 'AI feature (COMM)', 'mom_3m')      |      251 |             -6.049 |             0.000 |                        -7.974 |                        0.000 | True                       |
| ('US', 'AI feature (COMM)', 'mom_12m')     |      251 |             -3.315 |             0.014 |                        -7.575 |                        0.000 | True                       |
| ('US', 'AI feature (COMM)', 'mom_12_1x')   |      251 |             -2.768 |             0.063 |                        -8.063 |                        0.000 | False                      |
| ('US', 'AI feature (COMM)', 'sma10_gap')   |      251 |             -5.932 |             0.000 |                        -8.228 |                        0.000 | True                       |
| ('US', 'AI feature (COMM)', 'ma50_200')    |      251 |             -6.325 |             0.000 |                        -8.204 |                        0.000 | True                       |
| ('US', 'AI feature (COMM)', 'dist_52wh')   |      251 |             -4.708 |             0.000 |                        -9.607 |                        0.000 | True                       |
| ('US', 'AI feature (COMM)', 'rsi14')       |      251 |            -12.621 |             0.000 |                        -7.487 |                        0.000 | True                       |
| ('US', 'AI feature (COMM)', 'macd')        |      251 |            -20.291 |             0.000 |                        -8.212 |                        0.000 | True                       |
| ('US', 'AI feature (COMM)', 'bb_pctb')     |      251 |            -16.199 |             0.000 |                       -10.932 |                        0.000 | True                       |
| ('US', 'AI feature (COMM)', 'rv_13w')      |      251 |             -3.484 |             0.008 |                        -7.262 |                        0.000 | True                       |
| ('US', 'AI feature (COMM)', 'volvol')      |      251 |             -3.671 |             0.005 |                        -8.218 |                        0.000 | True                       |
| ('US', 'AI feature (GOLD)', 'mom_1m')      |      251 |            -16.788 |             0.000 |                        -9.219 |                        0.000 | True                       |
| ('US', 'AI feature (GOLD)', 'mom_3m')      |      251 |             -3.449 |             0.009 |                        -6.532 |                        0.000 | True                       |
| ('US', 'AI feature (GOLD)', 'mom_12m')     |      251 |             -2.270 |             0.182 |                        -6.035 |                        0.000 | False                      |
| ('US', 'AI feature (GOLD)', 'mom_12_1x')   |      251 |             -2.288 |             0.176 |                        -6.970 |                        0.000 | False                      |
| ('US', 'AI feature (GOLD)', 'sma10_gap')   |      251 |             -4.954 |             0.000 |                        -8.443 |                        0.000 | True                       |
| ('US', 'AI feature (GOLD)', 'ma50_200')    |      251 |             -3.092 |             0.027 |                        -9.253 |                        0.000 | True                       |
| ('US', 'AI feature (GOLD)', 'dist_52wh')   |      251 |             -4.693 |             0.000 |                       -18.394 |                        0.000 | True                       |
| ('US', 'AI feature (GOLD)', 'rsi14')       |      251 |            -12.983 |             0.000 |                        -8.894 |                        0.000 | True                       |
| ('US', 'AI feature (GOLD)', 'macd')        |      251 |            -13.924 |             0.000 |                        -7.940 |                        0.000 | True                       |
| ('US', 'AI feature (GOLD)', 'bb_pctb')     |      251 |            -15.756 |             0.000 |                        -5.955 |                        0.000 | True                       |
| ('US', 'AI feature (GOLD)', 'rv_13w')      |      251 |             -3.624 |             0.005 |                        -8.495 |                        0.000 | True                       |
| ('US', 'AI feature (GOLD)', 'volvol')      |      251 |             -3.821 |             0.003 |                        -8.655 |                        0.000 | True                       |
| ('US', 'AI feature (ALT)', 'mom_1m')       |      251 |             -8.421 |             0.000 |                        -7.014 |                        0.000 | True                       |
| ('US', 'AI feature (ALT)', 'mom_3m')       |      251 |             -4.484 |             0.000 |                        -7.201 |                        0.000 | True                       |
| ('US', 'AI feature (ALT)', 'mom_12m')      |      251 |             -3.224 |             0.019 |                        -7.710 |                        0.000 | True                       |
| ('US', 'AI feature (ALT)', 'mom_12_1x')    |      251 |             -4.249 |             0.001 |                        -4.604 |                        0.000 | True                       |
| ('US', 'AI feature (ALT)', 'sma10_gap')    |      251 |             -5.721 |             0.000 |                        -7.304 |                        0.000 | True                       |
| ('US', 'AI feature (ALT)', 'ma50_200')     |      251 |             -5.866 |             0.000 |                        -7.698 |                        0.000 | True                       |
| ('US', 'AI feature (ALT)', 'dist_52wh')    |      251 |             -4.568 |             0.000 |                        -6.965 |                        0.000 | True                       |
| ('US', 'AI feature (ALT)', 'rsi14')        |      251 |             -4.889 |             0.000 |                        -7.433 |                        0.000 | True                       |
| ('US', 'AI feature (ALT)', 'macd')         |      251 |            -14.650 |             0.000 |                        -7.690 |                        0.000 | True                       |
| ('US', 'AI feature (ALT)', 'bb_pctb')      |      251 |            -17.006 |             0.000 |                        -7.509 |                        0.000 | True                       |
| ('US', 'AI feature (ALT)', 'rv_13w')       |      251 |             -3.714 |             0.004 |                        -7.103 |                        0.000 | True                       |
| ('US', 'AI feature (ALT)', 'volvol')       |      251 |             -3.789 |             0.003 |                        -7.166 |                        0.000 | True                       |
| ('US', 'vol model (log EWMA vol)', 'BD_L') |      251 |             -7.785 |             0.000 |                        -9.550 |                        0.000 | True                       |
| ('US', 'vol model (log EWMA vol)', 'BD_M') |      251 |             -4.084 |             0.001 |                       -11.121 |                        0.000 | True                       |
| ('US', 'vol model (log EWMA vol)', 'BD_S') |      251 |             -2.786 |             0.060 |                       -12.437 |                        0.000 | False                      |
| ('US', 'vol model (log EWMA vol)', 'EQ')   |      251 |             -6.234 |             0.000 |                        -9.005 |                        0.000 | True                       |
| ('US', 'vol model (log EWMA vol)', 'ALT')  |      251 |             -5.800 |             0.000 |                        -8.396 |                        0.000 | True                       |
| ('US', 'vol model (log EWMA vol)', 'COMM') |      251 |             -4.521 |             0.000 |                        -9.745 |                        0.000 | True                       |
| ('US', 'vol model (log EWMA vol)', 'GOLD') |      251 |             -3.614 |             0.006 |                       -11.806 |                        0.000 | True                       |
| ('EU', 'GMM input', 'eq_ret_21')           |      224 |             -8.429 |             0.000 |                       -10.099 |                        0.000 | True                       |
| ('EU', 'GMM input', 'eq_logvol_21')        |      224 |             -3.788 |             0.003 |                       -11.208 |                        0.000 | True                       |
| ('EU', 'regime', 'P_turb')                 |      231 |             -3.611 |             0.006 |                       -11.832 |                        0.000 | True                       |
| ('EU', 'macro axis', 'growth_score')       |      251 |             -3.111 |             0.026 |                       -11.370 |                        0.000 | True                       |
| ('EU', 'macro axis', 'inflation_score')    |      251 |             -3.032 |             0.032 |                        -5.224 |                        0.000 | True                       |
| ('EU', 'AI feature (EQ)', 'mom_1m')        |      251 |            -14.933 |             0.000 |                        -9.475 |                        0.000 | True                       |
| ('EU', 'AI feature (EQ)', 'mom_3m')        |      251 |             -5.111 |             0.000 |                       -10.392 |                        0.000 | True                       |
| ('EU', 'AI feature (EQ)', 'mom_12m')       |      251 |             -4.247 |             0.001 |                        -7.422 |                        0.000 | True                       |
| ('EU', 'AI feature (EQ)', 'mom_12_1x')     |      251 |             -4.211 |             0.001 |                        -7.330 |                        0.000 | True                       |
| ('EU', 'AI feature (EQ)', 'sma10_gap')     |      251 |             -5.189 |             0.000 |                       -15.592 |                        0.000 | True                       |
| ('EU', 'AI feature (EQ)', 'ma50_200')      |      251 |             -5.877 |             0.000 |                        -8.006 |                        0.000 | True                       |
| ('EU', 'AI feature (EQ)', 'dist_52wh')     |      251 |             -3.419 |             0.010 |                       -16.409 |                        0.000 | True                       |
| ('EU', 'AI feature (EQ)', 'rsi14')         |      251 |            -13.732 |             0.000 |                       -10.888 |                        0.000 | True                       |
| ('EU', 'AI feature (EQ)', 'macd')          |      251 |             -7.449 |             0.000 |                       -10.479 |                        0.000 | True                       |
| ('EU', 'AI feature (EQ)', 'bb_pctb')       |      251 |             -6.947 |             0.000 |                        -7.922 |                        0.000 | True                       |
| ('EU', 'AI feature (EQ)', 'rv_13w')        |      251 |             -3.284 |             0.016 |                        -6.577 |                        0.000 | True                       |
| ('EU', 'AI feature (EQ)', 'volvol')        |      251 |             -4.511 |             0.000 |                        -8.340 |                        0.000 | True                       |
| ('EU', 'AI feature (EQ)', 'p_turb')        |      231 |             -3.611 |             0.006 |                       -11.832 |                        0.000 | True                       |
| ('EU', 'AI feature (DUR)', 'mom_1m')       |      251 |             -8.170 |             0.000 |                        -8.759 |                        0.000 | True                       |
| ('EU', 'AI feature (DUR)', 'mom_3m')       |      251 |             -3.410 |             0.011 |                        -8.794 |                        0.000 | True                       |
| ('EU', 'AI feature (DUR)', 'mom_12m')      |      251 |             -1.841 |             0.360 |                        -6.882 |                        0.000 | False                      |
| ('EU', 'AI feature (DUR)', 'mom_12_1x')    |      251 |             -1.755 |             0.403 |                        -7.359 |                        0.000 | False                      |
| ('EU', 'AI feature (DUR)', 'sma10_gap')    |      251 |             -4.447 |             0.000 |                       -13.083 |                        0.000 | True                       |
| ('EU', 'AI feature (DUR)', 'ma50_200')     |      251 |             -3.096 |             0.027 |                        -8.258 |                        0.000 | True                       |
| ('EU', 'AI feature (DUR)', 'dist_52wh')    |      251 |             -3.720 |             0.004 |                       -17.484 |                        0.000 | True                       |
| ('EU', 'AI feature (DUR)', 'rsi14')        |      251 |             -7.275 |             0.000 |                        -8.907 |                        0.000 | True                       |
| ('EU', 'AI feature (DUR)', 'macd')         |      251 |            -14.633 |             0.000 |                        -9.050 |                        0.000 | True                       |
| ('EU', 'AI feature (DUR)', 'bb_pctb')      |      251 |            -15.805 |             0.000 |                        -8.441 |                        0.000 | True                       |
| ('EU', 'AI feature (DUR)', 'rv_13w')       |      251 |             -3.568 |             0.006 |                        -7.397 |                        0.000 | True                       |
| ('EU', 'AI feature (DUR)', 'volvol')       |      251 |             -4.157 |             0.001 |                        -8.263 |                        0.000 | True                       |
| ('EU', 'AI feature (COMM)', 'mom_1m')      |      251 |             -8.744 |             0.000 |                        -7.130 |                        0.000 | True                       |
| ('EU', 'AI feature (COMM)', 'mom_3m')      |      251 |             -5.568 |             0.000 |                        -7.234 |                        0.000 | True                       |
| ('EU', 'AI feature (COMM)', 'mom_12m')     |      251 |             -2.708 |             0.073 |                        -7.194 |                        0.000 | False                      |
| ('EU', 'AI feature (COMM)', 'mom_12_1x')   |      251 |             -3.071 |             0.029 |                        -7.623 |                        0.000 | True                       |
| ('EU', 'AI feature (COMM)', 'sma10_gap')   |      251 |             -4.886 |             0.000 |                        -7.297 |                        0.000 | True                       |
| ('EU', 'AI feature (COMM)', 'ma50_200')    |      251 |             -5.518 |             0.000 |                        -7.568 |                        0.000 | True                       |
| ('EU', 'AI feature (COMM)', 'dist_52wh')   |      251 |             -3.423 |             0.010 |                        -7.002 |                        0.000 | True                       |
| ('EU', 'AI feature (COMM)', 'rsi14')       |      251 |            -11.633 |             0.000 |                       -10.306 |                        0.000 | True                       |
| ('EU', 'AI feature (COMM)', 'macd')        |      251 |            -11.454 |             0.000 |                        -9.212 |                        0.000 | True                       |
| ('EU', 'AI feature (COMM)', 'bb_pctb')     |      251 |            -15.482 |             0.000 |                       -11.119 |                        0.000 | True                       |
| ('EU', 'AI feature (COMM)', 'rv_13w')      |      251 |             -3.873 |             0.002 |                        -9.026 |                        0.000 | True                       |
| ('EU', 'AI feature (COMM)', 'volvol')      |      251 |             -3.749 |             0.003 |                        -8.382 |                        0.000 | True                       |
| ('EU', 'AI feature (GOLD)', 'mom_1m')      |      251 |            -16.693 |             0.000 |                        -8.669 |                        0.000 | True                       |
| ('EU', 'AI feature (GOLD)', 'mom_3m')      |      251 |             -2.940 |             0.041 |                        -7.877 |                        0.000 | True                       |
| ('EU', 'AI feature (GOLD)', 'mom_12m')     |      251 |             -2.486 |             0.119 |                        -6.334 |                        0.000 | False                      |
| ('EU', 'AI feature (GOLD)', 'mom_12_1x')   |      251 |             -2.540 |             0.106 |                        -7.232 |                        0.000 | False                      |
| ('EU', 'AI feature (GOLD)', 'sma10_gap')   |      251 |             -5.006 |             0.000 |                        -7.645 |                        0.000 | True                       |
| ('EU', 'AI feature (GOLD)', 'ma50_200')    |      251 |             -5.500 |             0.000 |                        -8.772 |                        0.000 | True                       |
| ('EU', 'AI feature (GOLD)', 'dist_52wh')   |      251 |             -4.504 |             0.000 |                       -19.366 |                        0.000 | True                       |
| ('EU', 'AI feature (GOLD)', 'rsi14')       |      251 |            -13.427 |             0.000 |                        -7.218 |                        0.000 | True                       |
| ('EU', 'AI feature (GOLD)', 'macd')        |      251 |            -13.995 |             0.000 |                        -8.241 |                        0.000 | True                       |
| ('EU', 'AI feature (GOLD)', 'bb_pctb')     |      251 |            -17.012 |             0.000 |                        -8.029 |                        0.000 | True                       |
| ('EU', 'AI feature (GOLD)', 'rv_13w')      |      251 |             -4.729 |             0.000 |                        -6.751 |                        0.000 | True                       |
| ('EU', 'AI feature (GOLD)', 'volvol')      |      251 |             -4.753 |             0.000 |                        -8.269 |                        0.000 | True                       |
| ('EU', 'AI feature (ALT)', 'mom_1m')       |      251 |             -6.008 |             0.000 |                        -8.793 |                        0.000 | True                       |
| ('EU', 'AI feature (ALT)', 'mom_3m')       |      251 |             -6.183 |             0.000 |                        -9.262 |                        0.000 | True                       |
| ('EU', 'AI feature (ALT)', 'mom_12m')      |      251 |             -3.202 |             0.020 |                        -8.490 |                        0.000 | True                       |
| ('EU', 'AI feature (ALT)', 'mom_12_1x')    |      251 |             -3.202 |             0.020 |                        -7.959 |                        0.000 | True                       |
| ('EU', 'AI feature (ALT)', 'sma10_gap')    |      251 |             -6.138 |             0.000 |                        -6.845 |                        0.000 | True                       |
| ('EU', 'AI feature (ALT)', 'ma50_200')     |      251 |             -5.912 |             0.000 |                        -7.087 |                        0.000 | True                       |
| ('EU', 'AI feature (ALT)', 'dist_52wh')    |      251 |             -5.441 |             0.000 |                        -8.927 |                        0.000 | True                       |
| ('EU', 'AI feature (ALT)', 'rsi14')        |      251 |            -12.682 |             0.000 |                       -10.421 |                        0.000 | True                       |
| ('EU', 'AI feature (ALT)', 'macd')         |      251 |            -16.180 |             0.000 |                        -9.929 |                        0.000 | True                       |
| ('EU', 'AI feature (ALT)', 'bb_pctb')      |      251 |            -15.624 |             0.000 |                       -10.480 |                        0.000 | True                       |
| ('EU', 'AI feature (ALT)', 'rv_13w')       |      251 |             -3.482 |             0.008 |                        -6.263 |                        0.000 | True                       |
| ('EU', 'AI feature (ALT)', 'volvol')       |      251 |             -3.110 |             0.026 |                        -8.004 |                        0.000 | True                       |
| ('EU', 'vol model (log EWMA vol)', 'BD_L') |      251 |             -4.762 |             0.000 |                        -9.402 |                        0.000 | True                       |
| ('EU', 'vol model (log EWMA vol)', 'BD_M') |      251 |             -3.103 |             0.026 |                       -13.476 |                        0.000 | True                       |
| ('EU', 'vol model (log EWMA vol)', 'BD_S') |      251 |             -2.825 |             0.055 |                       -12.314 |                        0.000 | False                      |
| ('EU', 'vol model (log EWMA vol)', 'EQ')   |      251 |             -7.083 |             0.000 |                        -9.213 |                        0.000 | True                       |
| ('EU', 'vol model (log EWMA vol)', 'ALT')  |      251 |             -4.576 |             0.000 |                       -15.240 |                        0.000 | True                       |
| ('EU', 'vol model (log EWMA vol)', 'COMM') |      251 |             -4.966 |             0.000 |                       -10.197 |                        0.000 | True                       |
| ('EU', 'vol model (log EWMA vol)', 'GOLD') |      251 |             -5.649 |             0.000 |                        -7.166 |                        0.000 | True                       |
| ('IN', 'GMM input', 'eq_ret_21')           |      248 |            -14.761 |             0.000 |                        -7.126 |                        0.000 | True                       |
| ('IN', 'GMM input', 'eq_logvol_21')        |      248 |             -4.508 |             0.000 |                        -8.347 |                        0.000 | True                       |
| ('IN', 'regime', 'P_turb')                 |      249 |             -6.561 |             0.000 |                       -10.808 |                        0.000 | True                       |
| ('IN', 'macro axis', 'growth_score')       |      251 |             -4.019 |             0.001 |                        -6.342 |                        0.000 | True                       |
| ('IN', 'macro axis', 'inflation_score')    |      251 |             -1.853 |             0.354 |                        -5.960 |                        0.000 | False                      |
| ('IN', 'AI feature (EQ)', 'mom_1m')        |      251 |            -14.812 |             0.000 |                        -7.197 |                        0.000 | True                       |
| ('IN', 'AI feature (EQ)', 'mom_3m')        |      251 |             -6.140 |             0.000 |                        -7.338 |                        0.000 | True                       |
| ('IN', 'AI feature (EQ)', 'mom_12m')       |      251 |             -3.816 |             0.003 |                        -8.677 |                        0.000 | True                       |
| ('IN', 'AI feature (EQ)', 'mom_12_1x')     |      251 |             -4.317 |             0.000 |                        -7.763 |                        0.000 | True                       |
| ('IN', 'AI feature (EQ)', 'sma10_gap')     |      251 |             -5.967 |             0.000 |                       -15.099 |                        0.000 | True                       |
| ('IN', 'AI feature (EQ)', 'ma50_200')      |      251 |             -6.589 |             0.000 |                        -6.438 |                        0.000 | True                       |
| ('IN', 'AI feature (EQ)', 'dist_52wh')     |      251 |             -3.993 |             0.001 |                       -15.474 |                        0.000 | True                       |
| ('IN', 'AI feature (EQ)', 'rsi14')         |      251 |             -8.701 |             0.000 |                        -9.004 |                        0.000 | True                       |
| ('IN', 'AI feature (EQ)', 'macd')          |      251 |            -12.277 |             0.000 |                        -8.336 |                        0.000 | True                       |
| ('IN', 'AI feature (EQ)', 'bb_pctb')       |      251 |             -9.432 |             0.000 |                        -7.765 |                        0.000 | True                       |
| ('IN', 'AI feature (EQ)', 'rv_13w')        |      251 |             -2.690 |             0.076 |                       -10.111 |                        0.000 | False                      |
| ('IN', 'AI feature (EQ)', 'volvol')        |      251 |             -2.962 |             0.039 |                        -8.753 |                        0.000 | True                       |
| ('IN', 'AI feature (EQ)', 'p_turb')        |      249 |             -6.561 |             0.000 |                       -10.808 |                        0.000 | True                       |
| ('IN', 'AI feature (DUR)', 'mom_1m')       |      189 |             -4.716 |             0.000 |                        -5.153 |                        0.000 | True                       |
| ('IN', 'AI feature (DUR)', 'mom_3m')       |      187 |             -4.002 |             0.001 |                        -5.580 |                        0.000 | True                       |
| ('IN', 'AI feature (DUR)', 'mom_12m')      |      178 |             -2.791 |             0.060 |                        -6.432 |                        0.000 | False                      |
| ('IN', 'AI feature (DUR)', 'mom_12_1x')    |      178 |             -2.610 |             0.091 |                        -6.337 |                        0.000 | False                      |
| ('IN', 'AI feature (DUR)', 'sma10_gap')    |      181 |             -3.652 |             0.005 |                        -5.265 |                        0.000 | True                       |
| ('IN', 'AI feature (DUR)', 'ma50_200')     |      181 |             -4.175 |             0.001 |                        -4.874 |                        0.000 | True                       |
| ('IN', 'AI feature (DUR)', 'dist_52wh')    |      178 |             -4.066 |             0.001 |                       -13.415 |                        0.000 | True                       |
| ('IN', 'AI feature (DUR)', 'rsi14')        |      190 |             -9.125 |             0.000 |                        -8.431 |                        0.000 | True                       |
| ('IN', 'AI feature (DUR)', 'macd')         |      190 |             -9.437 |             0.000 |                        -6.536 |                        0.000 | True                       |
| ('IN', 'AI feature (DUR)', 'bb_pctb')      |      189 |            -11.703 |             0.000 |                        -8.894 |                        0.000 | True                       |
| ('IN', 'AI feature (DUR)', 'rv_13w')       |      187 |             -3.429 |             0.010 |                        -6.387 |                        0.000 | True                       |
| ('IN', 'AI feature (DUR)', 'volvol')       |      183 |             -3.703 |             0.004 |                        -7.471 |                        0.000 | True                       |
| ('IN', 'AI feature (COMM)', 'mom_1m')      |      251 |             -9.601 |             0.000 |                        -8.273 |                        0.000 | True                       |
| ('IN', 'AI feature (COMM)', 'mom_3m')      |      251 |             -3.278 |             0.016 |                        -8.197 |                        0.000 | True                       |
| ('IN', 'AI feature (COMM)', 'mom_12m')     |      251 |             -2.903 |             0.045 |                        -7.748 |                        0.000 | True                       |
| ('IN', 'AI feature (COMM)', 'mom_12_1x')   |      251 |             -2.986 |             0.036 |                        -8.571 |                        0.000 | True                       |
| ('IN', 'AI feature (COMM)', 'sma10_gap')   |      251 |             -6.142 |             0.000 |                        -7.678 |                        0.000 | True                       |
| ('IN', 'AI feature (COMM)', 'ma50_200')    |      251 |             -6.253 |             0.000 |                        -7.318 |                        0.000 | True                       |
| ('IN', 'AI feature (COMM)', 'dist_52wh')   |      251 |             -3.762 |             0.003 |                       -14.101 |                        0.000 | True                       |
| ('IN', 'AI feature (COMM)', 'rsi14')       |      251 |             -6.149 |             0.000 |                        -9.881 |                        0.000 | True                       |
| ('IN', 'AI feature (COMM)', 'macd')        |      251 |             -7.705 |             0.000 |                        -8.548 |                        0.000 | True                       |
| ('IN', 'AI feature (COMM)', 'bb_pctb')     |      251 |             -7.006 |             0.000 |                       -10.673 |                        0.000 | True                       |
| ('IN', 'AI feature (COMM)', 'rv_13w')      |      251 |             -4.237 |             0.001 |                        -6.357 |                        0.000 | True                       |
| ('IN', 'AI feature (COMM)', 'volvol')      |      251 |             -4.115 |             0.001 |                        -6.992 |                        0.000 | True                       |
| ('IN', 'AI feature (GOLD)', 'mom_1m')      |      251 |            -17.177 |             0.000 |                        -9.113 |                        0.000 | True                       |
| ('IN', 'AI feature (GOLD)', 'mom_3m')      |      251 |             -3.479 |             0.009 |                        -9.977 |                        0.000 | True                       |
| ('IN', 'AI feature (GOLD)', 'mom_12m')     |      251 |             -2.567 |             0.100 |                        -5.934 |                        0.000 | False                      |
| ('IN', 'AI feature (GOLD)', 'mom_12_1x')   |      251 |             -2.015 |             0.280 |                        -6.414 |                        0.000 | False                      |
| ('IN', 'AI feature (GOLD)', 'sma10_gap')   |      251 |             -5.095 |             0.000 |                        -7.539 |                        0.000 | True                       |
| ('IN', 'AI feature (GOLD)', 'ma50_200')    |      251 |             -3.382 |             0.012 |                        -5.655 |                        0.000 | True                       |
| ('IN', 'AI feature (GOLD)', 'dist_52wh')   |      251 |             -3.503 |             0.008 |                       -15.046 |                        0.000 | True                       |
| ('IN', 'AI feature (GOLD)', 'rsi14')       |      251 |            -13.509 |             0.000 |                        -9.487 |                        0.000 | True                       |
| ('IN', 'AI feature (GOLD)', 'macd')        |      251 |             -9.445 |             0.000 |                        -8.311 |                        0.000 | True                       |
| ('IN', 'AI feature (GOLD)', 'bb_pctb')     |      251 |            -16.322 |             0.000 |                        -7.968 |                        0.000 | True                       |
| ('IN', 'AI feature (GOLD)', 'rv_13w')      |      251 |             -3.490 |             0.008 |                        -8.280 |                        0.000 | True                       |
| ('IN', 'AI feature (GOLD)', 'volvol')      |      251 |             -3.368 |             0.012 |                        -8.577 |                        0.000 | True                       |
| ('IN', 'AI feature (ALT)', 'mom_1m')       |      251 |             -5.825 |             0.000 |                        -7.810 |                        0.000 | True                       |
| ('IN', 'AI feature (ALT)', 'mom_3m')       |      251 |             -4.414 |             0.000 |                        -7.878 |                        0.000 | True                       |
| ('IN', 'AI feature (ALT)', 'mom_12m')      |      251 |             -3.154 |             0.023 |                        -7.799 |                        0.000 | True                       |
| ('IN', 'AI feature (ALT)', 'mom_12_1x')    |      251 |             -3.192 |             0.020 |                        -7.067 |                        0.000 | True                       |
| ('IN', 'AI feature (ALT)', 'sma10_gap')    |      251 |             -4.338 |             0.000 |                        -6.950 |                        0.000 | True                       |
| ('IN', 'AI feature (ALT)', 'ma50_200')     |      251 |             -3.125 |             0.025 |                        -6.396 |                        0.000 | True                       |
| ('IN', 'AI feature (ALT)', 'dist_52wh')    |      251 |             -4.233 |             0.001 |                        -6.267 |                        0.000 | True                       |
| ('IN', 'AI feature (ALT)', 'rsi14')        |      251 |            -13.047 |             0.000 |                        -7.357 |                        0.000 | True                       |
| ('IN', 'AI feature (ALT)', 'macd')         |      251 |             -7.372 |             0.000 |                        -7.255 |                        0.000 | True                       |
| ('IN', 'AI feature (ALT)', 'bb_pctb')      |      251 |             -5.499 |             0.000 |                        -8.127 |                        0.000 | True                       |
| ('IN', 'AI feature (ALT)', 'rv_13w')       |      251 |             -3.098 |             0.027 |                        -5.397 |                        0.000 | True                       |
| ('IN', 'AI feature (ALT)', 'volvol')       |      251 |             -4.004 |             0.001 |                        -7.106 |                        0.000 | True                       |
| ('IN', 'vol model (log EWMA vol)', 'EQ')   |      251 |             -3.057 |             0.030 |                       -11.487 |                        0.000 | True                       |
| ('IN', 'vol model (log EWMA vol)', 'ALT')  |      251 |             -4.355 |             0.000 |                        -7.080 |                        0.000 | True                       |
| ('IN', 'vol model (log EWMA vol)', 'COMM') |      251 |             -4.927 |             0.000 |                        -9.522 |                        0.000 | True                       |
| ('IN', 'vol model (log EWMA vol)', 'GOLD') |      251 |             -3.413 |             0.011 |                       -12.473 |                        0.000 | True                       |
| ('IN', 'vol model (log EWMA vol)', 'BD_L') |      184 |             -5.959 |             0.000 |                        -7.968 |                        0.000 | True                       |
