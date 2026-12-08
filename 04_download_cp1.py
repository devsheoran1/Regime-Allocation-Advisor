"""Checkpoint 1 data upgrades (CAPSTONE_SPEC.md section 2b).

Run from the code folder:   python 04_download_cp1.py            (all sources)
                            python 04_download_cp1.py nifty alfred  (only some)

Each source writes to data/<source>/ exactly what the provider served (raw), plus
download_log.txt and SHA256.txt. Existing raw files are never overwritten: a new
download of the same file gets a date suffix. Parsing lives in src/sources.py.
API keys come from .env (python-dotenv) and are never printed.
"""
import hashlib
import io
import json
import os
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).parent
DATA = ROOT / "data"
load_dotenv(ROOT / ".env")
END = date(2026, 11, 30)            # same cut-off as the existing snapshot
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
S = requests.Session()
S.headers.update({"User-Agent": UA})


class Source:
    """Collects log lines for one provider folder and writes the checksums at the end."""

    def __init__(self, name):
        self.name, self.dir, self.log = name, DATA / name, []
        self.dir.mkdir(parents=True, exist_ok=True)

    def path(self, fname):
        p = self.dir / fname
        if p.exists():                       # never overwrite a raw file
            p = self.dir / f"{p.stem}_{date.today():%Y%m%d}{p.suffix}"
        return p

    def save_bytes(self, fname, raw):
        if (self.dir / fname).exists() and (self.dir / fname).read_bytes() == raw:
            return self.dir / fname          # identical re-download: keep the original
        p = self.path(fname)
        p.write_bytes(raw)
        return p

    def ok(self, item, note):
        self.log.append(f"OK    {item:38s} {note}")

    def fail(self, item, err):
        self.log.append(f"FAIL  {item:38s} {str(err)[:200]}")

    def close(self):
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        with open(self.dir / "download_log.txt", "a") as f:
            f.write(f"# run {stamp}\n" + "\n".join(self.log) + "\n")
        files = sorted(p for p in self.dir.iterdir()
                       if p.is_file() and p.name not in {"SHA256.txt", "download_log.txt"})
        (self.dir / "SHA256.txt").write_text("".join(
            f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in files))
        print(f"[{self.name}]\n  " + "\n  ".join(self.log))


def get(url, timeout=90, **kw):
    r = S.get(url, timeout=timeout, **kw)
    r.raise_for_status()
    return r


# ----------------------------------------------------------------------------- NSE indices
def nifty():
    """Nifty 50 TRI and price, Nifty 10 yr Benchmark G-Sec (total return and clean price).

    niftyindices.com serves at most one year per request, so we loop over years.
    """
    src = Source("nifty")
    S.get("https://www.niftyindices.com/reports/historical-data", timeout=60)  # session cookie
    hdr = {"Content-Type": "application/json; charset=utf-8", "X-Requested-With": "XMLHttpRequest",
           "Origin": "https://www.niftyindices.com",
           "Referer": "https://www.niftyindices.com/reports/historical-data"}
    jobs = [  # (file, endpoint, index name, first year)
        ("nifty50_tri", "getTotalReturnIndexString", "NIFTY 50", 1999),
        ("nifty50_price", "getHistoricaldatatabletoString", "NIFTY 50", 1995),
        ("gsec10y_tri", "getHistoricaldatatabletoString", "Nifty 10 yr Benchmark G-Sec", 1999),
        ("gsec10y_clean", "getHistoricaldatatabletoString", "Nifty 10 yr Benchmark G-Sec (Clean Price)", 1999),
    ]
    for fname, ep, name, y0 in jobs:
        rows, empty = [], 0
        for y in range(y0, END.year + 1):
            a, b = date(y, 1, 1), min(date(y, 12, 31), END)
            cinfo = "{'name':'%s','startDate':'%s','endDate':'%s','indexName':'%s'}" % (
                name.upper(), a.strftime("%d-%b-%Y"), b.strftime("%d-%b-%Y"), name)
            try:
                r = S.post("https://www.niftyindices.com/BackPage/" + ep, json={"cinfo": cinfo},
                           headers=hdr, timeout=90)
                r.raise_for_status()
                js = r.json()
                js = json.loads(js["d"]) if isinstance(js, dict) and "d" in js else js
                rows.extend(js)
                empty += not js
            except Exception as e:  # noqa: BLE001
                src.fail(f"{fname} {y}", e)
            time.sleep(0.4)
        if rows:
            src.save_bytes(f"{fname}_raw.json", json.dumps(rows, indent=0).encode())
            src.ok(fname, f"{len(rows)} daily rows ({empty} empty years before data start)")
        else:
            src.fail(fname, "no rows")
    src.close()


