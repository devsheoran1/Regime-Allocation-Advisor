"""Data validation (CAPSTONE_SPEC.md section 2c). Thresholds and grading: DECISIONS.md D5, D6, D13.

Everything here is descriptive: it reads the raw files through src/sources.py and reports.
It does not change any data used by the backtest.
"""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from . import config as C
from . import sources as S

CUTOFF = pd.Timestamp("2026-11-30")
START = pd.Timestamp("1995-01-01")   # study window (DECISIONS D17f)
OUTLIER_DAILY = 0.15
STALE_RUN = 5
CORR_MIN, GAP_MAX, GAP_SAME = 0.98, 1.0, 0.3


# ============================================================================ series registry
def price_series():
    """Daily price/TR levels to audit: name -> (loader, description, second source for outliers)."""
    y = S.yahoo
    reg = {}
    core = {"VFINX": "US equity fund (S&P 500)", "VGTSX": "Intl equity fund", "VEIEX": "EM equity fund",
            "VGSIX": "US REIT fund", "VUSTX": "Long Treasury fund", "VFITX": "Interm. Treasury fund",
            "VWESX": "Long IG credit fund", "VWEHX": "High-yield fund", "GC=F": "Gold front-month future",
            "SPY": "S&P 500 ETF", "EFA": "EAFE ETF", "EEM": "EM ETF", "VNQ": "US REIT ETF", "TLT": "20y+ Treasury ETF",
            "IEF": "7-10y Treasury ETF", "LQD": "IG credit ETF", "HYG": "High-yield ETF", "GLD": "Gold ETF",
            "^VIX": "VIX", "^TNX": "10y Treasury yield x10", "^IRX": "13w T-bill yield",
            "^GDAXI": "DAX (TR, EUR)", "^GDAXIP": "DAX price index (EUR)", "^STOXX50E": "Euro Stoxx 50 (price, EUR)",
            "EZU": "MSCI EMU ETF (USD)", "IEV": "Europe ETF (USD)", "^BSESN": "Sensex (price, INR)",
            "^NSEI": "Nifty 50 (price, INR, Yahoo)", "INDA": "MSCI India ETF (USD)", "EURUSD=X": "USD per EUR",
            "INR=X": "INR per USD", "EURINR=X": "INR per EUR", "^INDIAVIX": "India VIX",
            "^SPGSCI": "S&P GSCI (Yahoo)", "PCRIX": "PIMCO Commodity Real Return fund", "DBC": "DB commodity ETF",
            "GSG": "GSCI commodity ETF", "RWX": "Intl REIT ETF", "VNQI": "Global ex-US REIT ETF",
            "PSP": "Listed private equity ETF", "IGF": "Global infrastructure ETF", "MERFX": "Merger arbitrage fund",
            "QAI": "Hedge multi-strategy ETF", "^PUT": "Cboe PutWrite index", "VIPSX": "TIPS fund",
            "BWX": "Intl Treasury ETF (USD)", "^GSPC": "S&P 500 price index", "^SP500TR": "S&P 500 total return index"}
    second = {"VFINX": "SPY", "SPY": "VFINX", "VGTSX": "EFA", "EFA": "VGTSX", "VEIEX": "EEM", "EEM": "VEIEX",
              "VGSIX": "VNQ", "VNQ": "VGSIX", "VUSTX": "TLT", "TLT": "VUSTX", "VFITX": "IEF", "IEF": "VFITX",
              "VWESX": "LQD", "LQD": "VWESX", "VWEHX": "HYG", "HYG": "VWEHX", "GC=F": "GLD", "GLD": "GC=F",
              "^GDAXI": "^STOXX50E", "^STOXX50E": "^GDAXI", "^GDAXIP": "^GDAXI", "EZU": "IEV", "IEV": "EZU",
              "^BSESN": "^NSEI", "^NSEI": "^BSESN", "INDA": "^NSEI", "^SPGSCI": "GSG", "GSG": "^SPGSCI",
              "DBC": "GSG", "PCRIX": "GSG", "^GSPC": "^SP500TR", "^SP500TR": "^GSPC", "RWX": "VNQI", "VNQI": "RWX",
              "^PUT": "^GSPC", "VIPSX": "TLT", "BWX": "EURUSD=X", "PSP": "SPY", "IGF": "SPY", "QAI": "SPY",
              "MERFX": "SPY", "^VIX": "^GSPC", "EURINR=X": "INR=X", "INR=X": "EURINR=X", "EURUSD=X": "EURINR=X",
              "^INDIAVIX": "^NSEI"}
    have = set(S.yahoo_all().columns)
    for t, d in core.items():
        if t in have:
            reg[t] = (lambda t=t: y(t), d, "Yahoo", second.get(t))
    for n, d, sec in [("nifty50_tri", "Nifty 50 total return (INR, NSE)", "^NSEI"),
                      ("nifty50_price", "Nifty 50 price (INR, NSE)", "^NSEI"),
                      ("gsec10y_tri", "Nifty 10y benchmark G-Sec total return (INR, NSE)", None),
                      ("gsec10y_clean", "Nifty 10y benchmark G-Sec clean price (INR, NSE)", "gsec10y_tri")]:
        reg[n] = (lambda n=n: S.nifty(n), d, "NSE Indices", sec)
    reg["Cboe PUT"] = (lambda: S.cboe("PUT"), "Cboe S&P 500 PutWrite (official file)", "Cboe", "^PUT")
    reg["Cboe BXM"] = (lambda: S.cboe("BXM"), "Cboe S&P 500 BuyWrite (official file)", "Cboe", "^GSPC")
    reg["DEXUSEU"] = (lambda: S.fx_h10("DEXUSEU"), "USD per EUR, Fed H.10 noon rate", "FRED/H.10", "EURUSD=X")
    reg["DEXINUS"] = (lambda: S.fx_h10("DEXINUS"), "INR per USD, Fed H.10 noon rate", "FRED/H.10", "INR=X")
    reg["KF_MKT"] = (lambda: (1 + S.ken_french_market()).cumprod(), "Ken French US market (TR)", "Ken French", "VFINX")
    return reg


