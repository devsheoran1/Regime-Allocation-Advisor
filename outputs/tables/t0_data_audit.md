# Table 0. Data audit (spec section 2c)

Generated 2026-12-08 02:42 by `05_audit.py` from the raw files in `data/` (cut-off 2026-11-30).
Rules fixed in advance in DECISIONS.md (D5, D6, D13, D16); post-hoc audit fixes disclosed in D17. Detail tables: `t0a`–`t0l` CSVs in this folder.

**Market series:** 74 audited: 48 OK, 23 WARN, 3 FAIL.  
**Macro series:** 42 audited: 35 OK, 6 WARN, 1 FAIL.  
**Checksums:** 57 files match, 0 mismatch, 0 not listed.

## 1. Coverage, gaps, stale prices, outliers (per series)

Missing % counts weekdays (Mon-Fri) without a value, so exchange holidays count as missing (2-4% is normal). Longest gap is in weekdays, ignoring each series' first and last month. Stale = longest run of identical closes. Outliers = daily |r| > 15% (monthly series: > 4 robust SD).

| series                     | description                                       | source      | first      | last       |   pct_missing |   longest_gap |   stale_max |   outliers | reconciliation   | status   | notes                                                                                                    |
|:---------------------------|:--------------------------------------------------|:------------|:-----------|:-----------|--------------:|--------------:|------------:|-----------:|:-----------------|:---------|:---------------------------------------------------------------------------------------------------------|
| VFINX                      | US equity fund (S&P 500)                          | Yahoo       | 1995-01-03 | 2026-11-30 |          3.53 |             4 |           0 |          0 | OK               | OK       |                                                                                                          |
| VGTSX                      | Intl equity fund                                  | Yahoo       | 1996-04-29 | 2026-11-30 |          3.56 |             4 |           0 |          0 | n/a              | OK       |                                                                                                          |
| VEIEX                      | EM equity fund                                    | Yahoo       | 1995-01-03 | 2026-11-30 |          3.53 |             4 |           5 |          0 | OK               | WARN     | stale run 5                                                                                              |
| VGSIX                      | US REIT fund                                      | Yahoo       | 1996-05-13 | 2026-11-30 |          3.56 |             4 |           0 |          5 | OK               | OK       |                                                                                                          |
| VUSTX                      | Long Treasury fund                                | Yahoo       | 1995-01-03 | 2026-11-30 |          3.53 |             4 |           0 |          0 | OK               | OK       |                                                                                                          |
| VFITX                      | Interm. Treasury fund                             | Yahoo       | 1995-01-03 | 2026-11-30 |          3.53 |             4 |           5 |          0 | n/a              | WARN     | stale run 5                                                                                              |
| VWESX                      | Long IG credit fund                               | Yahoo       | 1995-01-03 | 2026-11-30 |          3.53 |             4 |           5 |          0 | n/a              | WARN     | stale run 5                                                                                              |
| VWEHX                      | High-yield fund                                   | Yahoo       | 1995-01-03 | 2026-11-30 |          3.53 |             4 |          15 |          0 | WARN             | FAIL     | stale run 15; recon WARN: VWEHX vs HYG                                                                   |
| GC=F                       | Gold front-month future                           | Yahoo       | 2000-08-30 | 2026-11-30 |          3.81 |             3 |           0 |          0 | OK               | OK       |                                                                                                          |
| SPY                        | S&P 500 ETF                                       | Yahoo       | 1995-01-03 | 2026-11-30 |          3.53 |             4 |           0 |          0 | OK               | OK       |                                                                                                          |
| EFA                        | EAFE ETF                                          | Yahoo       | 2001-08-27 | 2026-11-30 |          3.63 |             2 |           0 |          1 | n/a              | OK       |                                                                                                          |
| EEM                        | EM ETF                                            | Yahoo       | 2003-04-14 | 2026-11-30 |          3.57 |             2 |           0 |          3 | n/a              | OK       |                                                                                                          |
| VNQ                        | US REIT ETF                                       | Yahoo       | 2004-09-29 | 2026-11-30 |          3.56 |             2 |           0 |          5 | OK               | OK       |                                                                                                          |
| TLT                        | 20y+ Treasury ETF                                 | Yahoo       | 2002-07-30 | 2026-11-30 |          3.56 |             2 |           0 |          0 | OK               | OK       |                                                                                                          |
| IEF                        | 7-10y Treasury ETF                                | Yahoo       | 2002-07-30 | 2026-11-30 |          3.56 |             2 |           0 |          0 | n/a              | OK       |                                                                                                          |
| LQD                        | IG credit ETF                                     | Yahoo       | 2002-07-30 | 2026-11-30 |          3.56 |             2 |           0 |          0 | n/a              | OK       |                                                                                                          |
| HYG                        | High-yield ETF                                    | Yahoo       | 2007-04-11 | 2026-11-30 |          3.55 |             2 |           0 |          0 | WARN             | WARN     | recon WARN: VWEHX vs HYG                                                                                 |
| GLD                        | Gold ETF                                          | Yahoo       | 2004-11-18 | 2026-11-30 |          3.58 |             2 |           0 |          0 | OK               | OK       |                                                                                                          |
| ^VIX                       | VIX                                               | Yahoo       | 1995-01-03 | 2026-11-30 |          3.50 |             4 |           0 |          0 | n/a              | OK       |                                                                                                          |
| ^TNX                       | 10y Treasury yield x10                            | Yahoo       | 1995-01-03 | 2026-11-30 |          3.74 |             4 |           0 |          0 | n/a              | OK       |                                                                                                          |
| ^IRX                       | 13w T-bill yield                                  | Yahoo       | 1995-01-03 | 2026-11-30 |          3.74 |             4 |           0 |          0 | n/a              | OK       |                                                                                                          |
| ^GDAXI                     | DAX (TR, EUR)                                     | Yahoo       | 1995-01-02 | 2026-11-30 |          2.83 |             3 |           0 |          0 | WARN             | WARN     | recon WARN: DAX (EUR) vs EZU in EUR                                                                      |
| ^GDAXIP                    | DAX price index (EUR)                             | Yahoo       | 2013-03-05 | 2026-11-30 |          2.90 |             3 |           0 |          0 | n/a              | OK       |                                                                                                          |
| ^STOXX50E                  | Euro Stoxx 50 (price, EUR)                        | Yahoo       | 2007-03-30 | 2026-11-30 |          3.90 |             4 |           0 |          0 | n/a              | OK       |                                                                                                          |
| EZU                        | MSCI EMU ETF (USD)                                | Yahoo       | 2000-07-31 | 2026-11-30 |          3.61 |             4 |           0 |          0 | WARN             | WARN     | recon WARN: DAX (EUR) vs EZU in EUR                                                                      |
| IEV                        | Europe ETF (USD)                                  | Yahoo       | 2000-07-28 | 2026-11-30 |          3.61 |             4 |           0 |          0 | OK               | OK       |                                                                                                          |
| ^BSESN                     | Sensex (price, INR)                               | Yahoo       | 1997-07-01 | 2026-11-30 |          5.60 |             3 |           0 |          1 | n/a              | OK       |                                                                                                          |
| ^NSEI                      | Nifty 50 (price, INR, Yahoo)                      | Yahoo       | 2007-09-17 | 2026-11-30 |          6.03 |             3 |           0 |          1 | OK               | OK       |                                                                                                          |
| INDA                       | MSCI India ETF (USD)                              | Yahoo       | 2012-02-03 | 2026-11-30 |          3.62 |             2 |           0 |          1 | WARN             | WARN     | 1 unconfirmed >15% move(s); recon WARN: Nifty 50 TRI in USD vs INDA; recon WARN: MSCI India NETR vs INDA |
| EURUSD=X                   | USD per EUR                                       | Yahoo       | 2003-12-01 | 2026-11-30 |          0.57 |            11 |           0 |          1 | WARN             | FAIL     | gap 11 weekdays to 2008-08-26; 1 suspected error(s); recon WARN: EURUSD=X (Yahoo) vs DEXUSEU (Fed H.10)  |
| INR=X                      | INR per USD                                       | Yahoo       | 2003-12-01 | 2026-11-30 |          0.62 |            17 |           0 |          0 | WARN             | WARN     | gap 17 weekdays to 2008-08-26; recon WARN: INR=X (Yahoo) vs DEXINUS (Fed H.10)                           |
| EURINR=X                   | INR per EUR                                       | Yahoo       | 2003-12-01 | 2026-11-30 |          0.58 |            17 |           0 |          0 | n/a              | WARN     | gap 17 weekdays to 2008-08-26                                                                            |
| ^INDIAVIX                  | India VIX                                         | Yahoo       | 2008-03-03 | 2026-11-30 |          6.13 |             3 |           0 |          0 | n/a              | OK       |                                                                                                          |
| ^SPGSCI                    | S&P GSCI (Yahoo)                                  | Yahoo       | 1995-01-03 | 2026-11-30 |          3.53 |             4 |           0 |          0 | WARN             | WARN     | recon WARN: ^SPGSCI vs GSG                                                                               |
| PCRIX                      | PIMCO Commodity Real Return fund                  | Yahoo       | 2002-07-01 | 2026-11-30 |          3.56 |             2 |           0 |          0 | WARN             | WARN     | recon WARN: PCRIX vs GSG                                                                                 |
| DBC                        | DB commodity ETF                                  | Yahoo       | 2006-02-06 | 2026-11-30 |          3.57 |             2 |           0 |          0 | n/a              | OK       |                                                                                                          |
| GSG                        | GSCI commodity ETF                                | Yahoo       | 2006-07-21 | 2026-11-30 |          3.58 |             2 |           0 |          0 | WARN             | WARN     | recon WARN: PCRIX vs GSG; recon WARN: ^SPGSCI vs GSG                                                     |
| RWX                        | Intl REIT ETF                                     | Yahoo       | 2006-12-19 | 2026-11-30 |          3.61 |             2 |           0 |          0 | n/a              | OK       |                                                                                                          |
| VNQI                       | Global ex-US REIT ETF                             | Yahoo       | 2010-11-01 | 2026-11-30 |          3.62 |             2 |           0 |          0 | n/a              | OK       |                                                                                                          |
| PSP                        | Listed private equity ETF                         | Yahoo       | 2006-10-24 | 2026-11-30 |          3.60 |             2 |           0 |          1 | n/a              | OK       |                                                                                                          |
| IGF                        | Global infrastructure ETF                         | Yahoo       | 2007-12-12 | 2026-11-30 |          3.60 |             2 |           0 |          0 | n/a              | OK       |                                                                                                          |
| MERFX                      | Merger arbitrage fund                             | Yahoo       | 1995-01-03 | 2026-11-30 |          3.53 |             4 |           7 |          0 | n/a              | WARN     | stale run 7                                                                                              |
| QAI                        | Hedge multi-strategy ETF                          | Yahoo       | 2009-03-25 | 2026-11-30 |          3.58 |             2 |           0 |          0 | n/a              | OK       |                                                                                                          |
| ^PUT                       | Cboe PutWrite index                               | Yahoo       | 1996-08-02 | 2026-11-30 |          3.65 |             4 |           0 |          2 | OK               | WARN     | 1 suspected error(s); 1 unconfirmed >15% move(s)                                                         |
| VIPSX                      | TIPS fund                                         | Yahoo       | 2000-06-29 | 2026-11-30 |          3.61 |             4 |           7 |          0 | n/a              | WARN     | stale run 7                                                                                              |
| BWX                        | Intl Treasury ETF (USD)                           | Yahoo       | 2007-10-11 | 2026-11-30 |          3.59 |             2 |           0 |          0 | WARN             | WARN     | recon WARN: Bund 10y proxy in USD vs BWX                                                                 |
| ^GSPC                      | S&P 500 price index                               | Yahoo       | 1995-01-03 | 2026-11-30 |          3.53 |             4 |           0 |          0 | n/a              | OK       |                                                                                                          |
| ^SP500TR                   | S&P 500 total return index                        | Yahoo       | 1995-01-03 | 2026-11-30 |          3.53 |             4 |           0 |          0 | OK               | OK       |                                                                                                          |
| nifty50_tri                | Nifty 50 total return (INR, NSE)                  | NSE Indices | 1999-06-30 | 2026-11-30 |          5.12 |             3 |           0 |          1 | OK, WARN         | WARN     | recon WARN: Nifty 50 TRI in USD vs INDA                                                                  |
| nifty50_price              | Nifty 50 price (INR, NSE)                         | NSE Indices | 1995-01-01 | 2026-11-30 |          5.32 |             5 |           0 |          1 | OK               | OK       |                                                                                                          |
| gsec10y_tri                | Nifty 10y benchmark G-Sec total return (INR, NSE) | NSE Indices | 2011-01-03 | 2026-11-30 |          3.11 |             2 |           0 |          0 | n/a              | OK       |                                                                                                          |
| gsec10y_clean              | Nifty 10y benchmark G-Sec clean price (INR, NSE)  | NSE Indices | 2018-01-01 | 2026-11-30 |          5.55 |             2 |           0 |          0 | n/a              | OK       |                                                                                                          |
| Cboe PUT                   | Cboe S&P 500 PutWrite (official file)             | Cboe        | 2007-01-03 | 2026-11-30 |          3.56 |             2 |           0 |          0 | OK               | OK       |                                                                                                          |
| Cboe BXM                   | Cboe S&P 500 BuyWrite (official file)             | Cboe        | 2002-03-22 | 2026-11-30 |          3.60 |             2 |           0 |          0 | n/a              | OK       |                                                                                                          |
| DEXUSEU                    | USD per EUR, Fed H.10 noon rate                   | FRED/H.10   | 1999-01-04 | 2026-11-23 |          3.88 |             2 |           0 |          0 | WARN             | WARN     | recon WARN: EURUSD=X (Yahoo) vs DEXUSEU (Fed H.10)                                                       |
| DEXINUS                    | INR per USD, Fed H.10 noon rate                   | FRED/H.10   | 1995-01-03 | 2026-11-23 |          3.86 |             2 |          11 |          0 | WARN             | FAIL     | stale run 11; recon WARN: INR=X (Yahoo) vs DEXINUS (Fed H.10)                                            |
| KF_MKT                     | Ken French US market (TR)                         | Ken French  | 1995-01-03 | 2026-09-30 |          3.54 |             4 |           0 |          0 | OK, WARN         | WARN     | ends 2026-09-30; recon WARN: MSCI World NETR vs Ken French market                                        |
| MSCI USA NETR              | MSCI USA net TR (USD)                             | MSCI        | 2000-12-29 | 2026-11-30 |          0.00 |             0 |           0 |          1 | OK               | OK       | 1 month(s) > 4 robust SD                                                                                 |
| MSCI USA STRD              | MSCI USA price (USD)                              | MSCI        | 1997-01-31 | 2026-11-30 |          0.00 |             0 |           0 |          1 | n/a              | OK       | 1 month(s) > 4 robust SD                                                                                 |
| MSCI Europe NETR           | MSCI Europe net TR (USD)                          | MSCI        | 2000-12-29 | 2026-11-30 |          0.00 |             0 |           0 |          1 | OK               | OK       | 1 month(s) > 4 robust SD                                                                                 |
| MSCI Europe STRD           | MSCI Europe price (USD)                           | MSCI        | 1997-01-31 | 2026-11-30 |          0.00 |             0 |           0 |          1 | n/a              | OK       | 1 month(s) > 4 robust SD                                                                                 |
| MSCI India NETR            | MSCI India net TR (USD)                           | MSCI        | 2000-12-29 | 2026-11-30 |          0.00 |             0 |           0 |          3 | OK, WARN         | WARN     | 3 month(s) > 4 robust SD; recon WARN: MSCI India NETR vs INDA                                            |
| MSCI India STRD            | MSCI India price (USD)                            | MSCI        | 1997-01-31 | 2026-11-30 |          0.00 |             0 |           0 |          2 | n/a              | OK       | 2 month(s) > 4 robust SD                                                                                 |
| MSCI World NETR            | MSCI World net TR (USD)                           | MSCI        | 2000-12-29 | 2026-11-30 |          0.00 |             0 |           0 |          1 | WARN             | WARN     | 1 month(s) > 4 robust SD; recon WARN: MSCI World NETR vs Ken French market                               |
| MSCI World STRD            | MSCI World price (USD)                            | MSCI        | 1997-01-31 | 2026-11-30 |          0.00 |             0 |           0 |          1 | n/a              | OK       | 1 month(s) > 4 robust SD                                                                                 |
| MSCI Emerging Markets NETR | MSCI Emerging Markets net TR (USD)                | MSCI        | 2000-12-29 | 2026-11-30 |          0.00 |             0 |           0 |          1 | OK               | OK       | 1 month(s) > 4 robust SD                                                                                 |
| MSCI Emerging Markets STRD | MSCI Emerging Markets price (USD)                 | MSCI        | 1997-01-31 | 2026-11-30 |          0.00 |             0 |           0 |          2 | n/a              | OK       | 2 month(s) > 4 robust SD                                                                                 |
| MSCI India NETR INR        | MSCI India net TR (INR)                           | MSCI        | 2000-12-29 | 2026-11-30 |          0.00 |             0 |           0 |          3 | OK               | OK       | 3 month(s) > 4 robust SD                                                                                 |
| MSCI Europe NETR EUR       | MSCI Europe net TR (EUR)                          | MSCI        | 2000-12-29 | 2026-11-30 |          0.00 |             0 |           0 |          2 | n/a              | OK       | 2 month(s) > 4 robust SD                                                                                 |
| Nareit Equity TR           | FTSE Nareit Equity REITs total return             | Nareit      | 1995-01-31 | 2026-11-30 |          0.00 |             0 |           0 |          6 | OK               | OK       | 6 month(s) > 4 robust SD                                                                                 |
| Nareit Equity PR           | FTSE Nareit Equity REITs price                    | Nareit      | 1995-01-31 | 2026-11-30 |          0.00 |             0 |           0 |          6 | n/a              | OK       | 6 month(s) > 4 robust SD                                                                                 |
| Nareit All REITs TR        | FTSE Nareit All REITs total return                | Nareit      | 1995-01-31 | 2026-11-30 |          0.00 |             0 |           0 |          6 | n/a              | OK       | 6 month(s) > 4 robust SD                                                                                 |
| AQR TSMOM                  | AQR time-series momentum, excess return           | AQR         | 1995-01-31 | 2026-05-29 |          0.00 |             0 |           0 |          0 | n/a              | WARN     | ends 2026-05-29                                                                                          |
| Bund10y TR proxy           | 10y Bund, yield-based TR (EUR)                    | Bundesbank  | 1997-09-30 | 2026-11-30 |          0.00 |             0 |           0 |          0 | WARN             | WARN     | recon WARN: Bund 10y proxy in USD vs BWX                                                                 |

