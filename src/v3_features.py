"""v3 features (DECISIONS D70, D76, D78a): real-time date-level and asset-level features for the AI engine.

Every value dated d (decision date, D25) uses data dated <= d only; first releases and publication lags as D26; expanding
z-scores with a 36-month minimum (D76b); asset-level features standardised across the region's assets at each date (D76a).
A feature that cannot be made real-time-safe is dropped, not approximated. Post-v2 study, pre-registered in commit 11e0545
(amended in 15f4ee0).

    FE = build(S, extra)      # S: v2 signal dict (cache or fresh), extra = load_extra()
    FE["date"][region]        # DataFrame indexed by decision date
    FE["asset"][region]       # dict name -> DataFrame (dates x assets), cross-sectionally standardised
"""
import numpy as np
import pandas as pd

from . import config as C
from . import sources as SRC
from .bundle import _pit
from .macro import asof, yoy
from .v3_names import ASSET

REGIONS = ["US", "EU", "IN"]
BIS_AREA = {"US": "US", "EU": "XM", "IN": "IN"}
ASSETS5 = ["EQ", "BD", "COMM", "GOLD", "ALT"]            # D71a: BD = home bond sleeve (D40)
MIN_Z = 36
STALE_DAYS = 183                                          # D20: an input older than 6 months is stale
HAM_H, HAM_P, HAM_MIN_OBS = 8, 4, 30                      # Hamilton (2018): h = 8 quarters, 4 lags; >= 30 regression rows
DATE_FEATURES = {      # name: (group, source study, tier)
    "p_Recovery": ("regime", "Kritzman, Page & Turkington 2012; Greetham & Hartnell 2004", "A"),
    "p_Overheat": ("regime", "Kritzman, Page & Turkington 2012; Greetham & Hartnell 2004", "A"),
    "p_Stagflation": ("regime", "Kritzman, Page & Turkington 2012; Greetham & Hartnell 2004", "A"),
    "p_Reflation": ("regime", "Kritzman, Page & Turkington 2012; Greetham & Hartnell 2004", "A"),
    "growth_score": ("regime", "Kritzman, Page & Turkington 2012", "A"),
    "infl_score": ("regime", "Kritzman, Page & Turkington 2012", "A"),
    "p_turb": ("regime", "Kritzman, Page & Turkington 2012 (v2 GMM)", "A"),
    "vix_z": ("risk", "Global fear gauge (D70b)", "A"),
    "us_p_turb": ("risk", "US turbulence as global fear gauge for EU and IN (D70b)", "A"),
    "rv21_z": ("risk", "Realised volatility (D70b)", "A"),
    "volvol_z": ("risk", "Vol-of-vol (D70b)", "A"),
    "slope_10y2y_z": ("rates", "Harvey 1988, 1989", "A"),
    "slope_10y3m_z": ("rates", "Harvey 1988, 1989", "A"),
    "sb_corr36_z": ("cross-asset", "Ilmanen 2003; Campbell, Pflueger & Viceira 2020", "A"),
    "ogap_z": ("macro", "Hamilton 2018; Cooper & Priestley 2009 (India: CLI proxy)", "A"),
    "cli_z": ("macro", "Lumholdt S7 (OECD CLI level)", "B"),
    "cli_chg3_z": ("macro", "Lumholdt S7 (OECD CLI 3-month change)", "B"),
    "taylor_gap_z": ("macro", "Taylor 1993; Bernanke 2015", "B"),
    "gap_x_rv_z": ("macro", "Biswas 2014", "B"),
}
ASSET_FEATURES = {"mom3": ("momentum", "Moskowitz, Ooi & Pedersen 2012", "B"),
                  "mom12": ("momentum", "Moskowitz, Ooi & Pedersen 2012", "B"),
                  "vol12": ("risk", "Own trailing 12-month volatility (D70c)", "B"),
                  "carry_z": ("carry", "Koijen et al. 2018 (bond sleeve only)", "B")}


