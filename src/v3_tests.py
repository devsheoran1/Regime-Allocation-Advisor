"""v3 research-card tests t66-t69 (DECISIONS D81, defined before they were computed). Descriptive, full sample, used by
no strategy. Same verdict words as D69i. Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0).
"""
import pickle

import numpy as np
import pandas as pd
import statsmodels.api as sm

from . import config as C
from . import lab as L
from .v3_features import load_extra
from .v3_names import ASSET
from .v3_quadrants import MIN_N, QUADS, REGIONS, _crisis_mask, build_region, load_state, verdict

OUT = C.OUT / "v3"
TAB = OUT / "tables"
LEVELS = {90: (5, 95), 95: (2.5, 97.5), 99: (0.5, 99.5)}


def _save(df, name, note):
    TAB.mkdir(parents=True, exist_ok=True)
    df.to_csv(TAB / f"{name}.csv", index=False)
    (TAB / f"{name}.md").write_text(note.strip() + "\n\n" + df.to_markdown(index=False, floatfmt=".3f") + "\n")
    print(f"  wrote {name} {df.shape}")


def _vrow(n, diff, dist, s):
    """Row in the format v3_quadrants.verdict expects."""
    r = {"n": n, "spells": 99, "diff": diff}
    for lv, (lo, hi) in LEVELS.items():
        r[f"diff_lo{lv}"], r[f"diff_hi{lv}"] = np.nanpercentile(dist, lo), np.nanpercentile(dist, hi)
    return r, verdict(r, s)


def _wcorr(Xi, Yi, Wi):
    sw = Wi.sum(-1)
    mx, my = (Wi * Xi).sum(-1) / sw, (Wi * Yi).sum(-1) / sw
    dx, dy = Xi - mx[..., None], Yi - my[..., None]
    cov = (Wi * dx * dy).sum(-1) / sw
    return cov / np.sqrt((Wi * dx * dx).sum(-1) / sw * (Wi * dy * dy).sum(-1) / sw)


def _idx(n, B, seed):
    return L.stationary_paths(n, B, n, 12, np.random.default_rng(seed))


# ============================================================================ t66 slope -> growth (Harvey)
def t66(S, extra):
    B_, dd, VU, U = S["B"], S["dd"], S["VU"], S["U"]
    dl = B_["daily"]
    al = B_["alfred"]["GDPC1"].sort_values(["realtime_start", "date"])
    us = al.groupby("date")["value"].last()
    us.index = pd.PeriodIndex(us.index, freq="Q")
    gdp = {"US": us, "EU": extra["eu_gdp"]}
    mp = dd.to_period("M")
    cash_eu = pd.Series(U.cash_m["EUR"].reindex(mp).values * 1200, index=dd)
    slopes = {"US": {"10y-3m": dl["T10Y3M"].reindex(dd), "10y-2y": dl["T10Y2Y"].reindex(dd)},
              "EU": {"10y-3m": dl["BUND_Y"].reindex(dd) - cash_eu, "10y-2y": (dl["BUND_Y"] - dl["BUND2_Y"]).reindex(dd)}}
    last = pd.Series(dd, index=dd.to_period("Q")).groupby(level=0).last()
    rows = []
    for r in ["US", "EU"]:
        y = np.log(gdp[r].dropna())
        for nm, sl in slopes[r].items():
            q = pd.Series(sl.reindex(last.values).values, index=last.index)
            g = 100 * (y.reindex(q.index + 4).values - y.reindex(q.index).values)
            d = pd.DataFrame({"slope": q.values, "g": g}, index=q.index).dropna()
            d = d[d.index >= pd.Period("1997Q4", "Q")]
            m = sm.OLS(d["g"].values, sm.add_constant(d["slope"].values)).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
            b, se = float(m.params[1]), float(m.bse[1])
            row = {"n": len(d), "spells": 99, "diff": b, "diff_lo90": b - 1.645 * se, "diff_hi90": b + 1.645 * se,
                   "diff_lo95": b - 1.96 * se, "diff_hi95": b + 1.96 * se, "diff_lo99": b - 2.576 * se, "diff_hi99": b + 2.576 * se}
            rows.append({"region": r, "slope": nm, "quarters": len(d), "first quarter": str(d.index[0]), "last quarter": str(d.index[-1]),
                         "coef (pp growth per pp slope)": b, "NW t (4 lags)": float(m.tvalues[1]), "R2": float(m.rsquared),
                         "90% low": row["diff_lo90"], "90% high": row["diff_hi90"], "verdict": verdict(row, +1)})
    rows.append({"region": "IN", "slope": "-", "verdict": "not tested (no long quarterly GDP series)"})
    return pd.DataFrame(rows)


