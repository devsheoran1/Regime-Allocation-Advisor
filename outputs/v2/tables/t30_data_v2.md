# t30 v2 data audit (T1, DECISIONS D37-D38)

Same grading as t0 (D13, D16, D17): stale run >= 10 FAIL, 5-9 WARN; daily |r| > 15% checked against a second source.
Yield and implied-vol levels are not put through the % return outlier rule (D17b).

## New series

| series              | what                                                                           | source     | first      | last       |   obs |   % missing weekdays |   longest gap |   max stale run |   outliers >15% | status   | why                                      |
|:--------------------|:-------------------------------------------------------------------------------|:-----------|:-----------|:-----------|------:|---------------------:|--------------:|----------------:|----------------:|:---------|:-----------------------------------------|
| VFISX               | Vanguard Short-Term Treasury fund (US short)                                   | Yahoo      | 1995-01-03 | 2026-11-30 |  8031 |                 3.53 |             4 |              21 |               0 | FAIL     | stale run 21                             |
| VFITX               | Vanguard Interm. Treasury fund (US medium; v1 series)                          | Yahoo      | 1995-01-03 | 2026-11-30 |  8031 |                 3.53 |             4 |               5 |               0 | WARN     | stale run 5                              |
| VUSTX               | Vanguard Long-Term Treasury fund (US long; v1 series)                          | Yahoo      | 1995-01-03 | 2026-11-30 |  8031 |                 3.53 |             4 |               0 |               0 | OK       |                                          |
| GLD                 | SPDR Gold Shares (global gold)                                                 | Yahoo      | 2004-11-18 | 2026-11-30 |  5542 |                 3.58 |             2 |               0 |               0 | OK       |                                          |
| MERFX               | Merger Fund (merger arb)                                                       | Yahoo      | 1995-01-03 | 2026-11-30 |  8031 |                 3.53 |             4 |               7 |               0 | WARN     | stale run 7                              |
| ARBFX               | Arbitrage Fund R (merger arb)                                                  | Yahoo      | 2000-09-18 | 2026-11-30 |  6589 |                 3.61 |             4 |              11 |               2 | FAIL     | stale run 11; 2 unconfirmed >15% move(s) |
| CVSIX               | Calamos Market Neutral Income A (relative-value arb, convertible-arb heritage) | Yahoo      | 1995-01-03 | 2026-11-30 |  8031 |                 3.53 |             4 |               6 |               0 | WARN     | stale run 6                              |
| Bund 2y yield       | Bundesbank Svensson 2y par yield (%)                                           | Bundesbank | 1997-08-07 | 2026-11-30 |  7442 |                 2.69 |             3 |               0 |               0 | OK       |                                          |
| Bund 5y yield       | Bundesbank Svensson 5y par yield (%)                                           | Bundesbank | 1997-08-07 | 2026-11-30 |  7442 |                 2.69 |             3 |               0 |               0 | OK       |                                          |
| VSTOXX              | VSTOXX implied vol (STOXX file)                                                | STOXX      | 1999-01-04 | 2026-11-30 |  7106 |                 2.40 |             3 |               0 |               0 | OK       |                                          |
| India VIX           | India VIX (Yahoo, v1 snapshot)                                                 | Yahoo      | 2008-03-03 | 2026-11-30 |  4591 |                 6.13 |             3 |               0 |               0 | OK       |                                          |
| NSE 4-8y G-Sec      | Nifty 4-8 yr G-Sec index (NSE, price)                                          | NSE        | 2018-01-01 | 2026-11-30 |  2207 |                 5.55 |             2 |               0 |               0 | OK       |                                          |
| NSE Composite G-Sec | Nifty Composite G-sec index (NSE, price)                                       | NSE        | 2018-01-01 | 2026-11-30 |  2207 |                 5.55 |             2 |               0 |               0 | OK       |                                          |

## Daily moves above 15%

|    | series   | date       |   ret_pct |   next_day_pct | second   |   second_move_pct | verdict       | clipped_by_25pct_rule   |
|---:|:---------|:-----------|----------:|---------------:|:---------|------------------:|:--------------|:------------------------|
|  0 | ARBFX    | 2001-01-03 |     16.75 |           0.79 | MERFX    |              0.45 | not confirmed | False                   |
|  1 | ARBFX    | 2001-04-05 |     19.95 |          -8.47 | MERFX    |              0.71 | not confirmed | False                   |

## Checksums (data/SHA256.txt)