## 2. Cross-source reconciliation (monthly returns, common sample)

OK = corr >= 0.98 and |annualised gap| <= 1.0 pp (0.3 pp for the same index from two vendors). WARN = corr >= 0.95 or gap within twice the limit. FAIL otherwise.

| pair                                   | start      | end        |   months |   corr |   ann_a |   ann_b |   gap_pp |   tracking_err_pp |   limit_pp | status   | note                                                             |
|:---------------------------------------|:-----------|:-----------|---------:|-------:|--------:|--------:|---------:|------------------:|-----------:|:---------|:-----------------------------------------------------------------|
| VFINX vs SPY                           | 1995-02-28 | 2026-11-30 |      382 |  0.999 |  10.904 |  10.910 |   -0.006 |             0.825 |      0.300 | OK       | same index (S&P 500 TR), fund vs ETF; fee gap ~5 bp              |
| VFINX vs ^SP500TR                      | 1995-02-28 | 2026-11-30 |      382 |  1.000 |  10.904 |  11.027 |   -0.123 |             0.097 |      0.300 | OK       | fund vs its index; expense ratio 14 bp                           |
| VFINX vs Ken French market             | 1995-02-28 | 2026-09-30 |      380 |  0.989 |  11.103 |  11.284 |   -0.182 |             2.319 |      1.000 | OK       | S&P 500 vs whole CRSP market (small caps)                        |
| DAX (EUR) vs EZU in EUR                | 2004-01-31 | 2026-11-30 |      275 |  0.926 |   8.437 |   6.747 |    1.689 |             6.509 |      1.000 | WARN     | Germany vs MSCI EMU; same currency after conversion              |
| Nifty 50 TRI in USD vs INDA            | 2012-03-31 | 2026-11-30 |      177 |  0.965 |   7.898 |   6.015 |    1.883 |             5.382 |      1.000 | WARN     | Nifty 50 vs MSCI India; INDA fee 65 bp                           |
| VGSIX vs Nareit Equity TR              | 1996-06-30 | 2026-11-30 |      366 |  0.996 |   8.876 |   9.321 |   -0.445 |             1.684 |      1.000 | OK       | MSCI US REIT vs FTSE Nareit Equity                               |
| VNQ vs Nareit Equity TR                | 2004-10-31 | 2026-11-30 |      266 |  0.996 |   7.417 |   7.844 |   -0.427 |             1.855 |      1.000 | OK       | MSCI US IMI REIT 25/50 vs FTSE Nareit Equity                     |
| VUSTX vs TLT                           | 2002-08-31 | 2026-11-30 |      292 |  0.992 |   3.504 |   3.451 |    0.053 |             2.249 |      1.000 | OK       | active long Treasury fund vs 20y+ index ETF                      |
| GLD vs GC=F                            | 2004-12-31 | 2026-11-30 |      264 |  0.992 |   9.498 |   9.989 |   -0.491 |             2.169 |      1.000 | OK       | spot gold (ETF, 40 bp fee) vs front-month future                 |
| PCRIX vs GSG                           | 2006-08-31 | 2026-11-30 |      244 |  0.855 |   1.359 |  -2.187 |    3.546 |            12.098 |      1.000 | FAIL     | Bloomberg Commodity + TIPS collateral vs S&P GSCI (energy-heavy) |
| Bund 10y proxy in USD vs BWX           | 2007-11-30 | 2026-11-30 |      229 |  0.688 |   0.448 |   0.258 |    0.190 |             8.259 |      1.000 | WARN     | German 10y vs global ex-US Treasuries, both unhedged USD         |
| Nifty 50 (NSE) vs ^NSEI (Yahoo)        | 2007-10-31 | 2026-11-30 |      230 |  1.000 |   8.991 |   8.991 |   -0.000 |             0.571 |      0.300 | OK       | same index, two vendors                                          |
| MSCI USA NETR vs SPY                   | 2001-01-31 | 2026-11-30 |      311 |  0.998 |   8.253 |   8.775 |   -0.522 |             0.891 |      1.000 | OK       | MSCI USA vs S&P 500                                              |
| MSCI Europe NETR vs IEV                | 2001-01-31 | 2026-11-30 |      311 |  0.988 |   5.403 |   5.109 |    0.294 |             2.791 |      1.000 | OK       | IEV tracks S&P Europe 350                                        |
| MSCI India NETR vs INDA                | 2012-03-31 | 2026-11-30 |      177 |  0.977 |   7.181 |   6.015 |    1.166 |             4.244 |      0.300 | WARN     | INDA tracks MSCI India (fee 65 bp)                               |
| MSCI EM NETR vs VEIEX                  | 2001-01-31 | 2026-11-30 |      311 |  0.982 |   8.594 |   8.017 |    0.577 |             3.949 |      1.000 | OK       | VEIEX tracks FTSE EM since 2013                                  |
| MSCI World NETR vs Ken French market   | 2001-01-31 | 2026-09-30 |      309 |  0.972 |   7.463 |   9.379 |   -1.916 |             3.637 |      1.000 | WARN     | world vs US market                                               |
| MSCI India NETR vs Nifty 50 TRI in USD | 2004-01-31 | 2026-11-30 |      275 |  0.983 |   9.637 |  10.115 |   -0.479 |             4.678 |      1.000 | OK       | MSCI India vs Nifty 50                                           |
| MSCI India NETR INR vs Nifty 50 TRI    | 2001-01-31 | 2026-11-30 |      311 |  0.986 |  13.248 |  13.930 |   -0.682 |             3.556 |      1.000 | OK       | both in INR: MSCI India (~85% of free float) vs Nifty 50         |
| ^PUT (Yahoo) vs Cboe PUT               | 2007-02-28 | 2026-11-30 |      238 |  1.000 |   6.969 |   6.969 |   -0.000 |             0.167 |      0.300 | OK       | same index, two vendors                                          |
| EURUSD=X (Yahoo) vs DEXUSEU (Fed H.10) | 2004-01-31 | 2026-11-30 |      275 |  0.978 |  -0.614 |  -0.632 |    0.018 |             1.856 |      0.300 | WARN     | same rate, two vendors (close vs noon)                           |
| INR=X (Yahoo) vs DEXINUS (Fed H.10)    | 2004-01-31 | 2026-11-30 |      275 |  0.937 |   3.165 |   3.159 |    0.006 |             2.565 |      0.300 | WARN     | same rate, two vendors (close vs noon)                           |
| VWEHX vs HYG                           | 2007-05-31 | 2026-11-30 |      235 |  0.906 |   5.313 |   4.678 |    0.635 |             4.422 |      1.000 | WARN     | active HY fund vs HY index ETF                                   |
| ^SPGSCI vs GSG                         | 2006-08-31 | 2026-11-30 |      244 |  0.978 |   1.328 |  -2.187 |    3.515 |             4.844 |      1.000 | WARN     | what is ^SPGSCI: excess/spot vs TR (GSG is TR minus fees)        |

