"""v2 data layer (DECISIONS D37, D38): raw parsers for the T1 downloads, the T1 audit (t30) and the
regional home-investor universe.

Each region holds home equity, home government bonds by duration (short / medium / long), home cash,
and the GLOBAL commodities, gold and alternatives converted to home currency unhedged (Fed H.10 FX,
as v1). Monthly holding returns follow the D25 timing (month-end to month-end); every risk estimate
that sets weights uses weekly returns (D18).
"""
import json

import numpy as np
import pandas as pd

from . import audit as A
from . import config as C
from . import sources as S
from .universe import Universe, _me, _par_bond_ret

D = C.ROOT / "data"
REGIONS = ["US", "EU", "IN"]
CCY = {"US": "USD", "EU": "EUR", "IN": "INR"}
ASSETS = ["EQ", "BD_S", "BD_M", "BD_L", "COMM", "GOLD", "ALT"]      # + CASH (home cash)
NAMES = {"EQ": "Home equity", "BD_S": "Short govt bond", "BD_M": "Medium govt bond", "BD_L": "Long govt bond",
         "COMM": "Commodities (PCRIX)", "GOLD": "Gold (GLD)", "ALT": "Alternatives (arb blend)", "CASH": "Home cash"}
BUND_MAT = {"BD_S": 2, "BD_M": 5, "BD_L": 10}


# ============================================================================ raw parsers
def yahoo_v2():
    df = pd.read_csv(D / "yahoo_v2" / "yahoo_v2_daily.csv", index_col=0, parse_dates=True)
    df.index = pd.DatetimeIndex(df.index).tz_localize(None).normalize()
    return df[~df.index.duplicated()].sort_index()


def bund_yield_daily(mat):
    return S.bundesbank({2: "bund2y_yield_daily", 5: "bund5y_yield_daily", 10: "bund10y_yield_daily"}[mat])


def bond_index(y, dt, mat):
    """Daily / weekly level index from a yield series in percent (constant maturity `mat`)."""
    y = y.dropna() / 100
    r = [np.nan] + [_par_bond_ret(a, b, mat - dt) for a, b in zip(y.values[:-1], y.values[1:])]
    return (1 + pd.Series(r, index=y.index).fillna(0)).cumprod()


def vstoxx():
    df = pd.read_csv(D / "stoxx" / "h_v2tx.txt", sep=";")
    s = pd.Series(pd.to_numeric(df["Indexvalue"], errors="coerce").values,
                  index=pd.to_datetime(df["Date"], format="%d.%m.%Y"))
    return s[~s.index.duplicated()].sort_index().dropna().rename("VSTOXX")


def nse_tenor(fname):
    rows = json.loads((D / "nifty" / f"{fname}_raw.json").read_text())
    df = pd.DataFrame(rows)
    s = pd.Series(pd.to_numeric(df["CLOSE"].astype(str).str.replace(",", ""), errors="coerce").values,
                  index=pd.to_datetime(df["HistoricalDate"], format="mixed", dayfirst=True))
    return s[~s.index.duplicated()].sort_index().dropna().rename(fname)


