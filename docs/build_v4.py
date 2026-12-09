"""Dashboard v4 data (docs/data/v4/*.json) from the frozen v3 tables and the cached engine state. Read-only: nothing here
trains a model or changes a result. Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0).

    python docs/build_v4.py      (needs outputs/v2/cache/signals.pkl, outputs/v3/cache/*.pkl and outputs/v3/tables)

Files: landing.json, research.json (copy of research_cards.json), today.json, engine.json, ips.json, methods.json.
Every number the site shows is written here as a number; the page text is built from these fields by js/v4.js.
"""
import json
import re
import pickle
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE))
from src import config as C                              # noqa: E402
from src import v2_engine as EN                         # noqa: E402
from src import v3_engine as E                           # noqa: E402
from src import v3_features as FT                        # noqa: E402
from src import v3_strategies as ST                      # noqa: E402
from src import v3_study as V3                           # noqa: E402
from src.macro import asof, yoy                          # noqa: E402
from src.v3_names import ASSET, CLOCK_TERM, DISPLAY, PROJECT_LABEL, STRATEGY  # noqa: E402
from src.v3_quadrants import QUADS, REGIONS, build_region  # noqa: E402

DOCS = CODE / "docs"
OUT = DOCS / "data" / "v4"
TAB = C.OUT / "v3" / "tables"
NAME = {"US": "United States", "EU": "Euro area", "IN": "India"}
CCY = {"US": "USD", "EU": "EUR", "IN": "INR"}
PROFILES = ["Conservative", "Balanced", "Growth", "Aggressive"]
ASSETS = ["EQ", "BD", "COMM", "GOLD", "ALT", "CASH"]
ASSET_PUBLIC = {"EQ": "Home equity", "BD": "Government bonds", "COMM": "Commodities", "GOLD": "Gold",
                "ALT": "Alternatives", "CASH": "Cash"}
PROFILE_TBL = {p: {"sigma": v[0] * 100, "eq": [v[1] * 100, v[2] * 100], "band": v[3] * 100, "cash": v[4] * 100,
                   "gamma": v[5], "maxdd": v[6] * 100} for p, v in ST.PROFILES.items()}
FEATURE_PUBLIC = {
    "p_Recovery": "Probability of Recovery", "p_Overheat": "Probability of Expansion", "p_Stagflation": "Probability of Peak",
    "p_Reflation": "Probability of Recession", "growth_score": "Growth score", "infl_score": "Inflation score",
    "p_turb": "Probability of a turbulent market", "us_p_turb": "US turbulence (global fear gauge)",
    "vix_z": "VIX", "rv21_z": "Realised volatility", "volvol_z": "Volatility of volatility",
    "slope_10y2y_z": "Yield curve 10y minus 2y", "slope_10y3m_z": "Yield curve 10y minus 3m",
    "sb_corr36_z": "36-month stock-bond correlation", "ogap_z": "Output gap", "cli_z": "Leading indicator level",
    "cli_chg3_z": "Leading indicator change", "taylor_gap_z": "Taylor-rule gap", "gap_x_rv_z": "Output gap times volatility",
    "mom3": "3-month momentum", "mom12": "12-month momentum", "vol12": "12-month volatility", "carry_z": "Bond carry",
    **{f"dummy {k}": f"{v} normal average return (baseline)" for k, v in
       {"EQ": "Home equity's", "BD": "Government bonds'", "COMM": "Commodities'", "GOLD": "Gold's", "ALT": "Alternatives'"}.items()}}


import re as _re
_CODE = _re.compile(r"\s*[\[(]?\b(?:D\d{1,3}[a-z]?|t\d{1,3}[a-z]?(?:_[A-Za-z0-9]+)*|v[123]|CP\d+)\b[\])]?(?:[,;]?)")
_SNAKE = _re.compile(r"\b[A-Za-z0-9]+_[A-Za-z0-9_]+\b")
_NUM = _re.compile(r"(?<![\w.])[+\-−]?\d+(?:\.\d+)?%?(?![\w.])")


PUBLIC_NAMES = [("Clock rules strategy", "cycle-based tilt"), ("Clock rules", "cycle-based tilt"), ("Buy-and-hold", "base portfolio"),
                ("AI ranking, with safety gate", "AI-guided tilt (record-checked)"), ("AI ranking, always on", "AI-guided tilt (always on)"),
                ("safety gate", "safety check"), ("strategic mix", "base portfolio")]


def public_text(s):
    """Plain text for the site: no table or decision codes, no snake_case file names, no embedded numbers (the numbers
    are shown from their own fields, through the formatter). Years are kept."""
    if not s:
        return s
    s = (s.replace("10y-2y", "10-year minus 2-year").replace("10y-3m", "10-year minus 3-month")
           .replace("Claims C1 to C4", "The four Investment Clock claims")
           .replace("Axis contrasts B1 to B7", "The seven All Weather contrasts")
           .replace("output-gap claims O1 to O12", "the twelve output-gap claims")
           .replace("computed in CP6d", "not yet computed")
           .replace("(CP6d)", "").replace("in CP6d", "later"))
    for old, new in PUBLIC_NAMES:
        s = s.replace(old, new)
    s = re.sub(r"\b[BCO]\d{1,2}\b(?: to [BCO]\d{1,2}\b)?", "", s)
    code = r"(?:\bD\d{1,3}[a-z]?\b|\bt\d{1,3}[a-z]?(?:_[A-Za-z0-9]+)*\b|\bv[123]\b|\bS\d{1,2}\b|\bCP\d+\b|_[A-Za-z0-9_]+)"
    out = _re.sub(r"\([^()]*" + code + r"[^()]*\)", "", s)       # parenthetical that names a code: drop it whole
    out = _re.sub(r"\[[^\]]*\]", "", out)
    out = _re.sub(code + r"\s*:\s*", "", out)                       # "t66: next ..." -> "next ..."
    out = _CODE.sub("", out)
    out = _SNAKE.sub("", out)
    out = _NUM.sub(lambda m: m.group(0) if len(m.group(0)) == 4 and m.group(0).isdigit() else "", out)
    out = _re.sub(r"\s{2,}", " ", out).replace(" ,", ",").replace(" .", ".").replace(" ;", ";")
    out = _re.sub(r"\s+([,.;:])", r"\1", out)
    out = out.strip(" ,;:")
    return out[:1].upper() + out[1:] if out else out