## 3. Price vs total return

| index                                   | start      | end        |   months |   ann_TR |   ann_PR |   gap_pp | note                            |
|:----------------------------------------|:-----------|:-----------|---------:|---------:|---------:|---------:|:--------------------------------|
| Nifty 50                                | 1999-07-31 | 2026-11-30 |      329 |    13.43 |    11.94 |     1.49 | equity, dividends ~1.2-1.5%/yr  |
| Nifty 50 (TRI vs Yahoo ^NSEI)           | 2007-10-31 | 2026-11-30 |      230 |    10.28 |     8.99 |     1.29 | what the old pipeline used      |
| S&P 500                                 | 1995-02-28 | 2026-11-30 |      382 |    11.03 |     9.02 |     2.01 | equity, dividends ~1.5-2%/yr    |
| DAX                                     | 2013-04-30 | 2026-11-30 |      164 |     9.02 |     5.87 |     3.15 | DAX is a performance (TR) index |
| FTSE Nareit Equity                      | 1995-02-28 | 2026-11-30 |      382 |     9.66 |     4.37 |     5.29 | REIT income is large            |
| India 10y G-Sec                         | 2018-02-28 | 2026-11-30 |      106 |     5.93 |    -0.91 |     6.85 | bond coupon income              |
| MSCI USA (net TR vs price)              | 2001-01-31 | 2026-11-30 |      311 |     8.25 |     6.87 |     1.38 | MSCI methodology                |
| MSCI Europe (net TR vs price)           | 2001-01-31 | 2026-11-30 |      311 |     5.40 |     2.59 |     2.82 | MSCI methodology                |
| MSCI India (net TR vs price)            | 2001-01-31 | 2026-11-30 |      311 |    10.31 |     8.87 |     1.44 | MSCI methodology                |
| MSCI World (net TR vs price)            | 2001-01-31 | 2026-11-30 |      311 |     7.25 |     5.34 |     1.91 | MSCI methodology                |
| MSCI Emerging Markets (net TR vs price) | 2001-01-31 | 2026-11-30 |      311 |     8.59 |     6.03 |     2.56 | MSCI methodology                |