def monthly_series():
    reg = {}
    for name in ["USA", "Europe", "India", "World", "Emerging Markets"]:   # EMU code unverified (D17d)
        for v in ["NETR", "STRD"]:
            reg[f"MSCI {name} {v}"] = (lambda n=name, v=v: S.msci(n, v), f"MSCI {name} {'net TR' if v == 'NETR' else 'price'} (USD)", "MSCI")
    reg["MSCI India NETR INR"] = (lambda: S.msci("India", "NETR", "INR"), "MSCI India net TR (INR)", "MSCI")
    reg["MSCI Europe NETR EUR"] = (lambda: S.msci("Europe", "NETR", "EUR"), "MSCI Europe net TR (EUR)", "MSCI")
    reg["Nareit Equity TR"] = (lambda: S.nareit("Equity", "Total", "Index"), "FTSE Nareit Equity REITs total return", "Nareit")
    reg["Nareit Equity PR"] = (lambda: S.nareit("Equity", "Price", "Index"), "FTSE Nareit Equity REITs price", "Nareit")
    reg["Nareit All REITs TR"] = (lambda: S.nareit("All REITs", "Total", "Index"), "FTSE Nareit All REITs total return", "Nareit")
    reg["AQR TSMOM"] = (lambda: (1 + S.aqr_tsmom()["TSMOM"]).cumprod(), "AQR time-series momentum, excess return", "AQR")
    reg["Bund10y TR proxy"] = (lambda: (1 + S.bund_return_monthly()).cumprod(), "10y Bund, yield-based TR (EUR)", "Bundesbank")
    return reg


