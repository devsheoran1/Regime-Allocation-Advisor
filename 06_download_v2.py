"""v2 data (DECISIONS D37-D38, task T1): extra US Treasury funds, gold, alternatives, Bund 2y/5y yields,
NSE G-Sec tenor indices and local implied-vol indices.

Run from the code folder:   python 06_download_v2.py              (all)
                            python 06_download_v2.py yahoo bbk    (only some)

Same rules as 04_download_cp1.py: raw files saved exactly as served into data/<source>/, never
overwritten, with download_log.txt and SHA256.txt per folder; one SHA-256 line per new file is also
appended to data/SHA256.txt. No API key is needed for anything here.
"""
import hashlib
import importlib.util
import json
import sys
import time
from datetime import date

import pandas as pd

spec = importlib.util.spec_from_file_location("dl1", __file__.replace("06_download_v2.py", "04_download_cp1.py"))
dl1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dl1)
Source, get, S, END, DATA = dl1.Source, dl1.get, dl1.S, dl1.END, dl1.DATA


def _register(paths):
    """Append one 'sha256  relative/path' line per new raw file to data/SHA256.txt (no duplicates)."""
    top = DATA / "SHA256.txt"
    have = top.read_text().splitlines() if top.exists() else []
    names = {ln.split("  ", 1)[1] for ln in have if "  " in ln}
    new = []
    for p in paths:
        rel = str(p.relative_to(DATA))
        if rel not in names:
            new.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {rel}")
    if new:
        top.write_text("\n".join(have + new) + "\n")


# ----------------------------------------------------------------------------- Yahoo
YAHOO = {
    "VFISX": "Vanguard Short-Term Treasury fund (US short bucket)",
    "ARBFX": "The Arbitrage Fund, retail (merger arbitrage)",
    "CVSIX": "Calamos Market Neutral Income A (relative-value arbitrage)",
    "^V2TX": "VSTOXX (euro implied vol), attempt",
    "V2TX.DE": "VSTOXX alt ticker, attempt",
}


def yahoo():
    import yfinance as yf
    src = Source("yahoo_v2")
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
    saved = []
    if out:
        p = src.path("yahoo_v2_daily.csv")
        pd.concat(out.values(), axis=1).sort_index().to_csv(p)
        saved.append(p)
    src.close()
    _register(saved)


# ----------------------------------------------------------------------------- Bundesbank 2y / 5y daily
BBK = {
    "bund2y_yield_daily": "BBSIS/D.I.ZST.ZI.EUR.S1311.B.A604.R02XX.R.A.A._Z._Z.A",
    "bund5y_yield_daily": "BBSIS/D.I.ZST.ZI.EUR.S1311.B.A604.R05XX.R.A.A._Z._Z.A",
}


def bbk():
    src = Source("bundesbank")
    saved = []
    for fname, key in BBK.items():
        try:
            r = get(f"https://api.statistiken.bundesbank.de/rest/data/{key}?format=csv&lang=en", timeout=120)
            saved.append(src.save_bytes(f"{fname}.csv", r.content))
            src.ok(fname, f"{len(r.text.splitlines())} lines ({key})")
        except Exception as e:  # noqa: BLE001
            src.fail(fname, f"{key}: {e}")
    src.close()
    _register(saved)


# ----------------------------------------------------------------------------- NSE G-Sec tenor indices
NSE_CANDIDATES = [  # (file, index name as NSE spells it)
    ("gsec_4_8y", "Nifty 4-8 yr G-Sec Index"),
    ("gsec_5y_bench", "Nifty 5 yr Benchmark G-Sec Index"),
    ("gsec_8_13y", "Nifty 8-13 yr G-Sec"),
    ("gsec_11_15y", "Nifty 11-15 yr G-Sec Index"),
    ("gsec_15plus", "Nifty 15 yr and above G-Sec Index"),
    ("gsec_composite", "Nifty Composite G-sec Index"),
    ("gsec_1_3y", "Nifty 1-3 yr G-Sec Index"),
    ("tbill_91d", "Nifty 91 Day T-Bill Index"),
    ("rate_1d", "Nifty 1D Rate Index"),
]


def nse(deadline_min=15):
    t_end = time.time() + 60 * deadline_min
    src = Source("nifty")
    S.get("https://www.niftyindices.com/reports/historical-data", timeout=60)
    hdr = {"Content-Type": "application/json; charset=utf-8", "X-Requested-With": "XMLHttpRequest",
           "Origin": "https://www.niftyindices.com",
           "Referer": "https://www.niftyindices.com/reports/historical-data"}

    def one(name, y):
        a, b = date(y, 1, 1), min(date(y, 12, 31), END)
        cinfo = "{'name':'%s','startDate':'%s','endDate':'%s','indexName':'%s'}" % (
            name.upper(), a.strftime("%d-%b-%Y"), b.strftime("%d-%b-%Y"), name)
        r = S.post("https://www.niftyindices.com/BackPage/getHistoricaldatatabletoString", json={"cinfo": cinfo},
                   headers=hdr, timeout=60)
        r.raise_for_status()
        js = r.json()
        return json.loads(js["d"]) if isinstance(js, dict) and "d" in js else js

    saved = []
    for fname, name in NSE_CANDIDATES:
        if time.time() > t_end:
            src.fail(fname, "time box (15 min) reached")
            continue
        try:
            probe = one(name, 2020)
        except Exception as e:  # noqa: BLE001
            src.fail(fname, f"probe 2020: {e}")
            continue
        if not probe:
            src.fail(fname, f"'{name}': no rows for 2020 (name not served)")
            continue
        rows = []
        for y in range(2000, END.year + 1):
            if time.time() > t_end:
                break
            try:
                rows.extend(one(name, y))
            except Exception as e:  # noqa: BLE001
                src.fail(f"{fname} {y}", e)
            time.sleep(0.3)
        if rows:
            saved.append(src.save_bytes(f"{fname}_raw.json", json.dumps(rows, indent=0).encode()))
            src.ok(fname, f"{len(rows)} daily rows '{name}'")
    src.close()
    _register(saved)