# the four growth and inflation phases a study's claim can be about, and the grid asset the claim names.
# Output-gap claims ("OG cycle: ...") use their own stages and are deliberately not mapped onto these.
PHASE_CLAIMS = {"Recovery": "EQ", "Expansion": "COMM", "Peak": "CASHRISK", "Recession": "BOND"}


# hand-written topic map (D91, display only): the phases a study's SUBJECT is about. It is not a test and gives no verdict.
_ALL = ["Recovery", "Expansion", "Peak", "Recession"]
_INFLATION, _GAP, _DOWNSIDE = ["Expansion", "Peak"], ["Recovery", "Recession"], ["Peak", "Recession"]
PHASE_TOPICS = {
    "greetham2004": _ALL, "bridgewater2012": _ALL, "fidelity": _ALL, "imr2014": _ALL,
    "ilmanen2003": _ALL,            # inflation sets the stock-bond link both when it is high and when it is low
    "kritzman2012": _ALL, "lumholdt_s7": _ALL, "sheikh2012": _ALL,
    "taylor1993": _ALL,             # policy rates follow both inflation and the output gap
    "neville2021": _INFLATION, "gold_commodities": _INFLATION,   # commodities: Expansion; gold: Peak
    "cooper2009": _GAP, "biswas2014": _GAP,
    "harvey1989": ["Recession"],    # yield curve
    "page2018": _DOWNSIDE, "chua2009": _DOWNSIDE,   # losses cluster when growth is falling
    # not about the growth and inflation cycle: shown only when no phase is picked
    "momentum_carry": ["Recession"],   # one card for trend following and carry (D92)
    "asness2012": [], "campbell1998": [], "demiguel2009": [], "dacunto2019": [],
}


def research_public():
    cards = json.loads((DOCS / "data" / "research_cards.json").read_text())
    for c in cards["cards"]:
        for k in ["claim", "our_test", "summary", "venue", "citation_status", "chapter"]:   # titles are bibliographic: kept as published
            if isinstance(c.get(k), str):
                c[k] = public_text(c[k])
        for t in c.get("tests", []):
            t["claim"] = public_text(t.get("claim", ""))
            head = t["claim"].split(":")[0]
            if head in PHASE_CLAIMS:
                t["phase"], t["asset"] = head, PHASE_CLAIMS[head]
            for r in t.get("regions", []):
                r["note"] = public_text(r.get("note", ""))
                r["row"] = ""
                r["table"] = ""
        c["phases"] = [p for p in PHASE_CLAIMS if any(t.get("phase") == p for t in c.get("tests", []))]
        c["related"] = [p for p in PHASE_TOPICS[c["id"]] if p not in c["phases"]]
    cards["label"] = ""
    cards["note"] = ""
    return cards


def load():
    S = pickle.loads((C.OUT / "v2" / "cache" / "signals.pkl").read_bytes())
    FE = pickle.loads((C.OUT / "v3" / "cache" / "features.pkl").read_bytes())
    MOD = pickle.loads((C.OUT / "v3" / "cache" / "v3_models.pkl").read_bytes())
    EX = FT.load_extra()
    return S, FE, MOD, EX


def clean(x):
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else round(float(x), 6)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return x


def recs(df):
    return [{k: clean(v) for k, v in r.items()} for r in df.to_dict(orient="records")]


# ============================================================================ landing
def verdict_counts(V):
    out = {}
    for fw, g in V.groupby("framework"):
        out[fw] = {r: g[g.region == r].verdict.value_counts().to_dict() for r in REGIONS}
    return out


def build_landing(V, t64a, t71, t72):
    def row(cid, region):
        x = V[(V.id == cid) & (V.region == region)].iloc[0]
        return {"id": cid, "region": region, "claim": x["claim"], "estimate": clean(x["estimate (% per month)"]),
                "lo": clean(x["CI90 low"]), "hi": clean(x["CI90 high"]), "verdict": x["verdict"], "n": int(x["n"]),
                "robust": x["robust"] == "yes", "table": "t61_framework_verdicts"}
    ic = t64a[t64a.model == "ensemble"]
    ens = [{"region": r, "ic": clean(ic[ic.region == r]["mean rank IC"].iloc[0]),
            "t": clean(ic[ic.region == r]["NW t (lag 2)"].iloc[0]), "months": int(ic[ic.region == r]["months"].iloc[0])}
           for r in REGIONS]
    b = t71[(t71.profile == "Balanced") & (t71.comparison == "AI ranking, with safety gate minus Buy-and-hold (frozen v2 S0)")]
    bal = [{"region": r, "diff": clean(x["Sharpe diff"]), "lo": clean(x["Sharpe 90% low"]), "hi": clean(x["Sharpe 90% high"])}
           for r, x in zip(b.region, b.to_dict(orient="records"))]
    pl = t72.set_index(t72.columns[0])
    placebo = [{"region": r, "real": clean(pl.loc[r, "real ridge+GBM mean rank IC"]),
                "pct": clean(pl.loc[r, "real IC percentile in placebo"]), "placebo_sd": clean(pl.loc[r, "std"])} for r in REGIONS]
    findings = [
        {"id": "clock_peak", "title": "Weak growth + rising prices: cash wins",
         "rows": [row("C3", "US"), row("C3", "EU"), row("C3", "IN")], "kind": "claim"},
        {"id": "inflation_down", "title": "Falling inflation is good for equities",
         "rows": [row("B6", "US"), row("B6", "EU"), row("B6", "IN")], "kind": "claim"},
        {"id": "recession_bonds", "title": "Recession: bonds lead, but the evidence is weak",
         "rows": [row("C4", "US"), row("C4", "EU"), row("C4", "IN")], "kind": "claim"},
        {"id": "ai_ranking", "title": "The AI's asset ranking is only weakly informative",
         "ic": ens, "kind": "ic"},
        {"id": "strategies", "title": "AI-guided tilts do not clearly beat the base portfolio",
         "diffs": bal, "kind": "diff"},
        {"id": "placebo", "title": "Against shuffled data, the AI is barely better",
         "placebo": placebo, "kind": "placebo"},
    ]
    frameworks = [
        {"id": "clock", "name": "The Investment Clock", "brand": "Merrill Lynch", "subtitle": "Greetham & Hartnell 2004 (Merrill Lynch)",
         "idea": "Each mix of growth and inflation favours one asset class.",
         "question": "Does each phase of the growth and inflation cycle favour one asset class?",
         "tests": ["C1", "C2", "C3", "C4"], "cards": ["greetham2004"]},
        {"id": "allweather", "name": "All Weather", "brand": "Bridgewater", "idea": "Don't predict; balance risk across all four economic environments.", "subtitle": "Bridgewater 2012, Bridgewater-style construction",
         "question": "Do assets respond to growth and inflation in the way the framework expects?",
         "tests": ["B1", "B2", "B3", "B4", "B5", "B6", "B7"], "cards": ["bridgewater2012"]},
        {"id": "ogcycle", "name": "Output-Gap Cycle Rules", "brand": "Fidelity-style business cycle", "idea": "Tilt by where the economy sits in its cycle.", "subtitle": "Fidelity-style business cycle, the earlier human-rules strategy",
         "question": "Do the four phases of the output-gap cycle favour the asset classes the rules say?",
         "tests": [f"O{k}" for k in range(1, 13)], "cards": ["fidelity"]},
    ]
    counts = {}
    for fw in frameworks:
        sub = V[V.id.isin(fw["tests"])]
        counts[fw["id"]] = {r: {k: int(v) for k, v in sub[sub.region == r].verdict.value_counts().items()} for r in REGIONS}
    for fw in frameworks:
        fw["counts"] = counts[fw["id"]]
    return {"frameworks": frameworks, "findings": findings,
            "counts_total": {k: int(v) for k, v in V.verdict.value_counts().items()},
            "label": PROJECT_LABEL}


