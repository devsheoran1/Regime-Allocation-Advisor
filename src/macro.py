"""Real-time macro inputs, growth x inflation surprise quadrants and the survey rule (D19, D20, D26, D27).

Every input is a point-in-time table (ref, avail, value). At a decision date d only rows with
avail <= d are visible. US ALFRED series use first releases: a growth rate of reference month r
is computed inside the vintage that first published r. Surprises are then z-scored on an
expanding window of their own real-time history (>= 60 months), never on the full sample.
"""
import numpy as np
import pandas as pd
from scipy.stats import norm

MIN_Z = 60            # months (D19, D27)
TREND = 36            # months, "vs trend" (spec 3)
QUADS = ["Recovery", "Overheat", "Stagflation", "Reflation"]
PLAIN = {"Reflation": "Slowing economy, cooling prices. Bonds usually lead.",
         "Recovery": "Economy picking up, prices calm. Stocks usually lead.",
         "Overheat": "Hot economy, rising prices. Commodities usually lead.",
         "Stagflation": "Slowing economy, rising prices. Cash and real assets defend."}


# ------------------------------------------------------------------ point-in-time helpers
def first_release_transform(rel, fn, lags, freq="M"):
    """For each reference period r: fn(values of r-k for k in lags, all as of r's first-release date)."""
    rel = rel.sort_values(["date", "realtime_start"])
    by = {k: (g["realtime_start"].values, g["value"].values) for k, g in rel.groupby("date")}
    dates = sorted(by)
    pos = {d: i for i, d in enumerate(dates)}
    rows = []
    for r in dates:
        v = by[r][0][0]                                    # first publication of r
        i = pos[r]
        vals = []
        for k in lags:
            if i - k < 0:
                vals = None
                break
            rs, vs = by[dates[i - k]]
            j = np.searchsorted(rs, v, side="right") - 1
            if j < 0:
                vals = None
                break
            vals.append(vs[j])
        if vals is None:
            continue
        rows.append((pd.Timestamp(r).to_period(freq), pd.Timestamp(v), fn(np.array(vals))))
    return pd.DataFrame(rows, columns=["ref", "avail", "value"])


def trend_dev(pit, n=TREND):
    """Value minus the mean of the previous n reference periods (all published earlier)."""
    p = pit.sort_values("ref").reset_index(drop=True)
    tr = p["value"].shift(1).rolling(n, min_periods=n).mean()
    out = p.assign(value=p["value"] - tr)
    out["avail"] = p["avail"].cummax()
    return out.dropna(subset=["value"])


def yoy(pit, k=12):
    p = pit.sort_values("ref").reset_index(drop=True)
    p = p.set_index("ref")
    prev = p["value"].reindex(p.index - k).values
    out = pd.DataFrame({"ref": p.index, "avail": p["avail"].values, "value": 100 * (p["value"].values / prev - 1)})
    return out.dropna()


def minus_expectation(actual, expect, to_q=False):
    """actual(ref) - expectation for the same reference period; known when both are known."""
    a = actual.copy()
    key = a["ref"].dt.asfreq("Q") if to_q else a["ref"]
    e = expect.sort_values("ref").drop_duplicates("ref", keep="last").set_index("ref")
    if not to_q:   # expectation targets may skip months: use the latest target <= ref
        e = e.reindex(pd.period_range(e.index.min(), e.index.max(), freq="M")).ffill()
    a["value"] = a["value"].values - e["value"].reindex(key).values
    a["avail"] = np.maximum(a["avail"].values, e["avail"].reindex(key).values)
    return a.dropna()


def asof(pit, dates):
    """Latest reference period visible at each date: value and the reference month."""
    p = pit.sort_values("ref")
    av, ref, val = p["avail"].values, p["ref"].values, p["value"].values
    out_v, out_r = [], []
    for d in dates:
        m = av <= np.datetime64(d)
        if not m.any():
            out_v.append(np.nan); out_r.append(pd.NaT); continue
        j = np.where(m)[0][-1]
        out_v.append(val[j]); out_r.append(ref[j])
    return pd.Series(out_v, index=dates), pd.Series(out_r, index=dates)


def expanding_z(x, min_n=MIN_Z):
    m = x.expanding(min_n).mean()
    s = x.expanding(min_n).std()
    return (x - m) / s


