"""Build the dashboard data in docs/data/ from the frozen v2.1 outputs (read-only).

    python docs/build_data.py          (or: python run_all.py --dashboard)

Copies outputs/v2/dashboard/*.json, turns the frozen v2 tables the site needs into small JSON files
(one per tab, lazy-loaded), writes meta.json (header dates), then checks:
  * licensing: every JSON key is on a written whitelist, and any long numeric series sits under a
    key that is a portfolio NAV, a regime probability, a Monte Carlo fan or a lab grid metric
    (never a raw index level or a raw monthly return of a licensed series);
  * size: no file > 5 MB, docs/ < 25 MB.
Fails (exit 1) on any violation. Nothing here recomputes a result.
"""
import calendar
import json
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import macro_snapshot  # noqa: E402

CODE = Path(__file__).resolve().parents[1]
V2 = CODE / "outputs" / "v2"
DASH = V2 / "dashboard"
TAB = V2 / "tables"
DOCS = CODE / "docs"
OUT = DOCS / "data"

COPY = ["today", "regimes", "strategies", "toggles", "correlations", "montecarlo",
        "lab_US", "lab_EU", "lab_IN"]

# frozen tables per page (file stem -> name in the JSON)
TABLES = {
    "tables_options": {"t35": "t35_headline", "t36": "t36_bootstrap_differences", "t37": "t37_subperiods",
                       "t38": "t38_by_regime_phase", "t42": "t42_forward_view"},
    "tables_verdict": {"t34e": "t34e_h1_bootstrap", "t35": "t35_headline", "t36": "t36_bootstrap_differences",
                       "t39": "t39_deflated_sharpe", "t50": "t50_ci_levels", "t50b": "t50b_ci_level_counts"},
    "tables_regimes": {"t31a": "t31a_regime_phase_summary", "t32a": "t32a_asset_stats_by_state",
                       "t33a": "t33a_cross_region_regimes", "t33b": "t33b_cross_region_correlations"},
    "tables_bonds": {"t40": "t40_duration_by_state"},
    "tables_alts": {"t41": "t41_toggles", "t44": "t44_alternatives", "t44b": "t44b_alternatives_by_regime",
                    "t45": "t45_factors_by_regime"},
    "tables_lab": {"t46": "t46_lab_candidates", "t35": "t35_headline"},
    "tables_forward": {"t42": "t42_forward_view", "t42b": "t42b_mc_calibration"},
    "tables_methods": {"t31a": "t31a_regime_phase_summary", "t47": "t47_placebo", "t50b": "t50b_ci_level_counts"},
}
CRISES = {"GFC Oct07-Mar09": ("2007-10", "2009-03"), "COVID Feb-Apr 2020": ("2020-02", "2020-04"), "2022": ("2022-01", "2022-12")}
V1_TABLE = CODE / "outputs" / "tables" / "t15a_headline.csv"   # v1 global design, appendix

# D39 profile settings (shown on the site; from DECISIONS.md, not a result)
PROFILES = {
    "Conservative": {"sigma": 7, "eq_lo": 10, "eq_hi": 40, "band": 10, "cash": 10, "gamma": 10, "maxdd": -12},
    "Balanced": {"sigma": 10, "eq_lo": 30, "eq_hi": 60, "band": 15, "cash": 5, "gamma": 6, "maxdd": -22},
    "Growth": {"sigma": 13, "eq_lo": 50, "eq_hi": 80, "band": 15, "cash": 5, "gamma": 4, "maxdd": -32},
    "Aggressive": {"sigma": 16, "eq_lo": 65, "eq_hi": 85, "band": 20, "cash": 0, "gamma": 2, "maxdd": -42},
}