def macro_series():
    """name -> (loader, description, source, frequency, publication lag in months, vintages?)."""
    f = S.fred
    reg = {
        # US (FRED latest; ALFRED vintages listed separately)
        "CPIAUCSL": (lambda: f("CPIAUCSL"), "US CPI", "FRED", "M", 1, "ALFRED"),
        "UNRATE": (lambda: f("UNRATE"), "US unemployment rate", "FRED", "M", 1, "ALFRED"),
        "INDPRO": (lambda: f("INDPRO"), "US industrial production", "FRED", "M", 1, "ALFRED"),
        "GDPC1": (lambda: f("GDPC1"), "US real GDP", "FRED", "Q", 2, "ALFRED"),
        "CFNAI": (lambda: f("CFNAI"), "Chicago Fed activity index", "FRED", "M", 1, "ALFRED"),
        "PCEPILFE": (lambda: f("PCEPILFE"), "US core PCE price index", "FRED", "M", 1, "no"),
        "GACDFSA066MSFRBPHI": (lambda: f("GACDFSA066MSFRBPHI"), "Philly Fed mfg activity", "FRED", "M", 0, "no (survey, not revised much)"),
        "GACDISA066MSFRBNY": (lambda: f("GACDISA066MSFRBNY"), "Empire State mfg conditions", "FRED", "M", 0, "no"),
        "BACTSAMFRBDAL": (lambda: f("BACTSAMFRBDAL"), "Dallas Fed mfg activity", "FRED", "M", 0, "no"),
        "ISM PMI (DBnomics)": (lambda: S.ism("pmi"), "ISM manufacturing PMI, 2020+ (dashboard only)", "DBnomics", "M", 0, "no"),
        "ISM new orders SA (DBnomics)": (lambda: S.ism("neword", "ISM_neword_sa"), "ISM new orders, SA", "DBnomics", "M", 0, "no"),
        "Philly SPF CPI next qtr": (lambda: S.philly_spf("CPI", "CPI3"), "SPF median CPI forecast, next quarter", "Philadelphia Fed", "Q", 0, "real-time survey"),
        "Philly SPF unemp next qtr": (lambda: S.philly_spf("UNEMP", "UNEMP3"), "SPF median unemployment, next quarter", "Philadelphia Fed", "Q", 0, "real-time survey"),
        "Philly SPF real GDP next qtr": (lambda: S.philly_spf("RGDP", "RGDP3"), "SPF median real GDP level, next quarter", "Philadelphia Fed", "Q", 0, "real-time survey"),
        "BAA10Y": (lambda: f("BAA10Y"), "Baa - 10y spread", "FRED", "D", 0, "n/a (market)"),
        "T10Y2Y": (lambda: f("T10Y2Y"), "10y - 2y slope", "FRED", "D", 0, "n/a (market)"),
        "NFCI": (lambda: f("NFCI"), "Chicago Fed financial conditions", "FRED", "W", 0, "revised weekly"),
        "SAHMREALTIME": (lambda: f("SAHMREALTIME"), "Sahm rule, real-time", "FRED", "M", 1, "real-time by construction"),
        "USREC": (lambda: f("USREC"), "NBER recessions (evaluation only)", "FRED", "M", 12, "evaluation only"),
        # Europe
        "EA HICP y/y": (lambda: S.eurostat("hicp_all_yoy"), "Euro-area HICP inflation", "Eurostat", "M", 1, "flash/final, small revisions"),
        "EA core HICP y/y": (lambda: S.eurostat("hicp_core_yoy"), "Euro-area HICP ex energy & food", "Eurostat", "M", 1, "small revisions"),
        "EA unemployment": (lambda: S.eurostat("unemployment"), "Euro-area unemployment rate", "Eurostat", "M", 1, "revised"),
        "EA industrial production": (lambda: S.eurostat("industrial_production"), "Euro-area IP (B-D)", "Eurostat", "M", 2, "revised"),
        "EA ESI": (lambda: S.eurostat("esi"), "EC Economic Sentiment Indicator", "Eurostat/EC", "M", 0, "barely revised"),
        "EA industry confidence": (lambda: S.eurostat("industry_confidence"), "EC industry confidence", "Eurostat/EC", "M", 0, "barely revised"),
        "ECB SPF HICP 12m": (lambda: S.ecb_spf("spf_hicp_p12m"), "ECB SPF inflation expectation, 1y ahead", "ECB", "Q", 0, "real-time survey"),
        "ECB SPF GDP ~1y": (lambda: S.ecb_spf("spf_rgdp_p9m"), "ECB SPF real GDP growth expectation (~1y ahead)", "ECB", "Q", 0, "real-time survey"),
        "ECB SPF unemp 12m": (lambda: S.ecb_spf("spf_unemp_p12m"), "ECB SPF unemployment expectation, 1y", "ECB", "Q", 0, "real-time survey"),
        "ECB SPF HICP long-term": (lambda: S.ecb_spf("spf_hicp_lt"), "ECB SPF long-term inflation expectation", "ECB", "Q", 0, "real-time survey"),
        "ECBDFR": (lambda: f("ECBDFR"), "ECB deposit rate", "FRED", "D", 0, "n/a"),
        "OECD CLI G4E": (lambda: S.oecd_cli("G4E"), "OECD CLI big-4 euro area", "OECD", "M", 1, "revised (latest vintage only)"),
        "Bund 10y yield": (lambda: S.bundesbank("bund10y_yield_daily"), "10y Bund yield (Svensson)", "Bundesbank", "D", 0, "n/a"),
        # India
        "OECD CLI India": (lambda: S.oecd_cli("IND"), "OECD CLI India", "OECD", "M", 1, "revised (latest vintage only)"),
        "OECD CLI USA": (lambda: S.oecd_cli("USA"), "OECD CLI US", "OECD", "M", 1, "revised (latest vintage only)"),
        "India CPI (IMF)": (lambda: S.dbnomics("imf_ifs_cpi_index"), "India CPI index (IMF IFS)", "IMF/DBnomics", "M", 1, "latest only"),
        "India IP (IMF)": (lambda: S.dbnomics("imf_ifs_ip_index"), "India IP index (IMF IFS)", "IMF/DBnomics", "M", 2, "latest only"),
        "India policy rate (IMF)": (lambda: S.dbnomics("imf_ifs_policy_rate"), "RBI policy rate (IMF IFS)", "IMF/DBnomics", "M", 0, "n/a"),
        "India 10y yield (IMF)": (lambda: S.dbnomics("imf_ifs_gsec_yield"), "India G-sec yield (IMF IFS)", "IMF/DBnomics", "M", 0, "n/a"),
        "INDIRLTLT01STM": (lambda: f("INDIRLTLT01STM"), "India 10y yield (OECD via FRED)", "FRED", "M", 1, "n/a"),
        "INDCPIALLMINMEI": (lambda: f("INDCPIALLMINMEI"), "India CPI (OECD via FRED)", "FRED", "M", 1, "latest only"),
        "IRSTCI01INM156N": (lambda: f("IRSTCI01INM156N"), "India call money rate (OECD via FRED)", "FRED", "M", 1, "n/a"),
    }
    try:
        S.richmond_composite()
        reg["Richmond mfg composite"] = (S.richmond_composite, "Richmond Fed mfg composite", "Richmond Fed", "M", 0, "no")
    except Exception:  # noqa: BLE001
        pass
    return reg