# ----------------------------------------------------------------------------- ALFRED vintages
ALFRED_IDS = ["GDPC1", "CPIAUCSL", "UNRATE", "INDPRO", "PAYEMS", "CFNAI"]


def alfred():
    """Every vintage of each series (realtime_start, date, value) from ALFRED via fredapi."""
    from fredapi import Fred
    src = Source("alfred")
    fred = Fred(api_key=os.environ["FRED_API_KEY"])
    for sid in ALFRED_IDS:
        try:
            df = fred.get_series_all_releases(sid)
            p = src.path(f"{sid}_all_releases.csv")
            df.to_csv(p, index=False)
            src.ok(sid, f"{len(df)} obs, {df['realtime_start'].nunique()} vintages, "
                        f"first vintage {pd.Timestamp(df['realtime_start'].min()).date()}")
        except Exception as e:  # noqa: BLE001
            src.fail(sid, e)
    src.close()


# ----------------------------------------------------------------------------- FRED (latest values)
FRED_IDS = {
    "GACDISA066MSFRBNY": "Empire State manufacturing, general business conditions, SA (2001+)",
    "BACTSAMFRBDAL": "Dallas Fed Texas manufacturing, general business activity, SA (2004+)",
    "GACDFSA066MSFRBPHI": "Philadelphia Fed manufacturing, current general activity, SA (1968+)",
    "SP500": "S&P 500 price index (FRED copy, last 10 years only)",
}


def fred():
    from fredapi import Fred
    src = Source("fred_cp1")
    f = Fred(api_key=os.environ["FRED_API_KEY"])
    out = {}
    for sid, desc in FRED_IDS.items():
        try:
            s = f.get_series(sid)
            out[sid] = s.rename(sid)
            src.ok(sid, f"{s.dropna().index.min().date()} -> {s.dropna().index.max().date()}  {desc}")
        except Exception as e:  # noqa: BLE001
            src.fail(sid, e)
    if out:
        pd.concat(out.values(), axis=1).to_csv(src.path("fred_cp1.csv"))
    src.close()


# ----------------------------------------------------------------------------- AQR
AQR = {
    "tsmom_monthly.xlsx": "https://www.aqr.com/-/media/AQR/Documents/Insights/Data-Sets/Time-Series-Momentum-Factors-Monthly.xlsx",
    "century_factor_premia_monthly.xlsx": "https://www.aqr.com/-/media/AQR/Documents/Insights/Data-Sets/Century-of-Factor-Premia-Monthly.xlsx",
}


def aqr():
    src = Source("aqr")
    for fname, url in AQR.items():
        try:
            r = get(url, timeout=120)
            if not r.content[:2] == b"PK":
                raise ValueError(f"not an xlsx ({r.headers.get('content-type')})")
            src.save_bytes(fname, r.content)
            src.ok(fname, f"{len(r.content)//1024} KB")
        except Exception as e:  # noqa: BLE001
            src.fail(fname, e)
    src.close()


# ----------------------------------------------------------------------------- Nareit
def nareit():
    src = Source("nareit")
    url = "https://www.reit.com/sites/default/files/returns/MonthlyHistoricalReturns.xls"
    try:
        r = get(url)
        if r.content[:4] not in (b"\xd0\xcf\x11\xe0", b"PK\x03\x04"):
            raise ValueError("site returned an HTML bot-check page, not the spreadsheet: manual download")
        src.save_bytes("MonthlyHistoricalReturns.xls", r.content)
        src.ok("MonthlyHistoricalReturns.xls", f"{len(r.content)//1024} KB")
    except Exception as e:  # noqa: BLE001
        src.fail("MonthlyHistoricalReturns.xls", e)
    src.close()


# ----------------------------------------------------------------------------- Eurostat
EUROSTAT = {  # file: dataset?filters
    "hicp_all_yoy": "prc_hicp_minr?geo=EA&coicop18=TOTAL&unit=RCH_A",
    "hicp_core_yoy": "prc_hicp_minr?geo=EA&coicop18=TOT_X_NRG_FOOD&unit=RCH_A",
    "hicp_all_index": "prc_hicp_minr?geo=EA&coicop18=TOTAL&unit=I15",
    "unemployment": "une_rt_m?geo=EA21&geo=EA20&s_adj=SA&age=TOTAL&sex=T&unit=PC_ACT",
    "industrial_production": "sts_inpr_m?geo=EA21&geo=EA20&nace_r2=B-D&s_adj=SCA&unit=I21",
    "esi": "ei_bssi_m_r2?geo=EA20&geo=EA21&indic=BS-ESI-I&s_adj=SA",
    "industry_confidence": "ei_bssi_m_r2?geo=EA20&geo=EA21&indic=BS-ICI-BAL&s_adj=SA",
}


