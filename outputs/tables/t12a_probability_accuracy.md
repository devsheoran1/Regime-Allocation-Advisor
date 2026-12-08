|                                   |   Brier |   Brier skill vs climatology |   hit rate (p>0.5 vs outcome) |     rows |
|:----------------------------------|--------:|-----------------------------:|------------------------------:|---------:|
| Climatology (expanding base rate) |   0.244 |                        0.000 |                         0.570 | 2259.000 |
| Twin: 12-1 momentum               |   0.245 |                       -0.002 |                         0.563 | 2259.000 |
| Twin: Faber 10m SMA               |   0.246 |                       -0.005 |                         0.568 | 2259.000 |
| Twin: quadrant hit rate           |   0.247 |                       -0.012 |                         0.568 | 2259.000 |
| Twin composite (gate benchmark)   |   0.244 |                        0.001 |                         0.573 | 2259.000 |
| ML: L2 logistic (always on)       |   0.254 |                       -0.039 |                         0.561 | 2259.000 |
| ML: GBM classifier (always on)    |   0.261 |                       -0.067 |                         0.552 | 2259.000 |
| Gated ensemble (before shrinkage) |   0.244 |                        0.001 |                         0.573 | 2259.000 |
| Gated ensemble, shrunk (used)     |   0.244 |                        0.002 |                         0.573 | 2259.000 |