# ============================================================================ t67 stock-bond correlation by inflation (Ilmanen)
def t67(DD, XX, B=2000):
    rows = []
    for ri, r in enumerate(REGIONS):
        D, X = DD[r], XX[r]
        bd = "BD_L" if r == "IN" else "BD_M"
        ok = (~D["stale"].values) & np.isin(D["lab"].values, QUADS) & X["EQ"].notna().values & X[bd].notna().values
        lab = D["lab"].values[ok]
        down = np.isin(lab, ["Recovery", "Reflation"]).astype(float)
        up = 1 - down
        x, y = X["EQ"].values[ok], X[bd].values[ok]
        idx = _idx(len(x), B, 6900 + ri)
        cd = _wcorr(x[idx], y[idx], down[idx]) - _wcorr(x[idx], y[idx], up[idx])
        pt = float(_wcorr(x, y, down) - _wcorr(x, y, up))
        n = int(min(down.sum(), up.sum()))
        r_, v = _vrow(n, pt, cd, -1)
        rows.append({"region": r, "bond": ASSET[bd], "months inflation down": int(down.sum()), "months inflation up": int(up.sum()),
                     "corr inflation down": float(_wcorr(x, y, down)), "corr inflation up": float(_wcorr(x, y, up)),
                     "difference (down minus up)": pt, "90% low": r_["diff_lo90"], "90% high": r_["diff_hi90"],
                     "95% low": r_["diff_lo95"], "95% high": r_["diff_hi95"], "99% low": r_["diff_lo99"], "99% high": r_["diff_hi99"],
                     "verdict": v})
    return pd.DataFrame(rows)


# ============================================================================ t68 tail correlations (Page & Panariello)
def t68(S, DD, XX, B=2000):
    rows = []
    for ri, r in enumerate(REGIONS):
        D, X = DD[r], XX[r]
        bd = "BD_L" if r == "IN" else "BD_M"
        for ai, a in enumerate([bd, "COMM", "GOLD", "ALT"]):
            ok = (~D["stale"].values) & X["EQ"].notna().values & X[a].notna().values
            rows.append(_tail(f"{r} home equity", ASSET[a] if a != bd else "Home bonds", X["EQ"].values[ok], X["EQ"].values[ok],
                              X[a].values[ok], 6950 + 10 * ri + ai, B))
    mo = S["B"]["monthly"]
    px = pd.DataFrame({"US": mo["MSCI_US"], "EU": mo["MSCI_EU"], "IN": mo["MSCI_IN"]}).pct_change(fill_method=None) * 100
    px = px.loc[pd.Period("2006-01", "M"):pd.Period("2026-11", "M")].dropna()
    for pi, (a, b) in enumerate([("US", "EU"), ("US", "IN"), ("EU", "IN")]):
        rows.append(_tail(f"{a} and {b} equity (USD)", f"{b} equity", px[[a, b]].mean(axis=1).values, px[a].values, px[b].values,
                          6990 + pi, B))
    return pd.DataFrame(rows)


