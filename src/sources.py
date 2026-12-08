"""Parsers for every raw data file. Each function reads files under data/ (never edits them)
and returns tidy pandas objects with a DatetimeIndex. Prices are levels; returns are built
in the audit or the model code, never stored back.
"""
import json
import warnings
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from . import config as C

D = C.ROOT / "data"
warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")


# ----------------------------------------------------------------------------- Yahoo snapshots
@lru_cache(None)
def yahoo_all():
    """All Yahoo daily closes on disk in one frame (core, extension, more, cp1)."""
    files = [D / "prices_daily.csv", D / "extension" / "yahoo_extension_daily.csv",
             D / "more" / "yahoo_more_daily.csv", D / "yahoo_cp1" / "yahoo_cp1_daily.csv"]
    frames = []
    for f in files:
        if f.exists():
            df = pd.read_csv(f, index_col=0, parse_dates=True)
            frames.append(df[~df.index.duplicated()])
    px = pd.concat(frames, axis=1).sort_index()
    px = px.loc[:, ~px.columns.duplicated()]
    px.index = pd.DatetimeIndex(px.index).tz_localize(None).normalize()
    return px


def yahoo(ticker):
    return yahoo_all()[ticker].dropna().rename(ticker)


# ----------------------------------------------------------------------------- Cboe / Fed H.10 FX
def cboe(ticker):
    """Cboe official daily history (PUT, BXM). Daily from 2007; a few sparse points before."""
    df = pd.read_csv(D / "cboe" / f"{ticker}_History.csv")
    s = pd.Series(df.iloc[:, 1].values, index=pd.to_datetime(df["DATE"], format="%m/%d/%Y"))
    s = s[~s.index.duplicated()].sort_index().astype(float)
    gap = s.index.to_series().diff().dt.days
    big = gap[gap > 10]
    start = big.index.max() if len(big) else s.index.min()   # first date of continuous daily history (D17g)
    return s[s.index >= start].rename(f"Cboe {ticker}")


def fx_h10(sid):
    """Fed H.10 noon buying rates via FRED: DEXUSEU (USD per EUR), DEXINUS (INR per USD)."""
    df = pd.read_csv(D / "fx_h10" / "fx_h10_daily.csv", index_col=0, parse_dates=True)
    return df[sid].dropna().rename(sid)


# ----------------------------------------------------------------------------- Ken French
def ken_french_market():
    """Daily market total return (Mkt-RF + RF), in decimals."""
    raw = (D / "extension" / "ff3_daily_raw.csv").read_text().splitlines()
    start = next(i for i, l in enumerate(raw) if l.startswith(",Mkt-RF"))
    rows = []
    for l in raw[start + 1:]:
        parts = [p.strip() for p in l.split(",")]
        if len(parts) < 5 or not parts[0].isdigit():
            break
        rows.append((pd.to_datetime(parts[0], format="%Y%m%d"), float(parts[1]) + float(parts[4])))
    s = pd.Series(dict(rows)) / 100.0
    return s.rename("KF_MKT")


# ----------------------------------------------------------------------------- NSE (niftyindices.com)
def nifty(name):
    """name: nifty50_tri, nifty50_ntr, nifty50_price, gsec10y_tri, gsec10y_clean. Daily levels."""
    fname = {"nifty50_ntr": "nifty50_tri"}.get(name, name)
    rows = json.loads((D / "nifty" / f"{fname}_raw.json").read_text())
    df = pd.DataFrame(rows)
    if "TotalReturnsIndex" in df:
        dates = df["Date"]
        col = "NTR_Value" if name == "nifty50_ntr" else "TotalReturnsIndex"
    else:
        dates, col = df["HistoricalDate"], "CLOSE"
    s = pd.Series(pd.to_numeric(df[col].astype(str).str.replace(",", ""), errors="coerce").values,
                  index=pd.to_datetime(dates, format="mixed", dayfirst=True))
    s = s[~s.index.duplicated()].sort_index().dropna()
    return s[s > 0].rename(name)


