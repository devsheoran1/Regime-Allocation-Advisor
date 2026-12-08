"""Download the extension data (Europe, India, FX, macro, factors) into data/extension/.

Run once from the code folder:  python 02_download_extension.py
Every series is tried on its own: a failure is logged and the rest still downloads.
Writes data/extension/*.csv, a download log, and SHA256.txt so anyone can check they
have exactly the same snapshot.
"""
import hashlib
import io
import zipfile
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd
import yfinance as yf

OUT = Path(__file__).parent / "data" / "extension"
OUT.mkdir(parents=True, exist_ok=True)
START, END = "1995-01-01", "2026-12-01"   # same cut-off as the core snapshot (data to 30 Nov 2026)

# Daily market data from Yahoo (adjusted closes, so dividends are included where Yahoo has them)
YAHOO = {
    # Europe equity
    "^GDAXI": "DAX, total-return index in EUR",
    "^STOXX50E": "Euro Stoxx 50, price index in EUR",
    "EZU": "iShares MSCI Eurozone ETF, USD",
    # India equity
    "^BSESN": "BSE Sensex, price index in INR (from 1997)",
    "^NSEI": "Nifty 50, price index in INR (from 2007)",
    "INDA": "iShares MSCI India ETF, USD (from 2012)",
    # FX (for USD / EUR / INR base-currency views)
    "EURUSD=X": "USD per EUR",
    "INR=X": "INR per USD",
    "EURINR=X": "INR per EUR",
    # Volatility indices outside the US
    "^VSTOXX": "VSTOXX, Euro Stoxx 50 implied vol (may be unavailable)",
    "^INDIAVIX": "India VIX (from 2008)",
}

# Monthly/daily macro series from FRED (no API key needed for this endpoint)
FRED = {
    # US cycle and stress
    "BAA10Y": "Moody's Baa minus 10y Treasury (credit spread), daily",
    "T10Y2Y": "10y minus 2y Treasury (curve slope), daily",
    "T10Y3M": "10y minus 3m Treasury, daily",
    "NFCI": "Chicago Fed National Financial Conditions Index, weekly",
    "CPIAUCSL": "US CPI, monthly (published with a lag; we lag it in the model)",
    "UNRATE": "US unemployment rate, monthly (lagged in the model)",
    "INDPRO": "US industrial production, monthly",
    "ICSA": "US initial jobless claims, weekly",
    "UMCSENT": "Michigan consumer sentiment, monthly",
    "USREC": "NBER recession indicator (EVALUATION ONLY, never a feature)",
    # Europe
    "CP0000EZ19M086NEST": "Euro-area HICP, monthly",
    "IRLTLT01DEM156N": "Germany 10y government yield, monthly",
    "IR3TIB01DEM156N": "Germany 3m interbank rate, monthly",
    "LRHUTTTTEZM156S": "Euro-area unemployment rate, monthly",
    # India
    "INDCPIALLMINMEI": "India CPI, monthly",
    "INDIRLTLT01STM": "India 10y government yield, monthly",
    # OECD composite leading indicators (some may have stopped updating; the log will say)
    "USALOLITONOSTSAM": "OECD CLI, US",
    "EA19LOLITONOSTSAM": "OECD CLI, euro area",
    "INDLOLITONOSTSAM": "OECD CLI, India",
}

FRENCH = {
    "ff3_daily": "F-F_Research_Data_Factors_daily_CSV.zip",
    "mom_daily": "F-F_Momentum_Factor_daily_CSV.zip",
}
FRENCH_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"

log = []


# 1. Yahoo
yahoo = {}
for ticker, desc in YAHOO.items():
    try:
        d = yf.download(ticker, start=START, end=END, auto_adjust=True, progress=False)
        if d.empty:
            raise ValueError("no rows returned")
        close = d["Close"]
        close = close.iloc[:, 0] if isinstance(close, pd.DataFrame) else close
        yahoo[ticker] = close.rename(ticker)
        log.append(f"OK    {ticker:22s} {close.dropna().index.min().date()} -> {close.dropna().index.max().date()}  ({desc})")
    except Exception as e:  # noqa: BLE001
        log.append(f"FAIL  {ticker:22s} {e}")
if yahoo:
    pd.concat(yahoo.values(), axis=1).sort_index().to_csv(OUT / "yahoo_extension_daily.csv")

# 2. FRED
fred = {}
for sid, desc in FRED.items():
    try:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
        s = pd.read_csv(url, index_col=0, parse_dates=True, na_values=".").iloc[:, 0]
        s = s[(s.index >= START) & (s.index < END)]
        if s.dropna().empty:
            raise ValueError("empty series")
        fred[sid] = s.rename(sid)
        log.append(f"OK    {sid:22s} {s.dropna().index.min().date()} -> {s.dropna().index.max().date()}  ({desc})")
    except Exception as e:  # noqa: BLE001
        log.append(f"FAIL  {sid:22s} {e}")
if fred:
    pd.concat(fred.values(), axis=1).sort_index().to_csv(OUT / "fred_macro.csv")

# 3. Ken French daily factors (used to replicate Moreira & Muir as a unit test of the engine)
for name, fname in FRENCH.items():
    try:
        raw = urlopen(Request(FRENCH_URL + fname, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            text = z.read(z.namelist()[0]).decode("latin-1")
        (OUT / f"{name}_raw.csv").write_text(text)
        log.append(f"OK    {name:22s} saved raw file ({len(text)//1024} KB)")
    except Exception as e:  # noqa: BLE001
        log.append(f"FAIL  {name:22s} {e}")

# 4. Log and checksums
(OUT / "download_log.txt").write_text("\n".join(log) + "\n")
hashes = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}"
          for p in sorted(OUT.glob("*.csv"))]
(OUT / "SHA256.txt").write_text("\n".join(hashes) + "\n")
print("\n".join(log))
print(f"\nSaved to {OUT}. Failures (if any) are listed above; send me the log.")