# ============================================================================ today
def last_value(series, last):
    s = series.loc[:last].dropna()
    return float(s.iloc[-1]) if len(s) else float("nan")


def raw_indicators(S, EX, r, last):
    """Raw (not z-scored) indicator values on the last decision date, from the same sources as the features."""
    B = S["B"]
    dl = B["daily"]
    out = {}
    mp = last.to_period("M")
    if r == "US":
        out["slope_3m"] = last_value(dl["T10Y3M"], last)
        out["slope_2y"] = last_value(dl["T10Y2Y"], last)
        out["gap"] = float(FT.us_gap(B["alfred"]["GDPC1"], pd.DatetimeIndex([last]))[last])
        pc = asof(yoy(B["pit"]["US_COREPCE_IDX"]), pd.DatetimeIndex([last]))[0].iloc[0]
        pol = EX["policy"]["US"].get(mp - 1, np.nan)
    elif r == "EU":
        cash = float(S["VU"].U.cash_m["EUR"].get(mp - 1, np.nan)) * 1200
        out["slope_3m"] = last_value(dl["BUND_Y"], last) - cash
        out["slope_2y"] = last_value(dl["BUND_Y"] - dl["BUND2_Y"], last)
        out["gap"] = float(FT.eu_gap(EX["eu_gdp"], pd.DatetimeIndex([last]))[last])
        pc = asof(B["pit"]["EU_CORE_YOY"], pd.DatetimeIndex([last]))[0].iloc[0]
        pol = EX["policy"]["EU"].get(mp - 1, np.nan)
    else:
        cash = float(S["VU"].U.cash_m["INR"].get(mp - 1, np.nan)) * 1200
        in10 = B["monthly"]["IN_Y10_OECD"].combine_first(B["monthly"]["IN_Y10_IMF"])
        out["slope_3m"] = float(in10.get(mp - 1, np.nan)) - cash
        out["slope_2y"] = None
        cs = EX["cli"]["IND"].dropna()
        dev = cs - cs.shift(1).rolling(36, min_periods=36).mean()
        out["gap"] = float(asof(FT._pit(dev.dropna(), 1, "CLIDEV"), pd.DatetimeIndex([last]))[0].iloc[0])
        v, ref = asof(yoy(B["pit"]["IN_CPI_IMF"]), pd.DatetimeIndex([last]))
        pc = None if FT._stale_mask(ref, pd.DatetimeIndex([last])).iloc[0] else v.iloc[0]
        pol = EX["policy"]["IN"].get(mp - 1, np.nan)
    rstar = 2.0 if last < pd.Timestamp("2009-01-01") else 1.0
    gap = out["gap"]
    if pc is not None and np.isfinite(pol) and pc is not None:
        out["taylor"] = float(pol - (pc + rstar + 0.5 * (pc - 2.0) + 0.5 * gap))
    else:
        out["taylor"] = None
    return out


def build_today(S, FE, EX):
    last = S["dd"][-1]
    out = {"signals_as_of": str(last.date()), "regions": {}}
    VU = S["VU"]
    for r in REGIONS:
        q = S["mac"]["quadrants"][r].loc[last]
        probs = {QUADS[i]: clean(float(q[f"p_{k}"])) for i, k in enumerate(QUADS)}
        stale = bool(q["growth_stale"]) or bool(q["inflation_stale"])
        label = q["label"]
        ind = raw_indicators(S, EX, r, last)
        R = VU.R[r]
        bd = "BD_L" if r == "IN" else "BD_M"
        done = R.loc[:last.to_period("M") - 1].tail(36)
        sb = float(done["EQ"].corr(done[bd])) if len(done.dropna()) >= 24 else None
        out["regions"][r] = {
            "name": NAME[r],
            "phase": "Neutral (stale data)" if label == "Neutral" else DISPLAY.get(label, label),
            "phase_clock": CLOCK_TERM.get(label, ""),
            "label": label,
            "probs": probs,
            "confidence": clean(float(q["p_max"])),
            "stale": stale,
            "p_turb": clean(last_value(S["preg"][r]["p_turb"], last)),
            "vix": clean(last_value(S["B"]["daily"]["VIX"], last)),
            "indicators": {"slope_3m": clean(ind["slope_3m"]), "slope_2y": clean(ind["slope_2y"]), "gap": clean(ind["gap"]),
                           "taylor": clean(ind["taylor"]), "stock_bond_corr": clean(sb)},
            "note_gap": "Leading-indicator proxy (OECD), labelled as a proxy in the methods" if r == "IN" else "",
        }
    return out