# ============================================================================ extra raw inputs (outside the bundle)
def load_extra():
    """BIS policy rates (D75) and Eurostat euro-area real GDP (D70b); both are files, so the look-ahead test must
    perturb them with perturb_extra."""
    bis = pd.read_csv(C.ROOT / "data" / "macro_snapshot" / "bis_cbpol_monthly_US_XM_IN.csv")
    pol = {}
    for r in REGIONS:
        x = bis[bis.REF_AREA == BIS_AREA[r]]
        pol[r] = pd.Series(x.OBS_VALUE.values, index=pd.PeriodIndex(x.TIME_PERIOD, freq="M")).sort_index()
    import json
    j = json.loads((C.ROOT / "data" / "eurostat" / "namq_10_gdp_EA20_CLV10_SCA_B1GQ.json").read_text())
    idx = sorted(j["dimension"]["time"]["category"]["index"].items(), key=lambda kv: kv[1])
    vals = {int(k): v for k, v in j["value"].items()}
    q = pd.PeriodIndex([k for k, _ in idx], freq="Q")
    eu = pd.Series([vals.get(i) for _, i in idx], index=q, dtype=float).dropna()
    cli = {a: SRC.oecd_cli(a) for a in ["USA", "G4E", "IND"]}
    return {"policy": pol, "eu_gdp": eu, "cli": cli}


def perturb_extra(extra, t, seed=0):
    """Replace every extra input published after t by noise (look-ahead test)."""
    rng = np.random.default_rng(seed)
    t = pd.Timestamp(t)
    out = {"policy": {}, "cli": {}}
    for r, s in extra["policy"].items():
        s = s.copy()
        late = s.index > t.to_period("M")
        s[late] = s[late] * rng.uniform(0.5, 1.5, late.sum())
        out["policy"][r] = s
    g = extra["eu_gdp"].copy()
    late = g.index.to_timestamp(how="end") + pd.offsets.MonthEnd(2) > t
    g[late] = g[late] * rng.uniform(0.9, 1.1, late.sum())
    out["eu_gdp"] = g
    for a, s in extra["cli"].items():
        s = s.copy()
        late = s.index.to_period("M") + 1 > t.to_period("M")
        s[late] = s[late] * rng.uniform(0.9, 1.1, late.sum())
        out["cli"][a] = s
    return out


# ============================================================================ helpers
def ez(x, n=MIN_Z):
    """Expanding z-score with a minimum of n observations (using data up to and including each date), winsorised at +-5."""
    z = (x - x.expanding(n).mean()) / x.expanding(n).std()
    return z.clip(-5, 5)


def _rv_daily(p):
    r = p.dropna().pct_change(fill_method=None)
    return np.sqrt(252 * (r ** 2).rolling(21).mean()).dropna()


def hamilton_gap(logy, h=HAM_H, p=HAM_P, min_obs=HAM_MIN_OBS):
    """Hamilton (2018) gap at the last observation of the quarterly log series logy (already restricted to what is
    known): residual of y_t on a constant and y_{t-h} ... y_{t-h-p+1}, estimated on all data up to the last quarter."""
    y = logy.values
    n = len(y)
    rows = n - h - p + 1
    if rows < min_obs:
        return np.nan
    X = np.column_stack([np.ones(rows)] + [y[p - 1 - j: n - h - j] for j in range(p)])
    z = y[h + p - 1:]
    b, *_ = np.linalg.lstsq(X, z, rcond=None)
    return float(100 * (z[-1] - X[-1] @ b))


def us_gap(al, dates):
    """US Hamilton gap from the GDPC1 vintage known at each date (ALFRED all-releases: latest value per quarter with
    realtime_start <= d)."""
    g = al.sort_values(["realtime_start", "date"])
    rs = g["realtime_start"].values.astype("datetime64[ns]")
    out = {}
    for d in dates:
        k = np.searchsorted(rs, np.datetime64(d), side="right")
        v = g.iloc[:k].groupby("date")["value"].last().sort_index()
        out[d] = hamilton_gap(np.log(v)) if len(v) else np.nan
    return pd.Series(out)


def eu_gap(gdp, dates):
    """Euro-area Hamilton gap: quarter q is known from the end of the second month after the quarter ends (D7)."""
    avail = (gdp.index.to_timestamp(how="end").normalize() + pd.offsets.MonthEnd(2)).values
    out = {}
    for d in dates:
        k = int((avail <= np.datetime64(d)).sum())
        out[d] = hamilton_gap(np.log(gdp.iloc[:k])) if k else np.nan
    return pd.Series(out)


def _monthly_asof(s, dates, lag=1):
    """Value of a Period-indexed monthly series for reference month (month of d) - lag."""
    return pd.Series(s.reindex(dates.to_period("M") - lag).values, index=dates)


