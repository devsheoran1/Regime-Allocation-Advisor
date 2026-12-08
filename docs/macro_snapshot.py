"""Display-only public macro table (D63): last 12 months per market, from files under data/.

Used by docs/build_data.py. Nothing here feeds a signal, weight or result. Quarterly and annual series
appear only in the month they are released; the Taylor rule uses the latest output gap known that month.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE))
from src import sources as S  # noqa: E402

SNAP = CODE / "data" / "macro_snapshot"
END = pd.Timestamp("2026-11-01")                     # same cut-off as the study (D14)
MONTHS = pd.date_range(END - pd.DateOffset(months=11), END, freq="MS")
TAYLOR_NOTE = ("Taylor rule = r* + π + 0.5(π − π*) + 0.5 × output gap, with r* = 2%, π* = {}%, "
               "π = core inflation and the latest output gap known that month.")


def monthly(s):
    """Month-start index, last observation in each month, nothing after the cut-off."""
    s = s.dropna()
    s = s[s.index < END + pd.offsets.MonthBegin(1)]
    return s.groupby(s.index.to_period("M")).last().to_timestamp()


def released(q, months_after_start):
    """Move a quarterly series (indexed by quarter start) to its release month."""
    return pd.Series(q.values, index=q.index + pd.DateOffset(months=months_after_start))


def col(key, group, label, unit, s, note):
    v = monthly(s).reindex(MONTHS)
    return {"key": key, "group": group, "label": label, "unit": unit, "note": note,
            "values": [None if pd.isna(x) else round(float(x), 4) for x in v]}


def taylor(core, gap_known, pi_star):
    c = monthly(core)
    g = gap_known.reindex(c.index, method="ffill")
    return 2.0 + c + 0.5 * (c - pi_star) + 0.5 * g


def us():
    f = S.fred
    gdp = f("GDPC1")
    gap_q = (gdp / f("GDPPOT").reindex(gdp.index) - 1) * 100
    gap = released(gap_q, 3)
    ffr, y10, y2 = monthly(f("DFF")), monthly(f("DGS10")), monthly(f("DGS2"))
    u = f("UNRATE")
    nrou = f("NROU").reindex(u.index, method="ffill")
    pce = f("PCEPILFE")
    core = (pce / pce.shift(12) - 1) * 100
    cpi = f("CPIAUCSL")
    cpi_m = cpi.reindex(pd.date_range(cpi.index[0], cpi.index[-1], freq="MS"))
    pce_note = "Core PCE price index, % on a year earlier (BEA via FRED)."
    return [
        col("us_gap", "Growth", "Output gap", "pct", gap, "% of CBO potential GDP, shown in the GDP release month (FRED)."),
        col("us_gdp", "Growth", "Real GDP, q/q ann.", "pct", released(((gdp / gdp.shift(1)) ** 4 - 1) * 100, 3),
            "Real GDP, quarter on quarter, annualised (BEA via FRED)."),
        col("us_survey", "Growth", "Philly Fed survey", "level", f("GACDFSA066MSFRBPHI"),
            "Philadelphia Fed manufacturing survey, current activity (diffusion index)."),
        col("us_unemp", "Labour market", "Unemployment rate", "pct", u, "BLS via FRED."),
        col("us_unemp_gap", "Labour market", "Unemployment gap", "pct", u - nrou, "Unemployment rate minus CBO natural rate."),
        col("us_cpi", "Inflation", "CPI headline y/y", "pct", (cpi_m / cpi_m.shift(12) - 1) * 100, "BLS via FRED."),
        col("us_core", "Inflation", "Core PCE y/y", "pct", core, pce_note),
        col("us_ffr", "Policy", "Fed funds rate", "pct", ffr, "Effective rate, month end (FRED DFF)."),
        col("us_taylor", "Policy", "Taylor rule rate", "pct", taylor(core, gap, 2.0), TAYLOR_NOTE.format(2)),
        col("us_y10", "Rates and curve", "UST 10y", "pct", y10, "Month end (FRED DGS10)."),
        col("us_y2", "Rates and curve", "UST 2y", "pct", y2, "Month end (FRED DGS2)."),
        col("us_s102", "Rates and curve", "Slope 10y−2y", "bps", (y10 - y2) * 100, "10-year minus 2-year yield."),
        col("us_s2p", "Rates and curve", "Slope 2y−fed funds", "bps", (y2 - ffr) * 100, "2-year yield minus fed funds."),
    ]


def eu():
    js = json.loads((SNAP / "eurostat_gdp_qoq.json").read_text())
    t = js["dimension"]["time"]["category"]["index"]
    q = pd.Series({pd.Period(k.replace("-", ""), "Q").start_time: js["value"].get(str(i)) for k, i in t.items()},
                  dtype=float).dropna()
    am = json.loads((SNAP / "ameco_output_gap_ea.json").read_text())["series"]["docs"][0]
    ann = {int(y): v for y, v in zip(am["period"], am["value"]) if v != "NA"}
    gap = pd.Series({pd.Timestamp(y, 11, 1): v for y, v in ann.items() if y <= END.year})
    gap_known = pd.Series({m: ann[m.year] for m in pd.date_range("2024-01-01", END, freq="MS")})
    core = S.eurostat("hicp_core_yoy")
    dfr = monthly(S.fred("ECBDFR"))
    y10, y2 = monthly(S.bundesbank("bund10y_yield_daily")), monthly(S.bundesbank("bund2y_yield_daily"))
    return [
        col("eu_gap", "Growth", "Output gap", "pct", gap, "Annual, % of potential GDP (European Commission AMECO), shown in November."),
        col("eu_gdp", "Growth", "Real GDP, q/q ann.", "pct", released(((1 + q / 100) ** 4 - 1) * 100, 3),
            "Quarterly growth, annualised, shown in the release month (Eurostat)."),
        col("eu_esi", "Growth", "Economic sentiment", "level", S.eurostat("esi"), "European Commission ESI (long-run average 100)."),
        col("eu_unemp", "Labour market", "Unemployment rate", "pct", S.eurostat("unemployment"), "Eurostat."),
        col("eu_hicp", "Inflation", "HICP headline y/y", "pct", S.eurostat("hicp_all_yoy"), "Eurostat."),
        col("eu_core", "Inflation", "Core HICP y/y", "pct", core, "HICP excluding energy and food (Eurostat)."),
        col("eu_dfr", "Policy", "ECB deposit rate", "pct", dfr, "Month end."),
        col("eu_taylor", "Policy", "Taylor rule rate", "pct", taylor(core, gap_known, 2.0), TAYLOR_NOTE.format(2)),
        col("eu_y10", "Rates and curve", "Bund 10y", "pct", y10, "Month end (Deutsche Bundesbank)."),
        col("eu_y2", "Rates and curve", "Bund 2y", "pct", y2, "Month end (Deutsche Bundesbank)."),
        col("eu_s102", "Rates and curve", "Slope 10y−2y", "bps", (y10 - y2) * 100, "10-year minus 2-year yield."),
        col("eu_s2p", "Rates and curve", "Slope 2y−policy", "bps", (y2 - dfr) * 100, "2-year yield minus ECB deposit rate."),
    ]


def india():
    k = pd.read_csv(SNAP / "oecd_kei_india.csv")

    def kei(measure, transformation="_Z", activity=None):
        d = k[(k.MEASURE == measure) & (k.TRANSFORMATION == transformation)]
        d = d[d.ACTIVITY == activity] if activity else d
        return pd.Series(d.OBS_VALUE.values, index=pd.to_datetime(d.TIME_PERIOD)).sort_index()
    obs = json.loads((SNAP / "fred_india_gdp_yoy.json").read_text())["observations"]
    gdp = pd.Series({pd.Timestamp(o["date"]): float(o["value"]) for o in obs if o["value"] != "."})
    y10, tb = kei("IRLT"), kei("IR3TIB")
    return [
        col("in_gdp", "Growth", "Real GDP y/y", "pct", released(gdp, 4), "OECD via FRED, shown in the release month."),
        col("in_cli", "Growth", "Leading indicator", "level", S.oecd_cli("IND"), "OECD composite leading indicator (long-run average 100)."),
        col("in_ip", "Growth", "Industrial production y/y", "pct", kei("PRVM", "GY", "BTE"), "OECD Key Economic Indicators."),
        col("in_cpi", "Inflation", "CPI headline y/y", "pct", kei("CP", "GY"), "OECD Key Economic Indicators."),
        col("in_y10", "Rates and curve", "G-Sec 10y", "pct", y10, "OECD Key Economic Indicators, monthly average."),
        col("in_tb", "Rates and curve", "3-month rate", "pct", tb,
            "OECD 3-month rate; the study uses this series as the 91-day T-bill (cash)."),
        col("in_slope", "Rates and curve", "Slope 10y−3m", "bps", (y10 - tb) * 100, "10-year yield minus 3-month rate."),
    ]


def build():
    return {"months": [m.strftime("%Y-%m") for m in MONTHS],
            "US": us(), "EU": eu(), "IN": india()}
