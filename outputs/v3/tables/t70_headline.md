Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0; D76 window). Holding months Jan 2006 to Nov 2026, home currency, net of 10 bp per unit of turnover. All strategies on the one window. CE at the profile's gamma (D44). Loss-limit breach = share of months with a drawdown from the running peak worse than the profile's maximum drawdown.

|                                                                      |   months |   CAGR % |   Vol % |   Sharpe |   Max DD % |   CE at profile gamma % |   Turnover /yr |   Loss-limit breach % |
|:---------------------------------------------------------------------|---------:|---------:|--------:|---------:|-----------:|------------------------:|---------------:|----------------------:|
| ('US', 'Conservative', 'Buy-and-hold')                               |  251.000 |    6.342 |   7.143 |    0.659 |    -22.445 |                   2.157 |          0.233 |                 5.179 |
| ('US', 'Conservative', 'Clock rules')                                |  251.000 |    6.523 |   7.199 |    0.678 |    -21.355 |                   2.289 |          0.402 |                 4.382 |
| ('US', 'Conservative', 'AI ranking, always on')                      |  251.000 |    6.591 |   7.478 |    0.665 |    -23.031 |                   2.177 |          1.040 |                 5.578 |
| ('US', 'Conservative', 'AI ranking, with safety gate')               |  251.000 |    6.529 |   7.289 |    0.672 |    -22.445 |                   2.244 |          0.514 |                 5.179 |
| ('US', 'Conservative', 'Perfect foresight (upper bound)')            |  251.000 |    6.614 |   7.240 |    0.685 |    -21.282 |                   2.341 |          0.864 |                 3.984 |
| ('US', 'Conservative', 'Half foresight (upper bound)')               |  251.000 |    6.535 |   7.202 |    0.679 |    -21.339 |                   2.295 |          0.856 |                 3.984 |
| ('US', 'Conservative', 'All Weather (Bridgewater-style)')            |  251.000 |    5.150 |   7.863 |    0.463 |    -21.510 |                   0.553 |          0.804 |                 6.375 |
| ('US', 'Conservative', 'All Weather (Bridgewater-style), unlevered') |  251.000 |    4.819 |   6.271 |    0.512 |    -14.289 |                   1.246 |          0.599 |                 1.992 |
| ('US', 'Conservative', 'Buy-and-hold (frozen v2 S0)')                |  251.000 |    6.342 |   7.143 |    0.659 |    -22.445 |                   2.157 |          0.233 |                 5.179 |
| ('US', 'Conservative', 'Output-gap cycle rules (frozen v2 S1)')      |  251.000 |    5.409 |   6.491 |    0.581 |    -15.107 |                   1.667 |          2.866 |                 2.390 |
| ('US', 'Conservative', 'AI model (frozen v2 S2)')                    |  251.000 |    5.871 |   6.596 |    0.641 |    -18.144 |                   2.054 |          0.387 |                 4.781 |
| ('US', 'Conservative', 'Benchmark 60/40')                            |  251.000 |    7.622 |   9.236 |    0.658 |    -30.539 |                   1.811 |          0.204 |                 7.968 |
| ('US', 'Conservative', 'Benchmark Diversified 60/20')                |  251.000 |    7.931 |   9.943 |    0.648 |    -33.903 |                   1.496 |          0.204 |                 8.367 |
| ('US', 'Conservative', 'Benchmark Permanent')                        |  251.000 |    6.598 |   7.249 |    0.686 |    -16.063 |                   2.348 |          0.239 |                 1.594 |
| ('US', 'Conservative', 'Benchmark 1/N')                              |  251.000 |    5.197 |   6.548 |    0.548 |    -16.752 |                   1.445 |          0.264 |                 3.187 |
| ('US', 'Conservative', 'Benchmark Risk parity')                      |  251.000 |    3.199 |   3.147 |    0.477 |     -9.963 |                   1.003 |          2.152 |                 0.000 |
| ('US', 'Balanced', 'Buy-and-hold')                                   |  251.000 |    7.880 |   9.875 |    0.647 |    -34.016 |                   3.460 |          0.217 |                 3.586 |
| ('US', 'Balanced', 'Clock rules')                                    |  251.000 |    8.009 |   9.740 |    0.666 |    -32.436 |                   3.644 |          0.423 |                 2.789 |
| ('US', 'Balanced', 'AI ranking, always on')                          |  251.000 |    8.120 |  10.224 |    0.650 |    -33.701 |                   3.513 |          1.294 |                 3.586 |
| ('US', 'Balanced', 'AI ranking, with safety gate')                   |  251.000 |    8.133 |  10.074 |    0.660 |    -34.016 |                   3.601 |          0.584 |                 3.586 |
| ('US', 'Balanced', 'Perfect foresight (upper bound)')                |  251.000 |    8.045 |   9.594 |    0.678 |    -32.002 |                   3.746 |          0.769 |                 2.789 |
| ('US', 'Balanced', 'Half foresight (upper bound)')                   |  251.000 |    7.992 |   9.654 |    0.670 |    -32.235 |                   3.669 |          0.784 |                 2.789 |
| ('US', 'Balanced', 'All Weather (Bridgewater-style)')                |  251.000 |    5.894 |   9.231 |    0.484 |    -21.510 |                   1.908 |          0.901 |                 0.000 |
| ('US', 'Balanced', 'All Weather (Bridgewater-style), unlevered')     |  251.000 |    5.289 |   6.770 |    0.546 |    -15.095 |                   2.317 |          0.607 |                 0.000 |
| ('US', 'Balanced', 'Buy-and-hold (frozen v2 S0)')                    |  251.000 |    7.880 |   9.875 |    0.647 |    -34.016 |                   3.460 |          0.217 |                 3.586 |
| ('US', 'Balanced', 'Output-gap cycle rules (frozen v2 S1)')          |  251.000 |    6.684 |   8.266 |    0.619 |    -24.692 |                   3.067 |          2.341 |                 0.797 |
| ('US', 'Balanced', 'AI model (frozen v2 S2)')                        |  251.000 |    7.246 |   9.042 |    0.632 |    -28.200 |                   3.266 |          0.444 |                 3.586 |
| ('US', 'Balanced', 'Benchmark 60/40')                                |  251.000 |    7.622 |   9.236 |    0.658 |    -30.539 |                   3.520 |          0.204 |                 1.992 |
| ('US', 'Balanced', 'Benchmark Diversified 60/20')                    |  251.000 |    7.931 |   9.943 |    0.648 |    -33.903 |                   3.474 |          0.204 |                 3.586 |
| ('US', 'Balanced', 'Benchmark Permanent')                            |  251.000 |    6.598 |   7.249 |    0.686 |    -16.063 |                   3.391 |          0.239 |                 0.000 |
| ('US', 'Balanced', 'Benchmark 1/N')                                  |  251.000 |    5.197 |   6.548 |    0.548 |    -16.752 |                   2.299 |          0.264 |                 0.000 |
| ('US', 'Balanced', 'Benchmark Risk parity')                          |  251.000 |    3.199 |   3.147 |    0.477 |     -9.963 |                   1.198 |          2.152 |                 0.000 |
| ('US', 'Growth', 'Buy-and-hold')                                     |  251.000 |    9.186 |  12.758 |    0.621 |    -44.514 |                   4.672 |          0.141 |                 3.586 |
| ('US', 'Growth', 'Clock rules')                                      |  251.000 |    9.320 |  12.605 |    0.637 |    -43.151 |                   4.851 |          0.394 |                 2.390 |
| ('US', 'Growth', 'AI ranking, always on')                            |  251.000 |    9.291 |  12.930 |    0.623 |    -43.602 |                   4.706 |          0.882 |                 3.586 |
| ('US', 'Growth', 'AI ranking, with safety gate')                     |  251.000 |    9.280 |  12.913 |    0.622 |    -44.514 |                   4.700 |          0.374 |                 3.586 |
| ('US', 'Growth', 'Perfect foresight (upper bound)')                  |  251.000 |    9.362 |  12.462 |    0.646 |    -42.794 |                   4.942 |          0.716 |                 2.390 |
| ('US', 'Growth', 'Half foresight (upper bound)')                     |  251.000 |    9.304 |  12.523 |    0.639 |    -42.989 |                   4.867 |          0.756 |                 2.390 |
| ('US', 'Growth', 'All Weather (Bridgewater-style)')                  |  251.000 |    6.508 |   9.944 |    0.514 |    -22.557 |                   3.135 |          0.935 |                 0.000 |
| ('US', 'Growth', 'All Weather (Bridgewater-style), unlevered')       |  251.000 |    5.289 |   6.770 |    0.546 |    -15.095 |                   2.772 |          0.607 |                 0.000 |
| ('US', 'Growth', 'Buy-and-hold (frozen v2 S0)')                      |  251.000 |    9.186 |  12.758 |    0.621 |    -44.514 |                   4.672 |          0.141 |                 3.586 |
| ('US', 'Growth', 'Output-gap cycle rules (frozen v2 S1)')            |  251.000 |    7.869 |  10.638 |    0.607 |    -34.975 |                   4.193 |          1.642 |                 0.797 |
| ('US', 'Growth', 'AI model (frozen v2 S2)')                          |  251.000 |    8.385 |  11.583 |    0.608 |    -37.254 |                   4.364 |          0.487 |                 2.390 |
| ('US', 'Growth', 'Benchmark 60/40')                                  |  251.000 |    7.622 |   9.236 |    0.658 |    -30.539 |                   4.375 |          0.204 |                 0.000 |
| ('US', 'Growth', 'Benchmark Diversified 60/20')                      |  251.000 |    7.931 |   9.943 |    0.648 |    -33.903 |                   4.463 |          0.204 |                 0.398 |
| ('US', 'Growth', 'Benchmark Permanent')                              |  251.000 |    6.598 |   7.249 |    0.686 |    -16.063 |                   3.913 |          0.239 |                 0.000 |
| ('US', 'Growth', 'Benchmark 1/N')                                    |  251.000 |    5.197 |   6.548 |    0.548 |    -16.752 |                   2.727 |          0.264 |                 0.000 |
| ('US', 'Growth', 'Benchmark Risk parity')                            |  251.000 |    3.199 |   3.147 |    0.477 |     -9.963 |                   1.296 |          2.152 |                 0.000 |
| ('US', 'Aggressive', 'Buy-and-hold')                                 |  251.000 |    9.690 |  13.662 |    0.623 |    -46.613 |                   6.646 |          0.115 |                 0.797 |
| ('US', 'Aggressive', 'Clock rules')                                  |  251.000 |    9.673 |  13.240 |    0.637 |    -44.997 |                   6.685 |          0.384 |                 0.398 |
| ('US', 'Aggressive', 'AI ranking, always on')                        |  251.000 |    9.472 |  13.412 |    0.617 |    -44.904 |                   6.480 |          0.793 |                 0.398 |
| ('US', 'Aggressive', 'AI ranking, with safety gate')                 |  251.000 |    9.613 |  13.690 |    0.617 |    -46.613 |                   6.571 |          0.310 |                 0.797 |
| ('US', 'Aggressive', 'Perfect foresight (upper bound)')              |  251.000 |    9.686 |  12.951 |    0.649 |    -44.445 |                   6.734 |          0.534 |                 0.398 |
| ('US', 'Aggressive', 'Half foresight (upper bound)')                 |  251.000 |    9.640 |  13.088 |    0.641 |    -44.757 |                   6.675 |          0.618 |                 0.398 |
| ('US', 'Aggressive', 'All Weather (Bridgewater-style)')              |  251.000 |    6.663 |  10.137 |    0.521 |    -22.557 |                   4.248 |          0.935 |                 0.000 |
| ('US', 'Aggressive', 'All Weather (Bridgewater-style), unlevered')   |  251.000 |    5.289 |   6.770 |    0.546 |    -15.095 |                   3.228 |          0.607 |                 0.000 |
| ('US', 'Aggressive', 'Buy-and-hold (frozen v2 S0)')                  |  251.000 |    9.690 |  13.662 |    0.623 |    -46.613 |                   6.646 |          0.115 |                 0.797 |
| ('US', 'Aggressive', 'Output-gap cycle rules (frozen v2 S1)')        |  251.000 |    8.329 |  11.250 |    0.618 |    -36.838 |                   5.686 |          1.553 |                 0.000 |
| ('US', 'Aggressive', 'AI model (frozen v2 S2)')                      |  251.000 |    9.070 |  12.721 |    0.615 |    -40.634 |                   6.202 |          0.368 |                 0.000 |
| ('US', 'Aggressive', 'Benchmark 60/40')                              |  251.000 |    7.622 |   9.236 |    0.658 |    -30.539 |                   5.230 |          0.204 |                 0.000 |
| ('US', 'Aggressive', 'Benchmark Diversified 60/20')                  |  251.000 |    7.931 |   9.943 |    0.648 |    -33.903 |                   5.453 |          0.204 |                 0.000 |
| ('US', 'Aggressive', 'Benchmark Permanent')                          |  251.000 |    6.598 |   7.249 |    0.686 |    -16.063 |                   4.435 |          0.239 |                 0.000 |
| ('US', 'Aggressive', 'Benchmark 1/N')                                |  251.000 |    5.197 |   6.548 |    0.548 |    -16.752 |                   3.154 |          0.264 |                 0.000 |
| ('US', 'Aggressive', 'Benchmark Risk parity')                        |  251.000 |    3.199 |   3.147 |    0.477 |     -9.963 |                   1.394 |          2.152 |                 0.000 |
| ('EU', 'Conservative', 'Buy-and-hold')                               |  251.000 |    4.218 |   6.096 |    0.502 |    -22.286 |                   1.198 |          0.210 |                 3.984 |
| ('EU', 'Conservative', 'Clock rules')                                |  251.000 |    4.532 |   6.126 |    0.549 |    -19.660 |                   1.486 |          0.318 |                 3.586 |
| ('EU', 'Conservative', 'AI ranking, always on')                      |  251.000 |    4.380 |   5.869 |    0.546 |    -20.519 |                   1.479 |          1.220 |                 3.984 |
| ('EU', 'Conservative', 'AI ranking, with safety gate')               |  251.000 |    4.225 |   6.149 |    0.500 |    -22.286 |                   1.175 |          0.349 |                 3.984 |
| ('EU', 'Conservative', 'Perfect foresight (upper bound)')            |  251.000 |    4.342 |   6.199 |    0.515 |    -17.817 |                   1.268 |          0.557 |                 2.789 |
| ('EU', 'Conservative', 'Half foresight (upper bound)')               |  251.000 |    4.426 |   6.153 |    0.531 |    -18.726 |                   1.371 |          0.632 |                 3.586 |
| ('EU', 'Conservative', 'All Weather (Bridgewater-style)')            |  251.000 |    3.400 |   5.906 |    0.387 |    -14.627 |                   0.539 |          0.650 |                 5.179 |
| ('EU', 'Conservative', 'All Weather (Bridgewater-style), unlevered') |  251.000 |    2.932 |   4.029 |    0.432 |     -9.758 |                   0.930 |          0.416 |                 0.000 |
| ('EU', 'Conservative', 'Buy-and-hold (frozen v2 S0)')                |  251.000 |    4.218 |   6.096 |    0.502 |    -22.286 |                   1.198 |          0.210 |                 3.984 |
| ('EU', 'Conservative', 'Output-gap cycle rules (frozen v2 S1)')      |  251.000 |    4.498 |   5.508 |    0.599 |    -12.875 |                   1.786 |          1.664 |                 1.195 |
| ('EU', 'Conservative', 'AI model (frozen v2 S2)')                    |  251.000 |    3.977 |   5.813 |    0.485 |    -19.771 |                   1.123 |          0.336 |                 3.586 |
| ('EU', 'Conservative', 'Benchmark 60/40')                            |  251.000 |    4.469 |   8.411 |    0.413 |    -32.747 |                  -0.086 |          0.191 |                10.359 |
| ('EU', 'Conservative', 'Benchmark Diversified 60/20')                |  251.000 |    5.180 |   8.773 |    0.477 |    -34.510 |                   0.309 |          0.200 |                 9.960 |
| ('EU', 'Conservative', 'Benchmark Permanent')                        |  251.000 |    5.149 |   5.565 |    0.710 |     -8.541 |                   2.401 |          0.209 |                 0.000 |
| ('EU', 'Conservative', 'Benchmark 1/N')                              |  251.000 |    4.132 |   5.102 |    0.575 |    -10.560 |                   1.635 |          0.242 |                 0.000 |
| ('EU', 'Conservative', 'Benchmark Risk parity')                      |  251.000 |    1.795 |   2.442 |    0.238 |     -6.444 |                   0.283 |          1.852 |                 0.000 |
| ('EU', 'Balanced', 'Buy-and-hold')                                   |  251.000 |    5.160 |   8.747 |    0.476 |    -34.620 |                   1.863 |          0.205 |                 3.984 |
| ('EU', 'Balanced', 'Clock rules')                                    |  251.000 |    5.481 |   8.579 |    0.519 |    -30.659 |                   2.243 |          0.319 |                 3.586 |
| ('EU', 'Balanced', 'AI ranking, always on')                          |  251.000 |    5.464 |   8.281 |    0.532 |    -31.490 |                   2.352 |          1.506 |                 3.586 |
| ('EU', 'Balanced', 'AI ranking, with safety gate')                   |  251.000 |    5.171 |   8.800 |    0.475 |    -34.620 |                   1.850 |          0.380 |                 3.984 |
| ('EU', 'Balanced', 'Perfect foresight (upper bound)')                |  251.000 |    5.285 |   8.561 |    0.499 |    -28.748 |                   2.069 |          0.475 |                 1.992 |
| ('EU', 'Balanced', 'Half foresight (upper bound)')                   |  251.000 |    5.377 |   8.564 |    0.508 |    -29.692 |                   2.153 |          0.544 |                 2.789 |
| ('EU', 'Balanced', 'All Weather (Bridgewater-style)')                |  251.000 |    3.465 |   6.031 |    0.391 |    -14.718 |                   1.265 |          0.645 |                 0.000 |
| ('EU', 'Balanced', 'All Weather (Bridgewater-style), unlevered')     |  251.000 |    2.932 |   4.029 |    0.432 |     -9.758 |                   1.254 |          0.416 |                 0.000 |
| ('EU', 'Balanced', 'Buy-and-hold (frozen v2 S0)')                    |  251.000 |    5.160 |   8.747 |    0.476 |    -34.620 |                   1.863 |          0.205 |                 3.984 |
| ('EU', 'Balanced', 'Output-gap cycle rules (frozen v2 S1)')          |  251.000 |    5.335 |   7.450 |    0.567 |    -22.924 |                   2.564 |          1.442 |                 0.797 |
| ('EU', 'Balanced', 'AI model (frozen v2 S2)')                        |  251.000 |    4.789 |   8.281 |    0.455 |    -31.020 |                   1.711 |          0.388 |                 3.586 |
| ('EU', 'Balanced', 'Benchmark 60/40')                                |  251.000 |    4.469 |   8.411 |    0.413 |    -32.747 |                   1.348 |          0.191 |                 3.586 |
| ('EU', 'Balanced', 'Benchmark Diversified 60/20')                    |  251.000 |    5.180 |   8.773 |    0.477 |    -34.510 |                   1.871 |          0.200 |                 3.984 |
| ('EU', 'Balanced', 'Benchmark Permanent')                            |  251.000 |    5.149 |   5.565 |    0.710 |     -8.541 |                   3.021 |          0.209 |                 0.000 |
| ('EU', 'Balanced', 'Benchmark 1/N')                                  |  251.000 |    4.132 |   5.102 |    0.575 |    -10.560 |                   2.161 |          0.242 |                 0.000 |
| ('EU', 'Balanced', 'Benchmark Risk parity')                          |  251.000 |    1.795 |   2.442 |    0.238 |     -6.444 |                   0.400 |          1.852 |                 0.000 |
| ('EU', 'Growth', 'Buy-and-hold')                                     |  251.000 |    5.964 |  11.422 |    0.455 |    -45.268 |                   2.589 |          0.149 |                 3.586 |
| ('EU', 'Growth', 'Clock rules')                                      |  251.000 |    6.293 |  11.235 |    0.488 |    -41.951 |                   2.963 |          0.289 |                 3.586 |
| ('EU', 'Growth', 'AI ranking, always on')                            |  251.000 |    6.266 |  10.887 |    0.498 |    -42.595 |                   3.052 |          1.275 |                 3.586 |
| ('EU', 'Growth', 'AI ranking, with safety gate')                     |  251.000 |    5.945 |  11.470 |    0.452 |    -45.268 |                   2.553 |          0.284 |                 3.586 |
| ('EU', 'Growth', 'Perfect foresight (upper bound)')                  |  251.000 |    6.100 |  11.196 |    0.474 |    -40.330 |                   2.797 |          0.434 |                 2.390 |
| ('EU', 'Growth', 'Half foresight (upper bound)')                     |  251.000 |    6.189 |  11.211 |    0.480 |    -41.134 |                   2.875 |          0.521 |                 2.390 |
| ('EU', 'Growth', 'All Weather (Bridgewater-style)')                  |  251.000 |    3.465 |   6.031 |    0.391 |    -14.718 |                   1.629 |          0.645 |                 0.000 |
| ('EU', 'Growth', 'All Weather (Bridgewater-style), unlevered')       |  251.000 |    2.932 |   4.029 |    0.432 |     -9.758 |                   1.416 |          0.416 |                 0.000 |
| ('EU', 'Growth', 'Buy-and-hold (frozen v2 S0)')                      |  251.000 |    5.964 |  11.422 |    0.455 |    -45.268 |                   2.589 |          0.149 |                 3.586 |
| ('EU', 'Growth', 'Output-gap cycle rules (frozen v2 S1)')            |  251.000 |    6.039 |   9.834 |    0.519 |    -33.417 |                   3.173 |          1.191 |                 0.797 |
| ('EU', 'Growth', 'AI model (frozen v2 S2)')                          |  251.000 |    5.496 |  10.798 |    0.434 |    -41.021 |                   2.357 |          0.405 |                 3.586 |
| ('EU', 'Growth', 'Benchmark 60/40')                                  |  251.000 |    4.469 |   8.411 |    0.413 |    -32.747 |                   2.065 |          0.191 |                 0.398 |
| ('EU', 'Growth', 'Benchmark Diversified 60/20')                      |  251.000 |    5.180 |   8.773 |    0.477 |    -34.510 |                   2.651 |          0.200 |                 0.797 |
| ('EU', 'Growth', 'Benchmark Permanent')                              |  251.000 |    5.149 |   5.565 |    0.710 |     -8.541 |                   3.331 |          0.209 |                 0.000 |
| ('EU', 'Growth', 'Benchmark 1/N')                                    |  251.000 |    4.132 |   5.102 |    0.575 |    -10.560 |                   2.425 |          0.242 |                 0.000 |
| ('EU', 'Growth', 'Benchmark Risk parity')                            |  251.000 |    1.795 |   2.442 |    0.238 |     -6.444 |                   0.459 |          1.852 |                 0.000 |
| ('EU', 'Aggressive', 'Buy-and-hold')                                 |  251.000 |    6.311 |  12.315 |    0.457 |    -47.989 |                   4.130 |          0.120 |                 1.594 |
| ('EU', 'Aggressive', 'Clock rules')                                  |  251.000 |    6.575 |  11.856 |    0.491 |    -43.229 |                   4.435 |          0.245 |                 0.797 |
| ('EU', 'Aggressive', 'AI ranking, always on')                        |  251.000 |    6.546 |  11.338 |    0.506 |    -43.212 |                   4.466 |          1.251 |                 0.797 |
| ('EU', 'Aggressive', 'AI ranking, with safety gate')                 |  251.000 |    6.232 |  12.328 |    0.451 |    -47.989 |                   4.055 |          0.247 |                 1.594 |
| ('EU', 'Aggressive', 'Perfect foresight (upper bound)')              |  251.000 |    6.473 |  11.702 |    0.488 |    -41.924 |                   4.357 |          0.255 |                 0.000 |
| ('EU', 'Aggressive', 'Half foresight (upper bound)')                 |  251.000 |    6.512 |  11.778 |    0.489 |    -42.586 |                   4.385 |          0.370 |                 0.398 |
| ('EU', 'Aggressive', 'All Weather (Bridgewater-style)')              |  251.000 |    3.465 |   6.031 |    0.391 |    -14.718 |                   1.994 |          0.645 |                 0.000 |
| ('EU', 'Aggressive', 'All Weather (Bridgewater-style), unlevered')   |  251.000 |    2.932 |   4.029 |    0.432 |     -9.758 |                   1.578 |          0.416 |                 0.000 |
| ('EU', 'Aggressive', 'Buy-and-hold (frozen v2 S0)')                  |  251.000 |    6.311 |  12.315 |    0.457 |    -47.989 |                   4.130 |          0.120 |                 1.594 |
| ('EU', 'Aggressive', 'Output-gap cycle rules (frozen v2 S1)')        |  251.000 |    6.446 |  10.441 |    0.531 |    -35.234 |                   4.473 |          1.008 |                 0.000 |
| ('EU', 'Aggressive', 'AI model (frozen v2 S2)')                      |  251.000 |    6.059 |  11.870 |    0.450 |    -44.529 |                   3.949 |          0.295 |                 0.797 |
| ('EU', 'Aggressive', 'Benchmark 60/40')                              |  251.000 |    4.469 |   8.411 |    0.413 |    -32.747 |                   2.782 |          0.191 |                 0.000 |
| ('EU', 'Aggressive', 'Benchmark Diversified 60/20')                  |  251.000 |    5.180 |   8.773 |    0.477 |    -34.510 |                   3.432 |          0.200 |                 0.000 |
| ('EU', 'Aggressive', 'Benchmark Permanent')                          |  251.000 |    5.149 |   5.565 |    0.710 |     -8.541 |                   3.641 |          0.209 |                 0.000 |
| ('EU', 'Aggressive', 'Benchmark 1/N')                                |  251.000 |    4.132 |   5.102 |    0.575 |    -10.560 |                   2.688 |          0.242 |                 0.000 |
| ('EU', 'Aggressive', 'Benchmark Risk parity')                        |  251.000 |    1.795 |   2.442 |    0.238 |     -6.444 |                   0.517 |          1.852 |                 0.000 |
| ('IN', 'Conservative', 'Buy-and-hold')                               |  251.000 |    8.746 |   5.723 |    0.400 |    -13.530 |                   0.649 |          0.249 |                 0.797 |
| ('IN', 'Conservative', 'Clock rules')                                |  251.000 |    8.389 |   5.432 |    0.358 |    -12.300 |                   0.465 |          0.385 |                 0.398 |
| ('IN', 'Conservative', 'AI ranking, always on')                      |  251.000 |    9.044 |   6.506 |    0.402 |    -13.530 |                   0.496 |          0.899 |                 0.797 |
| ('IN', 'Conservative', 'AI ranking, with safety gate')               |  251.000 |    8.649 |   5.908 |    0.374 |    -13.530 |                   0.463 |          0.407 |                 0.797 |
| ('IN', 'Conservative', 'Perfect foresight (upper bound)')            |  251.000 |    8.367 |   5.420 |    0.355 |     -7.824 |                   0.450 |          0.849 |                 0.000 |
| ('IN', 'Conservative', 'Half foresight (upper bound)')               |  251.000 |    8.373 |   5.389 |    0.358 |     -9.713 |                   0.471 |          0.840 |                 0.000 |
| ('IN', 'Conservative', 'All Weather (Bridgewater-style)')            |  251.000 |    8.350 |   5.930 |    0.325 |     -9.099 |                   0.159 |          0.676 |                 0.000 |
| ('IN', 'Conservative', 'All Weather (Bridgewater-style), unlevered') |  251.000 |    8.399 |   4.469 |    0.425 |     -5.655 |                   0.898 |          0.465 |                 0.000 |
| ('IN', 'Conservative', 'Buy-and-hold (frozen v2 S0)')                |  251.000 |    8.746 |   5.723 |    0.400 |    -13.530 |                   0.649 |          0.249 |                 0.797 |
| ('IN', 'Conservative', 'Output-gap cycle rules (frozen v2 S1)')      |  251.000 |    8.791 |   5.037 |    0.456 |     -7.588 |                   1.028 |          3.646 |                 0.000 |
| ('IN', 'Conservative', 'AI model (frozen v2 S2)')                    |  251.000 |    8.352 |   5.489 |    0.349 |    -13.530 |                   0.406 |          0.307 |                 0.797 |
| ('IN', 'Conservative', 'Benchmark 60/40')                            |  251.000 |   10.162 |  12.722 |    0.333 |    -36.336 |                  -3.854 |          0.251 |                 6.375 |
| ('IN', 'Conservative', 'Benchmark Diversified 60/20')                |  251.000 |   10.669 |  12.559 |    0.373 |    -37.715 |                  -3.218 |          0.265 |                 6.375 |
| ('IN', 'Conservative', 'Benchmark Permanent')                        |  251.000 |   10.173 |   6.652 |    0.550 |    -12.204 |                   1.441 |          0.249 |                 0.398 |
| ('IN', 'Conservative', 'Benchmark 1/N')                              |  251.000 |    9.118 |   6.094 |    0.433 |    -12.934 |                   0.772 |          0.299 |                 0.797 |
| ('IN', 'Conservative', 'Benchmark Risk parity')                      |  251.000 |    7.701 |   5.057 |    0.255 |     -7.521 |                   0.007 |          2.659 |                 0.000 |
| ('IN', 'Balanced', 'Buy-and-hold')                                   |  251.000 |    9.464 |   8.387 |    0.375 |    -24.812 |                   1.029 |          0.290 |                 1.195 |
| ('IN', 'Balanced', 'Clock rules')                                    |  251.000 |    8.977 |   7.787 |    0.340 |    -22.991 |                   0.824 |          0.432 |                 0.398 |
| ('IN', 'Balanced', 'AI ranking, always on')                          |  251.000 |    9.827 |   9.432 |    0.379 |    -24.812 |                   0.899 |          1.085 |                 1.195 |
| ('IN', 'Balanced', 'AI ranking, with safety gate')                   |  251.000 |    9.361 |   8.622 |    0.356 |    -24.812 |                   0.835 |          0.491 |                 1.195 |
| ('IN', 'Balanced', 'Perfect foresight (upper bound)')                |  251.000 |    9.183 |   7.553 |    0.373 |    -16.139 |                   1.104 |          0.780 |                 0.000 |
| ('IN', 'Balanced', 'Half foresight (upper bound)')                   |  251.000 |    9.082 |   7.629 |    0.358 |    -19.633 |                   0.981 |          0.777 |                 0.000 |
| ('IN', 'Balanced', 'All Weather (Bridgewater-style)')                |  251.000 |    8.986 |   6.627 |    0.386 |     -9.271 |                   1.239 |          0.713 |                 0.000 |
| ('IN', 'Balanced', 'All Weather (Bridgewater-style), unlevered')     |  251.000 |    8.752 |   5.032 |    0.447 |     -5.655 |                   1.496 |          0.492 |                 0.000 |
| ('IN', 'Balanced', 'Buy-and-hold (frozen v2 S0)')                    |  251.000 |    9.464 |   8.387 |    0.375 |    -24.812 |                   1.029 |          0.290 |                 1.195 |
| ('IN', 'Balanced', 'Output-gap cycle rules (frozen v2 S1)')          |  251.000 |    9.330 |   6.746 |    0.429 |    -15.116 |                   1.531 |          3.306 |                 0.000 |
| ('IN', 'Balanced', 'AI model (frozen v2 S2)')                        |  251.000 |    8.926 |   8.070 |    0.325 |    -24.819 |                   0.667 |          0.365 |                 1.195 |
| ('IN', 'Balanced', 'Benchmark 60/40')                                |  251.000 |   10.162 |  12.722 |    0.333 |    -36.336 |                  -0.616 |          0.251 |                 3.586 |
| ('IN', 'Balanced', 'Benchmark Diversified 60/20')                    |  251.000 |   10.669 |  12.559 |    0.373 |    -37.715 |                  -0.056 |          0.265 |                 3.187 |
| ('IN', 'Balanced', 'Benchmark Permanent')                            |  251.000 |   10.173 |   6.652 |    0.550 |    -12.204 |                   2.331 |          0.249 |                 0.000 |
| ('IN', 'Balanced', 'Benchmark 1/N')                                  |  251.000 |    9.118 |   6.094 |    0.433 |    -12.934 |                   1.529 |          0.299 |                 0.000 |
| ('IN', 'Balanced', 'Benchmark Risk parity')                          |  251.000 |    7.701 |   5.057 |    0.255 |     -7.521 |                   0.520 |          2.659 |                 0.000 |
| ('IN', 'Growth', 'Buy-and-hold')                                     |  251.000 |   10.287 |  11.162 |    0.373 |    -33.794 |                   1.676 |          0.283 |                 0.797 |
| ('IN', 'Growth', 'Clock rules')                                      |  251.000 |    9.820 |  10.521 |    0.349 |    -32.125 |                   1.457 |          0.425 |                 0.398 |
| ('IN', 'Growth', 'AI ranking, always on')                            |  251.000 |   10.627 |  12.165 |    0.378 |    -33.794 |                   1.635 |          1.079 |                 0.797 |
| ('IN', 'Growth', 'AI ranking, with safety gate')                     |  251.000 |   10.177 |  11.385 |    0.360 |    -33.794 |                   1.501 |          0.483 |                 0.797 |
| ('IN', 'Growth', 'Perfect foresight (upper bound)')                  |  251.000 |   10.038 |  10.238 |    0.375 |    -25.919 |                   1.745 |          0.788 |                 0.000 |
| ('IN', 'Growth', 'Half foresight (upper bound)')                     |  251.000 |    9.930 |  10.349 |    0.363 |    -29.087 |                   1.612 |          0.779 |                 0.000 |
| ('IN', 'Growth', 'All Weather (Bridgewater-style)')                  |  251.000 |    9.347 |   7.167 |    0.408 |     -9.271 |                   1.904 |          0.739 |                 0.000 |
| ('IN', 'Growth', 'All Weather (Bridgewater-style), unlevered')       |  251.000 |    9.010 |   5.544 |    0.454 |     -5.655 |                   1.908 |          0.518 |                 0.000 |
| ('IN', 'Growth', 'Buy-and-hold (frozen v2 S0)')                      |  251.000 |   10.287 |  11.162 |    0.373 |    -33.794 |                   1.676 |          0.283 |                 0.797 |
| ('IN', 'Growth', 'Output-gap cycle rules (frozen v2 S1)')            |  251.000 |   10.125 |   9.227 |    0.414 |    -23.957 |                   2.121 |          2.741 |                 0.000 |
| ('IN', 'Growth', 'AI model (frozen v2 S2)')                          |  251.000 |    9.530 |  10.664 |    0.321 |    -33.796 |                   1.150 |          0.382 |                 0.797 |
| ('IN', 'Growth', 'Benchmark 60/40')                                  |  251.000 |   10.162 |  12.722 |    0.333 |    -36.336 |                   1.003 |          0.251 |                 1.992 |
| ('IN', 'Growth', 'Benchmark Diversified 60/20')                      |  251.000 |   10.669 |  12.559 |    0.373 |    -37.715 |                   1.525 |          0.265 |                 2.390 |
| ('IN', 'Growth', 'Benchmark Permanent')                              |  251.000 |   10.173 |   6.652 |    0.550 |    -12.204 |                   2.777 |          0.249 |                 0.000 |
| ('IN', 'Growth', 'Benchmark 1/N')                                    |  251.000 |    9.118 |   6.094 |    0.433 |    -12.934 |                   1.908 |          0.299 |                 0.000 |
| ('IN', 'Growth', 'Benchmark Risk parity')                            |  251.000 |    7.701 |   5.057 |    0.255 |     -7.521 |                   0.777 |          2.659 |                 0.000 |
| ('IN', 'Aggressive', 'Buy-and-hold')                                 |  251.000 |   10.951 |  14.047 |    0.366 |    -42.406 |                   3.168 |          0.265 |                 0.398 |
| ('IN', 'Aggressive', 'Clock rules')                                  |  251.000 |   10.332 |  13.006 |    0.341 |    -40.130 |                   2.745 |          0.432 |                 0.000 |
| ('IN', 'Aggressive', 'AI ranking, always on')                        |  251.000 |   11.158 |  14.888 |    0.366 |    -42.406 |                   3.233 |          1.094 |                 0.398 |
| ('IN', 'Aggressive', 'AI ranking, with safety gate')                 |  251.000 |   10.858 |  14.252 |    0.357 |    -42.406 |                   3.055 |          0.460 |                 0.398 |
| ('IN', 'Aggressive', 'Perfect foresight (upper bound)')              |  251.000 |   10.776 |  12.507 |    0.382 |    -33.258 |                   3.213 |          0.636 |                 0.000 |
| ('IN', 'Aggressive', 'Half foresight (upper bound)')                 |  251.000 |   10.549 |  12.724 |    0.361 |    -36.819 |                   2.979 |          0.704 |                 0.000 |
| ('IN', 'Aggressive', 'All Weather (Bridgewater-style)')              |  251.000 |    9.661 |   7.770 |    0.419 |     -9.271 |                   2.663 |          0.770 |                 0.000 |
| ('IN', 'Aggressive', 'All Weather (Bridgewater-style), unlevered')   |  251.000 |    9.062 |   5.613 |    0.457 |     -5.655 |                   2.263 |          0.515 |                 0.000 |
| ('IN', 'Aggressive', 'Buy-and-hold (frozen v2 S0)')                  |  251.000 |   10.951 |  14.047 |    0.366 |    -42.406 |                   3.168 |          0.265 |                 0.398 |
| ('IN', 'Aggressive', 'Output-gap cycle rules (frozen v2 S1)')        |  251.000 |   10.639 |  11.274 |    0.400 |    -31.215 |                   3.235 |          2.358 |                 0.000 |
| ('IN', 'Aggressive', 'AI model (frozen v2 S2)')                      |  251.000 |    9.948 |  13.329 |    0.310 |    -42.410 |                   2.359 |          0.397 |                 0.398 |
| ('IN', 'Aggressive', 'Benchmark 60/40')                              |  251.000 |   10.162 |  12.722 |    0.333 |    -36.336 |                   2.623 |          0.251 |                 0.000 |
| ('IN', 'Aggressive', 'Benchmark Diversified 60/20')                  |  251.000 |   10.669 |  12.559 |    0.373 |    -37.715 |                   3.106 |          0.265 |                 0.000 |
| ('IN', 'Aggressive', 'Benchmark Permanent')                          |  251.000 |   10.173 |   6.652 |    0.550 |    -12.204 |                   3.222 |          0.249 |                 0.000 |
| ('IN', 'Aggressive', 'Benchmark 1/N')                                |  251.000 |    9.118 |   6.094 |    0.433 |    -12.934 |                   2.286 |          0.299 |                 0.000 |
| ('IN', 'Aggressive', 'Benchmark Risk parity')                        |  251.000 |    7.701 |   5.057 |    0.255 |     -7.521 |                   1.034 |          2.659 |                 0.000 |