# ============================================================================ today history (month slider on the Today page)
def hist_extras(S, EX, r, d):
    """Policy rate, yields, inflation and leading indicator at decision date d. Same as-of rules as raw_indicators (nothing later than d)."""
    B = S["B"]
    dl = B["daily"]
    mp = d.to_period("M")
    ix = pd.DatetimeIndex([d])
    pol = EX["policy"][r].loc[:mp - 1].dropna()
    out = {"policy": float(pol.iloc[-1]) if len(pol) else np.nan}   # latest published value, never later than d
    if r == "US":
        out["y2"], out["y10"] = last_value(dl["DGS2"], d), last_value(dl["DGS10"], d)
        cpi = B["monthly"]["US_CPI_LATEST"]
        out["cpi"] = float((cpi / cpi.shift(12) - 1).get(mp - 1, np.nan) * 100)
        out["core"] = float(asof(yoy(B["pit"]["US_COREPCE_IDX"]), ix)[0].iloc[0])
        cs = EX["cli"]["USA"].dropna()
    elif r == "EU":
        out["y2"], out["y10"] = last_value(dl["BUND2_Y"], d), last_value(dl["BUND_Y"], d)
        out["cpi"] = float(asof(B["pit"]["EU_HICP_YOY"], ix)[0].iloc[0])
        out["core"] = float(asof(B["pit"]["EU_CORE_YOY"], ix)[0].iloc[0])
        cs = EX["cli"]["G4E"].dropna()
    else:
        out["y2"] = None
        in10 = B["monthly"]["IN_Y10_OECD"].combine_first(B["monthly"]["IN_Y10_IMF"])
        out["y10"] = float(in10.get(mp - 1, np.nan))
        v, ref = asof(yoy(B["pit"]["IN_CPI_IMF"]), ix)
        out["cpi"] = None if FT._stale_mask(ref, ix).iloc[0] else float(v.iloc[0])
        out["core"] = None
        cs = EX["cli"]["IND"].dropna()
    out["cli"] = float(asof(FT._pit(cs, 1, "CLI"), ix)[0].iloc[0])
    return out


def ref_labels(S, EX, r, d):
    """The period each reading describes (day, month or quarter), shown as the tile's "As of" line. Same sources and
    as-of rules as the values; nothing later than d."""
    B = S["B"]
    dl = B["daily"]
    mp = d.to_period("M")
    ix = pd.DatetimeIndex([d])
    month = lambda x: None if x is None or pd.isna(x) else str(pd.Period(x, freq="M"))
    quarter = lambda q: None if q is None else f"{q.year}-Q{q.quarter}"
    day = lambda s: (lambda c: str(c.index[-1].date()) if len(c) else None)(s.loc[:d].dropna())
    ref = lambda pit: month(asof(pit, ix)[1].iloc[0])
    pol = EX["policy"][r].loc[:mp - 1].dropna()
    out = {"policy": month(pol.index[-1]) if len(pol) else None, "stock_bond_corr": str(mp - 1), "vix": day(dl["VIX"]),
           "p_turb": str(d.date())}
    if r == "US":
        g = B["alfred"]["GDPC1"]
        known = g[g["realtime_start"] <= d]["date"]
        out.update(y2=day(dl["DGS2"]), y10=day(dl["DGS10"]), slope_2y=day(dl["T10Y2Y"]), slope_3m=day(dl["T10Y3M"]),
                   cpi=str(mp - 1), core=ref(yoy(B["pit"]["US_COREPCE_IDX"])), cli=ref(FT._pit(EX["cli"]["USA"].dropna(), 1, "CLI")),
                   gap=quarter(pd.Timestamp(known.max()).to_period("Q")) if len(known) else None)
        out["taylor"] = out["core"]
    elif r == "EU":
        gdp = EX["eu_gdp"]
        k = int(((gdp.index.to_timestamp(how="end").normalize() + pd.offsets.MonthEnd(2)) <= d).sum())
        out.update(y2=day(dl["BUND2_Y"]), y10=day(dl["BUND_Y"]), slope_2y=day(dl["BUND_Y"]), slope_3m=day(dl["BUND_Y"]),
                   cpi=ref(B["pit"]["EU_HICP_YOY"]), core=ref(B["pit"]["EU_CORE_YOY"]),
                   cli=ref(FT._pit(EX["cli"]["G4E"].dropna(), 1, "CLI")), gap=quarter(gdp.index[k - 1]) if k else None)
        out["taylor"] = out["core"]
    else:
        cs = EX["cli"]["IND"].dropna()
        dev = cs - cs.shift(1).rolling(36, min_periods=36).mean()
        out.update(y2=None, y10=str(mp - 1), slope_2y=None, slope_3m=str(mp - 1), cpi=ref(yoy(B["pit"]["IN_CPI_IMF"])), core=None,
                   cli=ref(FT._pit(cs, 1, "CLI")), gap=ref(FT._pit(dev.dropna(), 1, "CLIDEV")))
        out["taylor"] = out["cpi"]
    return out