# ----------------------------------------------------------------------------- MSCI
@lru_cache(None)
def _msci():
    df = pd.concat([pd.read_csv(f) for f in sorted((D / "msci").glob("msci_monthly_levels*.csv"))])
    df = df[df.name != "EMU"]                  # code 106332 is not MSCI EMU (DECISIONS D17d)
    df["date"] = pd.to_datetime(df["date"].astype(str), format="%Y%m%d")
    return df


def msci(name, variant="NETR", ccy="USD"):
    df = _msci()
    d = df[(df.name == name) & (df.variant == variant) & (df.currency == ccy)]
    return d.set_index("date")["level"].sort_index().rename(f"MSCI {name} {variant} {ccy}")


# ----------------------------------------------------------------------------- Nareit
@lru_cache(None)
def _nareit():
    raw = pd.read_excel(D / "nareit" / "MonthlyHistoricalReturns.xls", sheet_name="Index Data", header=None)
    groups = raw.iloc[5].ffill()
    kind = raw.iloc[6].ffill()
    field = raw.iloc[7]
    cols = []
    for g, k, f in zip(groups, kind, field):
        cols.append(f"{g}|{k}|{f}" if isinstance(f, str) and f != "Date" else "Date")
    df = raw.iloc[9:].copy()
    df.columns = cols
    df = df.loc[:, ~pd.Index(cols).duplicated()]
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Date"]).set_index("Date")
    return df.apply(pd.to_numeric, errors="coerce")


def nareit(group="Equity", kind="Total", field="Index"):
    """Monthly FTSE Nareit level or return (%). group e.g. 'All REITs', 'Equity', 'Composite'."""
    df = _nareit()
    hits = [c for c in df.columns if c.split("|")[0].strip().startswith(group) and c.split("|")[1] == kind
            and c.split("|")[2] == field]
    if not hits:
        raise KeyError(f"Nareit column not found: {group}/{kind}/{field}; have {sorted({c.split('|')[0] for c in df.columns})}")
    return df[hits[0]].dropna().rename(f"Nareit {group} {kind} {field}")


# ----------------------------------------------------------------------------- AQR
def aqr_tsmom():
    raw = pd.read_excel(D / "aqr" / "tsmom_monthly.xlsx", sheet_name="TSMOM Factors", header=None)
    h = raw.index[raw.iloc[:, 1].astype(str).eq("TSMOM")][0]
    df = raw.iloc[h + 1:].copy()
    df.columns = ["Date"] + raw.iloc[h, 1:].tolist()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    return df.dropna(subset=["Date"]).set_index("Date").apply(pd.to_numeric, errors="coerce").dropna(how="all")


# ----------------------------------------------------------------------------- FRED / ALFRED
@lru_cache(None)
def fred_all():
    frames = []
    for f in [D / "extension" / "fred_macro.csv", D / "more" / "fred_more.csv", D / "fred_cp1" / "fred_cp1.csv"]:
        if f.exists():
            df = pd.read_csv(f, index_col=0, parse_dates=True)
            frames.append(df)
    df = pd.concat(frames, axis=1)
    return df.loc[:, ~df.columns.duplicated()].sort_index()


def fred(sid):
    return fred_all()[sid].dropna().rename(sid)


