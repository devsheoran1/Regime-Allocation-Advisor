"""CP2 raw-data bundle (DECISIONS D24-D26).

Everything the CP2/CP2b study reads is loaded once into one dict of pandas objects:

  daily   : daily levels on the US trading calendar (native currency), forward fill <= 3 days
  monthly : month-end levels / rates indexed by the month (Period 'M')
  pit     : point-in-time macro tables, one per input: columns ref, avail, value
  alfred  : raw ALFRED release tables (realtime_start, date, value)

`avail` is the first date a value could have been known (D26). The no-look-ahead test
(tests/test_no_lookahead.py) perturbs every daily row dated after t, every monthly row whose
month ends after t, every pit row with avail > t and every ALFRED row published after t,
then checks that no signal or weight dated <= t moves.
"""
import numpy as np
import pandas as pd

from . import config as C
from . import sources as S

CUT = pd.Timestamp("2026-11-30")          # D14 snapshot date


def _month_end(p):
    return p.to_timestamp(how="end").normalize()


def _pit(series, lag_months, name, ref_is_month=True):
    """Monthly series dated at the first of the reference month -> pit table."""
    s = series.dropna()
    ref = s.index.to_period("M")
    avail = (ref + lag_months).to_timestamp(how="end").normalize()
    return pd.DataFrame({"ref": ref, "avail": avail, "value": s.values, "name": name})