def eurostat():
    src = Source("eurostat")
    base = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
    for fname, q in EUROSTAT.items():
        try:
            r = get(base + q + "&format=JSON&lang=EN", timeout=120)
            js = r.json()
            n = len(js.get("value", {}))
            if n == 0:
                raise ValueError("query matched no observations")
            src.save_bytes(f"{fname}.json", r.content)
            t = list(js["dimension"]["time"]["category"]["index"])
            geos = list(js["dimension"]["geo"]["category"]["index"])
            src.ok(fname, f"{n} obs, {t[0]} -> {t[-1]}, geo {geos}")
        except Exception as e:  # noqa: BLE001
            src.fail(fname, e)
    src.close()


# ----------------------------------------------------------------------------- ECB (SPF, yields)
ECB = {
    "spf_hicp_p12m": "SPF/M.U2.HICP.POINT.P12M.Q.AVG",
    "spf_hicp_p24m": "SPF/M.U2.HICP.POINT.P24M.Q.AVG",
    # GDP horizons are quarter-based: P9M = the quarter ~1 year after the latest published GDP
    "spf_rgdp_p9m": "SPF/Q.U2.RGDP.POINT.P9M.Q.AVG",
    "spf_unemp_p12m": "SPF/M.U2.UNEM.POINT.P12M.Q.AVG",
    "spf_hicp_lt": "SPF/Q.U2.HICP.POINT.LT.Q.AVG",
}


def ecb():
    src = Source("ecb")
    for fname, key in ECB.items():
        try:
            r = get(f"https://data-api.ecb.europa.eu/service/data/{key}?format=csvdata", timeout=120)
            df = pd.read_csv(io.StringIO(r.text))
            src.save_bytes(f"{fname}.csv", r.content)
            src.ok(fname, f"{len(df)} obs, {df['TIME_PERIOD'].min()} -> {df['TIME_PERIOD'].max()}  ({key})")
        except Exception as e:  # noqa: BLE001
            src.fail(fname, f"{key}: {e}")
    src.close()


# ----------------------------------------------------------------------------- OECD CLI
def oecd():
    """The OECD CLI dataflow no longer publishes a euro-area aggregate; G4E (France, Germany,
    Italy, Spain) plus the four countries are the closest replacement (see DECISIONS.md)."""
    src = Source("oecd")
    url = ("https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES@DF_CLI,/"
           "G4E+DEU+FRA+ITA+ESP+USA+IND+G20.M.LI...AA...H?startPeriod=1990-01&format=csvfilewithlabels")
    try:
        r = get(url, timeout=180)
        df = pd.read_csv(io.StringIO(r.text))
        src.save_bytes("oecd_cli_g4e_raw.csv", r.content)
        src.ok("CLI", f"{len(df)} rows, areas {sorted(df['REF_AREA'].unique())}, "
                      f"{df['TIME_PERIOD'].min()} -> {df['TIME_PERIOD'].max()}")
    except Exception as e:  # noqa: BLE001
        src.fail("CLI", e)
    src.close()


# ----------------------------------------------------------------------------- regional Fed surveys
FED_FILES = {
    "empire_sa_diffusion.csv": "https://www.newyorkfed.org/medialibrary/media/survey/empire/data/ESMS_SeasonallyAdjusted_Diffusion.csv",
    "richmond_mfg_historical.xlsx": ("https://www.richmondfed.org/-/media/RichmondFedOrg/region_communities/"
                                     "regional_data_analysis/regional_economy/surveys_of_business_conditions/"
                                     "manufacturing/data/mfg_historicaldata.xlsx"),
}


def fedsurveys():
    src = Source("fedsurveys")
    for fname, url in FED_FILES.items():
        try:
            r = get(url, timeout=120)
            src.save_bytes(fname, r.content)
            src.ok(fname, f"{len(r.content)//1024} KB")
        except Exception as e:  # noqa: BLE001
            src.fail(fname, e)
    # Kansas City: the site is slow; look for the historical file link on the survey page
    try:
        import re
        r = get("https://www.kansascityfed.org/surveys/manufacturing-survey/", timeout=150)
        links = sorted(set(re.findall(r'href="([^"]+\.xlsx?[^"]*)"', r.text)))
        if not links:
            raise ValueError("no spreadsheet link on the survey page")
        u = links[0] if links[0].startswith("http") else "https://www.kansascityfed.org" + links[0]
        r2 = get(u, timeout=150)
        src.save_bytes("kansascity_mfg_" + Path(u.split("?")[0]).name, r2.content)
        src.ok("kansas city", u)
    except Exception as e:  # noqa: BLE001
        src.fail("kansas city", e)
    src.close()