## 4. Daily |return| > 15% and monthly outliers

| series                     | date       |   ret_pct |   next_day_pct | second   |   second_move_pct | verdict                       | clipped_by_25pct_rule   |
|:---------------------------|:-----------|----------:|---------------:|:---------|------------------:|:------------------------------|:------------------------|
| VGSIX                      | 2008-10-28 |     16.98 |          -3.11 | VNQ      |             15.64 | confirmed real                | False                   |
| VGSIX                      | 2008-11-24 |     18.44 |           1.77 | VNQ      |             17.01 | confirmed real                | False                   |
| VGSIX                      | 2008-12-01 |    -19.32 |          13.43 | VNQ      |            -19.51 | confirmed real                | False                   |
| VGSIX                      | 2009-03-23 |     16.88 |          -8.58 | VNQ      |             16.17 | confirmed real                | False                   |
| VGSIX                      | 2020-03-16 |    -17.95 |           6.03 | VNQ      |            -17.73 | confirmed real                | False                   |
| EFA                        | 2008-10-13 |     15.89 |          -2.06 | VGTSX    |             12.14 | confirmed real                | False                   |
| EEM                        | 2008-10-13 |     22.77 |          -4.98 | VEIEX    |             14.66 | confirmed real                | False                   |
| EEM                        | 2008-10-15 |    -16.17 |           4.91 | VEIEX    |            -11.85 | confirmed real                | False                   |
| EEM                        | 2008-10-28 |     20.93 |          -3.17 | VEIEX    |             13.25 | confirmed real                | False                   |
| VNQ                        | 2008-10-28 |     15.64 |          -3.54 | VGSIX    |             16.98 | confirmed real                | False                   |
| VNQ                        | 2008-11-24 |     17.01 |           1.58 | VGSIX    |             18.44 | confirmed real                | False                   |
| VNQ                        | 2008-12-01 |    -19.51 |          13.28 | VGSIX    |            -19.32 | confirmed real                | False                   |
| VNQ                        | 2009-03-23 |     16.17 |          -7.71 | VGSIX    |             16.88 | confirmed real                | False                   |
| VNQ                        | 2020-03-16 |    -17.73 |           5.78 | VGSIX    |            -17.95 | confirmed real                | False                   |
| ^BSESN                     | 2009-05-18 |     17.34 |           0.12 | ^NSEI    |             17.74 | confirmed real                | False                   |
| ^NSEI                      | 2009-05-18 |     17.74 |          -0.11 | ^BSESN   |             17.34 | confirmed real                | False                   |
| INDA                       | 2020-03-16 |    -15.44 |           9.98 | ^NSEI    |             -7.61 | not confirmed                 | False                   |
| EURUSD=X                   | 2008-12-08 |     17.31 |         -13.35 | EURINR=X |              1.21 | suspected error               | False                   |
| PSP                        | 2008-10-13 |     18.38 |           2.52 | SPY      |             14.52 | confirmed real                | False                   |
| ^PUT                       | 2020-03-13 |     35.31 |         -28.38 | ^GSPC    |              9.29 | suspected error               | True                    |
| ^PUT                       | 2020-03-16 |    -28.38 |           5.83 | ^GSPC    |            -11.98 | not confirmed                 | True                    |
| nifty50_tri                | 2009-05-18 |     17.74 |          -0.11 | ^NSEI    |             17.74 | confirmed real                | False                   |
| nifty50_price              | 2009-05-18 |     17.74 |          -0.11 | ^NSEI    |             17.74 | confirmed real                | False                   |
| MSCI USA NETR              | 2008-10-31 |    -17.15 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI USA STRD              | 2008-10-31 |    -17.25 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI Europe NETR           | 2008-10-31 |    -21.24 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI Europe STRD           | 2008-10-31 |    -21.32 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI India NETR            | 2008-10-31 |    -28.48 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI India NETR            | 2009-05-31 |     36.68 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI India NETR            | 2020-03-31 |    -25.13 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI India STRD            | 2008-10-31 |    -28.56 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI India STRD            | 2009-05-31 |     36.63 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI World NETR            | 2008-10-31 |    -18.96 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI World STRD            | 2008-10-31 |    -19.05 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI Emerging Markets NETR | 2008-10-31 |    -27.37 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI Emerging Markets STRD | 1998-08-31 |    -29.29 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI Emerging Markets STRD | 2008-10-31 |    -27.50 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI India NETR INR        | 2008-10-31 |    -24.69 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI India NETR INR        | 2009-05-31 |     28.70 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI India NETR INR        | 2020-03-31 |    -21.52 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI Europe NETR EUR       | 2002-09-30 |    -13.82 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| MSCI Europe NETR EUR       | 2020-03-31 |    -14.35 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit Equity TR           | 2008-10-31 |    -31.67 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit Equity TR           | 2008-11-30 |    -23.06 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit Equity TR           | 2009-01-31 |    -17.31 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit Equity TR           | 2009-02-28 |    -20.82 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit Equity TR           | 2009-04-30 |     31.02 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit Equity TR           | 2020-03-31 |    -21.92 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit Equity PR           | 2008-10-31 |    -31.91 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit Equity PR           | 2008-11-30 |    -23.60 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit Equity PR           | 2009-01-31 |    -17.52 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit Equity PR           | 2009-02-28 |    -21.28 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit Equity PR           | 2009-04-30 |     30.50 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit Equity PR           | 2020-03-31 |    -22.50 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit All REITs TR        | 2008-10-31 |    -30.23 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit All REITs TR        | 2008-11-30 |    -21.51 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit All REITs TR        | 2009-01-31 |    -16.49 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit All REITs TR        | 2009-02-28 |    -19.46 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit All REITs TR        | 2009-04-30 |     27.97 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |
| Nareit All REITs TR        | 2020-03-31 |    -20.85 |         nan    |          |            nan    | monthly > 4 robust SD (check) | False                   |

## 5. Stale-price runs (>= 5 identical closes; monthly series >= 3 identical month-ends)