| file                              | sha256              | status   |
|:----------------------------------|:--------------------|:---------|
| prices_daily.csv                  | 8667990121d29a9d... | match    |
| yahoo_v2/yahoo_v2_daily.csv       | c2ca7931ab0e2c06... | match    |
| bundesbank/bund2y_yield_daily.csv | 8f93185e0ea4759a... | match    |
| bundesbank/bund5y_yield_daily.csv | c3a87fbd22ddd9bc... | match    |
| stoxx/h_v2tx.txt                  | dd6930273340379a... | match    |
| nifty/gsec_4_8y_raw.json          | 17ab3e8ed9e4984f... | match    |
| nifty/gsec_8_13y_raw.json         | 833d72191704e0c8... | match    |
| nifty/gsec_11_15y_raw.json        | 3a58c3719ea6c072... | match    |
| nifty/gsec_15plus_raw.json        | 2bf44f3ea301e031... | match    |
| nifty/gsec_composite_raw.json     | e36b3fedc7e29a5d... | match    |
| nifty/rate_1d_raw.json            | d288ea9a42a15d4b... | match    |

## Regional monthly coverage (home currency)

|                | what                              | first month   | last month   |   months |
|:---------------|:----------------------------------|:--------------|:-------------|---------:|
| ('US', 'EQ')   | Home equity                       | 2001-01       | 2026-11      |  311.000 |
| ('US', 'BD_S') | Short govt bond                   | 1995-02       | 2026-11      |  382.000 |
| ('US', 'BD_M') | Medium govt bond                  | 1995-02       | 2026-11      |  382.000 |
| ('US', 'BD_L') | Long govt bond                    | 1995-02       | 2026-11      |  382.000 |
| ('US', 'COMM') | Commodities (PCRIX)               | 2002-08       | 2026-11      |  292.000 |
| ('US', 'GOLD') | Gold (GLD)                        | 2004-12       | 2026-11      |  264.000 |
| ('US', 'ALT')  | Alternatives (arb blend)          | 2000-10       | 2026-11      |  314.000 |
| ('US', 'CASH') | Home cash                         | 1995-02       | 2026-11      |  382.000 |
| ('US', 'ALL')  | first month with every held asset | 2004-12       |              |  nan     |
| ('EU', 'EQ')   | Home equity                       | 2001-01       | 2026-11      |  311.000 |
| ('EU', 'BD_S') | Short govt bond                   | 1997-09       | 2026-11      |  351.000 |
| ('EU', 'BD_M') | Medium govt bond                  | 1997-09       | 2026-11      |  351.000 |
| ('EU', 'BD_L') | Long govt bond                    | 1997-09       | 2026-11      |  351.000 |
| ('EU', 'COMM') | Commodities (PCRIX)               | 2002-08       | 2026-11      |  292.000 |
| ('EU', 'GOLD') | Gold (GLD)                        | 2004-12       | 2026-11      |  264.000 |
| ('EU', 'ALT')  | Alternatives (arb blend)          | 2000-10       | 2026-11      |  314.000 |
| ('EU', 'CASH') | Home cash                         | 1995-02       | 2026-11      |  382.000 |
| ('EU', 'ALL')  | first month with every held asset | 2004-12       |              |  nan     |
| ('IN', 'EQ')   | Home equity                       | 2001-01       | 2026-11      |  311.000 |
| ('IN', 'BD_S') | Short govt bond                   | 1995-02       | 2026-11      |  382.000 |
| ('IN', 'BD_M') | Medium govt bond                  |               |              |    0.000 |
| ('IN', 'BD_L') | Long govt bond                    | 2005-01       | 2026-11      |  263.000 |
| ('IN', 'COMM') | Commodities (PCRIX)               | 2002-08       | 2026-11      |  292.000 |
| ('IN', 'GOLD') | Gold (GLD)                        | 2004-12       | 2026-11      |  264.000 |
| ('IN', 'ALT')  | Alternatives (arb blend)          | 2000-10       | 2026-11      |  314.000 |
| ('IN', 'CASH') | Home cash                         | 1995-02       | 2026-11      |  382.000 |
| ('IN', 'ALL')  | first month with every held asset | 2005-01       |              |  nan     |


## Notes

- VFISX: flat-NAV runs (up to 21 days, 2013) are cent rounding on a low-vol fund; monthly vol is not understated (monthly/daily vol ratio 0.88). Kept.
- ARBFX: two daily jumps in early 2001 (+16.8%, +20.0%) not confirmed by MERFX and a stale run of 11 days (Jul 2013): graded FAIL under D13, kept because it covers Jan 2001-Nov 2026 as D38 requires; it is 25% of ALT and the flagged days are before the out-of-sample period (they only enter early covariance and training windows).
- VSTOXX (1999+) does not cover the whole EU regime sample (1995+) and India VIX starts 2008: neither is added to the regional GMMs (D38 rule; logged in DECISIONS).
- NSE G-Sec tenor indices: the historical-data endpoint serves only price indices from 2018 (4-8y, 8-13y, 11-15y, 15y+, composite); no 1-3y index is served. India therefore uses the D38 fallback: short = 91-day T-bill return (cash-like proxy), no medium bucket.