# ---------------------------------------------------------------- licensing whitelist
REG, PROF = r"(US|EU|IN)", r"(Conservative|Balanced|Growth|Aggressive)"
STRATS = ["S0 Buy-and-hold SAA", "S1 Human rules", "S2 AI", "S3 Man + Machine"]
BENCH = ["60/40", "Diversified 60/20", "Permanent", "1/N", "Risk parity"]
ASSETS = ["EQ", "BD_S", "BD_M", "BD_L", "COMM", "GOLD", "ALT", "CASH"]
SCORES = ["s_eq", "s_dur", "s_com", "s_gold", "s_alt"]
STRUCT = [
    # structure / meta
    "decision_date", "holding_month", "regions", "months", "dates", "phase", "P_turb", "score_columns",
    "S0", "S1", "S2", "S3", "scores", "weights", "human_phase", "growth_score", "growth_score_3m_ago",
    "p_inflation_up", "inflation_overlay", "stress_override", "below_10m_sma", "ai_gate_on",
    "US", "EU", "IN", "Benchmark", "Conservative", "Balanced", "Growth", "Aggressive", "b", "c",
    "note", "fans", "table", "hindsight_warning", "sample", "assets", "grid_weights", "grid_metrics",
    "candidates", "market_data_through", "signals_as_of", "holding_month_label", "backtest_start",
    "backtest_end", "repo_url", "profiles", "sigma", "eq_lo", "eq_hi", "band", "cash", "gamma",
    "maxdd", "built_from", "v1", "a",
    # table columns (frozen v2 tables)
    "region", "profile", "strategy", "classifier", "state", "months", "% of months",
    "avg duration (months)", "asset", "mean excess % ann.", "vol % ann.", "Sharpe", "pair",
    "% months same AI regime", "Cohen's kappa", "joint state", "corr (USD)", "comparison", "diff",
    "90% CI low", "90% CI high", "P(diff >= 0)", "CAGR %", "Vol %", "Sortino", "Max DD %",
    "CE at profile gamma %", "Turnover /yr", "Cost drag %/yr", "Sharpe diff", "Sharpe 90% CI low",
    "Sharpe 90% CI high", "CE diff (bp/yr)", "CE 90% CI low", "CE 90% CI high", "P(Sharpe diff <= 0)",
    "period", "total return %", "toggle", "BD_S excess % ann.", "BD_M excess % ann.",
    "BD_L excess % ann.", "long minus short % ann.", "series", "first", "last", "vol %", "MaxDD %",
    "skew", "corr US equity", "corr EU equity", "corr IN equity", "region regime", "excess ret % ann",
    "worst month %", "vol % ann", "all", "Calm", "Turbulent", "Recovery", "Expansion", "Slowdown", "Downturn",
    "Turb-Calm", "mix", "CVaR 5% %", "pct of grid with lower Sharpe", "P_turb today",
    "P(loss over 5y) %", "bad (5th pct) ann. %", "median ann. %", "good (95th pct) ann. %",
    "median max DD %", "P(max DD worse than tolerance) %", "starts", "coverage_pct", "below_pct",
    "above_pct", "datasets", "LR gate on % (mean)", "GBM gate on % (mean)", "any gate on % (mean)",
    "datasets with any gate-on year %", "S1-S0 Sharpe mean", "S1-S0 p5", "S1-S0 p95",
    "S2-S0 Sharpe mean", "S2-S0 p5", "S2-S0 p95", "S3-S0 Sharpe mean", "S3-S0 p5", "S3-S0 p95",
    "real data LR on %", "real data GBM on %", "trials N", "expected max Sharpe of N unskilled trials",
    "Deflated Sharpe probability", "CE fee vs 60/40 (bp/yr)", "CE fee vs 1/N (bp/yr)",
    "CE fee vs RP (bp/yr)", "CE fee vs baseline_v1 (VT: GBM + regimes) (bp/yr)",
    # t50 / t50b (confidence-level robustness, D58)
    "hypothesis", "metric", "point", "rows",
    *[f"{lv} {k}" for lv in ("90%", "95%", "99%") for k in ("low", "high", "verdict")],
    *[f"excl. zero at {lv}" for lv in ("90%", "95%", "99%")],
    # commentary.json
    "model", "generated_at", "status", "today", "backtest", "prompt", "input", "input_sha256",
    "attempts", "raw", "checks", "passed", "final", "detail", "error", "temperature", "prompt_suffix",
    "fields", "format", "numbers", "banned", "significance", "length", "view",
]
# public macro (D63): official statistics and policy/market rates for the display-only snapshot
PUBLIC_MACRO = ["key", "group", "label", "unit", "note", "values"] + [f"w {a}" for a in ASSETS] + [f"corr P_turb {x}(t) vs {y}(t{s})" for x, y in
                                  [("US", "EU"), ("US", "IN"), ("EU", "IN")]
                                  for s in ["-3", "-2", "-1", "+0", "+1", "+2", "+3"]]