def _stale_mask(ref, dates):
    end = ref.map(lambda x: x.to_timestamp(how="end") if pd.notna(x) else pd.NaT)
    return (pd.Series(dates, index=dates) - pd.to_datetime(end)).dt.days > STALE_DAYS


# ============================================================================ build
def build(S, extra=None):
    from .v2_data import V2Universe  # noqa: F401  (S["VU"] is already one)
    extra = extra or load_extra()
    B, VU, U, dd, mac, preg = S["B"], S["VU"], S["U"], S["dd"], S["mac"], S["preg"]
    mp = dd.to_period("M")
    dl, mo, pit = B["daily"], B["monthly"], B["pit"]
    out_date, out_asset, meta = {}, {}, {}

    # ---- shared: cash rate known at d (end of m-1), US P_turb, VIX, CLI
    cash = {r: pd.Series(U.cash_m[{"US": "USD", "EU": "EUR", "IN": "INR"}[r]].reindex(mp).values * 1200, index=dd) for r in REGIONS}
    vix = pd.Series(dl["VIX"].reindex(dd).values, index=dd)
    us_pt = preg["US"]["p_turb"].reindex(dd)
    cli_pit = {"US": _pit(extra["cli"]["USA"], 1, "CLI_US"), "EU": _pit(extra["cli"]["G4E"], 1, "CLI_EU"),
               "IN": _pit(extra["cli"]["IND"], 1, "CLI_IN")}
    cli_chg = {k: _pit(v.dropna() - v.dropna().shift(3), 1, "CLICHG").dropna(subset=["value"]) for k, v in
               {"US": extra["cli"]["USA"], "EU": extra["cli"]["G4E"], "IN": extra["cli"]["IND"]}.items()}

    # ---- output gaps (D70b)
    gaps = {"US": us_gap(B["alfred"]["GDPC1"], dd), "EU": eu_gap(extra["eu_gdp"], dd)}
    cli_lvl, cli_ref = {}, {}
    for r in REGIONS:
        cli_lvl[r], cli_ref[r] = asof(cli_pit[r], dd)
    cs = extra["cli"]["IND"].dropna()
    dev = cs - cs.shift(1).rolling(36, min_periods=36).mean()        # CLI minus its trailing 36-month mean
    gaps["IN"], _ = asof(_pit(dev.dropna(), 1, "CLIDEV"), dd)         # India proxy (labelled "proxy")

    # ---- inflation for the Taylor gap
    infl = {}
    infl["US"], _ = asof(yoy(pit["US_COREPCE_IDX"]), dd)
    infl["EU"], _ = asof(pit["EU_CORE_YOY"], dd)
    v, ref = asof(yoy(pit["IN_CPI_IMF"]), dd)
    infl["IN"] = v.where(~_stale_mask(ref, dd))

    # ---- India 10y splice (OECD where it exists, IMF before; D12)
    in10 = mo["IN_Y10_OECD"].combine_first(mo["IN_Y10_IMF"])

    for r in REGIONS:
        F = pd.DataFrame(index=dd)
        q = mac["quadrants"][r].reindex(dd)
        for k in ["Recovery", "Overheat", "Stagflation", "Reflation"]:
            F[f"p_{k}"] = q[f"p_{k}"]
        F["growth_score"], F["infl_score"] = q["growth_score"], q["inflation_score"]
        F["p_turb"] = preg[r]["p_turb"].reindex(dd)
        F["us_p_turb"] = us_pt if r != "US" else preg["US"]["p_turb"].reindex(dd)
        F["vix_z"] = ez(vix)
        eq = VU.daily_levels[r]["EQ"].dropna()
        rv = _rv_daily(eq)
        rvd = rv.reindex(rv.index.union(dd)).ffill(limit=5).reindex(dd)
        wk = rv.resample("W-FRI").last().rolling(26).std()
        vvd = wk.reindex(wk.index.union(dd)).ffill(limit=7).reindex(dd)
        F["rv21_z"], F["volvol_z"] = ez(rvd), ez(vvd)
        # slopes
        if r == "US":
            s2, s3 = dl["T10Y2Y"].reindex(dd), dl["T10Y3M"].reindex(dd)
        elif r == "EU":
            s2 = (dl["BUND_Y"] - dl["BUND2_Y"]).reindex(dd)
            s3 = dl["BUND_Y"].reindex(dd) - cash[r]
        else:
            s2 = pd.Series(np.nan, index=dd)                           # no India 2y series: dropped for India
            s3 = _monthly_asof(in10, dd, 1) - cash[r]
        F["slope_10y2y_z"], F["slope_10y3m_z"] = ez(s2), ez(s3)
        # stock-bond correlation (36 months, complete months before d's month)
        R = VU.R[r]
        bd = "BD_L" if r == "IN" else "BD_M"
        c36 = R["EQ"].rolling(36).corr(R[bd])
        F["sb_corr36_z"] = ez(_monthly_asof(c36, dd, 1))
        # output gap, CLI, Taylor gap, Biswas interaction
        gap = gaps[r]
        F["ogap_z"] = ez(gap)
        F["cli_z"] = ez(cli_lvl[r])
        chg, cref = asof(cli_chg[r], dd)
        F["cli_chg3_z"] = ez(chg)
        pol = _monthly_asof(extra["policy"][r], dd, 1)
        pi = infl[r]
        rstar = pd.Series(np.where(dd < pd.Timestamp("2009-01-01"), 2.0, 1.0), index=dd)
        taylor = pi + rstar + 0.5 * (pi - 2.0) + 0.5 * gap
        F["taylor_gap_z"] = ez(pol - taylor)
        F["gap_x_rv_z"] = (F["ogap_z"] * F["rv21_z"]).clip(-25, 25)
        out_date[r] = F

        # ---- asset-level (D70c, D76a): monthly series through the last complete month, standardised across assets
        legs = VU.bonds(r)
        M = pd.DataFrame({"EQ": R["EQ"], "BD": R[legs].mean(axis=1, skipna=False), "COMM": R["COMM"], "GOLD": R["GOLD"],
                          "ALT": R["ALT"]})
        lr = np.log1p(M)
        feats = {"mom3": np.expm1(lr.rolling(3, min_periods=3).sum()), "mom12": np.expm1(lr.rolling(12, min_periods=12).sum()),
                 "vol12": M.rolling(12, min_periods=12).std() * np.sqrt(12)}
        A = {}
        for name, X in feats.items():
            Xd = pd.DataFrame(X.reindex(mp - 1).values, index=dd, columns=ASSETS5)
            n = Xd.notna().sum(axis=1)
            z = Xd.sub(Xd.mean(axis=1), axis=0).div(Xd.std(axis=1, ddof=0), axis=0)
            A[name] = z.where(n >= 3).clip(-5, 5)
        # bond carry (bond sleeve only): (10y yield - home cash)/12, expanding z
        y10 = dl["DGS10"].reindex(dd) if r == "US" else (dl["BUND_Y"].reindex(dd) if r == "EU" else _monthly_asof(in10, dd, 1))
        cz = ez((y10 - cash[r]) / 12)
        carry = pd.DataFrame(np.nan, index=dd, columns=ASSETS5)
        carry["BD"] = cz
        A["carry_z"] = carry
        out_asset[r] = A
    return {"date": out_date, "asset": out_asset, "meta": meta}