| series   | start      | end        |   days |
|:---------|:-----------|:-----------|-------:|
| VEIEX    | 1995-09-01 | 1995-09-08 |      5 |
| VFITX    | 2006-12-14 | 2006-12-20 |      5 |
| VWESX    | 1999-10-05 | 1999-10-11 |      5 |
| VWEHX    | 1995-01-13 | 1995-01-20 |      6 |
| VWEHX    | 1995-03-24 | 1995-03-30 |      5 |
| VWEHX    | 1995-09-14 | 1995-09-20 |      5 |
| VWEHX    | 1995-09-22 | 1995-09-28 |      5 |
| VWEHX    | 1995-10-04 | 1995-10-11 |      6 |
| VWEHX    | 1995-10-20 | 1995-10-30 |      7 |
| VWEHX    | 1995-11-08 | 1995-11-17 |      8 |
| VWEHX    | 1995-11-20 | 1995-11-29 |      7 |
| VWEHX    | 1996-04-22 | 1996-04-29 |      6 |
| VWEHX    | 1996-05-20 | 1996-05-28 |      6 |
| VWEHX    | 1996-09-16 | 1996-09-23 |      6 |
| VWEHX    | 1996-10-09 | 1996-10-15 |      5 |
| VWEHX    | 1996-12-11 | 1996-12-17 |      5 |
| VWEHX    | 1997-01-14 | 1997-01-20 |      5 |
| VWEHX    | 1997-01-21 | 1997-01-30 |      8 |
| VWEHX    | 1997-04-22 | 1997-04-28 |      5 |
| VWEHX    | 1997-05-14 | 1997-05-21 |      6 |
| VWEHX    | 1997-06-17 | 1997-06-23 |      5 |
| VWEHX    | 1997-10-20 | 1997-10-24 |      5 |
| VWEHX    | 1997-11-06 | 1997-11-13 |      6 |
| VWEHX    | 1997-11-14 | 1997-11-21 |      6 |
| VWEHX    | 1997-12-22 | 1997-12-30 |      6 |
| VWEHX    | 1998-01-09 | 1998-01-21 |      8 |
| VWEHX    | 1998-04-03 | 1998-04-09 |      5 |
| VWEHX    | 1998-04-13 | 1998-04-17 |      5 |
| VWEHX    | 1998-04-20 | 1998-04-24 |      5 |
| VWEHX    | 1998-05-01 | 1998-05-07 |      5 |
| VWEHX    | 1998-05-29 | 1998-06-10 |      9 |
| VWEHX    | 1998-06-18 | 1998-06-25 |      6 |
| VWEHX    | 1998-07-07 | 1998-07-21 |     11 |
| VWEHX    | 1999-01-06 | 1999-01-13 |      6 |
| VWEHX    | 1999-03-24 | 1999-03-30 |      5 |
| VWEHX    | 1999-04-21 | 1999-04-28 |      6 |
| VWEHX    | 1999-05-18 | 1999-05-24 |      5 |
| VWEHX    | 1999-06-30 | 1999-07-07 |      5 |
| VWEHX    | 1999-09-15 | 1999-09-21 |      5 |
| VWEHX    | 1999-10-01 | 1999-10-12 |      8 |
| VWEHX    | 1999-10-21 | 1999-10-27 |      5 |
| VWEHX    | 1999-11-05 | 1999-11-12 |      6 |
| VWEHX    | 1999-11-19 | 1999-11-26 |      5 |
| VWEHX    | 1999-12-20 | 1999-12-27 |      5 |
| VWEHX    | 2000-02-09 | 2000-02-18 |      8 |
| VWEHX    | 2000-02-29 | 2000-03-13 |     10 |
| VWEHX    | 2000-03-15 | 2000-03-21 |      5 |
| VWEHX    | 2000-06-23 | 2000-06-29 |      5 |
| VWEHX    | 2000-06-30 | 2000-07-11 |      7 |
| VWEHX    | 2000-07-20 | 2000-07-27 |      6 |
| VWEHX    | 2001-02-09 | 2001-02-16 |      6 |
| VWEHX    | 2001-08-08 | 2001-08-14 |      5 |
| VWEHX    | 2001-10-19 | 2001-10-25 |      5 |
| VWEHX    | 2002-02-07 | 2002-02-13 |      5 |
| VWEHX    | 2002-03-20 | 2002-03-26 |      5 |
| VWEHX    | 2002-04-03 | 2002-04-09 |      5 |
| VWEHX    | 2002-11-07 | 2002-11-13 |      5 |
| VWEHX    | 2003-01-13 | 2003-01-17 |      5 |
| VWEHX    | 2003-09-18 | 2003-09-29 |      8 |
| VWEHX    | 2003-10-01 | 2003-10-07 |      5 |
| VWEHX    | 2003-11-14 | 2003-11-20 |      5 |
| VWEHX    | 2004-01-13 | 2004-01-20 |      5 |
| VWEHX    | 2004-03-08 | 2004-03-12 |      5 |
| VWEHX    | 2004-04-05 | 2004-04-12 |      5 |
| VWEHX    | 2004-08-06 | 2004-08-17 |      8 |
| VWEHX    | 2004-08-31 | 2004-09-08 |      6 |
| VWEHX    | 2004-09-14 | 2004-09-22 |      7 |
| VWEHX    | 2004-09-30 | 2004-10-06 |      5 |
| VWEHX    | 2004-11-17 | 2004-11-24 |      6 |
| VWEHX    | 2004-12-16 | 2004-12-23 |      6 |
| VWEHX    | 2005-01-21 | 2005-01-27 |      5 |
| VWEHX    | 2005-02-14 | 2005-02-18 |      5 |
| VWEHX    | 2005-03-01 | 2005-03-08 |      6 |
| VWEHX    | 2005-06-10 | 2005-06-21 |      8 |
| VWEHX    | 2005-06-22 | 2005-06-28 |      5 |
| VWEHX    | 2005-07-20 | 2005-07-27 |      6 |
| VWEHX    | 2005-08-12 | 2005-08-19 |      6 |
| VWEHX    | 2005-08-31 | 2005-09-14 |     10 |
| VWEHX    | 2005-12-14 | 2005-12-23 |      8 |
| VWEHX    | 2006-01-24 | 2006-01-30 |      5 |
| VWEHX    | 2006-01-31 | 2006-02-06 |      5 |
| VWEHX    | 2006-02-07 | 2006-02-16 |      8 |
| VWEHX    | 2006-03-20 | 2006-03-28 |      7 |
| VWEHX    | 2006-03-31 | 2006-04-06 |      5 |
| VWEHX    | 2006-04-12 | 2006-04-27 |     11 |
| VWEHX    | 2006-04-28 | 2006-05-11 |     10 |
| VWEHX    | 2006-07-07 | 2006-07-13 |      5 |
| VWEHX    | 2006-07-14 | 2006-07-27 |     10 |
| VWEHX    | 2006-08-04 | 2006-08-16 |      9 |
| VWEHX    | 2006-08-18 | 2006-08-30 |      9 |
| VWEHX    | 2006-09-06 | 2006-09-12 |      5 |
| VWEHX    | 2006-09-13 | 2006-09-20 |      6 |
| VWEHX    | 2006-10-13 | 2006-10-23 |      7 |
| VWEHX    | 2006-12-20 | 2006-12-28 |      6 |
| VWEHX    | 2007-01-05 | 2007-01-16 |      7 |
| VWEHX    | 2007-02-07 | 2007-02-13 |      5 |
| VWEHX    | 2007-04-05 | 2007-04-13 |      6 |
| VWEHX    | 2007-04-23 | 2007-04-27 |      5 |
| VWEHX    | 2007-04-30 | 2007-05-04 |      5 |
| VWEHX    | 2007-05-07 | 2007-05-21 |     11 |
| VWEHX    | 2007-06-12 | 2007-06-19 |      6 |
| VWEHX    | 2007-09-06 | 2007-09-12 |      5 |
| VWEHX    | 2007-12-19 | 2007-12-28 |      7 |
| VWEHX    | 2008-04-07 | 2008-04-11 |      5 |
| VWEHX    | 2009-10-30 | 2009-11-09 |      7 |
| VWEHX    | 2009-11-19 | 2009-11-27 |      6 |
| VWEHX    | 2010-01-07 | 2010-01-15 |      7 |
| VWEHX    | 2010-03-17 | 2010-03-25 |      7 |
| VWEHX    | 2010-04-21 | 2010-05-03 |      9 |
| VWEHX    | 2010-12-15 | 2010-12-22 |      6 |
| VWEHX    | 2011-02-08 | 2011-02-15 |      6 |
| VWEHX    | 2011-02-28 | 2011-03-09 |      8 |
| VWEHX    | 2011-04-14 | 2011-04-20 |      5 |
| VWEHX    | 2011-05-06 | 2011-05-13 |      6 |
| VWEHX    | 2011-12-13 | 2011-12-19 |      5 |
| VWEHX    | 2012-02-10 | 2012-02-17 |      6 |
| VWEHX    | 2012-03-08 | 2012-03-14 |      5 |
| VWEHX    | 2012-04-18 | 2012-04-24 |      5 |
| VWEHX    | 2012-09-14 | 2012-09-20 |      5 |
| VWEHX    | 2012-12-21 | 2012-12-28 |      5 |
| VWEHX    | 2013-01-10 | 2013-01-22 |      8 |
| VWEHX    | 2013-02-14 | 2013-02-21 |      5 |
| VWEHX    | 2013-03-12 | 2013-03-27 |     12 |
| VWEHX    | 2013-03-28 | 2013-04-08 |      7 |
| VWEHX    | 2013-04-15 | 2013-04-22 |      6 |
| VWEHX    | 2013-05-14 | 2013-05-21 |      6 |
| VWEHX    | 2013-09-05 | 2013-09-11 |      5 |
| VWEHX    | 2013-11-18 | 2013-11-25 |      6 |
| VWEHX    | 2013-12-09 | 2013-12-13 |      5 |
| VWEHX    | 2013-12-16 | 2013-12-30 |     10 |
| VWEHX    | 2014-01-16 | 2014-01-23 |      5 |
| VWEHX    | 2014-03-11 | 2014-03-18 |      6 |
| VWEHX    | 2014-04-04 | 2014-04-25 |     15 |
| VWEHX    | 2014-04-30 | 2014-05-06 |      5 |
| VWEHX    | 2014-05-09 | 2014-05-29 |     14 |
| VWEHX    | 2014-05-30 | 2014-06-06 |      6 |
| VWEHX    | 2014-06-09 | 2014-06-18 |      8 |
| VWEHX    | 2014-06-19 | 2014-06-27 |      7 |
| VWEHX    | 2014-06-30 | 2014-07-08 |      6 |
| VWEHX    | 2014-08-20 | 2014-08-28 |      7 |
| VWEHX    | 2014-11-04 | 2014-11-11 |      6 |
| VWEHX    | 2015-02-06 | 2015-02-13 |      6 |
| VWEHX    | 2015-03-24 | 2015-03-30 |      5 |
| VWEHX    | 2015-04-21 | 2015-04-28 |      6 |
| VWEHX    | 2015-05-14 | 2015-05-22 |      7 |
| VWEHX    | 2015-08-12 | 2015-08-18 |      5 |
| VWEHX    | 2016-07-14 | 2016-07-25 |      8 |
| VWEHX    | 2016-08-16 | 2016-08-29 |     10 |
| VWEHX    | 2016-10-19 | 2016-10-25 |      5 |
| VWEHX    | 2016-11-22 | 2016-11-29 |      5 |
| VWEHX    | 2017-02-13 | 2017-02-17 |      5 |
| VWEHX    | 2017-04-05 | 2017-04-13 |      7 |
| VWEHX    | 2017-06-05 | 2017-06-12 |      6 |
| VWEHX    | 2017-07-20 | 2017-07-28 |      7 |
| VWEHX    | 2017-07-31 | 2017-08-04 |      5 |
| VWEHX    | 2017-08-31 | 2017-09-15 |     11 |
| VWEHX    | 2017-09-18 | 2017-09-25 |      6 |
| VWEHX    | 2017-10-03 | 2017-10-11 |      7 |
| VWEHX    | 2017-10-18 | 2017-10-24 |      5 |
| VWEHX    | 2017-11-30 | 2017-12-06 |      5 |
| VWEHX    | 2017-12-19 | 2017-12-28 |      7 |
| VWEHX    | 2018-03-05 | 2018-03-13 |      7 |
| VWEHX    | 2018-07-12 | 2018-07-23 |      8 |
| VWEHX    | 2018-09-04 | 2018-09-11 |      6 |
| VWEHX    | 2018-09-13 | 2018-09-19 |      5 |
| VWEHX    | 2018-09-20 | 2018-09-27 |      6 |
| VWEHX    | 2019-04-17 | 2019-04-29 |      8 |
| VWEHX    | 2019-07-11 | 2019-07-17 |      5 |
| VWEHX    | 2019-10-23 | 2019-10-29 |      5 |
| VWEHX    | 2019-11-08 | 2019-11-18 |      7 |
| VWEHX    | 2019-12-18 | 2019-12-30 |      8 |
| VWEHX    | 2020-01-09 | 2020-01-22 |      9 |
| VWEHX    | 2020-02-12 | 2020-02-20 |      6 |
| VWEHX    | 2020-08-05 | 2020-08-11 |      5 |
| VWEHX    | 2020-08-14 | 2020-08-21 |      6 |
| VWEHX    | 2020-09-09 | 2020-09-15 |      5 |
| VWEHX    | 2020-10-16 | 2020-10-23 |      6 |
| VWEHX    | 2020-12-04 | 2020-12-10 |      5 |
| VWEHX    | 2020-12-14 | 2020-12-18 |      5 |
| VWEHX    | 2021-01-14 | 2021-01-21 |      5 |
| VWEHX    | 2021-02-09 | 2021-02-17 |      6 |
| VWEHX    | 2021-04-23 | 2021-04-29 |      5 |
| VWEHX    | 2021-04-30 | 2021-05-06 |      5 |
| VWEHX    | 2021-06-10 | 2021-06-16 |      5 |
| VWEHX    | 2021-06-17 | 2021-06-23 |      5 |
| VWEHX    | 2021-07-22 | 2021-07-29 |      6 |
| VWEHX    | 2021-07-30 | 2021-08-05 |      5 |
| VWEHX    | 2021-08-10 | 2021-08-20 |      9 |
| VWEHX    | 2021-09-01 | 2021-09-13 |      8 |
| VWEHX    | 2021-10-21 | 2021-10-28 |      6 |
| VWEHX    | 2022-02-15 | 2022-02-23 |      6 |
| VWEHX    | 2023-04-21 | 2023-04-27 |      5 |
| VWEHX    | 2023-06-08 | 2023-06-14 |      5 |
| VWEHX    | 2023-09-06 | 2023-09-13 |      6 |
| VWEHX    | 2024-05-08 | 2024-05-14 |      5 |
| VWEHX    | 2024-06-18 | 2024-06-27 |      7 |
| VWEHX    | 2024-09-05 | 2024-09-11 |      5 |
| VWEHX    | 2024-10-08 | 2024-10-14 |      5 |
| VWEHX    | 2024-10-23 | 2024-10-30 |      6 |
| VWEHX    | 2024-10-31 | 2024-11-06 |      5 |
| VWEHX    | 2024-12-04 | 2024-12-11 |      6 |
| VWEHX    | 2024-12-19 | 2024-12-30 |      7 |
| VWEHX    | 2025-01-17 | 2025-01-24 |      5 |
| VWEHX    | 2025-02-18 | 2025-02-24 |      5 |
| VWEHX    | 2025-05-01 | 2025-05-09 |      7 |
| VWEHX    | 2025-05-14 | 2025-05-20 |      5 |
| VWEHX    | 2025-06-04 | 2025-06-10 |      5 |
| VWEHX    | 2025-07-14 | 2025-07-18 |      5 |
| VWEHX    | 2025-07-22 | 2025-07-29 |      6 |
| VWEHX    | 2025-08-04 | 2025-08-12 |      7 |
| VWEHX    | 2025-08-13 | 2025-08-19 |      5 |
| VWEHX    | 2025-09-11 | 2025-09-24 |     10 |
| VWEHX    | 2025-09-30 | 2025-10-07 |      6 |
| VWEHX    | 2025-12-08 | 2025-12-18 |      9 |
| VWEHX    | 2025-12-19 | 2025-12-29 |      6 |
| VWEHX    | 2026-01-05 | 2026-01-16 |     10 |
| VWEHX    | 2026-01-21 | 2026-01-27 |      5 |
| VWEHX    | 2026-04-21 | 2026-04-27 |      5 |
| VWEHX    | 2026-08-04 | 2026-08-12 |      7 |
| MERFX    | 2002-03-25 | 2002-04-01 |      5 |
| MERFX    | 2005-08-02 | 2005-08-08 |      5 |
| MERFX    | 2009-12-14 | 2009-12-18 |      5 |
| MERFX    | 2010-12-03 | 2010-12-09 |      5 |
| MERFX    | 2011-02-09 | 2011-02-15 |      5 |
| MERFX    | 2012-02-27 | 2012-03-02 |      5 |
| MERFX    | 2017-03-07 | 2017-03-13 |      5 |
| MERFX    | 2017-04-05 | 2017-04-11 |      5 |
| MERFX    | 2019-08-27 | 2019-09-03 |      5 |
| MERFX    | 2023-06-30 | 2023-07-07 |      5 |
| MERFX    | 2023-09-26 | 2023-10-04 |      7 |
| MERFX    | 2025-03-24 | 2025-03-28 |      5 |
| VIPSX    | 2000-09-27 | 2000-10-05 |      7 |
| VIPSX    | 2000-12-07 | 2000-12-13 |      5 |
| DEXINUS  | 1995-06-13 | 1995-06-20 |      6 |
| DEXINUS  | 1996-08-12 | 1996-08-20 |      7 |
| DEXINUS  | 1996-08-26 | 1996-08-30 |      5 |
| DEXINUS  | 1996-09-23 | 1996-10-02 |      8 |
| DEXINUS  | 1999-01-06 | 1999-01-12 |      5 |
| DEXINUS  | 1999-03-15 | 1999-03-26 |     10 |
| DEXINUS  | 1999-03-30 | 1999-04-05 |      5 |
| DEXINUS  | 1999-05-04 | 1999-05-13 |      8 |
| DEXINUS  | 1999-05-19 | 1999-05-25 |      5 |
| DEXINUS  | 1999-12-16 | 1999-12-30 |     11 |
| DEXINUS  | 2000-01-03 | 2000-01-10 |      6 |
| DEXINUS  | 2003-08-26 | 2003-09-02 |      5 |
| DEXINUS  | 2003-12-08 | 2003-12-15 |      6 |

