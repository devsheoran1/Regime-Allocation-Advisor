"""Second data pull: more asset classes, more macro, the ISM, leading indicators,
central-bank and official forecasts, short rates for currency hedging, and the
Chronos time-series model weights (Lecture 9).

Run once from the code folder:  python 03_download_more.py
Every item is tried on its own; failures are logged and the rest still downloads.
Output: data/more/*.csv, data/more/download_log.txt, data/more/SHA256.txt,
        models/chronos-bolt-small/ (model weights, used offline afterwards)
"""
import hashlib
import io
import json
import subprocess
import sys
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd
import yfinance as yf

ROOT = Path(__file__).parent
OUT = ROOT / "data" / "more"
OUT.mkdir(parents=True, exist_ok=True)
START, END = "1995-01-01", "2026-12-01"
log = []


def get(url, timeout=60):
    return urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=timeout).read()


def ok(name, s, note=""):
    s = s.dropna()
    log.append(f"OK    {name:28s} {s.index.min()} -> {s.index.max()}  {note}")


# ---------------------------------------------------------------- 1. assets (Yahoo)
YAHOO = {
    # commodities
    "^SPGSCI": "S&P GSCI index (the one used in the Four Phases study)",
    "PCRIX": "PIMCO Commodity Real Return fund (from 2002)",
    "DBC": "Invesco DB Commodity ETF (from 2006)",
    "GSG": "iShares GSCI Commodity ETF (from 2006)",
    # real estate
    "RWX": "SPDR Dow Jones International Real Estate ETF (from 2006)",
    "VNQI": "Vanguard Global ex-US Real Estate ETF (from 2010)",
    # alternatives
    "PSP": "Invesco Global Listed Private Equity ETF (from 2006)",
    "IGF": "iShares Global Infrastructure ETF (from 2007)",
    "MERFX": "Merger Fund (merger arbitrage, hedge-fund style, from 1989)",
    "QAI": "IQ Hedge Multi-Strategy Tracker ETF (from 2009)",
    "^PUT": "Cboe S&P 500 PutWrite index (volatility-premium strategy)",
    "^BXM": "Cboe S&P 500 BuyWrite index (covered calls)",
    # inflation-linked and extra bonds
    "VIPSX": "Vanguard Inflation-Protected Securities fund (TIPS, from 2000)",
    "BWX": "SPDR International Treasury Bond ETF (from 2007)",
    # extra volatility indices
    "^VXEEM": "Cboe emerging-markets ETF volatility index",
    "^V2TX": "VSTOXX (second ticker try)",
}
yahoo = {}
for t, desc in YAHOO.items():
    try:
        d = yf.download(t, start=START, end=END, auto_adjust=True, progress=False)
        if d.empty:
            raise ValueError("no rows returned")
        c = d["Close"]
        c = c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c
        yahoo[t] = c.rename(t)
        ok(t, c, desc)
    except Exception as e:  # noqa: BLE001
        log.append(f"FAIL  {t:28s} {e}")
if yahoo:
    pd.concat(yahoo.values(), axis=1).sort_index().to_csv(OUT / "yahoo_more_daily.csv")

# ---------------------------------------------------------------- 2. macro (FRED)
FRED = {
    # Lumholdt's TAA toolkit: output gap, unemployment gap, core PCE, Taylor rule inputs
    "GDPC1": "US real GDP (quarterly)",
    "GDPPOT": "CBO potential GDP (output gap = GDPC1/GDPPOT - 1)",
    "NROU": "CBO natural rate of unemployment (unemployment gap)",
    "PCEPILFE": "Core PCE price index",
    "DFF": "Effective fed funds rate (daily)",
    "DGS2": "2y Treasury yield (daily)",
    "DGS10": "10y Treasury yield (daily)",
    "T5YIE": "5y breakeven inflation (daily, from 2003)",
    "DFII10": "10y real yield, TIPS (daily, from 2003)",
    # activity / leading indicators (free stand-ins where ISM and the LEI are licensed)
    "CFNAI": "Chicago Fed National Activity Index",
    "CFNAIMA3": "CFNAI 3-month average (below -0.7 = recession signal)",
    "GACDFSA066MSFRBPHI": "Philadelphia Fed manufacturing survey, current activity",
    "GACDINA066MSFRBNY": "Empire State manufacturing survey, current activity",
    "SAHMREALTIME": "Sahm rule recession indicator, real-time vintage",
    "RECPROUSM156N": "Smoothed US recession probabilities",
    "PERMIT": "US building permits",
    # Fed Summary of Economic Projections (central-bank forecasts, from 2007/2015)
    "GDPC1MD": "FOMC median projection: real GDP growth",
    "PCECTPIMD": "FOMC median projection: PCE inflation",
    "UNRATEMD": "FOMC median projection: unemployment",
    "FEDTARMD": "FOMC median projection: fed funds rate (the dots)",
    # Europe
    "ECBDFR": "ECB deposit facility rate (daily)",
    "ECBMRRFR": "ECB main refinancing rate",
    "CPHPTT01EZM659N": "Euro-area HICP inflation y/y (OECD)",
    "IRSTCI01EZM156N": "Euro-area overnight rate (for currency hedging)",
    "IR3TIB01EZM156N": "Euro-area 3m interbank rate (for currency hedging)",
    # India
    "INTDSRINM193N": "India discount/policy rate (IMF IFS)",
    "IR3TIB01INM156N": "India 3m interbank rate (for currency hedging), try 1",
    "INDIR3TIB01STM": "India 3m interbank rate, try 2",
    "IRSTCI01INM156N": "India call money rate, try 3",
    "INDCPALTT01CTGYM": "India CPI inflation y/y (OECD), try 1",
    "CPALTT01INM659N": "India CPI inflation y/y (OECD), try 2",
    "INDPROINDMISMEI": "India industrial production",
}
fred = {}
for sid, desc in FRED.items():
    try:
        s = pd.read_csv(io.BytesIO(get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}")),
                        index_col=0, parse_dates=True, na_values=".").iloc[:, 0]
        s = s[(s.index >= START) & (s.index < END)]
        if s.dropna().empty:
            raise ValueError("empty series")
        fred[sid] = s.rename(sid)
        ok(sid, s, desc)
    except Exception as e:  # noqa: BLE001
        log.append(f"FAIL  {sid:28s} {e}")