def _tail(pair, other, cond, x, y, seed, B):
    lo, hi = np.quantile(cond, 0.2), np.quantile(cond, 0.8)
    left, right = (cond <= lo).astype(float), (cond >= hi).astype(float)
    idx = _idx(len(x), B, seed)
    dist = _wcorr(x[idx], y[idx], left[idx]) - _wcorr(x[idx], y[idx], right[idx])
    pt = float(_wcorr(x, y, left) - _wcorr(x, y, right))
    r_, v = _vrow(int(min(left.sum(), right.sum())), pt, dist, +1)
    return {"pair": pair, "against": other, "months in each tail": int(min(left.sum(), right.sum())),
            "corr all months": float(_wcorr(x, y, np.ones(len(x)))), "corr left tail": float(_wcorr(x, y, left)),
            "corr right tail": float(_wcorr(x, y, right)), "left minus right": pt, "90% low": r_["diff_lo90"],
            "90% high": r_["diff_hi90"], "95% low": r_["diff_lo95"], "95% high": r_["diff_hi95"], "99% low": r_["diff_lo99"],
            "99% high": r_["diff_hi99"], "verdict": v}


# ============================================================================ t69 crisis months (Baur & Lucey; Erb & Harvey)
def t69(DD, XX, B=2000):
    rows = []
    for ri, r in enumerate(REGIONS):
        D, X = DD[r], XX[r]
        crisis = _crisis_mask(D.index)
        for a in ["EQ", "BD_L" if r == "IN" else "BD_M", "COMM", "GOLD"]:
            ok = (~D["stale"].values) & X[a].notna().values
            x = X[a].values[ok]
            c = crisis[ok].astype(float)
            idx = _idx(len(x), B, 6980 + ri)
            Xi, Ci = x[idx], c[idx]
            with np.errstate(invalid="ignore", divide="ignore"):
                dist = (Xi * Ci).sum(1) / Ci.sum(1) - (Xi * (1 - Ci)).sum(1) / (1 - Ci).sum(1)
            pt = float(x[c > 0].mean() - x[c == 0].mean())
            r_, v = _vrow(int(c.sum()), pt, dist, +1)
            rows.append({"region": r, "asset": ASSET.get(a, "Home bonds" if a.startswith("BD") else a), "crisis months": int(c.sum()),
                         "mean in crisis (% per month)": float(x[c > 0].mean()), "mean in other months": float(x[c == 0].mean()),
                         "difference": pt, "90% low": r_["diff_lo90"], "90% high": r_["diff_hi90"],
                         "95% low": r_["diff_lo95"], "95% high": r_["diff_hi95"], "99% low": r_["diff_lo99"],
                         "99% high": r_["diff_hi99"], "verdict (claim: above other months)": v})
    return pd.DataFrame(rows)


def run(quick=False):
    B = 200 if quick else 2000
    S = load_state()
    extra = load_extra()
    DD, XX = {}, {}
    for r in REGIONS:
        DD[r], XX[r] = build_region(S, r)
    base = ("Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0); methods and verdict rule fixed in D81 before "
            "the numbers existed. Descriptive, full sample, used by no strategy. Verdict words as D69i (90% interval). ")
    _save(t66(S, extra), "t66_slope_growth", base + "Next-4-quarter real GDP growth on the yield-curve slope at the last decision date of each quarter "
          "(Harvey 1988, 1989), Newey-West 4 lags, interval = coefficient ± 1.645 standard errors; claim: coefficient above zero.")
    _save(t67(DD, XX, B), "t67_stock_bond_corr", base + "Correlation of monthly home-equity and home-bond excess returns in inflation-down minus "
          "inflation-up months (Ilmanen 2003); claim: lower when inflation is down. Bootstrap 2,000 draws, mean block 12.")
    _save(t68(S, DD, XX, B), "t68_tail_correlations", base + "Correlation in the left tail (conditioning series in its bottom 20%) minus the right tail "
          "(top 20%) (Page & Panariello 2018, simple tail split without data augmentation); claim: higher in the left tail.")
    _save(t69(DD, XX, B), "t69_crisis_months", base + "Mean excess return in the 13 crisis months (Sep 2008-Jun 2009, Feb-Apr 2020) minus the mean in other months "
          "(Baur & Lucey 2010; Erb & Harvey 2013). Only 13 crisis months, fewer than 36, so D69f makes every verdict insufficient.")


if __name__ == "__main__":
    import sys
    run(quick="--quick" in sys.argv)
