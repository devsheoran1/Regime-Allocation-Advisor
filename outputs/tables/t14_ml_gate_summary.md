|                           | twin           |   years on |   years |   % years on |   OOS loss gated system |   OOS loss twin only |   OOS loss always-on ML |
|:--------------------------|:---------------|-----------:|--------:|-------------:|------------------------:|---------------------:|------------------------:|
| ('P(beats cash)', 'LR')   | twin composite |          0 |      22 |        0.000 |                   0.244 |                0.244 |                   0.246 |
| ('P(beats cash)', 'GBM')  | twin composite |          0 |      22 |        0.000 |                   0.244 |                0.244 |                   0.249 |
| ('Volatility', 'HAR')     | EWMA           |         17 |      22 |       77.273 |                   0.615 |                0.809 |                   0.628 |
| ('Volatility', 'GBM')     | EWMA           |         16 |      22 |       72.727 |                   0.615 |                0.809 |                   0.765 |
| ('Volatility', 'Chronos') | EWMA           |         22 |      22 |      100.000 |                   0.615 |                0.809 |                   0.635 |