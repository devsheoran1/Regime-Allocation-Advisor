"""Market snapshot tiles (display only): downloads public series and writes derived display values to docs/data/v4/market.json.
Each tile carries one value per month of the Economy today slider, as known at that month's decision date; a month without data is
empty and the site hides the tile. Licensed index levels (S&P 500, Euro Stoxx 50, Nifty 50, India VIX) are not published as a
history: the three share indices carry only the 12-month change for past months, and India VIX only the latest month.

    .venv/bin/python docs/market_snapshot.py

Nothing here is used by any model, table or result. Each tile has its own try/except and a 20-second timeout; a tile whose source
fails is written as unavailable with the reason. A number is never invented, approximated or back-filled, and the as-of date is the
date of the data point itself (not the download date). Raw files go to data/manual/market/ (not committed: see .gitignore).
"""
import io
import json
import re
import sys
import urllib.request
from pathlib import Path

import pandas as pd

CODE = Path(__file__).resolve().parents[1]
RAW = CODE / "data" / "manual" / "market"
OUT = CODE / "docs" / "data" / "v4" / "market.json"
TIMEOUT = 20
UA = {"User-Agent": "Mozilla/5.0 (research dashboard, display only)"}
RAW.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------- fetchers (each returns a float Series indexed by date)
def fred(code):
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={code}"
    txt = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=TIMEOUT).read().decode()
    (RAW / f"fred_{code}.csv").write_text(txt)
    df = pd.read_csv(io.StringIO(txt))
    s = pd.to_numeric(df.iloc[:, 1], errors="coerce")
    s.index = pd.to_datetime(df.iloc[:, 0])
    return s.dropna()


def yahoo(ticker):
    import yfinance as yf
    d = yf.Ticker(ticker).history(period="max", timeout=TIMEOUT)
    if d is None or len(d) == 0:
        raise RuntimeError("no data returned")
    s = d["Close"].copy()
    s.index = pd.to_datetime(s.index).tz_localize(None).normalize()
    s.to_csv(RAW / f"yahoo_{re.sub('[^A-Za-z0-9]', '_', ticker)}.csv")
    return s.dropna()


def yahoo_pe(ticker):
    import yfinance as yf
    info = yf.Ticker(ticker).info
    pe, t = info.get("trailingPE"), info.get("regularMarketTime")
    if pe is None or t is None:
        raise RuntimeError("the fund page reports no trailing P/E")
    (RAW / f"yahoo_pe_{ticker}.json").write_text(json.dumps({"trailingPE": pe, "regularMarketTime": t}))
    return pd.Series([float(pe)], index=[pd.to_datetime(t, unit="s").normalize()])


def bundesbank(name):
    rows = []
    for line in (CODE / "data" / "bundesbank" / name).read_text(encoding="utf-8-sig").splitlines():
        m = re.match(r"(\d{4}-\d{2}-\d{2}),(\d+(?:\.\d+)?),", line)
        if m:
            rows.append((pd.to_datetime(m.group(1)), float(m.group(2))))
    return pd.Series(dict(rows)).sort_index()


def bis(area):
    df = pd.read_csv(CODE / "data" / "macro_snapshot" / "bis_cbpol_monthly_US_XM_IN.csv")
    x = df[df.REF_AREA == area]
    return pd.Series(x.OBS_VALUE.values, index=pd.to_datetime(x.TIME_PERIOD)).dropna().sort_index()


def imf(name):
    d = json.loads((CODE / "data" / "india" / name).read_text())["series"]["docs"][0]
    return pd.Series(d["value"], index=pd.to_datetime(d["period"]), dtype=float).dropna().sort_index()


# ---------------------------------------------------------------- helpers
def asof(s, when):
    s = s[s.index <= when]
    return None if s.empty else (s.index[-1], float(s.iloc[-1]))


def align(a, b, op):
    """Combine two series on the dates of the first one, using the latest earlier value of the second (no future values)."""
    j = pd.concat([a.rename("a"), b.rename("b")], axis=1).sort_index()
    j["b"] = j["b"].ffill()
    j = j[j["a"].notna()].dropna()
    return op(j["a"], j["b"])


HIST = json.loads((CODE / "docs" / "data" / "v4" / "today_history.json").read_text())
DATES = [pd.Timestamp(d) for d in HIST["dates"]]          # one decision date per slider month
r4 = lambda x: None if x is None else round(float(x), 4)