def build_today_history(S, EX):
    """Monthly history Jan 2006 to Nov 2026 per country (display only; every value uses data available at its decision date)."""
    dates = [d for d in S["dd"] if d >= pd.Timestamp("2006-01-01")]
    VU = S["VU"]
    out = {"months": [d.strftime("%Y-%m") for d in dates], "dates": [str(d.date()) for d in dates], "regions": {}}
    for r in REGIONS:
        q = S["mac"]["quadrants"][r]
        bd = "BD_L" if r == "IN" else "BD_M"
        keys = ["pR", "pE", "pP", "pC", "growth", "inflation", "conf", "p_turb", "vix", "slope_3m", "slope_2y", "gap", "taylor",
                "stock_bond_corr", "policy", "y2", "y10", "cpi", "core", "cli"]
        cols = {k: [] for k in keys}
        labels, stale, refs = [], [], {}
        for d in dates:
            for k, v in ref_labels(S, EX, r, d).items():
                refs.setdefault(k, []).append(v)
            row = q.loc[d]
            ind = raw_indicators(S, EX, r, d)
            ex = hist_extras(S, EX, r, d)
            done = VU.R[r].loc[:d.to_period("M") - 1].tail(36)
            sb = float(done["EQ"].corr(done[bd])) if len(done.dropna()) >= 24 else None
            vals = {"pR": row["p_Recovery"], "pE": row["p_Overheat"], "pP": row["p_Stagflation"], "pC": row["p_Reflation"],
                    "growth": row["growth_score"], "inflation": row["inflation_score"], "conf": row["p_max"],
                    "p_turb": last_value(S["preg"][r]["p_turb"], d), "vix": last_value(S["B"]["daily"]["VIX"], d),
                    "slope_3m": ind["slope_3m"], "slope_2y": ind["slope_2y"], "gap": ind["gap"], "taylor": ind["taylor"],
                    "stock_bond_corr": sb, **{k: ex[k] for k in ("policy", "y2", "y10", "cpi", "core", "cli")}}
            for k in keys:
                v = vals[k]
                cols[k].append(None if v is None or not np.isfinite(float(v)) else round(float(v), 4))
            labels.append(str(row["label"]))
            stale.append(bool(row["growth_stale"]) or bool(row["inflation_stale"]))
        out["regions"][r] = {"series": cols, "ref": refs, "label": labels, "stale": stale}
    return out


# ============================================================================ engine
def ai_today(S, FE, MOD, r, last, kinds, od):
    """Today's AI ranking: each model's December refit in force, predicting the last decision date."""
    P = E.Panel(S, FE, r, 3)
    i = len(S["dd"]) - 1
    rows = []
    for k in kinds:
        decs = sorted(MOD[(r, k)]["models"].keys())
        D = [d for d in decs if d <= i][-1]
        m = MOD[(r, k)]["models"][D]
        row = m["f"].predict([i], m["assets"])[0]
        full = np.full(5, np.nan)
        for a, s in zip(m["assets"], row):
            full[a] = s
        rows.append(full)
    ens_row = np.nanmean(np.stack([E.zscore_rows(np.array(x)[None, :])[0] for x in rows]), axis=0)
    return ens_row, P


def ai_gate_today(S, FE, MOD, r, kinds, od):
    """Safety gate on the last decision date (D73f): realised rank ICs of the ensemble over the decision dates before it."""
    dd = S["dd"]
    P = E.Panel(S, FE, r, 3)
    ens = V3.ensemble_of(MOD, r, kinds)
    ic = E.ic_series(P, ens, od).dropna()
    return ST.gate_open(ic, dd[-1], dd)


def ips_block(S, FE, MOD, EX, kinds, od, t70, t61):
    dd, VU = S["dd"], S["VU"]
    last = len(dd) - 1
    d_last = dd[last]
    out = {}
    for r in REGIONS:
        bonds = VU.bonds(r)
        P = E.Panel(S, FE, r, 3)
        D, X = build_region(S, r)
        cv = ST.ClockVerdicts(S, r)
        verd = cv.at(d_last)
        quad = S["mac"]["quadrants"][r].loc[d_last]
        pr = {q: float(quad[f"p_{q}"]) for q in QUADS}
        off = {q for q, v in verd.items() if v == "fails"}
        clock_s = ST.clock_score(pr, off)            # frozen rule (the corrected India run is not adopted)
        ens_row, _ = ai_today(S, FE, MOD, r, d_last, kinds, od)
        elig = np.isfinite(ens_row)
        ai_s = ST.ai_score(ens_row, elig) if elig.any() else {a: 0.0 for a in ST.ASSETS5}
        gate = ai_gate_today(S, FE, MOD, r, kinds, od)
        out[r] = {"name": NAME[r], "gate_open": bool(gate), "claims": [], "profiles": {}}
        for cl in ["Recovery", "Overheat", "Stagflation", "Reflation"]:
            cid = {"Recovery": "C1", "Overheat": "C2", "Stagflation": "C3", "Reflation": "C4"}[cl]
            x = t61[(t61.id == cid) & (t61.region == r)]
            if len(x):
                x = x.iloc[0]
                out[r]["claims"].append({"id": cid, "phase": DISPLAY[cl], "verdict": x["verdict"],
                                         "estimate": clean(x["estimate (% per month)"]), "lo": clean(x["CI90 low"]),
                                         "hi": clean(x["CI90 high"]), "n": int(x["n"]), "switched_off_today": cl in off})
        for p in PROFILES:
            base = EN.saa_at(S["saa"][(r, "a")][p], d_last)
            clk = ST.apply_tilts(base, clock_s, p, bonds)
            ai = ST.apply_tilts(base, ai_s, p, bonds) if gate else dict(base)
            sub = {"saa": grouped(base, bonds, r), "clock": grouped(clk, bonds, r), "ai": grouped(ai, bonds, r),
                   "ai_applied": bool(gate),
                   "history": history(t70, r, p)}
            out[r]["profiles"][p] = sub
        out[r]["ai_scores_today"] = {k: clean(v) for k, v in ai_s.items()}
        out[r]["clock_scores_today"] = {k: clean(v) for k, v in clock_s.items()}
    return out


def grouped(w, bonds, region=None):
    """Public groups. India has one cash line (3-month interbank rate): its short bucket is the cash-like proxy (D38),
    so it is shown inside cash and the bond line is the 10-year G-Sec index. Presentation only; same weights."""
    if region == "IN":
        cash = w.get("CASH", 0.0) + w.get("BD_S", 0.0)
        bd = w.get("BD_L", 0.0)
    else:
        cash = w.get("CASH", 0.0)
        bd = sum(w.get(b, 0.0) for b in bonds)
    out = {"EQ": w.get("EQ", 0.0), "BD": bd, "COMM": w.get("COMM", 0.0), "GOLD": w.get("GOLD", 0.0),
           "ALT": w.get("ALT", 0.0), "CASH": cash}
    return {k: clean(float(v)) for k, v in out.items()}