# ----------------------------------------------------------------------------- VSTOXX (STOXX site)
def vstoxx():
    src = Source("stoxx")
    saved = []
    for url in ["https://www.stoxx.com/document/Indices/Current/HistoricalData/h_v2tx.txt",
                "https://www.stoxx.com/document/Indices/Current/HistoricalData/h_vstoxx.txt"]:
        try:
            r = get(url, timeout=60)
            if len(r.content) < 1000 or b"<html" in r.content[:500].lower():
                raise ValueError(f"not a data file ({len(r.content)} bytes)")
            saved.append(src.save_bytes(url.rsplit("/", 1)[1], r.content))
            src.ok(url.rsplit("/", 1)[1], f"{len(r.text.splitlines())} lines")
            break
        except Exception as e:  # noqa: BLE001
            src.fail(url.rsplit("/", 1)[1], e)
    src.close()
    _register(saved)


# ----------------------------------------------------------------------------- Tier 2 (T11): factors and sectors
KF = ["F-F_Research_Data_5_Factors_2x3_CSV.zip", "F-F_Momentum_Factor_CSV.zip", "12_Industry_Portfolios_CSV.zip",
      "Europe_5_Factors_CSV.zip", "Europe_Mom_Factor_CSV.zip"]


def kenfrench():
    src = Source("kenfrench")
    saved = []
    for f in KF:
        try:
            r = get("https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/" + f)
            saved.append(src.save_bytes(f, r.content))
            src.ok(f, f"{len(r.content)} bytes")
        except Exception as e:  # noqa: BLE001
            src.fail(f, e)
    src.close()
    _register(saved)


NIFTY_SECTORS = ["NIFTY BANK", "NIFTY IT", "NIFTY FMCG", "NIFTY PHARMA", "NIFTY AUTO", "NIFTY METAL", "NIFTY ENERGY",
                 "NIFTY REALTY"]


def nifty_sectors(deadline_min=10):
    """Nifty sector total return indices (T11), same endpoint as 04_download_cp1.nifty(); 10-minute box."""
    src = Source("nifty_sectors")
    t0 = time.time()
    S.get("https://www.niftyindices.com/reports/historical-data", timeout=60)
    hdr = {"Content-Type": "application/json; charset=utf-8", "X-Requested-With": "XMLHttpRequest",
           "Origin": "https://www.niftyindices.com", "Referer": "https://www.niftyindices.com/reports/historical-data"}
    saved = []
    for name in NIFTY_SECTORS:
        rows = []
        for y in range(1999, END.year + 1):
            if time.time() - t0 > deadline_min * 60:
                src.fail(name, "time box reached")
                break
            a, b = date(y, 1, 1), min(date(y, 12, 31), END)
            cinfo = "{'name':'%s','startDate':'%s','endDate':'%s','indexName':'%s'}" % (
                name, a.strftime("%d-%b-%Y"), b.strftime("%d-%b-%Y"), name)
            try:
                r = S.post("https://www.niftyindices.com/BackPage/getTotalReturnIndexString", json={"cinfo": cinfo},
                           headers=hdr, timeout=60)
                r.raise_for_status()
                js = r.json()
                js = json.loads(js["d"]) if isinstance(js, dict) and "d" in js else js
                rows.extend(js)
            except Exception as e:  # noqa: BLE001
                src.fail(f"{name} {y}", e)
            time.sleep(0.3)
        if rows:
            saved.append(src.save_bytes(name.lower().replace(" ", "_") + "_tri_raw.json",
                                        json.dumps(rows, indent=0).encode()))
            src.ok(name, f"{len(rows)} daily rows")
        else:
            src.fail(name, "no rows")
    src.close()
    _register(saved)


def iima():
    """IIMA Indian Fama-French-momentum factors, monthly (T11): the file name is read off the data page."""
    import re
    src = Source("iima")
    base = "https://faculty.iima.ac.in/iffm/Indian-Fama-French-Momentum/"
    saved = []
    try:
        html = get(base, headers={"User-Agent": "Mozilla/5.0"}).text
        f = re.search(r'href="(DATA/[^"]*FourFactors_and_Market_Returns_Monthly[^"]*\.csv)"', html).group(1)
        r = get(base + f, headers={"User-Agent": "Mozilla/5.0"})
        saved.append(src.save_bytes(f.split("/")[-1], r.content))
        src.ok(f, f"{len(r.content)} bytes")
    except Exception as e:  # noqa: BLE001
        src.fail("four factors monthly", e)
    src.close()
    _register(saved)


ALL = {"yahoo": yahoo, "bbk": bbk, "nse": nse, "vstoxx": vstoxx, "kenfrench": kenfrench, "nifty_sectors": nifty_sectors, "iima": iima}

if __name__ == "__main__":
    for name in (sys.argv[1:] or ALL):
        try:
            ALL[name]()
        except Exception as e:  # noqa: BLE001
            print(f"[{name}] crashed: {e}")