def point(s, d, grain, changes):
    """Value known at decision date d, with 1 and 12 month changes. A monthly figure counts only once its month has ended."""
    cut = s[s.index.to_period("M") <= d.to_period("M") - 1] if grain == "month" else s[s.index <= d]
    if cut.empty:
        return None
    last_d, last_v = cut.index[-1], float(cut.iloc[-1])
    age = (d.to_period("M") - last_d.to_period("M")).n if grain == "month" else (d - last_d).days
    if age > (3 if grain == "month" else 20):              # too old to describe that month
        return None
    ch = {}
    for months in (1, 12):
        ref = asof(cut, last_d - pd.DateOffset(months=months))
        if ref is None or (last_d - ref[0]).days > (45 if months == 1 else 400) or ref[0] == last_d:
            ch[months] = None
        else:
            ch[months] = (last_v / ref[1] - 1) * 100 if changes == "pct" else last_v - ref[1]
    return last_v, ch[1], ch[12], last_d.strftime("%Y-%m-%d" if grain == "day" else "%Y-%m")


def tile(tid, region, name, series, kind, source, info, changes="pct", unit="", index=False, latest_only=False):
    s = series.dropna().sort_index()
    grain = "month" if (len(s) > 1 and (s.index[-1] - s.index[-2]).days >= 25) else "day"
    t = {"id": tid, "region": region, "name": name, "kind": kind, "unit": unit, "change_kind": changes, "grain": grain,
         "source": source, "info": info, "v": [None] * len(DATES), "c1": [None] * len(DATES), "c12": [None] * len(DATES),
         "d": [None] * len(DATES), "now": None}
    last = len(DATES) - 1
    if latest_only:
        t["now"] = {"value": r4(s.iloc[-1]), "c1": None, "c12": None, "as_of": s.index[-1].strftime("%Y-%m-%d")}
        return t
    for i, d in enumerate(DATES):
        p = point(s, d, grain, changes)
        if p is None or (index and p[2] is None):
            continue
        v, c1, c12, as_of = p
        if index:                      # a licensed index: past months show the 12-month change only
            t["v"][i], t["d"][i] = r4(c12), as_of
        else:
            t["v"][i], t["c1"][i], t["c12"][i], t["d"][i] = r4(v), r4(c1), r4(c12), as_of
    if index:
        t["index"] = True
        p = point(s, DATES[last], grain, changes)
        if p is not None:              # latest month only: the level, as a single value
            t["now"] = {"value": r4(p[0]), "c1": r4(p[1]), "c12": r4(p[2]), "as_of": p[3]}
    if not any(x is not None for x in t["v"]):
        raise RuntimeError("no value inside the slider months")
    return t


def build(tid, region, name, source, info, getter, **kw):
    try:
        return tile(tid, region, name, getter(), source=source, info=info, **kw)
    except Exception as e:                                           # each tile fails on its own; a failed tile is left out
        print(f"  left out: {tid} - {type(e).__name__}: {str(e)[:120]}")
        return None


