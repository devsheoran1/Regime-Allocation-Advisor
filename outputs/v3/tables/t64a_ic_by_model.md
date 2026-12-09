Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0; D76 window). Holding months Jan 2006 to Nov 2026, home currency, net of 10 bp per unit of turnover. Rank IC of the 3-month cross-asset ranking against realised excess returns (D71, D73). NW t uses lag 2 (h - 1). Brier skill for P(top half) (D73j) is not in this table: the probability calibration (Tier B) was not built.

|                    |   months |   mean rank IC |   NW t (lag 2) |   IC hit rate % |   top-asset hit rate % | |t| >= 3   |
|:-------------------|---------:|---------------:|---------------:|----------------:|-----------------------:|:-----------|
| ('US', 'ridge')    |      249 |          0.046 |          0.970 |          49.398 |                 28.112 | False      |
| ('US', 'gbm')      |      249 |          0.097 |          1.971 |          56.627 |                 34.538 | False      |
| ('US', 'rf')       |      249 |          0.041 |          0.852 |          49.398 |                 31.325 | False      |
| ('US', 'mlp')      |      249 |          0.088 |          2.190 |          56.225 |                 28.514 | False      |
| ('US', 'ensemble') |      249 |          0.079 |          1.742 |          55.823 |                 30.924 | False      |
| ('EU', 'ridge')    |      249 |         -0.006 |         -0.142 |          43.775 |                 16.867 | False      |
| ('EU', 'gbm')      |      249 |         -0.031 |         -0.740 |          47.390 |                 23.695 | False      |
| ('EU', 'rf')       |      249 |          0.008 |          0.204 |          46.988 |                 26.506 | False      |
| ('EU', 'mlp')      |      249 |         -0.029 |         -0.720 |          44.177 |                 20.884 | False      |
| ('EU', 'ensemble') |      249 |         -0.008 |         -0.188 |          45.783 |                 25.703 | False      |
| ('IN', 'ridge')    |      213 |          0.088 |          1.804 |          54.930 |                 38.028 | False      |
| ('IN', 'gbm')      |      213 |          0.001 |          0.022 |          50.704 |                 28.169 | False      |
| ('IN', 'rf')       |      213 |          0.033 |          0.753 |          49.296 |                 30.047 | False      |
| ('IN', 'mlp')      |      213 |          0.015 |          0.349 |          48.357 |                 25.822 | False      |
| ('IN', 'ensemble') |      213 |          0.061 |          1.269 |          52.113 |                 37.089 | False      |