def load_bundle():
    px = S.yahoo_all()
    cal = px.index[px["VFINX"].notna()]
    cal = cal[(cal >= "1995-01-01") & (cal <= CUT)]

    d = {}
    for t in ["VFINX", "VFITX", "VWESX", "VWEHX", "VUSTX", "VGSIX", "IEV", "PCRIX", "GSG", "MERFX",
              "SPY", "IEF", "TLT", "LQD", "HYG", "EFA", "EEM", "VNQ", "GLD", "^GDAXI", "^VIX", "^TNX", "^IRX"]:
        d[t.replace("^", "")] = px[t]
    d["NIFTY_TRI"] = S.nifty("nifty50_tri")
    d["NIFTY_PX"] = S.nifty("nifty50_price")
    d["GSEC_TRI"] = S.nifty("gsec10y_tri")
    # PutWrite: Cboe official file from 2007, Yahoo ^PUT before (CP1 rec #3), chained at the join
    cb = S.cboe("PUT")
    yp = px["^PUT"].dropna()
    yp = yp[yp.index < cb.index[0]]
    d["PUT"] = pd.concat([yp * cb.iloc[0] / yp.iloc[-1] if len(yp) else yp, cb])
    d["BUND_Y"] = S.bundesbank("bund10y_yield_daily")
    # FX: Fed H.10 primary, Yahoo only after the last H.10 date (CP1 rec #2)
    h = S.fx_h10
    eur, inr = h("DEXUSEU"), h("DEXINUS")
    eur = pd.concat([eur, px["EURUSD=X"].dropna().loc[eur.index[-1] + pd.Timedelta(days=1):]])
    inr = pd.concat([inr, px["INR=X"].dropna().loc[inr.index[-1] + pd.Timedelta(days=1):]])
    d["USDEUR"], d["INRUSD"] = eur, inr
    f = S.fred_all()
    for sid in ["BAA10Y", "T10Y2Y", "T10Y3M", "DGS2", "DGS10", "DFF"]:
        d[sid] = f[sid]
    # NFCI is dated on the Friday of the week it measures and published the next Wednesday
    d["NFCI"] = f["NFCI"].dropna().rename(lambda x: x + pd.Timedelta(days=5))
    daily = pd.DataFrame({k: v[~v.index.duplicated()] for k, v in d.items()})
    daily = daily.reindex(daily.index.union(cal)).sort_index().ffill(limit=3).reindex(cal)

    # ---------------- monthly
    m = {}
    for reg, name in [("US", "USA"), ("EU", "Europe"), ("IN", "India")]:
        m[f"MSCI_{reg}"] = S.msci(name, "NETR", "USD")
    m["MSCI_EU_EUR"] = S.msci("Europe", "NETR", "EUR")
    m["MSCI_IN_INR"] = S.msci("India", "NETR", "INR")
    m["NAREIT"] = S.nareit("Equity", "Total", "Index")
    m["TSMOM_EX"] = S.aqr_tsmom()["TSMOM"]
    m["BUND_TR"] = (1 + S.bund_return_monthly()).cumprod()
    m["IN_Y10_IMF"] = S.dbnomics("imf_ifs_gsec_yield")
    m["IN_Y10_OECD"] = f["INDIRLTLT01STM"].dropna()
    m["EUR_3M"] = f["IR3TIB01DEM156N"].dropna()
    m["INR_TB91"] = f["INDIR3TIB01STM"].dropna()
    m["INR_CALL"] = f["IRSTCI01INM156N"].dropna()
    m["US_CPI_LATEST"] = f["CPIAUCSL"].dropna()          # evaluation only (Monte Carlo inflation)
    monthly = {}
    for k, v in m.items():
        v = v.dropna()
        v = v[~v.index.duplicated(keep="last")]
        v.index = pd.DatetimeIndex(v.index).to_period("M")
        monthly[k] = v[~v.index.duplicated(keep="last")]
    monthly = pd.DataFrame(monthly).sort_index()
    monthly = monthly[monthly.index <= CUT.to_period("M")]

    # ---------------- point-in-time macro (D26)
    pit = []
    pit.append(_pit(f["CFNAIMA3"], 1, "CFNAIMA3_latest"))   # not used for the US axis (ALFRED is)
    pit.append(_pit(f["GACDFSA066MSFRBPHI"], 0, "SURV_PHILLY"))
    pit.append(_pit(f["GACDISA066MSFRBNY"] if "GACDISA066MSFRBNY" in f else pd.Series(dtype=float), 0, "SURV_EMPIRE"))
    pit.append(_pit(f["BACTSAMFRBDAL"], 1, "SURV_DALLAS"))
    pit.append(_pit(S.richmond_composite().rename(lambda x: pd.Timestamp(x)), 1, "SURV_RICHMOND"))
    pit.append(_pit(f["PCEPILFE"], 1, "US_COREPCE_IDX"))
    pit.append(_pit(f["SAHMREALTIME"], 1, "SAHM"))
    pit.append(_pit(S.eurostat("esi"), 1, "EU_ESI"))
    pit.append(_pit(S.eurostat("industry_confidence"), 1, "EU_INDCONF"))
    pit.append(_pit(S.eurostat("hicp_all_yoy"), 1, "EU_HICP_YOY"))
    pit.append(_pit(S.eurostat("hicp_core_yoy"), 1, "EU_CORE_YOY"))
    pit.append(_pit(S.oecd_cli("IND"), 1, "IN_CLI"))
    pit.append(_pit(S.dbnomics("imf_ifs_ip_index"), 2, "IN_IP_IMF"))
    pit.append(_pit(f["INDPROINDMISMEI"], 2, "IN_IP_FRED"))
    pit.append(_pit(S.dbnomics("imf_ifs_cpi_index"), 1, "IN_CPI_IMF"))
    pit.append(_pit(f["INDCPIALLMINMEI"], 1, "IN_CPI_FRED"))
    # ECB SPF 1y-ahead HICP: indexed by target month, published ~10 months before it (D26)
    spf = S.ecb_spf("spf_hicp_p12m")
    ref = pd.DatetimeIndex(spf.index).to_period("M")
    pit.append(pd.DataFrame({"ref": ref, "avail": (ref - 10).to_timestamp(how="end").normalize(),
                             "value": spf.values, "name": "EU_SPF_HICP"}))
    # Philly SPF: expectation for the survey quarter itself, known from mid-quarter
    for var, num, den, nm in [("RGDP", "RGDP2", "RGDP1", "US_SPF_GDP"), ("CPI", "CPI2", None, "US_SPF_CPI")]:
        df = pd.read_excel(S.D / "more" / "philly_spf_median_level.xlsx", sheet_name=var)
        q = pd.PeriodIndex.from_fields(year=df["YEAR"], quarter=df["QUARTER"], freq="Q")
        if den:
            val = 100 * ((pd.to_numeric(df[num], errors="coerce") / pd.to_numeric(df[den], errors="coerce")) ** 4 - 1)
        else:
            val = pd.to_numeric(df[num], errors="coerce")
        pit.append(pd.DataFrame({"ref": q, "avail": q.to_timestamp() + pd.Timedelta(days=45),
                                 "value": val.values, "name": nm}).dropna())
    pit = {p["name"].iloc[0]: p.drop(columns="name").reset_index(drop=True) for p in pit if len(p)}

    alfred = {sid: S.alfred_releases(sid)[["realtime_start", "date", "value"]]
              .query("realtime_start <= @CUT").reset_index(drop=True)
              for sid in ["CFNAI", "CPIAUCSL", "PAYEMS", "GDPC1", "UNRATE", "INDPRO"]}
    return {"daily": daily, "monthly": monthly, "pit": pit, "alfred": alfred}


def perturb(B, t, seed=1):
    """Copy of the bundle where everything dated after t is replaced by noise (look-ahead test)."""
    t = pd.Timestamp(t)
    rng = np.random.default_rng(seed)
    out = {}
    dl = B["daily"].copy().astype(float)
    late = dl.index > t
    dl.loc[late] = dl.loc[late] * rng.uniform(0.5, 1.5, size=dl.loc[late].shape)
    out["daily"] = dl
    mo = B["monthly"].copy().astype(float)
    late = mo.index.to_timestamp(how="end") > t
    mo.loc[late] = mo.loc[late] * rng.uniform(0.5, 1.5, size=mo.loc[late].shape)
    out["monthly"] = mo
    out["pit"] = {}
    for k, p in B["pit"].items():
        p = p.copy()
        p["value"] = p["value"].astype(float)
        late = p["avail"] > t
        p.loc[late, "value"] = p.loc[late, "value"] * rng.uniform(-2, 3, late.sum())
        out["pit"][k] = p
    out["alfred"] = {}
    for k, a in B["alfred"].items():
        a = a.copy()
        a["value"] = a["value"].astype(float)
        late = a["realtime_start"] > t
        a.loc[late, "value"] = a.loc[late, "value"] * rng.uniform(0.5, 1.5, late.sum())
        out["alfred"][k] = a
    return out