# ----------------------------------------------------------------------------- MSCI
MSCI = {  # code: name (checked against the ETF that tracks it in the audit)
    "984000": "USA", "106332": "EMU", "990500": "Europe", "935600": "India",
    "990100": "World", "891800": "Emerging Markets",
}


def msci():
    src = Source("msci")
    base = "https://app2.msci.com/products/service/index/indexmaster/getLevelDataForGraph"
    rows = []
    for code, name in MSCI.items():
        for variant in ["NETR", "STRD", "GRTR"]:
            for ccy in ["USD", "LOCAL"]:
                try:
                    r = get(f"{base}?currency_symbol={ccy}&index_variant={variant}&start_date=19970101"
                            f"&end_date={END:%Y%m%d}&data_frequency=END_OF_MONTH&index_codes={code}", timeout=90)
                    js = r.json()
                    if "indexes" not in js:
                        raise ValueError(js.get("error_message", "no data"))
                    for x in js["indexes"]["INDEX_LEVELS"]:
                        rows.append({"code": code, "name": name, "variant": variant, "currency": ccy,
                                     "date": x["calc_date"], "level": x["level_eod"]})
                    src.ok(f"{name} {variant} {ccy}", f"{len(js['indexes']['INDEX_LEVELS'])} months")
                except Exception as e:  # noqa: BLE001
                    src.fail(f"{name} {variant} {ccy}", e)
                time.sleep(0.3)
    if rows:
        pd.DataFrame(rows).to_csv(src.path("msci_monthly_levels.csv"), index=False)
    # local-currency versions ("LOCAL" is refused; the currency code works)
    rows = []
    for code, name, ccy in [("990500", "Europe", "EUR"), ("935600", "India", "INR")]:
        for variant in ["NETR", "STRD"]:
            try:
                r = get(f"{base}?currency_symbol={ccy}&index_variant={variant}&start_date=19970101"
                        f"&end_date={END:%Y%m%d}&data_frequency=END_OF_MONTH&index_codes={code}", timeout=90)
                lv = r.json()["indexes"]["INDEX_LEVELS"]
                rows += [{"code": code, "name": name, "variant": variant, "currency": ccy,
                          "date": x["calc_date"], "level": x["level_eod"]} for x in lv]
                src.ok(f"{name} {variant} {ccy}", f"{len(lv)} months")
            except Exception as e:  # noqa: BLE001
                src.fail(f"{name} {variant} {ccy}", e)
    if rows:
        pd.DataFrame(rows).to_csv(src.path("msci_monthly_levels_local.csv"), index=False)
    src.close()


# ----------------------------------------------------------------------------- Bundesbank
BBK = {
    "bund10y_yield_daily": "BBSIS/D.I.ZST.ZI.EUR.S1311.B.A604.R10XX.R.A.A._Z._Z.A",
    "bund10y_yield_monthly": "BBSIS/M.I.ZST.ZI.EUR.S1311.B.A604.R10XX.R.A.A._Z._Z.A",
    "bund5y_yield_monthly": "BBSIS/M.I.ZST.ZI.EUR.S1311.B.A604.R05XX.R.A.A._Z._Z.A",
}


def bundesbank():
    """German federal securities yields from the term structure (Svensson) estimates.

    A free REX/total-return series was not found in the API within the time box, so Bund
    returns are built from yields (spec 2b fallback: y/12 - D*dy) and checked against BWX.
    """
    src = Source("bundesbank")
    for fname, key in BBK.items():
        try:
            r = get(f"https://api.statistiken.bundesbank.de/rest/data/{key}?format=csv&lang=en", timeout=120)
            src.save_bytes(f"{fname}.csv", r.content)
            src.ok(fname, f"{len(r.text.splitlines())} lines ({key})")
        except Exception as e:  # noqa: BLE001
            src.fail(fname, f"{key}: {e}")
    src.close()