# ============================================================================ T1 audit (t30)
def audit_t30():
    """Coverage, outliers (second source), stale runs, checksum for every new v2 series (D13 rules)."""
    yv = yahoo_v2()
    px = S.yahoo_all()
    reg = {
        "VFISX": (yv["VFISX"], "Vanguard Short-Term Treasury fund (US short)", "Yahoo", px["VFITX"], "VFITX"),
        "VFITX": (px["VFITX"], "Vanguard Interm. Treasury fund (US medium; v1 series)", "Yahoo", yv["VFISX"], "VFISX"),
        "VUSTX": (px["VUSTX"], "Vanguard Long-Term Treasury fund (US long; v1 series)", "Yahoo", px["TLT"], "TLT"),
        "GLD": (px["GLD"], "SPDR Gold Shares (global gold)", "Yahoo", px["GC=F"], "GC=F"),
        "MERFX": (px["MERFX"], "Merger Fund (merger arb)", "Yahoo", yv["ARBFX"], "ARBFX"),
        "ARBFX": (yv["ARBFX"], "Arbitrage Fund R (merger arb)", "Yahoo", px["MERFX"], "MERFX"),
        "CVSIX": (yv["CVSIX"], "Calamos Market Neutral Income A (relative-value arb, convertible-arb heritage)",
                  "Yahoo", px["MERFX"], "MERFX"),
        "Bund 2y yield": (bund_yield_daily(2), "Bundesbank Svensson 2y par yield (%)", "Bundesbank", None, None),
        "Bund 5y yield": (bund_yield_daily(5), "Bundesbank Svensson 5y par yield (%)", "Bundesbank", None, None),
        "VSTOXX": (vstoxx(), "VSTOXX implied vol (STOXX file)", "STOXX", px["^VIX"], "^VIX"),
        "India VIX": (px["^INDIAVIX"], "India VIX (Yahoo, v1 snapshot)", "Yahoo", None, None),
        "NSE 4-8y G-Sec": (nse_tenor("gsec_4_8y"), "Nifty 4-8 yr G-Sec index (NSE, price)", "NSE", None, None),
        "NSE Composite G-Sec": (nse_tenor("gsec_composite"), "Nifty Composite G-sec index (NSE, price)", "NSE", None, None),
    }
    levels_like = {"Bund 2y yield", "Bund 5y yield", "VSTOXX", "India VIX"}
    rows, outl = [], []
    for name, (s, desc, src, sec, sec_name) in reg.items():
        s = s.dropna()
        s = s[(s.index >= A.START) & (s.index <= A.CUTOFF)]
        cov = A.weekday_coverage(s)
        runs = [] if name.startswith("Bund") else A.stale_runs(s)
        mx = max([r[2] for r in runs], default=0)
        o = [] if name in levels_like else A.outliers(name, s, sec_name, {sec_name: sec} if sec is not None else {})
        outl += o
        status, why = "OK", []
        if mx >= 10:
            status, why = "FAIL", why + [f"stale run {mx}"]
        elif mx >= 5:
            status, why = "WARN", why + [f"stale run {mx}"]
        if cov["longest_gap"] > 7:
            status = "WARN" if status == "OK" else status
            why.append(f"gap {cov['longest_gap']} weekdays to {cov['gap_ends']}")
        if (A.CUTOFF - pd.Timestamp(cov["last"])).days > 45:
            status = "WARN" if status == "OK" else status
            why.append(f"ends {cov['last']}")
        sus = [x for x in o if x["verdict"] == "suspected error"]
        unc = [x for x in o if x["verdict"] in ("not confirmed", "no second source")]
        if sus:
            status = "FAIL" if any(abs(x["ret_pct"]) <= 25 for x in sus) else ("WARN" if status == "OK" else status)
            why.append(f"{len(sus)} suspected error(s)")
        if unc:
            status = "WARN" if status == "OK" else status
            why.append(f"{len(unc)} unconfirmed >15% move(s)")
        rows.append({"series": name, "what": desc, "source": src, "first": cov["first"], "last": cov["last"],
                     "obs": cov["n"], "% missing weekdays": cov["pct_missing"], "longest gap": cov["longest_gap"],
                     "max stale run": mx, "outliers >15%": len(o), "status": status, "why": "; ".join(why)})
    t = pd.DataFrame(rows).set_index("series")
    # checksums of the new raw files (data/SHA256.txt lines added by 06_download_v2.py)
    ck = []
    for line in (D / "SHA256.txt").read_text().splitlines():
        h, n = line.split("  ", 1)
        p = D / n
        import hashlib
        ok = p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == h
        ck.append({"file": n, "sha256": h[:16] + "...", "status": "match" if ok else "MISMATCH"})
    return t, pd.DataFrame(outl), pd.DataFrame(ck).set_index("file")


# ============================================================================ bundle
def load_bundle_v2(B=None):
    """v1 bundle plus the v2 daily series as extra columns of B["daily"] (same calendar and <= 3-day
    forward fill as v1), so the look-ahead perturbation reaches them."""
    from .bundle import load_bundle
    B = dict(B or load_bundle())
    dl = B["daily"]
    if "VFISX" in dl:                       # already a v2 bundle (e.g. a perturbed copy)
        return B
    yv = yahoo_v2()
    new = {"VFISX": yv["VFISX"], "ARBFX": yv["ARBFX"], "CVSIX": yv["CVSIX"],
           "BUND2_Y": bund_yield_daily(2), "BUND5_Y": bund_yield_daily(5)}
    add = pd.DataFrame({k: v[~v.index.duplicated()] for k, v in new.items()})
    add = add.reindex(add.index.union(dl.index)).sort_index().ffill(limit=3).reindex(dl.index)
    B["daily"] = dl.join(add)
    return B


def bund_monthly_from_daily(y_daily, mat):
    """D10 yield-built monthly return of a constant-maturity Bund from a daily yield column (percent)."""
    y = y_daily.dropna()
    y = y.groupby(y.index.to_period("M")).last() / 100
    r = [np.nan] + [_par_bond_ret(a, b, mat - 1 / 12) for a, b in zip(y.values[:-1], y.values[1:])]
    return pd.Series(r, index=y.index)