def history(t70, r, p):
    x = t70[(t70.region == r) & (t70.profile == p)]
    keep = {"Buy-and-hold": "Buy-and-hold", "Clock rules": "Clock rules", "AI ranking, with safety gate": "AI ranking, with safety gate",
            "AI ranking, always on": "AI ranking, always on", "Benchmark 60/40": "60/40", "Benchmark Permanent": "Permanent Portfolio (Browne)"}
    out = {}
    for _, y in x.iterrows():
        if y["strategy"] in keep:
            out[keep[y["strategy"]]] = {"cagr": clean(y["CAGR %"]), "vol": clean(y["Vol %"]), "sharpe": clean(y["Sharpe"]),
                                        "maxdd": clean(y["Max DD %"]), "ce": clean(y["CE at profile gamma %"]),
                                        "breach": clean(y["Loss-limit breach %"])}
    return out


# "name [study; study] +0.12; ..." -- a study list can itself contain "; ", so match whole entries instead of splitting
DRIVER_RE = re.compile(r"\s*([^;\[\]]+?) \[([^\]]*)\] ([+-][0-9.]+)(?:;|$)")


def parse_drivers(text):
    """Public drivers with the economic meaning (fixed text, never generated)."""
    out = []
    for raw, study, coef in DRIVER_RE.findall(text or ""):
        coef = float(coef)
        base = raw.split(" x ")[0]
        out.append({"label": pub_feature(raw), "study": study, "coef": clean(coef),
                    "meaning": FEATURE_MEANING.get(base, "")})
    return out


def build_engine(t64a, t64b, t65, t70, t71, t72, t73, S=None):
    log = t65.copy()
    phase_at = {}
    if S is not None:
        for r in REGIONS:
            q = S["mac"]["quadrants"][r]
            phase_at[r] = {str(d.date()): q.loc[d, "label"] for d in q.index}
    log["drivers"] = log["top-3 drivers (top-ranked asset)"].fillna("")
    return {
        "ic": recs(t64a.rename(columns={"NW t (lag 2)": "t", "mean rank IC": "ic", "IC hit rate %": "hit",
                                         "top-asset hit rate %": "top_hit"})),
        "gate": [{"region": a, "year": int(b), "share": clean(float(c))} for a, b, c in zip(t64b.iloc[:, 0], t64b.iloc[:, 1], t64b.iloc[:, 2])],
        "log": [{"date": str(x["date"]), "region": x["region"], "ranking": x["predicted ranking"] if isinstance(x["predicted ranking"], str) else "",
                 "drivers": parse_drivers(x["drivers"]), "refit": str(x["decision refit"]), "gate": bool(x["gate open"]),
                 "phase": DISPLAY.get(phase_at.get(x["region"], {}).get(str(x["date"]), ""), "")} for _, x in log.iterrows()],
        "headline": recs(t70),
        "bootstrap": recs(t71),
        "placebo": recs(t72.reset_index().rename(columns={t72.reset_index().columns[0]: "region"})),
        "dsr": recs(t73.reset_index()),
    }


# ============================================================================ methods
FOOTNOTE_INDIA = ("India stale-month fix: a corrected run switches off the cycle-based tilt in months where India's growth or inflation reading "
                  "is stale. It changes the Balanced Sharpe of that tilt in India only in the fourth decimal (0.33975 to 0.33976). The frozen "
                  "numbers are the ones shown; the corrected outputs are kept separately.")


# One shared glossary: the Methods table and every (i) pop-up on the site read this list.
GLOSSARY = [
    ("Your base portfolio", "The long-term mix for your profile, rebalanced monthly.", ["Your base portfolio", "base portfolio"]),
    ("Cycle-based tilt", "Moves the base portfolio toward the asset the Investment Clock favours in the current growth and inflation phase, within your limits.", ["Cycle-based tilt"]),
    ("AI-guided tilt (record-checked)", "Moves the base portfolio by the AI's ranking of assets, but only in months when the AI's past 36-month record passed a test; otherwise it keeps the base portfolio.", ["AI-guided tilt (record-checked)"]),
    ("AI-guided tilt (always on)", "Moves the base portfolio by the AI's ranking of assets every month, whatever its past record.", ["AI-guided tilt (always on)"]),
    ("Output-gap cycle rules", "Asset weights set by where the economy sits in its output-gap cycle, the earlier rule-based strategy.", ["Output-gap cycle rules", "output-gap cycle rules"]),
    ("Permanent Portfolio (Browne)", "A quarter each in equities, long government bonds, gold and cash.", ["Permanent Portfolio (Browne)", "Permanent Portfolio"]),
    ("All Weather (Bridgewater-style)", "Weights set so each of the four growth and inflation environments carries equal risk, with borrowing allowed.", ["All Weather (Bridgewater-style)"]),
    ("60/40", "Sixty percent equity and forty percent government bonds.", ["60/40"]),
    ("Diversified 60/20", "Sixty percent equity, twenty percent bonds, and five percent each of commodities, gold, alternatives and cash.", ["Diversified 60/20"]),
    ("Equal weight (1/N)", "The same weight in every asset class.", ["Equal weight (1/N)"]),
    ("Risk parity", "Each asset class contributes the same amount of risk.", ["Risk parity"]),
    ("Perfect foresight (upper bound)", "The cycle-based tilt with next month's phase known in advance. Nobody can invest this way.", ["Perfect foresight (upper bound)"]),
    ("Half foresight (upper bound)", "Perfect foresight in a random half of months. Nobody can invest this way.", ["Half foresight (upper bound)"]),
    ("AI model (earlier version)", "The earlier AI model, kept as it was; it is not run again here.", ["AI model (earlier version)"]),
]