# ============================================================================ checks
def weekday_coverage(s):
    s = s.dropna()
    s = s[s.index <= CUTOFF]
    days = pd.bdate_range(s.index.min(), s.index.max())
    have = s.index.normalize().unique()
    missing = days.difference(have)
    pos = np.searchsorted(days, have)
    gaps = np.diff(pos) - 1 if len(pos) > 1 else np.array([0])
    # longest gap ignoring the first and last month (listing/delisting noise)
    inner = (have[1:] > have[0] + pd.Timedelta(days=31)) & (have[1:] < have[-1] - pd.Timedelta(days=31))
    lg = int(gaps[inner].max()) if inner.any() else int(gaps.max())
    lg_end = have[1:][inner][np.argmax(gaps[inner])] if inner.any() and lg > 0 else None
    return dict(first=s.index.min().date(), last=s.index.max().date(), n=len(s),
                pct_missing=100 * len(missing) / len(days), longest_gap=lg,
                gap_ends=lg_end.date() if lg_end is not None else "")


def stale_runs(s, min_run=STALE_RUN):
    """Runs of >= min_run identical consecutive values (on days that have data)."""
    s = s.dropna()
    same = s.diff().eq(0)
    grp = (~same).cumsum()
    runs = same.groupby(grp).sum() + 1
    runs = runs[runs >= min_run]
    out = []
    for g, n in runs.items():
        idx = s.index[grp == g]
        out.append((idx[0].date(), idx[-1].date(), int(n)))
    return out