def alfred_releases(sid):
    df = pd.read_csv(D / "alfred" / f"{sid}_all_releases.csv", parse_dates=["realtime_start", "date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    return df.dropna(subset=["value"])


def alfred_first_release(sid):
    """Value of each observation as first published, with its publication date."""
    df = alfred_releases(sid).sort_values(["date", "realtime_start"])
    first = df.groupby("date").first()
    return first[["value", "realtime_start"]]


def alfred_asof(sid, when):
    """The full series as it looked on date `when` (latest vintage published on or before it)."""
    df = alfred_releases(sid)
    df = df[df.realtime_start <= pd.Timestamp(when)].sort_values(["date", "realtime_start"])
    return df.groupby("date")["value"].last()


# ----------------------------------------------------------------------------- Eurostat / ECB / OECD
def eurostat(fname, geo=None):
    js = json.loads((D / "eurostat" / f"{fname}.json").read_text())
    dims, sizes = js["id"], js["size"]
    cats = {d: list(js["dimension"][d]["category"]["index"].keys()) for d in dims}
    # position of each observation in the flattened array -> its time and geo
    strides = np.cumprod([1] + sizes[::-1][:-1])[::-1]
    t_i, g_i = dims.index("time"), dims.index("geo")
    out = {}
    for k, v in js["value"].items():
        k = int(k)
        idx = [(k // strides[j]) % sizes[j] for j in range(len(dims))]
        g = cats["geo"][idx[g_i]]
        out.setdefault(g, {})[cats["time"][idx[t_i]]] = v
    frames = {g: pd.Series(d) for g, d in out.items()}
    df = pd.DataFrame(frames)
    df.index = pd.PeriodIndex(df.index, freq="M").to_timestamp()
    df = df.sort_index()
    if geo:
        return df[geo].dropna().rename(f"{fname}_{geo}")
    # changing composition: newest aggregate where available, older one before
    order = [g for g in ["EA21", "EA20", "EA19", "EA"] if g in df]
    s = df[order[0]].copy()
    for g in order[1:]:
        s = s.combine_first(df[g])
    return s.dropna().rename(fname)


def ecb_spf(fname):
    df = pd.read_csv(D / "ecb" / f"{fname}.csv")
    t = df["TIME_PERIOD"].astype(str)
    idx = pd.PeriodIndex(t.str.replace("-Q", "Q"), freq="Q").to_timestamp() if t.str.contains("Q").any() \
        else pd.to_datetime(t)
    return pd.Series(df["OBS_VALUE"].values, index=idx, name=fname).sort_index()


def oecd_cli(area):
    f = D / "oecd" / "oecd_cli_g4e_raw.csv"
    df = pd.read_csv(f)
    d = df[df.REF_AREA == area]
    return pd.Series(d.OBS_VALUE.values, index=pd.to_datetime(d.TIME_PERIOD), name=f"CLI_{area}").sort_index()


# ----------------------------------------------------------------------------- Bundesbank / Bund returns
def bundesbank(fname):
    raw = pd.read_csv(D / "bundesbank" / f"{fname}.csv", skiprows=9, header=None, names=["date", "value", "flag"],
                      na_values=["."], encoding="utf-8-sig")
    raw["date"] = pd.to_datetime(raw["date"], errors="coerce")
    s = raw.dropna(subset=["date", "value"]).set_index("date")["value"].astype(float)
    return s.rename(fname)


def bund_return_monthly(maturity=10):
    """Yield-based monthly total return of a constant-maturity Bund (spec 2b fallback, DECISIONS D10).

    A par bond (annual coupon y_{t-1}) is bought at y_{t-1} and revalued one month later at y_t
    with one month less to maturity. The full (dirty) price already contains the accrued
    coupon, so the return ~ y_{t-1}/12 - D*dy + convexity, with no separate carry term.
    """
    y = bundesbank("bund10y_yield_daily").resample("ME").last() / 100.0
    n = maturity

    def price(c, yy, T):
        t = np.arange(1, int(np.ceil(T)) + 1) - (np.ceil(T) - T)
        return np.sum(c / (1 + yy) ** t) + 1 / (1 + yy) ** T

    r = {}
    for (d0, y0), (d1, y1) in zip(y.iloc[:-1].items(), y.iloc[1:].items()):
        if np.isnan(y0) or np.isnan(y1):
            continue
        r[d1] = price(y0, y1, n - 1 / 12) - 1             # bought at par (price 1)
    return pd.Series(r, name="Bund10y_TR_proxy")


# ----------------------------------------------------------------------------- regional Fed surveys
def richmond_composite():
    f = D / "fedsurveys" / "richmond_mfg_historical.xlsx"
    if not f.exists():
        raise FileNotFoundError(f)
    raw = pd.read_excel(f, header=None)
    h = next(i for i in range(15) if raw.iloc[i].astype(str).str.contains("sa_mfg_composite|Composite", case=False).any())
    df = raw.iloc[h + 1:].copy()
    df.columns = raw.iloc[h].astype(str)
    dcol = df.columns[0]
    df[dcol] = pd.to_datetime(df[dcol], errors="coerce")
    col = [c for c in df.columns if "composite" in c.lower() and c.lower().startswith("sa")]
    col = col or [c for c in df.columns if "composite" in c.lower()]
    return pd.to_numeric(df.set_index(dcol)[col[0]], errors="coerce").dropna().rename("Richmond_composite")


# ----------------------------------------------------------------------------- India (IMF IFS via DBnomics)
def dbnomics(fname):
    js = json.loads((D / "india" / f"{fname}.json").read_text())
    doc = js["series"]["docs"][0]
    s = pd.Series(pd.to_numeric(pd.Series(doc["value"]), errors="coerce").values,
                  index=pd.PeriodIndex(doc["period"], freq="M").to_timestamp(), name=fname)
    return s.dropna()


# ----------------------------------------------------------------------------- IMF WEO historical forecasts
WEO_COUNTRIES = {"United States": "USA", "Euro area": "EA", "India": "IND"}


def weo(var):
    """Tidy IMF WEO historical forecasts: one row per (country, vintage, target year).

    vintage: 'S2010' = April 2010 WEO, 'F2010' = October 2010 WEO. The vintage publication
    date (mid-April / mid-October) is what the model may condition on.
    """
    raw = pd.read_excel(D / "manual" / "weohistorical.xlsx", sheet_name=var)
    raw = raw[raw["country"].isin(WEO_COUNTRIES)]
    vcols = [c for c in raw.columns if isinstance(c, str) and c[:1] in "SF" and c[1:5].isdigit()]
    long = raw.melt(id_vars=["country", "year"], value_vars=vcols, var_name="vintage", value_name="value")
    long["value"] = pd.to_numeric(long["value"], errors="coerce")
    long = long.dropna(subset=["value"])
    long["vintage_year"] = long["vintage"].str[1:5].astype(int)
    long["season"] = long["vintage"].str[0]
    long["published"] = pd.to_datetime(long["vintage_year"].astype(str) + np.where(long["season"] == "S", "-04-15", "-10-15"))
    long["horizon"] = long["year"] - long["vintage_year"]
    long["region"] = long["country"].map(WEO_COUNTRIES)
    return long[["region", "vintage", "published", "year", "horizon", "value"]].sort_values(["region", "published", "year"])


# ----------------------------------------------------------------------------- ISM (DBnomics mirror) / Philly SPF
def ism(ds="pmi", col=None):
    df = pd.read_csv(D / "more" / f"ism_{ds}.csv", index_col=0, parse_dates=True)
    return df[col or df.columns[0]].dropna().rename(f"ISM {ds}")


def philly_spf(var="CPI", col=None):
    """Philadelphia Fed SPF median; quarterly survey date = mid-quarter. col e.g. CPI3 (next quarter)."""
    df = pd.read_excel(D / "more" / "philly_spf_median_level.xlsx", sheet_name=var)
    idx = pd.PeriodIndex.from_fields(year=df["YEAR"], quarter=df["QUARTER"], freq="Q").to_timestamp() + pd.Timedelta(days=45)
    return pd.Series(pd.to_numeric(df[col or f"{var}3"], errors="coerce").values, index=idx, name=f"SPF {col or var + '3'}").dropna()