def methods():
    return {
        "footnote": FOOTNOTE_INDIA,
        "europe_placebo": {"table": 30, "full_precision": 31},   # D86: one shuffled run moved by rounding; frozen table kept
        "strategies": [{"name": a, "what": b, "match": m} for a, b, m in GLOSSARY],
        "assets": [{"name": ASSET_PUBLIC[k]} for k in ["EQ", "BD", "COMM", "GOLD", "ALT", "CASH"]],
        "phases": [{"name": DISPLAY[q], "clock": CLOCK_TERM[q]} for q in QUADS],
    }


# ============================================================================ additions for the Part A pages
FEATURE_MEANING = {
    "growth_score": "The average of this country's growth readings (activity, jobs or confidence surveys), each compared with its own past (Greetham & Hartnell 2004 for the Clock).",
    "infl_score": "The average of this country's inflation readings, measured against forecasts or the recent trend (Bridgewater 2012, All Weather).",
    "p_Recovery": "Probability the economy is in Recovery (growth up, inflation down): the Clock's stocks phase.",
    "p_Overheat": "Probability of Expansion (growth up, inflation up): the Clock's commodities phase.",
    "p_Stagflation": "Probability of Peak (growth down, inflation up): the Clock's cash phase.",
    "p_Reflation": "Probability of Recession (growth down, inflation down): the Clock's bonds phase.",
    "p_turb": "Probability of a turbulent market from the regime model (Kritzman, Page & Turkington 2012).",
    "us_p_turb": "The US turbulence probability, used as a global fear gauge for Europe and India.",
    "vix_z": "Implied volatility of US stocks, a fear gauge.",
    "rv21_z": "Recent realised volatility of the home equity market.",
    "volvol_z": "How unstable volatility has been recently.",
    "slope_10y2y_z": "Yield curve, 10-year minus 2-year (Harvey 1988, 1989): flat or inverted curves have come before slowdowns.",
    "slope_10y3m_z": "Yield curve, 10-year minus 3-month (Harvey 1988, 1989).",
    "sb_corr36_z": "Stock-bond correlation over 36 months (Ilmanen 2003): low or negative when inflation is low.",
    "ogap_z": "Output gap, measured in real time (Hamilton 2018): how far output runs above or below trend (Cooper & Priestley 2009).",
    "cli_z": "OECD leading indicator level (Lumholdt's cycle indicator set).",
    "cli_chg3_z": "Change in the OECD leading indicator over three months.",
    "taylor_gap_z": "Gap between the policy rate and the Taylor rule (Taylor 1993).",
    "gap_x_rv_z": "Output gap times recent volatility (Biswas 2014).",
    "mom3": "Three-month price momentum (Moskowitz, Ooi & Pedersen 2012).",
    "mom12": "Twelve-month price momentum (Moskowitz, Ooi & Pedersen 2012).",
    "vol12": "Twelve-month volatility of the asset.",
    "carry_z": "Yield earned by holding the bonds over cash (Koijen et al. 2018).",
    **{f"dummy {k}": f"How {v} has done on average, whatever the economy is doing. It is the starting point the other drivers adjust."
       for k, v in {"EQ": "home equity", "BD": "government bonds", "COMM": "commodities", "GOLD": "gold", "ALT": "global alternatives"}.items()},
}


def pub_feature(name):
    """Public label for a model feature name, incl. interaction terms (date feature x asset)."""
    if " x " in name:
        a, b = name.split(" x ")
        return f"{FEATURE_MEANING_LABEL.get(a, a)} for {ASSET_PUBLIC.get(b, b).lower()}"
    return FEATURE_MEANING_LABEL.get(name, name)


FEATURE_MEANING_LABEL = {k: v for k, v in FEATURE_PUBLIC.items()}


def agreement_of(rows):
    """Model agreement (display only, D86): mean pairwise rank correlation of the models' scores across the assets they score."""
    from scipy.stats import spearmanr
    vals = []
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            a, b = rows[i], rows[j]
            ok = np.isfinite(a) & np.isfinite(b)
            if ok.sum() >= 3:
                rho = spearmanr(a[ok], b[ok])[0]
                if np.isfinite(rho):
                    vals.append(rho)
    return float(np.mean(vals)) if vals else None


def agreement_history(MOD, S, od, kinds):
    out = {}
    for r in REGIONS:
        seq = []
        for i in od:
            rows = [MOD[(r, k)]["scores"][i] for k in kinds]
            seq.append({"date": str(S["dd"][i].date()), "agreement": clean(agreement_of(rows))})
        out[r] = seq
    return out


def word_agreement(v):
    if v is None:
        return "not available"
    return "high" if v >= 0.5 else ("medium" if v >= 0.2 else "low")


def build_heat(S):
    """Phase x asset cells (descriptive, full sample; the t60 main version, plus the version without 2008-09 and 2020)."""
    t60 = pd.read_csv(TAB / "t60_quadrant_evidence.csv")
    q = t60[(t60.framework == "quadrant") & (t60.kind == "cell")]
    main = q[q.version == "main"]
    ex = q[q.version == "excrisis"].set_index(["region", "asset", "key"])["diff"]
    out = []
    for _, x in main.iterrows():
        k = (x["region"], x["asset"], x["key"])
        out.append({"region": x["region"], "asset": x["asset"], "phase": x["key"], "n": int(x["n"]), "spells": int(x["spells"]),
                    "diff": clean(x["diff"]), "lo90": clean(x["diff_lo90"]), "hi90": clean(x["diff_hi90"]),
                    "ex_crisis": clean(ex.get(k, np.nan))})
    return out