## 6. Time zones: why cross-region statistics use weekly or monthly returns

| market       |   daily_same_day |   daily_vs_US_previous_day |   weekly |   monthly |
|:-------------|-----------------:|---------------------------:|---------:|----------:|
| Nifty 50 TRI |            0.221 |                      0.216 |    0.435 |     0.511 |
| DAX          |            0.561 |                      0.183 |    0.745 |     0.773 |

Same-day daily correlation with the US understates co-movement because India and Europe close before New York; the previous-day US return carries part of it. Weekly and monthly correlations don't have this problem, so no same-day cross-region signal is used.

## 6b. Smoothing check: daily vs monthly volatility (2006+)

A ratio well below 1 means daily returns understate risk (stale/rounded NAVs or slow-trading bonds). The baseline pipeline estimates volatility from daily returns, so a low ratio makes an asset look safer than it is.

| series   |   vol_daily |   vol_monthly |   ratio |   pct_zero_days |   lag1_autocorr_daily |
|:---------|------------:|--------------:|--------:|----------------:|----------------------:|
| VFINX    |      19.325 |        15.074 |   1.282 |           0.437 |                -0.122 |
| VGTSX    |      19.589 |        17.168 |   1.141 |           2.567 |                -0.051 |
| VEIEX    |      21.605 |        19.888 |   1.086 |           1.483 |                 0.000 |
| VGSIX    |      29.419 |        21.760 |   1.352 |           1.312 |                -0.175 |
| VUSTX    |      13.071 |        12.273 |   1.065 |           4.811 |                -0.020 |
| VFITX    |       4.788 |         4.587 |   1.044 |          14.071 |                -0.018 |
| VWESX    |      10.872 |        10.611 |   1.025 |           6.731 |                 0.005 |
| VWEHX    |       5.093 |         7.893 |   0.645 |          41.034 |                 0.353 |
| GC=F     |      18.756 |        17.384 |   1.079 |           0.475 |                -0.012 |
| SPY      |      19.232 |        15.038 |   1.279 |           0.247 |                -0.104 |
| EFA      |      21.277 |        16.899 |   1.259 |           0.742 |                -0.112 |
| EEM      |      28.032 |        20.806 |   1.347 |           0.685 |                -0.124 |
| VNQ      |      28.782 |        21.701 |   1.326 |           0.494 |                -0.162 |
| TLT      |      14.717 |        13.808 |   1.066 |           0.437 |                -0.029 |
| IEF      |       6.808 |         6.571 |   1.036 |           0.856 |                -0.030 |
| LQD      |       8.582 |         8.027 |   1.069 |           1.103 |                 0.001 |
| HYG      |      10.785 |        10.149 |   1.063 |           1.518 |                 0.000 |
| GLD      |      18.598 |        17.517 |   1.062 |           0.323 |                -0.020 |

