# t82 baselines for the AI ranking (exploratory, D87 item 3)

Exploratory, added after the v3 freeze (D87 item 3). Ridge only; same walk-forward, 3-month embargo, inner grid and seeds as the frozen ridge model. Rank IC against realised 3-month excess returns; Newey-West t with lag 2; placebo = the same model refitted on targets shuffled within date, scored against the real targets (100 runs per country).

| country   | baseline                          |   months |   mean rank IC |   NW t (lag 2) |   placebo runs |   placebo mean IC |   percentile against placebo |
|:----------|:----------------------------------|---------:|---------------:|---------------:|---------------:|------------------:|-----------------------------:|
| US        | all features (frozen ridge model) |      249 |          0.046 |          0.970 |            100 |            -0.002 |                       82.000 |
| EU        | all features (frozen ridge model) |      249 |         -0.006 |         -0.142 |            100 |             0.010 |                       34.000 |
| IN        | all features (frozen ridge model) |      213 |          0.088 |          1.804 |            100 |             0.002 |                       97.000 |
| US        | phase probabilities only          |      249 |          0.053 |          1.002 |            100 |            -0.002 |                       83.000 |
| EU        | phase probabilities only          |      249 |          0.042 |          0.859 |            100 |             0.003 |                       78.000 |
| IN        | phase probabilities only          |      213 |          0.065 |          1.415 |            100 |             0.003 |                       85.000 |
| US        | macro only                        |      249 |          0.015 |          0.322 |            100 |            -0.000 |                       65.000 |
| EU        | macro only                        |      249 |         -0.021 |         -0.448 |            100 |             0.005 |                       38.000 |
| IN        | macro only                        |      213 |          0.085 |          1.833 |            100 |             0.004 |                       95.000 |
| US        | momentum and bond carry only      |      249 |          0.035 |          0.753 |            100 |             0.000 |                       77.000 |
| EU        | momentum and bond carry only      |      249 |         -0.007 |         -0.169 |            100 |             0.010 |                       37.000 |
| IN        | momentum and bond carry only      |      213 |          0.050 |          1.049 |            100 |             0.001 |                       80.000 |
| US        | historical mean only              |      249 |          0.056 |          1.085 |              0 |           nan     |                      nan     |
| EU        | historical mean only              |      249 |          0.033 |          0.686 |              0 |           nan     |                      nan     |
| IN        | historical mean only              |      249 |          0.049 |          1.077 |              0 |           nan     |                      nan     |