def outliers(name, s, second, levels):
    """Daily |r| > 15%: check against a second source; flag reversals as suspected errors."""
    r = s.pct_change(fill_method=None).dropna()
    flagged = r[r.abs() > OUTLIER_DAILY]
    rows = []
    r2 = levels.get(second)
    r2 = r2.pct_change(fill_method=None).dropna() if r2 is not None else None
    for d, v in flagged.items():
        nxt = r[r.index > d].iloc[0] if (r.index > d).any() else np.nan
        reversal = (not np.isnan(nxt)) and np.sign(nxt) != np.sign(v) and abs(nxt) >= 0.8 * abs(v) / (1 + v)
        conf, move2 = "no second source", np.nan
        if r2 is not None:
            w = r2[(r2.index >= d - pd.Timedelta(days=1)) & (r2.index <= d + pd.Timedelta(days=1))]
            if len(w):
                same = w[np.sign(w) == np.sign(v)]
                w = same if len(same) else w
                move2 = w.iloc[np.argmax(np.abs(w.values))]
                conf = "confirmed real" if np.sign(move2) == np.sign(v) and abs(move2) >= 0.5 * abs(v) else "not confirmed"
        verdict = "suspected error" if (reversal and conf != "confirmed real") else conf
        rows.append(dict(series=name, date=d.date(), ret_pct=100 * v, next_day_pct=100 * nxt,
                         second=second or "", second_move_pct=100 * move2 if not np.isnan(move2) else np.nan,
                         verdict=verdict, clipped_by_25pct_rule=abs(v) > 0.25))
    return rows


def to_monthly(level):
    level = level.dropna()
    level = level[level.index <= CUTOFF]
    m = level.resample("ME").last()
    # drop a final partial month only if the series stops before its last week
    return m


def mret(level):
    return to_monthly(level).pct_change(fill_method=None).dropna()


def ann(r):
    return (1 + r).prod() ** (12 / len(r)) - 1


def reconcile(a_name, a, b_name, b, same_index=False, reason=""):
    ra, rb = mret(a), mret(b)
    j = pd.concat([ra, rb], axis=1, join="inner").dropna()
    if len(j) < 24:
        return dict(pair=f"{a_name} vs {b_name}", months=len(j), status="FAIL", note="fewer than 24 common months")
    corr = j.iloc[:, 0].corr(j.iloc[:, 1])
    gap = 100 * (ann(j.iloc[:, 0]) - ann(j.iloc[:, 1]))
    te = 100 * (j.iloc[:, 0] - j.iloc[:, 1]).std() * np.sqrt(12)
    lim = GAP_SAME if same_index else GAP_MAX
    if corr >= CORR_MIN and abs(gap) <= lim:
        status = "OK"
    elif corr >= 0.95 or abs(gap) <= 2 * lim:
        status = "WARN"
    else:
        status = "FAIL"
    return dict(pair=f"{a_name} vs {b_name}", start=j.index[0].date(), end=j.index[-1].date(), months=len(j),
                corr=corr, ann_a=100 * ann(j.iloc[:, 0]), ann_b=100 * ann(j.iloc[:, 1]), gap_pp=gap,
                tracking_err_pp=te, limit_pp=lim, status=status, note=reason)


def in_ccy(level, fx, mult=True):
    fx = fx.reindex(level.index).ffill(limit=3)
    return (level * fx if mult else level / fx).dropna()