# ------------------------------------------------------------------ inputs
def build_inputs(B):
    al, P = B["alfred"], B["pit"]
    I = {}
    # US growth
    I["US_G_CFNAI"] = first_release_transform(al["CFNAI"], lambda v: v.mean(), [0, 1, 2])
    I["US_G_PAYROLL"] = trend_dev(first_release_transform(al["PAYEMS"], lambda v: 100 * ((v[0] / v[1]) ** 4 - 1), [0, 3]))
    gdp = first_release_transform(al["GDPC1"], lambda v: 100 * ((v[0] / v[1]) ** 4 - 1), [0, 1], freq="Q")
    gdp["ref"] = gdp["ref"].dt.asfreq("M", how="end")
    I["US_G_GDP"] = minus_expectation(gdp, P["US_SPF_GDP"], to_q=True)
    # US inflation
    cpi = first_release_transform(al["CPIAUCSL"], lambda v: 100 * ((v[0] / v[1]) ** 4 - 1), [0, 3])
    I["US_I_CPI"] = minus_expectation(cpi, P["US_SPF_CPI"], to_q=True)
    I["US_I_COREPCE"] = trend_dev(yoy(P["US_COREPCE_IDX"]))
    # Europe
    I["EU_G_ESI"] = P["EU_ESI"]
    I["EU_G_INDCONF"] = P["EU_INDCONF"]
    I["EU_I_HICP"] = minus_expectation(P["EU_HICP_YOY"], P["EU_SPF_HICP"])
    I["EU_I_CORE"] = trend_dev(P["EU_CORE_YOY"])
    # India (vs trend, D20)
    I["IN_G_CLI"] = P["IN_CLI"]
    I["IN_G_IP"] = trend_dev(yoy(P["IN_IP_IMF"]))
    I["IN_I_CPI"] = trend_dev(yoy(P["IN_CPI_IMF"]))
    # extra US real-time series used as ML features / guardrails
    I["US_CPI_YOY_FR"] = first_release_transform(al["CPIAUCSL"], lambda v: 100 * (v[0] / v[1] - 1), [0, 12])
    I["US_COREPCE_YOY"] = yoy(P["US_COREPCE_IDX"])
    I["SAHM"] = P["SAHM"]
    return I


AXES = {"US": {"growth": ["US_G_CFNAI", "US_G_SURVEY", "US_G_PAYROLL", "US_G_GDP"],
               "inflation": ["US_I_CPI", "US_I_COREPCE"]},
        "EU": {"growth": ["EU_G_ESI", "EU_G_INDCONF"], "inflation": ["EU_I_HICP", "EU_I_CORE"]},
        "IN": {"growth": ["IN_G_CLI", "IN_G_IP"], "inflation": ["IN_I_CPI"]}}
SURVEYS = ["SURV_PHILLY", "SURV_EMPIRE", "SURV_RICHMOND", "SURV_DALLAS"]


def survey_composite(B, dates):
    """D19: mean of the regional Fed manufacturing indices visible at each date."""
    vals = pd.DataFrame({s: asof(B["pit"][s], dates)[0] for s in SURVEYS})
    return vals.mean(axis=1)


def macro_panel(B, dates):
    """Real-time macro state at each decision date (every month from 1995)."""
    I = build_inputs(B)
    X, REF = {}, {}
    for k, p in I.items():
        X[k], REF[k] = asof(p, dates)
    X["US_G_SURVEY"] = survey_composite(B, dates)
    REF["US_G_SURVEY"] = pd.Series(pd.NaT, index=dates)
    X = pd.DataFrame(X)
    Z = X.apply(expanding_z)
    out = {"raw": X, "z": Z, "ref": pd.DataFrame(REF)}
    # quadrants per region
    Q = {}
    for reg, ax in AXES.items():
        q = pd.DataFrame(index=dates)
        for a, cols in ax.items():
            score = Z[cols].mean(axis=1, skipna=True)
            p = pd.Series(norm.cdf(score), index=dates).where(score.notna())
            stale = pd.Series(False, index=dates)
            if reg == "IN":      # D20: an input older than 6 months -> neutral axis
                for c in cols:
                    r = out["ref"][c]
                    end = pd.to_datetime(r.dropna().map(lambda x: x.to_timestamp(how="end")))
                    age = (pd.Series(dates, index=dates) - end.reindex(dates)).dt.days
                    stale |= (age > 183) | r.isna()
                p = p.where(~stale, 0.5)
            q[f"{a}_score"], q[f"p_{a}_up"], q[f"{a}_stale"] = score, p.fillna(0.5), stale
        g, i = q["p_growth_up"], q["p_inflation_up"]
        q["p_Recovery"], q["p_Overheat"] = g * (1 - i), g * i
        q["p_Stagflation"], q["p_Reflation"] = (1 - g) * i, (1 - g) * (1 - i)
        P = q[[f"p_{x}" for x in QUADS]]
        q["label"] = P.idxmax(axis=1).str[2:]
        q["p_max"] = P.max(axis=1)
        q.loc[q["p_max"] <= 0.25 + 1e-9, "label"] = "Neutral"      # both axes at 0.5 (e.g. D20 stale)
        q["valid"] = q["growth_score"].notna() & q["inflation_score"].notna()
        Q[reg] = q
    out["quadrants"] = Q
    # D19 survey rule (US) and its regional analogues (D28)
    sz = {"US": expanding_z(X["US_G_SURVEY"]), "EU": Z["EU_G_INDCONF"], "IN": Z["IN_G_CLI"]}
    S = {}
    for reg, z in sz.items():
        z3 = z.rolling(3).mean()
        S[reg] = pd.DataFrame({"z": z, "z3": z3, "elevated": z3 < -1.0, "severe": z3 < -1.5})
    out["survey"] = S
    return out