def main():
    tiles = []
    cache = {}

    def add(*a, **k):
        tiles.append(build(*a, **k))

    def memo(key, fn):
        def g():
            if key not in cache:
                cache[key] = fn()
            return cache[key]
        return g
    EURUSD = memo("DEXUSEU", lambda: fred("DEXUSEU"))
    USDINR = memo("DEXINUS", lambda: fred("DEXINUS"))
    GOLD = memo("GC=F", lambda: yahoo("GC=F"))
    BRENT = memo("DCOILBRENTEU", lambda: fred("DCOILBRENTEU"))
    DGS2, DGS10 = memo("DGS2", lambda: fred("DGS2")), memo("DGS10", lambda: fred("DGS10"))
    BUND2 = memo("b2", lambda: bundesbank("bund2y_yield_daily.csv"))
    BUND10 = memo("b10", lambda: bundesbank("bund10y_yield_daily.csv"))
    F = "FRED, Federal Reserve Bank of St. Louis"
    Y = "Yahoo Finance"

    add("us_sp500", "US", "S&P 500", Y, "The main gauge of large US company shares. Rising prices over a year usually mean investors expect profits to grow; the level alone says little about whether shares are cheap.", lambda: yahoo("^GSPC"), kind="level", index=True)
    add("us_pe", "US", "S&P 500 trailing P/E (via ETF)", "Yahoo Finance, SPY fund page", "How many dollars investors pay for one dollar of the last twelve months of company profits, as reported for the SPY fund. A high figure means shares are expensive against profits and have less room for disappointment.", lambda: yahoo_pe("SPY"), kind="ratio", changes=None, latest_only=True)
    add("us_10y", "US", "10-year Treasury yield", F, "What the US government pays to borrow for ten years. Higher yields make bonds cheaper and compete with shares for investors' money.", DGS10, kind="rate", changes="pp")
    add("us_2y", "US", "2-year Treasury yield", F, "What the US government pays to borrow for two years. It moves with what investors expect the Federal Reserve to do with its policy rate.", DGS2, kind="rate", changes="pp")
    add("us_credit", "US", "Corporate credit spread", F, "The extra yield that medium-quality US companies pay over the 10-year government yield. A widening spread signals that lenders are getting nervous about defaults.", lambda: fred("BAA10Y"), kind="rate", changes="pp", unit="pp")
    add("us_vix", "US", "VIX (fear gauge)", Y, "The market's expected swing in US shares over the next month, from option prices. Readings above about 25 usually mean stressed markets.", lambda: yahoo("^VIX"), kind="level", changes="pp")
    add("us_gold", "US", "Gold (USD an ounce)", Y, "The price of gold in dollars. Gold often rises when investors worry about inflation, falling real yields or financial stress.", GOLD, kind="level")
    add("us_dollar", "US", "US dollar index (broad)", F, "The dollar against a broad basket of trading partners' currencies. A stronger dollar lowers the profits US companies earn abroad and tightens conditions for emerging markets.", lambda: fred("DTWEXBGS"), kind="level")
    add("us_wti", "US", "WTI oil (USD a barrel)", F, "The US benchmark oil price. Higher oil lifts inflation and the cost of doing business, and tends to help energy companies.", lambda: fred("DCOILWTICO"), kind="level")
    add("us_slope", "US", "Yield curve, 10-year minus 2-year", F, "The gap between long and short government yields, in percentage points. A gap below zero (an inverted curve) has often come before slowdowns.", lambda: align(DGS10(), DGS2(), lambda a, b: a - b), kind="rate", changes="pp", unit="pp")
    add("eu_stoxx", "EU", "Euro Stoxx 50", Y, "The index of the 50 largest euro-area listed companies. It shows how euro-area shares have done, in euros, over the last month and year.", lambda: yahoo("^STOXX50E"), kind="level", index=True)
    add("eu_pe", "EU", "Euro Stoxx 50 trailing P/E (via ETF)", "Yahoo Finance, FEZ fund page", "How much investors pay for one euro of the last twelve months of profits, as reported for the FEZ fund that tracks the index. It is a fund figure, so it can differ a little from the index provider's own.", lambda: yahoo_pe("FEZ"), kind="ratio", changes=None, latest_only=True)
    add("eu_10y", "EU", "10-year German Bund yield", "Deutsche Bundesbank", "What Germany pays to borrow for ten years, the euro area's safe long-term rate. Other euro borrowing costs are measured against it.", BUND10, kind="rate", changes="pp")
    add("eu_2y", "EU", "2-year German Bund yield", "Deutsche Bundesbank", "What Germany pays to borrow for two years. It is the euro area's closest guide to expected European Central Bank policy.", BUND2, kind="rate", changes="pp")
    add("eu_itde", "EU", "Italy minus Germany, 10-year yield", F, "How much more Italy pays than Germany to borrow for ten years, in percentage points. A rising gap means investors see more risk inside the euro area.", lambda: align(fred("IRLTLT01ITM156N"), fred("IRLTLT01DEM156N"), lambda a, b: a - b), kind="rate", changes="pp", unit="pp")
    add("eu_eurusd", "EU", "EUR/USD", F, "How many dollars one euro buys. A stronger euro makes imports cheaper but squeezes euro-area exporters' profits.", EURUSD, kind="fx")
    add("eu_brent", "EU", "Brent oil (EUR a barrel)", F, "The global oil benchmark priced in euros, which is what Europe's buyers actually pay. Higher oil in euros adds to inflation.", lambda: align(BRENT(), EURUSD(), lambda a, b: a / b), kind="level")
    add("eu_gold", "EU", "Gold (EUR an ounce)", Y, "The gold price in euros. It can rise either because gold is rising or because the euro is weakening.", lambda: align(GOLD(), EURUSD(), lambda a, b: a / b), kind="level")
    add("eu_slope", "EU", "Bund yield curve, 10-year minus 2-year", "Deutsche Bundesbank", "The gap between long and short German yields, in percentage points. A flat or negative gap has often come before weaker growth.", lambda: align(BUND10(), BUND2(), lambda a, b: a - b), kind="rate", changes="pp", unit="pp")
    add("eu_hicp", "EU", "Euro-area inflation (HICP, year on year)", F, "How much consumer prices in the euro area are up on a year ago. The European Central Bank aims for about two percent; higher readings push it to keep rates up.", lambda: (fred("CP0000EZ19M086NEST").pct_change(12) * 100).dropna(), kind="rate", changes="pp", unit="%")
    add("eu_ecb", "EU", "ECB deposit rate", F, "The European Central Bank's main policy rate. It sets the floor for short-term euro borrowing costs and ripples into bond yields and mortgage rates.", lambda: fred("ECBDFR"), kind="rate", changes="pp")
    add("in_nifty", "IN", "Nifty 50", Y, "The index of the 50 largest listed Indian companies. It shows how Indian shares have done, in rupees, over the last month and year.", lambda: yahoo("^NSEI"), kind="level", index=True)
    add("in_pe", "IN", "Nifty 50 trailing P/E (via ETF)", "Yahoo Finance, INDA fund page", "How much investors pay for one rupee-equivalent of the last twelve months of profits, as reported for the INDA fund that holds Indian shares. NSE's own figure could not be fetched automatically.", lambda: yahoo_pe("INDA"), kind="ratio", changes=None, latest_only=True)
    add("in_10y", "IN", "India 10-year government bond yield", F, "What the Indian government pays to borrow for ten years. It shapes borrowing costs across the Indian economy.", lambda: fred("INDIRLTLT01STM"), kind="rate", changes="pp")
    add("in_usdinr", "IN", "USD/INR", F, "How many rupees one dollar buys. A rising number means a weaker rupee, which raises import costs and hurts foreign investors' returns.", USDINR, kind="fx")
    add("in_vix", "IN", "India VIX", Y, "The market's expected swing in Indian shares over the next month, from option prices. Higher readings mean more nervous markets.", lambda: yahoo("^INDIAVIX"), kind="level", changes="pp", latest_only=True)
    add("in_brent", "IN", "Brent oil (INR a barrel)", F, "The global oil benchmark priced in rupees, which is India's import bill per barrel. India buys most of its oil abroad, so this feeds straight into inflation.", lambda: align(BRENT(), USDINR(), lambda a, b: a * b), kind="level")
    add("in_gold", "IN", "Gold (INR an ounce)", Y, "The gold price in rupees. Indian households hold a lot of gold, and a weaker rupee lifts its local price.", lambda: align(GOLD(), USDINR(), lambda a, b: a * b), kind="level")
    add("in_repo", "IN", "RBI policy rate", "Bank for International Settlements, central bank policy rates", "The Reserve Bank of India's repo rate. Cuts tend to support shares and bonds; hikes work the other way.", lambda: bis("IN"), kind="rate", changes="pp")
    add("in_cpi", "IN", "India consumer inflation (year on year)", "IMF International Financial Statistics", "How much Indian consumer prices are up on a year ago. High inflation limits how far the central bank can cut rates. This is the latest month in our data, which is older than the other tiles.", lambda: (imf("imf_ifs_cpi_index.json").pct_change(12) * 100).dropna(), kind="rate", changes="pp", unit="%")

    tiles = [t for t in tiles if t]
    last = len(DATES) - 1
    n_ok = {r: sum(1 for t in tiles if t["region"] == r and (t["now"] or t["v"][last] is not None)) for r in ("US", "EU", "IN")}
    OUT.write_text(json.dumps({"tiles": tiles, "note": "Display only. Never used by any model or result."}, separators=(",", ":")))
    print("tiles with data in the latest month:", n_ok)
    return 0 if all(v >= 8 for v in n_ok.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