ALLOWED_KEYS = set(STRUCT) | set(PUBLIC_MACRO) | set(STRATS) | set(BENCH) | set(ASSETS) | set(SCORES) | set(PROFILES)
ALLOWED_PATTERNS = [re.compile(p) for p in [
    rf"^{REG} \| {PROF} \| S[0-3]$",              # Monte Carlo fan keys
    rf"^{REG}\|(Calm|Turbulent)$",                 # correlations.json keys
    r"^t\d{2}[a-z]?$",                            # frozen table ids
    r"^(CAGR %|Vol %|Sharpe|Max DD %|CVaR 5% %)$",  # lab grid metrics
    r"^(60/40 \(equity / medium bond; IN long\)|1/N|All equity|Permanent \(25 eq / long bd / gold / cash\)"
    r"|Hindsight max Sharpe|Hindsight min vol \(cash <= 20%\)|Hindsight max CAGR with MaxDD > -20%)$",
]]
# a numeric list of >= 24 numbers may only sit under one of these keys
SERIES_OK = set(STRATS) | set(BENCH) | {"P_turb", "S1", "S2", "grid_weights", "CAGR %", "Vol %",
                                         "Sharpe", "Max DD %", "CVaR 5% %"}
SERIES_OK_PATTERNS = [ALLOWED_PATTERNS[0]]
FORBIDDEN = re.compile(r"(level|price|index_?val|raw_?ret|monthly_?ret|close|nav_index|tri\b)", re.I)


def key_ok(k):
    return k in ALLOWED_KEYS or any(p.match(k) for p in ALLOWED_PATTERNS)