# ============================================================================ t62 table
def t62(FE, S, path):
    """Feature table: source study, regions built, first valid decision date, share missing in the evaluation window."""
    od = S["od"]
    rows = []
    for name, (grp, study, tier) in DATE_FEATURES.items():
        for r in REGIONS:
            s = FE["date"][r][name]
            ok = s.dropna()
            rows.append({"feature": name, "level": "date", "group": grp, "tier": tier, "source study": study, "region": r,
                         "built": "yes" if len(ok) else "no (dropped)", "first valid date": str(ok.index[0].date()) if len(ok) else "",
                         "missing in 2005-12..2026-10 (%)": 100 * s.loc[od].isna().mean()})
    for name, (grp, study, tier) in ASSET_FEATURES.items():
        for r in REGIONS:
            s = FE["asset"][r][name]
            ok = s.dropna(how="all")
            rows.append({"feature": name, "level": "asset", "group": grp, "tier": tier, "source study": study, "region": r,
                         "built": "yes" if len(ok) else "no (dropped)", "first valid date": str(ok.index[0].date()) if len(ok) else "",
                         "missing in 2005-12..2026-10 (%)": 100 * s.loc[od].isna().all(axis=1).mean() if len(ok) else 100.0})
    T = pd.DataFrame(rows)
    T.to_csv(path.with_suffix(".csv"), index=False)
    return T


