"""Buckets, sub-assets, returns and decision dates for CP2/CP2b (DECISIONS D24, D25).

Monthly holding returns come from the official / investable series of D24. Weekly returns of
daily proxies feed every risk estimate that sets weights (D18). Daily proxies in local currency
feed the technical signals.
"""
import numpy as np
import pandas as pd

BUCKETS = ["EQ_US", "EQ_EU", "EQ_IN", "BD_US", "BD_EU", "BD_IN", "COMM", "RE", "ALT"]
REGION = {"EQ_US": "US", "EQ_EU": "EU", "EQ_IN": "IN", "BD_US": "US", "BD_EU": "EU", "BD_IN": "IN",
          "COMM": "US", "RE": "US", "ALT": "US"}
LOCAL_CCY = {"US": "USD", "EU": "EUR", "IN": "INR"}
NAMES = {"EQ_US": "US equity", "EQ_EU": "Europe equity", "EQ_IN": "India equity", "BD_US": "US bonds",
         "BD_EU": "Euro bonds (Bund)", "BD_IN": "India bonds (G-Sec)", "COMM": "Commodities",
         "RE": "Real estate", "ALT": "Alternatives", "GOV_US": "US Treasuries", "CR_US": "US credit",
         "PUT": "PutWrite", "CASH": "Cash"}
GOV_SHARE = 0.7                     # BD_US = 70% VFITX + 20% VWESX + 10% VWEHX (D24)


def decision_dates(cal, offset=2):
    """offset=2: second-to-last trading day of each month (D25); 3 = the 2-day-lag robustness."""
    s = pd.Series(cal, index=cal)
    g = s.groupby([cal.year, cal.month])
    out = g.apply(lambda x: x.iloc[-offset] if len(x) >= offset else pd.NaT).dropna()
    return pd.DatetimeIndex(out.values)


def _par_bond_ret(y0, y1, T):
    """Return of a par bond (annual coupon y0) bought at y0 and repriced at y1 with T years left."""
    n = int(np.ceil(T))
    t = np.arange(1, n + 1) - (n - T)
    return np.sum(y0 / (1 + y1) ** t) + 1 / (1 + y1) ** T - 1


def _bond_index(y, dt):
    """Level index from a yield series in percent, one step = dt years (constant 10y maturity)."""
    y = y.dropna() / 100
    r = [np.nan] + [_par_bond_ret(a, b, 10 - dt) for a, b in zip(y.values[:-1], y.values[1:])]
    return (1 + pd.Series(r, index=y.index).fillna(0)).cumprod()


def _me(daily_col):
    """Month-end level (last trading day) indexed by month."""
    s = daily_col.dropna()
    return s.groupby(s.index.to_period("M")).last()