# ----------------------------------------------------------------------------- India macro
def india():
    """RBI DBIE is blocked to scripts (HTTP 418 / TLS reset). Try the DBnomics mirror of IMF
    IFS and the OECD for the India series; RBI files themselves are a manual download."""
    src = Source("india")
    series = {
        "imf_ifs_policy_rate": "IMF/IFS/M.IN.FPOLM_PA",
        "imf_ifs_gsec_yield": "IMF/IFS/M.IN.FIGB_PA",
        "imf_ifs_tbill_rate": "IMF/IFS/M.IN.FITB_PA",
        "imf_ifs_cpi_index": "IMF/IFS/M.IN.PCPI_IX",
        "imf_ifs_ip_index": "IMF/IFS/M.IN.AIP_IX",
    }
    for fname, sid in series.items():
        try:
            r = get(f"https://api.db.nomics.world/v22/series/{sid}?observations=1&format=json", timeout=90)
            js = r.json()
            doc = js["series"]["docs"][0]
            src.save_bytes(f"{fname}.json", r.content)
            src.ok(fname, f"{doc['period'][0]} -> {doc['period'][-1]}  ({sid})")
        except Exception as e:  # noqa: BLE001
            src.fail(fname, f"{sid}: {e}")
    for u in ["https://data.rbi.org.in/", "https://dbie.rbi.org.in/"]:
        try:
            get(u, timeout=30)
            src.ok(u, "reachable")
        except Exception as e:  # noqa: BLE001
            src.fail(u, f"blocked: {e}")
    src.close()


# ----------------------------------------------------------------------------- Yahoo (price-vs-TR checks)
YAHOO = {
    "^GSPC": "S&P 500 price index",
    "^SP500TR": "S&P 500 total return index",
    "^GDAXIP": "DAX price index (Kursindex)",
    "IEV": "iShares Europe ETF (MSCI Europe check)",
    "VNQ": "Vanguard Real Estate ETF",
}


def yahoo():
    import yfinance as yf
    src = Source("yahoo_cp1")
    out = {}
    for t, desc in YAHOO.items():
        try:
            d = yf.download(t, start="1995-01-01", end="2026-12-01", auto_adjust=True, progress=False)
            if d.empty:
                raise ValueError("no rows")
            c = d["Close"]
            c = c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c
            out[t] = c.rename(t)
            src.ok(t, f"{c.dropna().index.min().date()} -> {c.dropna().index.max().date()}  {desc}")
        except Exception as e:  # noqa: BLE001
            src.fail(t, e)
    if out:
        pd.concat(out.values(), axis=1).sort_index().to_csv(src.path("yahoo_cp1_daily.csv"))
    src.close()


# ----------------------------------------------------------------------------- Cboe (official index files)
def cboe():
    """Cboe's own daily history for PutWrite (PUT) and BuyWrite (BXM): replaces Yahoo ^PUT,
    which has a bad print on 2020-03-13 (+35% then -28%)."""
    src = Source("cboe")
    for t in ["PUT", "BXM"]:
        try:
            r = get(f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{t}_History.csv", timeout=90)
            src.save_bytes(f"{t}_History.csv", r.content)
            src.ok(t, f"{len(r.text.splitlines()) - 1} rows")
        except Exception as e:  # noqa: BLE001
            src.fail(t, e)
    src.close()


# ----------------------------------------------------------------------------- FX (Fed H.10 noon rates)
def fx():
    """FRED/H.10 daily FX: second source for Yahoo FX (which has a hole in Aug 2008 and a bad
    tick on 2008-12-08)."""
    from fredapi import Fred
    src = Source("fx_h10")
    f = Fred(api_key=os.environ["FRED_API_KEY"])
    out = {}
    for sid, desc in {"DEXUSEU": "USD per EUR", "DEXINUS": "INR per USD"}.items():
        try:
            s = f.get_series(sid)
            out[sid] = s.rename(sid)
            src.ok(sid, f"{s.dropna().index.min().date()} -> {s.dropna().index.max().date()}  {desc}")
        except Exception as e:  # noqa: BLE001
            src.fail(sid, e)
    if out:
        pd.concat(out.values(), axis=1).to_csv(src.path("fx_h10_daily.csv"))
    src.close()


ALL = {"cboe": cboe, "fx": fx, "nifty": nifty, "alfred": alfred, "fred": fred, "aqr": aqr, "nareit": nareit,
       "eurostat": eurostat, "ecb": ecb, "oecd": oecd, "fedsurveys": fedsurveys, "msci": msci,
       "bundesbank": bundesbank, "india": india, "yahoo": yahoo}

if __name__ == "__main__":
    for name in (sys.argv[1:] or ALL):
        try:
            ALL[name]()
        except Exception as e:  # noqa: BLE001
            print(f"[{name}] crashed: {e}")