## 7. Currency effect (unhedged conversion at the same-day FX close)

| asset               | start      | end        |   ann_local |   ann_USD |   currency_effect_pp |   vol_local |   vol_USD |
|:--------------------|:-----------|:-----------|------------:|----------:|---------------------:|------------:|----------:|
| Nifty 50 TRI        | 2004-01-31 | 2026-11-30 |       13.60 |     10.12 |                -3.49 |       20.85 |     25.46 |
| DAX                 | 2004-01-31 | 2026-11-30 |        8.44 |      7.79 |                -0.65 |       17.16 |     21.08 |
| India 10y G-Sec TRI | 2011-02-28 | 2026-11-30 |        6.37 |      1.72 |                -4.65 |        4.25 |      8.78 |

## 8. Macro series: coverage and publication lag (look-ahead control)

Every macro input is lagged by `pub_lag_months` before it can enter a signal. Full list with sources in `data/processed/macro_catalog.csv`.

| series                       | description                                     | source           | freq   | first      | last       |   obs |   pub_lag_months | vintages                      | status   | notes                                                                                                                                          |
|:-----------------------------|:------------------------------------------------|:-----------------|:-------|:-----------|:-----------|------:|-----------------:|:------------------------------|:---------|:-----------------------------------------------------------------------------------------------------------------------------------------------|
| CPIAUCSL                     | US CPI                                          | FRED             | M      | 1995-01-01 | 2026-10-01 |   381 |                1 | ALFRED                        | OK       |                                                                                                                                                |
| UNRATE                       | US unemployment rate                            | FRED             | M      | 1995-01-01 | 2026-11-01 |   382 |                1 | ALFRED                        | OK       |                                                                                                                                                |
| INDPRO                       | US industrial production                        | FRED             | M      | 1995-01-01 | 2026-10-01 |   382 |                1 | ALFRED                        | OK       |                                                                                                                                                |
| GDPC1                        | US real GDP                                     | FRED             | Q      | 1995-01-01 | 2026-07-01 |   127 |                2 | ALFRED                        | OK       |                                                                                                                                                |
| CFNAI                        | Chicago Fed activity index                      | FRED             | M      | 1995-01-01 | 2026-10-01 |   382 |                1 | ALFRED                        | OK       |                                                                                                                                                |
| PCEPILFE                     | US core PCE price index                         | FRED             | M      | 1995-01-01 | 2026-10-01 |   382 |                1 | no                            | OK       |                                                                                                                                                |
| GACDFSA066MSFRBPHI           | Philly Fed mfg activity                         | FRED             | M      | 1995-01-01 | 2026-11-01 |   383 |                0 | no (survey, not revised much) | OK       |                                                                                                                                                |
| GACDISA066MSFRBNY            | Empire State mfg conditions                     | FRED             | M      | 2001-07-01 | 2026-11-01 |   305 |                0 | no                            | OK       |                                                                                                                                                |
| BACTSAMFRBDAL                | Dallas Fed mfg activity                         | FRED             | M      | 2004-06-01 | 2026-11-01 |   270 |                0 | no                            | OK       |                                                                                                                                                |
| ISM PMI (DBnomics)           | ISM manufacturing PMI, 2020+ (dashboard only)   | DBnomics         | M      | 2020-05-01 | 2025-12-01 |    68 |                0 | no                            | FAIL     | last period ends 2025-12-31 (334 days before cut-off); 4 value(s) outside [25, 75]: 2025-09 = 11.1, 2025-10 = 10, 2025-11 = 10, 2025-12 = 10.3 |
| ISM new orders SA (DBnomics) | ISM new orders, SA                              | DBnomics         | M      | 2021-01-01 | 2025-12-01 |    60 |                0 | no                            | WARN     | last period ends 2025-12-31 (334 days before cut-off)                                                                                          |
| Philly SPF CPI next qtr      | SPF median CPI forecast, next quarter           | Philadelphia Fed | Q      | 1981-08-15 | 2026-11-15 |   182 |                0 | real-time survey              | OK       |                                                                                                                                                |
| Philly SPF unemp next qtr    | SPF median unemployment, next quarter           | Philadelphia Fed | Q      | 1968-11-15 | 2026-11-15 |   233 |                0 | real-time survey              | OK       |                                                                                                                                                |
| Philly SPF real GDP next qtr | SPF median real GDP level, next quarter         | Philadelphia Fed | Q      | 1968-11-15 | 2026-11-15 |   233 |                0 | real-time survey              | OK       |                                                                                                                                                |
| BAA10Y                       | Baa - 10y spread                                | FRED             | D      | 1995-01-03 | 2026-11-30 |  7977 |                0 | n/a (market)                  | OK       |                                                                                                                                                |
| T10Y2Y                       | 10y - 2y slope                                  | FRED             | D      | 1995-01-03 | 2026-11-30 |  7983 |                0 | n/a (market)                  | OK       |                                                                                                                                                |
| NFCI                         | Chicago Fed financial conditions                | FRED             | W      | 1995-01-06 | 2026-11-27 |  1665 |                0 | revised weekly                | OK       |                                                                                                                                                |
| SAHMREALTIME                 | Sahm rule, real-time                            | FRED             | M      | 1995-01-01 | 2026-11-01 |   382 |                1 | real-time by construction     | OK       |                                                                                                                                                |
| USREC                        | NBER recessions (evaluation only)               | FRED             | M      | 1995-01-01 | 2026-11-01 |   383 |               12 | evaluation only               | OK       | evaluation only, never a feature                                                                                                               |
| EA HICP y/y                  | Euro-area HICP inflation                        | Eurostat         | M      | 1997-01-01 | 2026-11-01 |   359 |                1 | flash/final, small revisions  | OK       |                                                                                                                                                |
| EA core HICP y/y             | Euro-area HICP ex energy & food                 | Eurostat         | M      | 2000-12-01 | 2026-11-01 |   312 |                1 | small revisions               | OK       |                                                                                                                                                |
| EA unemployment              | Euro-area unemployment rate                     | Eurostat         | M      | 2000-01-01 | 2026-10-01 |   322 |                1 | revised                       | OK       |                                                                                                                                                |
| EA industrial production     | Euro-area IP (B-D)                              | Eurostat         | M      | 1991-01-01 | 2026-09-01 |   429 |                2 | revised                       | OK       |                                                                                                                                                |
| EA ESI                       | EC Economic Sentiment Indicator                 | Eurostat/EC      | M      | 1980-01-01 | 2026-11-01 |   563 |                0 | barely revised                | OK       |                                                                                                                                                |
| EA industry confidence       | EC industry confidence                          | Eurostat/EC      | M      | 1980-01-01 | 2026-11-01 |   563 |                0 | barely revised                | OK       |                                                                                                                                                |
| ECB SPF HICP 12m             | ECB SPF inflation expectation, 1y ahead         | ECB              | Q      | 1999-12-01 | 2026-09-01 |   109 |                0 | real-time survey              | OK       |                                                                                                                                                |
| ECB SPF GDP ~1y              | ECB SPF real GDP growth expectation (~1y ahead) | ECB              | Q      | 1999-07-01 | 2026-10-01 |   110 |                0 | real-time survey              | OK       |                                                                                                                                                |
| ECB SPF unemp 12m            | ECB SPF unemployment expectation, 1y            | ECB              | Q      | 1999-11-01 | 2026-11-01 |   110 |                0 | real-time survey              | OK       |                                                                                                                                                |
| ECB SPF HICP long-term       | ECB SPF long-term inflation expectation         | ECB              | Q      | 1999-01-01 | 2026-10-01 |   106 |                0 | real-time survey              | OK       |                                                                                                                                                |
| ECBDFR                       | ECB deposit rate                                | FRED             | D      | 1999-01-01 | 2026-11-30 | 10196 |                0 | n/a                           | OK       |                                                                                                                                                |
| OECD CLI G4E                 | OECD CLI big-4 euro area                        | OECD             | M      | 1990-01-01 | 2026-11-01 |   443 |                1 | revised (latest vintage only) | OK       |                                                                                                                                                |
| Bund 10y yield               | 10y Bund yield (Svensson)                       | Bundesbank       | D      | 1997-08-07 | 2026-11-30 |  7442 |                0 | n/a                           | OK       |                                                                                                                                                |
| OECD CLI India               | OECD CLI India                                  | OECD             | M      | 1994-04-01 | 2026-11-01 |   392 |                1 | revised (latest vintage only) | OK       |                                                                                                                                                |
| OECD CLI USA                 | OECD CLI US                                     | OECD             | M      | 1990-01-01 | 2026-11-01 |   443 |                1 | revised (latest vintage only) | OK       |                                                                                                                                                |
| India CPI (IMF)              | India CPI index (IMF IFS)                       | IMF/DBnomics     | M      | 1957-01-01 | 2025-06-01 |   822 |                1 | latest only                   | WARN     | last period ends 2025-06-30 (518 days before cut-off)                                                                                          |
| India IP (IMF)               | India IP index (IMF IFS)                        | IMF/DBnomics     | M      | 1971-01-01 | 2024-10-01 |   646 |                2 | latest only                   | WARN     | last period ends 2024-10-31 (760 days before cut-off)                                                                                          |
| India policy rate (IMF)      | RBI policy rate (IMF IFS)                       | IMF/DBnomics     | M      | 2005-12-01 | 2017-07-01 |    74 |                0 | n/a                           | WARN     | last period ends 2017-07-31 (3409 days before cut-off)                                                                                         |
| India 10y yield (IMF)        | India G-sec yield (IMF IFS)                     | IMF/DBnomics     | M      | 1960-01-01 | 2017-05-01 |   461 |                0 | n/a                           | WARN     | last period ends 2017-05-31 (3470 days before cut-off)                                                                                         |
| INDIRLTLT01STM               | India 10y yield (OECD via FRED)                 | FRED             | M      | 2011-12-01 | 2026-10-01 |   179 |                1 | n/a                           | OK       |                                                                                                                                                |
| INDCPIALLMINMEI              | India CPI (OECD via FRED)                       | FRED             | M      | 1995-01-01 | 2025-03-01 |   363 |                1 | latest only                   | WARN     | last period ends 2025-03-31 (609 days before cut-off)                                                                                          |
| IRSTCI01INM156N              | India call money rate (OECD via FRED)           | FRED             | M      | 1995-01-01 | 2026-10-01 |   382 |                1 | n/a                           | OK       |                                                                                                                                                |
| Richmond mfg composite       | Richmond Fed mfg composite                      | Richmond Fed     | M      | 1993-11-01 | 2026-11-01 |   397 |                0 | no                            | OK       |                                                                                                                                                |