def build_charts(S, t70):
    """Cumulative wealth (monthly, from the frozen run's returns) and the risk-return points."""
    import pickle as _pk
    frozen = _pk.loads((C.OUT / "v3" / "cache" / "bt_frozen.pkl").read_bytes())
    v2 = _pk.loads((C.OUT / "v2" / "cache" / "v2_state.pkl").read_bytes())["BT"]
    wealth = {}
    for r in REGIONS:
        for p in PROFILES:
            res = frozen[(r, p)]
            series = {
                "Your base portfolio": res["Buy-and-hold"],
                "Cycle-based tilt": res["Clock rules"],
                "AI-guided tilt (record-checked)": res["AI ranking, with safety gate"],
                "Output-gap cycle rules": v2[(r, p, "S1")],
                "Permanent Portfolio (Browne)": v2[(r, "Benchmark", "Permanent")],
                "All Weather (Bridgewater-style)": res["All Weather (Bridgewater-style)"],
            }
            out = {}
            for name, bt in series.items():
                w = (1 + bt["ret"]).cumprod()
                out[name] = {"months": [str(m) for m in w.index], "wealth": [clean(float(x)) for x in w.values]}
            wealth[f"{r}|{p}"] = out
    scatter = recs(t70[t70.profile == "Balanced"][["region", "strategy", "Max DD %", "CE at profile gamma %"]])
    return {"wealth": wealth, "scatter": scatter, "heat": build_heat(S)}


def build_placebo_runs():
    pr = pd.read_csv(TAB / "t72_placebo_runs.csv")
    return [{"region": a, "ic": clean(b)} for a, b in zip(pr.region, pr["placebo mean rank IC"])]


def build_gate_monthly(log):
    return [{"date": str(x["date"]), "region": x["region"], "gate": bool(x["gate open"])} for _, x in log.iterrows()]


def conviction(gate_open, confidence, agreement_v, clock_on, stale):
    """Conviction words (D86), from frozen states only."""
    if stale:
        clock_word = "none"
    elif not clock_on:
        clock_word = "none"
    else:
        clock_word = "full" if (confidence is not None and confidence >= 0.60) else "reduced"
    if not gate_open:
        ai_word = "none"
    else:
        ai_word = "full" if (agreement_v is not None and agreement_v >= 0.5) else "reduced"
    return clock_word, ai_word


def monthly_tilts(S, MOD, kinds, od, profile="Balanced"):
    """For each region and decision date: the Balanced profile's base portfolio, what the AI ranking would change, and
    whether the safety check allowed it. Read from the frozen engine's scores and gate rule."""
    dd, VU = S["dd"], S["VU"]
    out = {}
    for r in REGIONS:
        bonds = VU.bonds(r)
        ens = V3.ensemble_of(MOD, r, kinds)
        seq = []
        quad = S["mac"]["quadrants"][r]
        for i in od:
            d = dd[i]
            base = EN.saa_at(S["saa"][(r, "a")][profile], d)
            row = ens[i]
            gate = ST.gate_open(GATE_IC[r], d, dd) if GATE_IC.get(r) is not None else False
            ai = ST.apply_tilts(base, ST.ai_score(row, np.isfinite(row)), profile, bonds) if np.isfinite(row).any() else dict(base)
            seq.append({"date": str(d.date()), "base": grouped(base, bonds, r), "ai": grouped(ai, bonds, r), "gate": bool(gate)})
        out[r] = seq
    return out


GATE_IC = {}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    S, FE, MOD, EX = load()
    od = [i for i, d in enumerate(S["dd"]) if d in set(S["od"])]
    kinds = ["ridge", "gbm", "rf", "mlp"]
    V = pd.read_csv(TAB / "t61_framework_verdicts.csv")
    t64a = pd.read_csv(TAB / "t64a_ic_by_model.csv")
    t64b = pd.read_csv(TAB / "t64b_gate_by_year.csv")
    t65 = pd.read_csv(TAB / "t65_decision_log.csv")
    t70 = pd.read_csv(TAB / "t70_headline.csv")
    t71 = pd.read_csv(TAB / "t71_bootstrap.csv")
    t72 = pd.read_csv(TAB / "t72_placebo.csv")
    t73 = pd.read_csv(TAB / "t73_deflated_sharpe.csv")
    (OUT / "landing.json").write_text(json.dumps(build_landing(V, t64a, t71, t72), indent=1, default=str))
    (OUT / "research.json").write_text(json.dumps(research_public(), indent=1, ensure_ascii=False, default=str))
    (OUT / "today.json").write_text(json.dumps(build_today(S, FE, EX), indent=1, default=str))
    (OUT / "today_history.json").write_text(json.dumps(build_today_history(S, EX), separators=(",", ":"), default=str))
    (OUT / "engine.json").write_text(json.dumps(build_engine(t64a, t64b, t65, t70, t71, t72, t73, S), indent=1, default=str))
    ips = {"profiles": PROFILE_TBL, "profile_order": PROFILES, "asset_names": ASSET_PUBLIC,
           "regions": ips_block(S, FE, MOD, EX, kinds, od, t70, V),
           "saa_review": str(max(S["saa"][("US", "a")]["Balanced"].keys()).date())}
    (OUT / "ips.json").write_text(json.dumps(ips, indent=1, default=str))
    (OUT / "methods.json").write_text(json.dumps(methods(), indent=1, default=str))
    od_all = od
    for r in REGIONS:
        GATE_IC[r] = E.ic_series(E.Panel(S, FE, r, 3), V3.ensemble_of(MOD, r, kinds), od).dropna()
    agree = agreement_history(MOD, S, od_all, kinds)
    kinds_all = kinds
    eng = json.loads((OUT / "engine.json").read_text())
    eng["agreement"] = agree
    b82 = pd.read_csv(TAB / "t82_baselines.csv")
    eng["baseline_mean"] = recs(b82[b82.baseline == "historical mean only"][["country", "months", "mean rank IC", "NW t (lag 2)"]]
                                .rename(columns={"country": "region", "mean rank IC": "ic", "NW t (lag 2)": "t"}))
    eng["placebo_runs"] = build_placebo_runs()
    eng["gate_monthly"] = build_gate_monthly(t65)
    eng["tilts_balanced"] = monthly_tilts(S, MOD, kinds, od)
    (OUT / "engine.json").write_text(json.dumps(eng, indent=1, default=str))
    (OUT / "charts.json").write_text(json.dumps(build_charts(S, t70), indent=1, default=str))
    print("wrote", sorted(p.name for p in OUT.glob("*.json")))


if __name__ == "__main__":
    main()