class Universe:
    def __init__(self, B):
        self.B = B
        dl, mo = B["daily"], B["monthly"]
        self.cal = dl.index
        # ---------- FX (USD per unit of local currency), month-end and daily
        self.fx_d = pd.DataFrame({"USD": 1.0, "EUR": dl["USDEUR"], "INR": 1 / dl["INRUSD"]}, index=dl.index)
        self.fx_m = pd.DataFrame({c: _me(self.fx_d[c]) for c in self.fx_d})
        # ---------- daily proxy levels in local currency (technicals)
        bd_us = (1 + GOV_SHARE * dl["VFITX"].pct_change(fill_method=None) + 0.2 * dl["VWESX"].pct_change(fill_method=None)
                 + 0.1 * dl["VWEHX"].pct_change(fill_method=None)).cumprod()
        bund_d = _bond_index(dl["BUND_Y"], 1 / 252).reindex(dl.index)
        self.proxy_local = pd.DataFrame({
            "EQ_US": dl["VFINX"], "EQ_EU": dl["IEV"] / dl["USDEUR"], "EQ_IN": dl["NIFTY_TRI"],
            "BD_US": bd_us, "BD_EU": bund_d, "BD_IN": dl["GSEC_TRI"],
            "COMM": dl["PCRIX"], "RE": dl["VGSIX"], "ALT": dl["MERFX"]})
        # ---------- monthly holding returns
        self.cash_m = self._cash()
        self.ret_local = self._monthly_local()
        self.ret_usd = self._to_usd(self.ret_local)
        # ---------- weekly proxies
        self.week_usd, self.week_local = self._weekly()

    # -------------------------------------------------------------- cash (D24)
    def _cash(self):
        dl, mo = self.B["daily"], self.B["monthly"]
        usd = _me(dl["IRX"])
        inr = mo["INR_TB91"].combine_first(mo["INR_CALL"])
        rates = pd.DataFrame({"USD": usd, "EUR": mo["EUR_3M"], "INR": inr}).sort_index()
        idx = pd.period_range(rates.index.min(), self.cal[-1].to_period("M"), freq="M")
        rates = rates.reindex(idx).ffill()
        return (rates.shift(1) / 100 / 12)       # month m earns the rate known at the end of m-1

    # -------------------------------------------------------------- monthly returns in local ccy
    def _monthly_local(self):
        dl, mo = self.B["daily"], self.B["monthly"]
        r = {}
        r["EQ_US"] = mo["MSCI_US"].pct_change(fill_method=None)
        r["EQ_EU"] = mo["MSCI_EU_EUR"].pct_change(fill_method=None)
        r["EQ_IN"] = mo["MSCI_IN_INR"].pct_change(fill_method=None)
        f = {k: _me(dl[k]).pct_change(fill_method=None) for k in ["VFITX", "VWESX", "VWEHX", "PCRIX", "MERFX", "GSG", "VNQ", "PUT"]}
        r["GOV_US"] = f["VFITX"]
        r["CR_US"] = (2 * f["VWESX"] + f["VWEHX"]) / 3
        r["BD_US"] = GOV_SHARE * r["GOV_US"] + (1 - GOV_SHARE) * r["CR_US"]
        r["BD_EU"] = mo["BUND_TR"].pct_change(fill_method=None)
        gsec = _me(dl["GSEC_TRI"]).pct_change(fill_method=None)
        proxy = _bond_index(mo["IN_Y10_IMF"].dropna(), 1 / 12).pct_change(fill_method=None)
        proxy.index = mo["IN_Y10_IMF"].dropna().index
        r["BD_IN"] = gsec.combine_first(proxy[proxy.index < gsec.dropna().index[0]])
        self.bd_in_proxy_months = proxy.index[proxy.index < gsec.dropna().index[0]]
        r["COMM"], r["ALT"], r["PUT"] = f["PCRIX"], f["MERFX"], f["PUT"]
        r["RE"] = mo["NAREIT"].pct_change(fill_method=None)
        r["COMM_GSG"], r["RE_VNQ"] = f["GSG"], f["VNQ"]
        r["ALT_TSMOM"] = 0.5 * f["MERFX"] + 0.5 * (mo["TSMOM_EX"] + self.cash_m["USD"])
        out = pd.DataFrame(r).sort_index()
        return out[out.index >= pd.Period("1995-02", "M")]

    def _to_usd(self, loc):
        fxr = self.fx_m.pct_change(fill_method=None)
        out = loc.copy()
        for c in ["EQ_EU", "BD_EU"]:
            out[c] = (1 + loc[c]) * (1 + fxr["EUR"].reindex(loc.index)) - 1
        for c in ["EQ_IN", "BD_IN"]:
            out[c] = (1 + loc[c]) * (1 + fxr["INR"].reindex(loc.index)) - 1
        return out

    def convert(self, r_usd, ccy):
        """Convert USD monthly returns into an unhedged base currency."""
        if ccy == "USD":
            return r_usd
        fxr = self.fx_m[ccy].pct_change(fill_method=None).reindex(r_usd.index)
        return (1 + r_usd).div(1 + fxr, axis=0) - 1

    # -------------------------------------------------------------- weekly proxies (D18)
    def _weekly(self):
        dl = self.B["daily"]
        wk = lambda s: s.dropna().resample("W-FRI").last()
        lv = {"EQ_US": dl["VFINX"], "EQ_EU": dl["IEV"], "EQ_IN": dl["NIFTY_TRI"] / dl["INRUSD"],
              "GOV_US": dl["VFITX"], "COMM": dl["PCRIX"], "RE": dl["VGSIX"], "ALT": dl["MERFX"],
              "BD_IN": dl["GSEC_TRI"] / dl["INRUSD"], "PUT": dl["PUT"]}
        W = pd.DataFrame({k: wk(v) for k, v in lv.items()}).pct_change(fill_method=None)
        W["CR_US"] = (2 * wk(dl["VWESX"]).pct_change(fill_method=None) + wk(dl["VWEHX"]).pct_change(fill_method=None)) / 3
        by = wk(dl["BUND_Y"])
        bund = _bond_index(by, 1 / 52).pct_change(fill_method=None)
        W["BD_EU"] = (1 + bund) * (1 + wk(dl["USDEUR"]).pct_change(fill_method=None)) - 1
        W["BD_US"] = GOV_SHARE * W["GOV_US"] + (1 - GOV_SHARE) * W["CR_US"]
        W = W[W.index <= self.cal[-1]]
        # local-currency versions for the region-alone engines
        eur = wk(dl["USDEUR"]).pct_change(fill_method=None)
        inr = (1 / wk(dl["INRUSD"])).pct_change(fill_method=None)
        L = {}
        for c in W:
            L[c + "@EUR"] = (1 + W[c]) / (1 + eur) - 1
            L[c + "@INR"] = (1 + W[c]) / (1 + inr) - 1
        return W, pd.DataFrame(L)[W.index[0]:]

    def weekly(self, ccy="USD"):
        if ccy == "USD":
            return self.week_usd
        L = self.week_local[[c for c in self.week_local if c.endswith("@" + ccy)]]
        return L.rename(columns=lambda c: c.split("@")[0])

    def monthly(self, ccy="USD"):
        """Monthly holding returns of every sub-asset in base currency `ccy` (unhedged)."""
        return self.convert(self.ret_usd, ccy)