# ============================================================================ regional universe
class V2Universe:
    """Monthly home-currency holding returns per region, weekly home-currency risk proxies, daily
    home-currency proxy levels for technicals. Wraps the v1 Universe (FX, cash, MSCI, BD_IN).
    B must come from load_bundle_v2()."""

    def __init__(self, B, U=None):
        self.B, self.U = B, U or Universe(B)
        U = self.U
        dl = B["daily"]
        self.daily_usd = pd.DataFrame({"VFISX": dl["VFISX"], "VFITX": dl["VFITX"], "VUSTX": dl["VUSTX"],
                                       "PCRIX": dl["PCRIX"], "GLD": dl["GLD"], "MERFX": dl["MERFX"], "ARBFX": dl["ARBFX"],
                                       "CVSIX": dl["CVSIX"]})
        self.bund_y = {2: dl["BUND2_Y"], 5: dl["BUND5_Y"], 10: dl["BUND_Y"]}
        # ---- global sleeves in USD, monthly
        g = pd.DataFrame({k: _me(v).pct_change(fill_method=None) for k, v in self.daily_usd.items()})
        g["ALT"] = 0.25 * g["MERFX"] + 0.25 * g["ARBFX"] + 0.5 * g["CVSIX"]
        g["ALT"] = g["ALT"].where(g[["MERFX", "ARBFX", "CVSIX"]].notna().all(axis=1))
        self.glob_usd = pd.DataFrame({"COMM": g["PCRIX"], "GOLD": g["GLD"], "ALT": g["ALT"]})
        # ---- regional monthly returns, home currency
        R = {}
        cash = U.cash_m
        us = pd.DataFrame({"EQ": U.ret_local["EQ_US"], "BD_S": g["VFISX"], "BD_M": g["VFITX"], "BD_L": g["VUSTX"]})
        R["US"] = us.join(self.glob_usd, how="outer")
        eu = pd.DataFrame({"EQ": U.ret_local["EQ_EU"],
                           **{k: bund_monthly_from_daily(self.bund_y[m], m) for k, m in BUND_MAT.items()}})
        R["EU"] = eu.join(U.convert(self.glob_usd, "EUR"), how="outer")
        inn = pd.DataFrame({"EQ": U.ret_local["EQ_IN"], "BD_S": cash["INR"], "BD_L": U.ret_local["BD_IN"]})
        inn["BD_M"] = np.nan                                                    # D38: no India medium bucket
        R["IN"] = inn.join(U.convert(self.glob_usd, "INR"), how="outer")
        self.R = {}
        for r in REGIONS:
            x = R[r][ASSETS].copy()
            x["CASH"] = cash[CCY[r]].reindex(x.index)
            x = x[(x.index >= pd.Period("1995-02", "M")) & (x.index <= pd.Period("2026-11", "M"))]
            self.R[r] = x
        self.re_us = U.ret_local["RE"]          # US REIT robustness row (D38, D48j)
        self.daily_levels = self._daily_levels()
        self.W = self._weekly()

    def has_medium(self, region):
        return region != "IN"

    def bonds(self, region):
        return ["BD_S", "BD_M", "BD_L"] if self.has_medium(region) else ["BD_S", "BD_L"]

    # ------------------------------------------------------------ daily levels, home currency
    def _daily_levels(self):
        dl, U = self.B["daily"], self.U
        fx = U.fx_d                                       # USD per unit of local currency
        usd = self.daily_usd
        alt_r = (0.25 * usd["MERFX"].pct_change(fill_method=None) + 0.25 * usd["ARBFX"].pct_change(fill_method=None)
                 + 0.5 * usd["CVSIX"].pct_change(fill_method=None))
        alt = (1 + alt_r.fillna(0)).cumprod().where(usd[["MERFX", "ARBFX", "CVSIX"]].notna().all(axis=1))
        glob = pd.DataFrame({"COMM": usd["PCRIX"], "GOLD": usd["GLD"], "ALT": alt})
        L = {}
        L["US"] = pd.DataFrame({"EQ": dl["VFINX"], "BD_S": usd["VFISX"], "BD_M": usd["VFITX"], "BD_L": usd["VUSTX"],
                                **glob})
        eu = pd.DataFrame({"EQ": dl["IEV"] / dl["USDEUR"]}, index=dl.index)
        for k, m in BUND_MAT.items():
            eu[k] = bond_index(self.bund_y[m], 1 / 252, m).reindex(dl.index)
        L["EU"] = eu.join(glob.div(fx["EUR"], axis=0))
        inn = pd.DataFrame({"EQ": dl["NIFTY_TRI"], "BD_L": dl["GSEC_TRI"]}, index=dl.index)
        L["IN"] = inn.join(glob.mul(dl["INRUSD"], axis=0))
        return L

    # ------------------------------------------------------------ weekly risk proxies (D18), home currency
    def _weekly(self):
        out = {}
        for r, lv in self.daily_levels.items():
            w = lv.apply(lambda s: s.dropna().resample("W-FRI").last()).pct_change(fill_method=None)
            if r == "EU":                               # Bund legs: weekly from weekly yields (as v1)
                for k, m in BUND_MAT.items():
                    by = self.bund_y[m].dropna().resample("W-FRI").last()
                    w[k] = bond_index(by, 1 / 52, m).pct_change(fill_method=None).reindex(w.index)
            out[r] = w[w.index <= pd.Timestamp("2026-11-30")]
        return out

    def first_full_month(self, region):
        """First holding month in which every asset the region holds has a return."""
        x = self.R[region][[a for a in ASSETS if not (a == "BD_M" and not self.has_medium(region))] + ["CASH"]]
        return x.dropna().index[0]