DROPPED = [
    ("CAPE; earnings yield minus real 10y yield (US)", "Campbell & Shiller 1998; Asness 2003", "B",
     "Shiller's public file (econ.yale.edu/~shiller/data/ie_data.xls, fetched 9 Dec 2026) stops in Sep 2023 and no free earnings series covers Oct 2023 - Nov 2026, "
     "so the feature would be missing for the last 38 months; dropped, not approximated (D70d). The horizon module cannot show a current CAPE expected return."),
    ("US CBO and EU AMECO output gaps", "Cooper & Priestley 2009", "A", "Not real-time (revised, annual); display only on the Today page (D70b, D77)."),
    ("India 10y minus 2y slope", "Harvey 1988, 1989", "A", "No India 2-year yield series; the 10y minus 3-month slope is built (D70b)."),
    ("Equity dividend-yield carry", "Koijen et al. 2018", "B", "No free dividend-yield series for the MSCI indices (D70c)."),
    ("Commodity and gold carry", "Koijen et al. 2018", "B", "No futures curve data (D70c)."),
    ("Laubach-Williams r* in the Taylor gap", "Laubach & Williams 2003", "C", "Tier C; the Taylor gap uses the fixed r* of D70b."),
    ("Policy-rate rising/falling (monetary condition)", "Conover et al. 2008", "C", "Test table only, not a feature (D70f)."),
]


def run():
    import pickle
    import time
    t0 = time.time()
    OUT = C.OUT / "v3"
    (OUT / "cache").mkdir(parents=True, exist_ok=True)
    (OUT / "tables").mkdir(parents=True, exist_ok=True)
    S = pickle.loads((C.OUT / "v2" / "cache" / "signals.pkl").read_bytes())
    extra = load_extra()
    FE = build(S, extra)
    (OUT / "cache" / "features.pkl").write_bytes(pickle.dumps(FE))
    T = t62(FE, S, OUT / "tables" / "t62_features")
    wide = T.pivot_table(index=["feature", "level", "group", "tier", "source study"], columns="region",
                         values="first valid date", aggfunc="first")[REGIONS].reset_index()
    miss = T.pivot_table(index="feature", columns="region", values="missing in 2005-12..2026-10 (%)", aggfunc="first")[REGIONS]
    miss.columns = [f"missing % {c}" for c in miss.columns]
    wide = wide.merge(miss.reset_index(), on="feature")
    wide = wide.replace({"": "dropped"})
    order = list(DATE_FEATURES) + list(ASSET_FEATURES)
    wide = wide.set_index("feature").loc[order].reset_index()
    md = ["# t62 v3 feature table (D70, D76, D78a; frozen at the end of CP6c, before any model is trained)", "",
          "Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0). Every feature uses data dated on or before the decision date; "
          "first releases and publication lags as D26 (ALFRED vintages for US GDP; latest vintage where no vintages exist, the D26 limitation); "
          "expanding z-score with a 36-month minimum, clipped at +-5 (D76b); asset-level features are standardised across the region's assets at each date (D76a). "
          "'first valid' = first decision date with a value; 'missing %' = share of the 251 evaluation-window decision dates (Dec 2005 - Oct 2026) without a value "
          "(missing values are handled by the model, D76b). India's output gap is the OECD CLI deviation from its trailing 36-month mean, a labelled proxy; "
          "India's Taylor gap uses that proxy and CPI inflation (missing once the IMF CPI is more than six months old).", "",
          "Hamilton (2018) gap: log real GDP regressed on a constant and its values 8 to 11 quarters earlier, re-estimated at each decision date on the data known then "
          "(US: ALFRED GDPC1 vintage; euro area EA20: Eurostat namq_10_gdp, quarter known from the end of the second month after it ends; at least 30 regression rows).", "",
          "## Built features", "", wide.to_markdown(index=False, floatfmt=".0f"), "", "## Not built (dropped, not approximated)", "",
          pd.DataFrame(DROPPED, columns=["feature", "source study", "tier", "why"]).to_markdown(index=False), "",
          "Targets, not features: the 3-month and 12-month cross-asset excess returns of D71 (CP6d)."]
    (OUT / "tables" / "t62_features.md").write_text("\n".join(md) + "\n")
    print(f"  wrote t62_features, cache/features.pkl [{time.time() - t0:.0f}s]")
    return FE


if __name__ == "__main__":
    run()