def reconciliation_table(levels):
    L = levels
    usd_per_eur, inr_per_usd = L["EURUSD=X"], L["INR=X"]
    pairs = [
        ("VFINX", L["VFINX"], "SPY", L["SPY"], True, "same index (S&P 500 TR), fund vs ETF; fee gap ~5 bp"),
        ("VFINX", L["VFINX"], "^SP500TR", L["^SP500TR"], True, "fund vs its index; expense ratio 14 bp"),
        ("VFINX", L["VFINX"], "Ken French market", L["KF_MKT"], False, "S&P 500 vs whole CRSP market (small caps)"),
        ("DAX (EUR)", L["^GDAXI"], "EZU in EUR", in_ccy(L["EZU"], usd_per_eur, mult=False), False,
         "Germany vs MSCI EMU; same currency after conversion"),
        ("Nifty 50 TRI in USD", in_ccy(L["nifty50_tri"], inr_per_usd, mult=False), "INDA", L["INDA"], False,
         "Nifty 50 vs MSCI India; INDA fee 65 bp"),
        ("VGSIX", L["VGSIX"], "Nareit Equity TR", L["Nareit Equity TR"], False, "MSCI US REIT vs FTSE Nareit Equity"),
        ("VNQ", L["VNQ"], "Nareit Equity TR", L["Nareit Equity TR"], False, "MSCI US IMI REIT 25/50 vs FTSE Nareit Equity"),
        ("VUSTX", L["VUSTX"], "TLT", L["TLT"], False, "active long Treasury fund vs 20y+ index ETF"),
        ("GLD", L["GLD"], "GC=F", L["GC=F"], False, "spot gold (ETF, 40 bp fee) vs front-month future"),
        ("PCRIX", L["PCRIX"], "GSG", L["GSG"], False, "Bloomberg Commodity + TIPS collateral vs S&P GSCI (energy-heavy)"),
        ("Bund 10y proxy in USD", in_ccy(L["Bund10y TR proxy"], usd_per_eur), "BWX", L["BWX"], False,
         "German 10y vs global ex-US Treasuries, both unhedged USD"),
        ("Nifty 50 (NSE)", L["nifty50_price"], "^NSEI (Yahoo)", L["^NSEI"], True, "same index, two vendors"),
        ("MSCI USA NETR", L["MSCI USA NETR"], "SPY", L["SPY"], False, "MSCI USA vs S&P 500"),
        ("MSCI Europe NETR", L["MSCI Europe NETR"], "IEV", L["IEV"], False, "IEV tracks S&P Europe 350"),
        ("MSCI India NETR", L["MSCI India NETR"], "INDA", L["INDA"], True, "INDA tracks MSCI India (fee 65 bp)"),
        ("MSCI EM NETR", L["MSCI Emerging Markets NETR"], "VEIEX", L["VEIEX"], False, "VEIEX tracks FTSE EM since 2013"),
        ("MSCI World NETR", L["MSCI World NETR"], "Ken French market", L["KF_MKT"], False, "world vs US market"),
        ("MSCI India NETR", L["MSCI India NETR"], "Nifty 50 TRI in USD", in_ccy(L["nifty50_tri"], inr_per_usd, mult=False),
         False, "MSCI India vs Nifty 50"),
        ("MSCI India NETR INR", L["MSCI India NETR INR"], "Nifty 50 TRI", L["nifty50_tri"], False,
         "both in INR: MSCI India (~85% of free float) vs Nifty 50"),
        ("^PUT (Yahoo)", L["^PUT"], "Cboe PUT", L["Cboe PUT"], True, "same index, two vendors"),
        ("EURUSD=X (Yahoo)", L["EURUSD=X"], "DEXUSEU (Fed H.10)", L["DEXUSEU"], True, "same rate, two vendors (close vs noon)"),
        ("INR=X (Yahoo)", L["INR=X"], "DEXINUS (Fed H.10)", L["DEXINUS"], True, "same rate, two vendors (close vs noon)"),
        ("VWEHX", L["VWEHX"], "HYG", L["HYG"], False, "active HY fund vs HY index ETF"),
        ("^SPGSCI", L["^SPGSCI"], "GSG", L["GSG"], False, "what is ^SPGSCI: excess/spot vs TR (GSG is TR minus fees)"),
    ]
    return pd.DataFrame([reconcile(*p) for p in pairs])