def licensing_check(obj, path, errors, parent="", fname=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if fname == "commentary.json" and k == "input":
                continue                  # Gemini input: display strings built only from today.json, t35, t36
            if not key_ok(k) or (FORBIDDEN.search(k) and k not in ALLOWED_KEYS):
                errors.append(f"{fname}: key not on the whitelist: {k!r}")
            licensing_check(v, f"{path}/{k}", errors, k, fname)
    elif isinstance(obj, list):
        nums = [x for x in obj if isinstance(x, (int, float)) and not isinstance(x, bool)]
        if len(nums) >= 24 and not (parent in SERIES_OK or any(p.match(parent) for p in SERIES_OK_PATTERNS)
                                    or parent in ("fans",)):
            errors.append(f"{fname}: long numeric series under a non-whitelisted key: {path}")
        for i, x in enumerate(obj):
            # lists of lists (fans, S1/S2 scores, grid weights) keep the parent key
            licensing_check(x, f"{path}[{i}]", errors, parent if isinstance(x, list) else "", fname)


# ---------------------------------------------------------------- helpers
def check_crisis_slices(strat):
    """The site computes crisis returns from NAV slices; for Balanced they must equal t37 as printed."""
    t37 = pd.read_csv(TAB / "t37_subperiods.csv")
    months = strat["months"]
    n = 0
    for r in ("US", "EU", "IN"):
        navs = {**strat[r]["Balanced"], **strat[r]["Benchmark"]}
        for period, (a, b) in CRISES.items():
            for name, nav in navs.items():
                row = t37[(t37.region == r) & (t37.period == period) & (t37.strategy == name)]
                if row.empty:
                    continue
                got = 100 * (nav[months.index(b)] / nav[months.index(a) - 1] - 1)
                want = row["total return %"].iloc[0]
                assert f"{got:.1f}" == f"{want:.1f}", f"crisis return {r} {name} {period}: {got:.4f} vs t37 {want:.4f}"
                n += 1
    assert n >= 36, f"only {n} crisis returns checked against t37"
    return n

def nan_to_null(o):
    if isinstance(o, float) and o != o:
        return None
    if isinstance(o, dict):
        return {k: nan_to_null(v) for k, v in o.items()}
    if isinstance(o, list):
        return [nan_to_null(v) for v in o]
    return o


def strict_load(path):
    def bad(c):
        raise ValueError(f"{path.name}: {c} is not valid JSON")
    return json.loads(path.read_text(), parse_constant=bad)


def records(csv):
    df = pd.read_csv(csv)
    df = df.round(6)
    return json.loads(df.to_json(orient="records"))


def month_label(ym):
    y, m = map(int, ym.split("-"))
    return f"{calendar.month_abbr[m]} {y}"


def day_label(ymd):
    y, m, d = map(int, ymd.split("-"))
    return f"{d} {calendar.month_abbr[m]} {y}"


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in COPY:   # NaN (e.g. the all-cash mix's Sharpe) is not valid JSON in a browser: write it as null
        obj = json.loads((DASH / f"{f}.json").read_text())
        (OUT / f"{f}.json").write_text(json.dumps(nan_to_null(obj), separators=(",", ":"), allow_nan=False))
    for name, tabs in TABLES.items():
        data = {k: records(TAB / f"{stem}.csv") for k, stem in tabs.items()}
        if name == "tables_methods":
            data["v1"] = records(V1_TABLE)
        (OUT / f"{name}.json").write_text(json.dumps(data, separators=(",", ":")))

    strat = json.loads((DASH / "strategies.json").read_text())
    today = json.loads((DASH / "today.json").read_text())
    last = strat["months"][-1]
    y, m = map(int, last.split("-"))
    n_crisis = check_crisis_slices(strat)
    (OUT / "macro.json").write_text(json.dumps(macro_snapshot.build(), separators=(",", ":"), ensure_ascii=False))
    for old in ("tables_strategies", "tables_evidence"):
        (OUT / f"{old}.json").unlink(missing_ok=True)
    meta = {
        "market_data_through": f"{calendar.monthrange(y, m)[1]} {calendar.month_abbr[m]} {y}",
        "signals_as_of": day_label(today["decision_date"]),
        "holding_month_label": month_label(today["holding_month"]),
        "backtest_start": month_label(strat["months"][0]),
        "backtest_end": month_label(last),
        "repo_url": "https://github.com/devsheoran1/Regime-Allocation-Advisor",
        "profiles": PROFILES,
        "built_from": "outputs/v2 (v2.1 freeze a894a95)",
    }
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1))
    if not (OUT / "commentary.json").exists():
        (OUT / "commentary.json").write_text(json.dumps({"status": "missing"}))

    # ------------------------------------------------------------ checks
    errors = []
    for f in sorted(OUT.glob("*.json")):
        try:
            licensing_check(strict_load(f), "", errors, fname=f.name)
        except ValueError as e:
            errors.append(str(e))
    for f in OUT.glob("*.json"):
        if f.stat().st_size > 5e6:
            errors.append(f"{f.name} is larger than 5 MB")
    total = sum(p.stat().st_size for p in DOCS.rglob("*") if p.is_file())
    if total > 25e6:
        errors.append(f"docs/ is {total / 1e6:.1f} MB (> 25 MB)")
    if errors:
        print("BUILD FAILED:\n  " + "\n  ".join(sorted(set(errors))[:30]))
        sys.exit(1)
    n = len(list(OUT.glob("*.json")))
    print(f"docs/data: {n} JSON files, docs/ {total / 1e6:.1f} MB; licensing whitelist OK; {n_crisis} crisis returns = t37; "
          f"header: data {meta['market_data_through']} | signals {meta['signals_as_of']} | "
          f"backtest {meta['backtest_start']} - {meta['backtest_end']}")


if __name__ == "__main__":
    build()