if fred:
    pd.concat(fred.values(), axis=1).sort_index().to_csv(OUT / "fred_more.csv")

# ---------------------------------------------------------------- 3. ISM PMI (via DBnomics, free mirror)
for ds in ["pmi", "neword", "inventories", "prices", "employment"]:
    try:
        url = f"https://api.db.nomics.world/v22/series/ISM/{ds}?observations=1&format=json&limit=50"
        js = json.loads(get(url))
        rows = {}
        for doc in js["series"]["docs"]:
            rows[f"ISM_{ds}_{doc['series_code']}"] = pd.Series(doc["value"], index=pd.to_datetime(doc["period"]))
        df = pd.DataFrame(rows).apply(pd.to_numeric, errors="coerce")
        df.to_csv(OUT / f"ism_{ds}.csv")
        ok(f"ISM {ds}", df.iloc[:, 0], f"{df.shape[1]} series")
    except Exception as e:  # noqa: BLE001
        log.append(f"FAIL  ISM {ds:24s} {e}")

# ---------------------------------------------------------------- 4. OECD leading indicators, current (FRED copy stopped updating)
OECD = ("https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES@DF_CLI,/"
        "USA+EA20+IND+CHN+G20.M.LI...AA...H?startPeriod=1995-01&format=csvfilewithlabels")
try:
    df = pd.read_csv(io.BytesIO(get(OECD, timeout=120)))
    df.to_csv(OUT / "oecd_cli_raw.csv", index=False)
    log.append(f"OK    OECD CLI                     {len(df)} rows, areas {sorted(df['REF_AREA'].unique())}")
except Exception as e:  # noqa: BLE001
    log.append(f"FAIL  OECD CLI                     {e}")

# ---------------------------------------------------------------- 5. official forecasts (real-time by construction)
# 5a. IMF World Economic Outlook, every April/October vintage since 1990 (US, euro area, India)
IMF_HIST = "https://www.imf.org/-/media/Files/Publications/WEO/WEO-Database/WEOhistorical.ashx"
try:
    raw = get(IMF_HIST, timeout=180)
    (OUT / "imf_weo_historical.xlsx").write_bytes(raw)
    log.append(f"OK    IMF WEO historical forecasts  {len(raw)//1024} KB")
except Exception as e:  # noqa: BLE001
    log.append(f"FAIL  IMF WEO historical forecasts  {e}")
# 5b. ECB Survey of Professional Forecasters: GDP and HICP one-year-ahead expectations
ECB_SPF = {
    "ecb_spf_hicp_1y": "SPF/Q.U2.HICP.POINT.P12M.Q.AVG",
    "ecb_spf_gdp_1y": "SPF/Q.U2.RGDP.POINT.P12M.Q.AVG",
}
for name, key in ECB_SPF.items():
    try:
        df = pd.read_csv(io.BytesIO(get(f"https://data-api.ecb.europa.eu/service/data/{key}?format=csvdata")))
        df.to_csv(OUT / f"{name}.csv", index=False)
        log.append(f"OK    {name:28s} {len(df)} rows")
    except Exception as e:  # noqa: BLE001
        log.append(f"FAIL  {name:28s} {e}")
# 5c. Philadelphia Fed Survey of Professional Forecasters (US), median forecasts
SPF = "https://www.philadelphiafed.org/-/media/frbp/assets/surveys-and-data/survey-of-professional-forecasters/historical-data/medianlevel.xlsx"
try:
    raw = get(SPF, timeout=120)
    (OUT / "philly_spf_median_level.xlsx").write_bytes(raw)
    log.append(f"OK    Philly Fed SPF medians       {len(raw)//1024} KB")
except Exception as e:  # noqa: BLE001
    log.append(f"FAIL  Philly Fed SPF medians       {e}")

# ---------------------------------------------------------------- 6. Chronos weights (GenAI time-series model, Lecture 9)
try:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "huggingface_hub"], check=True)
    from huggingface_hub import snapshot_download
    snapshot_download("amazon/chronos-bolt-small", local_dir=str(ROOT / "models" / "chronos-bolt-small"))
    log.append(f"OK    Chronos-Bolt small weights   saved to models/chronos-bolt-small")
except Exception as e:  # noqa: BLE001
    log.append(f"FAIL  Chronos weights              {e}")

# ---------------------------------------------------------------- log + checksums
(OUT / "download_log.txt").write_text("\n".join(log) + "\n")
(OUT / "SHA256.txt").write_text("\n".join(
    f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}"
    for p in sorted(OUT.glob("*")) if p.suffix in {".csv", ".xlsx"}) + "\n")
print("\n".join(log))
print(f"\n{sum(l.startswith('OK') for l in log)} OK, {sum(l.startswith('FAIL') for l in log)} failed. "
      "Failures are fine: tell me 'done' and I'll work around them.")