def pr_vs_tr(levels):
    L = levels
    pairs = [
        ("Nifty 50", "nifty50_tri", "nifty50_price", "equity, dividends ~1.2-1.5%/yr"),
        ("Nifty 50 (TRI vs Yahoo ^NSEI)", "nifty50_tri", "^NSEI", "what the old pipeline used"),
        ("S&P 500", "^SP500TR", "^GSPC", "equity, dividends ~1.5-2%/yr"),
        ("DAX", "^GDAXI", "^GDAXIP", "DAX is a performance (TR) index"),
        ("FTSE Nareit Equity", "Nareit Equity TR", "Nareit Equity PR", "REIT income is large"),
        ("India 10y G-Sec", "gsec10y_tri", "gsec10y_clean", "bond coupon income"),
    ]
    for n in ["USA", "Europe", "India", "World", "Emerging Markets"]:
        pairs.append((f"MSCI {n} (net TR vs price)", f"MSCI {n} NETR", f"MSCI {n} STRD", "MSCI methodology"))
    rows = []
    for nm, tr, pr, note in pairs:
        if tr not in L or pr not in L:
            continue
        j = pd.concat([mret(L[tr]), mret(L[pr])], axis=1, join="inner").dropna()
        rows.append(dict(index=nm, start=j.index[0].date(), end=j.index[-1].date(), months=len(j),
                         ann_TR=100 * ann(j.iloc[:, 0]), ann_PR=100 * ann(j.iloc[:, 1]),
                         gap_pp=100 * (ann(j.iloc[:, 0]) - ann(j.iloc[:, 1])), note=note))
    return pd.DataFrame(rows)


def fx_effect(levels):
    L = levels
    rows = []
    for nm, loc, fx, mult in [("Nifty 50 TRI", "nifty50_tri", "INR=X", False), ("DAX", "^GDAXI", "EURUSD=X", True),
                              ("India 10y G-Sec TRI", "gsec10y_tri", "INR=X", False)]:
        usd = in_ccy(L[loc], L[fx], mult=mult)
        j = pd.concat([mret(L[loc]), mret(usd)], axis=1, join="inner").dropna()
        a_loc, a_usd = ann(j.iloc[:, 0]), ann(j.iloc[:, 1])
        rows.append(dict(asset=nm, start=j.index[0].date(), end=j.index[-1].date(), ann_local=100 * a_loc,
                         ann_USD=100 * a_usd, currency_effect_pp=100 * (a_usd - a_loc),
                         vol_local=100 * j.iloc[:, 0].std() * np.sqrt(12), vol_USD=100 * j.iloc[:, 1].std() * np.sqrt(12)))
    return pd.DataFrame(rows)


def time_zone_check(levels):
    """Same-day daily correlation understates cross-region co-movement when markets close at
    different times; weekly/monthly returns don't. Shown for India and Germany vs the US."""
    L = levels
    us = L["SPY"].pct_change(fill_method=None)
    rows = []
    for nm, k in [("Nifty 50 TRI", "nifty50_tri"), ("DAX", "^GDAXI")]:
        x = L[k].pct_change(fill_method=None)
        j = pd.concat([x, us, us.shift(1)], axis=1, join="inner").dropna()
        w = pd.concat([L[k].resample("W-FRI").last().pct_change(fill_method=None),
                       L["SPY"].resample("W-FRI").last().pct_change(fill_method=None)], axis=1).dropna()
        m = pd.concat([mret(L[k]), mret(L["SPY"])], axis=1).dropna()
        rows.append(dict(market=nm, daily_same_day=j.iloc[:, 0].corr(j.iloc[:, 1]),
                         daily_vs_US_previous_day=j.iloc[:, 0].corr(j.iloc[:, 2]),
                         weekly=w.iloc[:, 0].corr(w.iloc[:, 1]), monthly=m.iloc[:, 0].corr(m.iloc[:, 1])))
    return pd.DataFrame(rows)