### ALFRED: how big are revisions? (first release vs value as of the cut-off, observations since 2000)

| series   |   vintages | first_vintage   |   median_pub_lag_days |   mean_abs_revision |   max_abs_revision | unit                 |
|:---------|-----------:|:----------------|----------------------:|--------------------:|-------------------:|:---------------------|
| GDPC1    |        421 | 1991-12-04      |                119.00 |                1.15 |               6.47 | pp annualised growth |
| CPIAUCSL |        671 | 1972-07-21      |                 45.00 |                0.89 |               3.77 | pp annualised growth |
| UNRATE   |        801 | 1960-03-15      |                 34.00 |                0.05 |               0.20 | level                |
| INDPRO   |       1226 | 1927-01-26      |                 45.00 |                3.86 |              23.81 | pp annualised growth |
| PAYEMS   |        861 | 1955-05-06      |                 34.00 |                0.62 |               5.50 | pp annualised growth |
| CFNAI    |        184 | 2011-05-23      |                 55.00 |                0.23 |               2.23 | level                |

### IMF WEO historical forecasts (parsed from `data/manual/weohistorical.xlsx`)

| variable        | region   |   vintages | first_vintage   | last_vintage   |   current_year_forecasts |
|:----------------|:---------|-----------:|:----------------|:---------------|-------------------------:|
| real GDP growth | EA       |         46 | 2000-04-15      | 2022-10-15     |                       45 |
| real GDP growth | IND      |         66 | 1990-04-15      | 2022-10-15     |                       66 |
| real GDP growth | USA      |         66 | 1990-04-15      | 2022-10-15     |                       66 |
| CPI inflation   | EA       |         47 | 1999-10-15      | 2022-10-15     |                       46 |
| CPI inflation   | IND      |         66 | 1990-04-15      | 2022-10-15     |                       66 |
| CPI inflation   | USA      |         66 | 1990-04-15      | 2022-10-15     |                       66 |

## 9. Checksums

All 57 raw files listed in `data/**/SHA256.txt` match their checksums.