def alfred_revisions():
    """How much each US series is revised: first release vs today's value (look-ahead evidence)."""
    rows = []
    for sid in ["GDPC1", "CPIAUCSL", "UNRATE", "INDPRO", "PAYEMS", "CFNAI"]:
        df = S.alfred_releases(sid)
        df = df[df.realtime_start <= CUTOFF]
        first = df.sort_values("realtime_start").groupby("date").first()
        last = df.sort_values("realtime_start").groupby("date").last()
        j = pd.concat([first["value"], last["value"], first["realtime_start"]], axis=1, keys=["first", "latest", "pub"]).dropna()
        j = j[j.index >= "2000-01-01"]
        if sid in ("GDPC1", "CPIAUCSL", "INDPRO", "PAYEMS"):   # compare growth rates, not levels (rebasing)
            per = 4 if sid == "GDPC1" else 12
            dates = list(last.index)
            gf = {}
            for t0, t1 in zip(dates[:-1], dates[1:]):
                if t1 < pd.Timestamp("2000-01-01"):
                    continue
                pub = first.loc[t1, "realtime_start"]
                prev = df[(df.date == t0) & (df.realtime_start <= pub)]
                if len(prev):   # growth as first published: both values from the same vintage
                    gf[t1] = first.loc[t1, "value"] / prev.sort_values("realtime_start")["value"].iloc[-1] - 1
            gf = pd.Series(gf)
            gl = last["value"].pct_change(fill_method=None)
            rev = (gf - gl.reindex(gf.index)).dropna() * 100 * per
            unit = "pp annualised growth"
        else:
            rev = (j["first"] - j["latest"])
            unit = "level"
        lag = (j["pub"] - j.index).dt.days
        rows.append(dict(series=sid, vintages=df.realtime_start.nunique(), first_vintage=df.realtime_start.min().date(),
                         median_pub_lag_days=float(lag.median()), mean_abs_revision=float(rev.abs().mean()),
                         max_abs_revision=float(rev.abs().max()), unit=unit))
    return pd.DataFrame(rows)


def checksums():
    rows = []
    for shaf in sorted((C.ROOT / "data").rglob("SHA256.txt")):
        listed = {}
        for line in shaf.read_text().splitlines():
            if line.strip():
                h, n = line.split(None, 1)
                listed[n.strip()] = h
        folder = shaf.parent
        for n, h in listed.items():
            p = folder / n
            ok = p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == h
            rows.append(dict(folder=str(folder.relative_to(C.ROOT)), file=n, status="match" if ok else "MISMATCH"))
        for p in folder.iterdir():
            if p.is_file() and p.name not in listed and p.name not in {"SHA256.txt", "download_log.txt", ".DS_Store"} \
                    and p.suffix in {".csv", ".xlsx", ".xls", ".json", ".txt"} and folder.name != "processed":
                rows.append(dict(folder=str(folder.relative_to(C.ROOT)), file=p.name, status="NOT LISTED"))
    return pd.DataFrame(rows)


def weo_summary():
    rows = []
    for var, nm in [("ngdp_rpch", "real GDP growth"), ("pcpi_pch", "CPI inflation")]:
        w = S.weo(var)
        for reg_, g in w.groupby("region"):
            cy = g[g.horizon == 0]
            rows.append(dict(variable=nm, region=reg_, vintages=g.vintage.nunique(),
                             first_vintage=g.published.min().date(), last_vintage=g.published.max().date(),
                             current_year_forecasts=len(cy)))
    return pd.DataFrame(rows)


def smoothing_check(levels, names):
    """Annualised vol from daily returns vs from monthly returns. Stale or rounded NAVs
    (and slow-trading bonds) make daily vol too low relative to monthly vol."""
    rows = []
    for n in names:
        s = levels[n].dropna()
        s = s[s.index >= "2006-01-01"]
        rd = s.pct_change(fill_method=None).dropna()
        rm = mret(s)
        rows.append(dict(series=n, vol_daily=100 * rd.std() * np.sqrt(252), vol_monthly=100 * rm.std() * np.sqrt(12),
                         ratio=(rd.std() * np.sqrt(252)) / (rm.std() * np.sqrt(12)),
                         pct_zero_days=100 * (rd == 0).mean(), lag1_autocorr_daily=rd.autocorr(1)))
    return pd.DataFrame(rows)
