"""Checkpoint 1 data audit (CAPSTONE_SPEC.md 2c). Offline; reads data/ only.

    python 05_audit.py

Writes outputs/tables/t0_data_audit.md (the paper annex) plus t0*.csv detail tables, and
data/processed/{macro_catalog,weo_forecasts}.csv. Grading rules: DECISIONS.md D5, D6, D13, D16.
"""
import hashlib
from datetime import datetime

import numpy as np
import pandas as pd

from src import audit as A
from src import config as C
from src import sources as S

TAB = C.TAB
TAB.mkdir(parents=True, exist_ok=True)
PROC = C.ROOT / "data" / "processed"
PROC.mkdir(parents=True, exist_ok=True)
LOOSE = {("Bund 10y proxy in USD", "BWX"), ("PCRIX", "GSG"), ("^SPGSCI", "GSG"),
         ("MSCI World NETR", "Ken French market"), ("VFINX", "Ken French market")}
NO_STALE = {"^TNX", "^IRX"}
LEVELS = {"^VIX", "^INDIAVIX", "^TNX", "^IRX"}   # not prices: no % return outlier rule (D17b)
RANK = {"OK": 0, "WARN": 1, "FAIL": 2}
PLAUSIBLE = {"ISM PMI (DBnomics)": (25, 75), "ISM new orders SA (DBnomics)": (20, 80), "UNRATE": (2, 16),
             "EA unemployment": (4, 15), "EA ESI": (50, 130), "GACDFSA066MSFRBPHI": (-80, 80),
             "GACDISA066MSFRBNY": (-80, 80), "BACTSAMFRBDAL": (-90, 80)}


def worst(*s):
    return max(s, key=lambda x: RANK[x])


def md(df, floatfmt=".2f"):
    return df.to_markdown(index=False, floatfmt=floatfmt)


def main():
    # ------------------------------------------------------------------ 0. manual folder checksum
    man = C.ROOT / "data" / "manual"
    if not (man / "SHA256.txt").exists():
        (man / "SHA256.txt").write_text("".join(
            f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n"
            for p in sorted(man.iterdir()) if p.is_file() and p.suffix in {".xlsx", ".xls", ".csv"}))

    # ------------------------------------------------------------------ 1. load every series
    levels, meta, load_fail = {}, {}, []
    for name, (fn, desc, src, second) in A.price_series().items():
        try:
            s = fn().astype(float)
            levels[name] = s[(s.index <= A.CUTOFF) & (s.index >= A.START)]
            meta[name] = dict(kind="daily", desc=desc, source=src, second=second)
        except Exception as e:  # noqa: BLE001
            load_fail.append((name, desc, str(e)[:120]))
    for name, (fn, desc, src) in A.monthly_series().items():
        try:
            s = fn().astype(float)
            levels[name] = s[(s.index <= A.CUTOFF) & (s.index >= A.START)]
            meta[name] = dict(kind="monthly", desc=desc, source=src, second=None)
        except Exception as e:  # noqa: BLE001
            load_fail.append((name, desc, str(e)[:120]))

    # ------------------------------------------------------------------ 2. reconciliation and PR/TR
    rec = A.reconciliation_table(levels)
    rec.to_csv(TAB / "t0b_reconciliation.csv", index=False)
    prtr = A.pr_vs_tr(levels)
    prtr.to_csv(TAB / "t0c_price_vs_total_return.csv", index=False)
    fx = A.fx_effect(levels)
    fx.to_csv(TAB / "t0d_currency_effect.csv", index=False)
    tz = A.time_zone_check(levels)
    tz.to_csv(TAB / "t0e_time_zones.csv", index=False)
    sm = A.smoothing_check(levels, ["VFINX", "VGTSX", "VEIEX", "VGSIX", "VUSTX", "VFITX", "VWESX", "VWEHX", "GC=F",
                                    "SPY", "EFA", "EEM", "VNQ", "TLT", "IEF", "LQD", "HYG", "GLD"])
    sm.to_csv(TAB / "t0l_smoothing.csv", index=False)

    # reconciliation status per series
    name_map = {"Ken French market": "KF_MKT", "EZU in EUR": "EZU", "DAX (EUR)": "^GDAXI",
                "Nifty 50 TRI in USD": "nifty50_tri", "Bund 10y proxy in USD": "Bund10y TR proxy",
                "Nifty 50 (NSE)": "nifty50_price", "^NSEI (Yahoo)": "^NSEI", "MSCI EM NETR": "MSCI Emerging Markets NETR",
                "^PUT (Yahoo)": "^PUT", "EURUSD=X (Yahoo)": "EURUSD=X", "DEXUSEU (Fed H.10)": "DEXUSEU",
                "INR=X (Yahoo)": "INR=X", "DEXINUS (Fed H.10)": "DEXINUS"}
    rec_status = {}
    for _, r in rec.iterrows():
        a, b = r["pair"].split(" vs ")
        st = r["status"]
        if (a, b) in LOOSE and st == "FAIL":
            st = "WARN"
        for x in (a, b):
            k = name_map.get(x, x)
            rec_status.setdefault(k, []).append((st, r["pair"]))

    # ------------------------------------------------------------------ 3. per-series checks
    rows, out_rows, stale_rows = [], [], []
    for name, s in levels.items():
        m = meta[name]
        notes = []
        if m["kind"] == "daily":
            cov = A.weekday_coverage(s)
            st_runs = [] if name in NO_STALE else A.stale_runs(s)
            outs = [] if name in LEVELS else A.outliers(name, s, m["second"], levels)
        else:
            mm = s.resample("ME").last()
            full = pd.date_range(mm.index.min(), mm.index.max(), freq="ME")
            miss = full.difference(mm.dropna().index)
            cov = dict(first=s.index.min().date(), last=s.index.max().date(), n=len(s),
                       pct_missing=100 * len(miss) / len(full), longest_gap=0, gap_ends="")
            st_runs = A.stale_runs(mm, 3)  # 3 identical month-ends is already odd
            r = mm.pct_change(fill_method=None).dropna()
            mad = 1.4826 * (r - r.median()).abs().median()
            flag = r[(r - r.median()).abs() > 4 * mad]
            outs = [dict(series=name, date=d.date(), ret_pct=100 * v, next_day_pct=np.nan, second="",
                         second_move_pct=np.nan, verdict="monthly > 4 robust SD (check)", clipped_by_25pct_rule=False)
                    for d, v in flag.items()]
        status = "OK"
        max_run = max([x[2] for x in st_runs], default=0)
        if max_run >= 10:
            status = "FAIL"; notes.append(f"stale run {max_run}")
        elif max_run >= 5:
            status = worst(status, "WARN"); notes.append(f"stale run {max_run}")
        if cov["longest_gap"] > 7:
            status = worst(status, "WARN"); notes.append(f"gap {cov['longest_gap']} weekdays to {cov['gap_ends']}")
        days_old = (A.CUTOFF - pd.Timestamp(cov["last"])).days
        if days_old > 45:
            status = worst(status, "WARN"); notes.append(f"ends {cov['last']}")
        susp = [o for o in outs if o["verdict"] == "suspected error"]
        unconf = [o for o in outs if o["verdict"] in ("not confirmed", "no second source")]
        for o in susp:
            status = worst(status, "WARN" if abs(o["ret_pct"]) > 25 else "FAIL")
        if susp:
            notes.append(f"{len(susp)} suspected error(s)")
        if unconf:
            status = worst(status, "WARN"); notes.append(f"{len(unconf)} unconfirmed >15% move(s)")
        if m["kind"] == "monthly" and outs:
            notes.append(f"{len(outs)} month(s) > 4 robust SD")
        for st, pair in rec_status.get(name, []):
            if st != "OK":
                status = worst(status, st); notes.append(f"recon {st}: {pair}")
        recs = ", ".join(sorted({st for st, _ in rec_status.get(name, [])})) or "n/a"
        out_rows += outs
        stale_rows += [dict(series=name, start=a, end=b, days=n) for a, b, n in st_runs]
        rows.append(dict(series=name, description=m["desc"], source=m["source"], freq=m["kind"],
                         first=cov["first"], last=cov["last"], obs=cov["n"], pct_missing=cov["pct_missing"],
                         longest_gap=cov["longest_gap"], stale_max=max_run, outliers=len(outs),
                         reconciliation=recs, status=status, notes="; ".join(notes)))
    for name, desc, err in load_fail:
        rows.append(dict(series=name, description=desc, source="", freq="", first="", last="", obs=0,
                         pct_missing=np.nan, longest_gap=np.nan, stale_max=np.nan, outliers=np.nan,
                         reconciliation="", status="FAIL", notes=f"could not load: {err}"))
    series = pd.DataFrame(rows)
    series.to_csv(TAB / "t0a_series_audit.csv", index=False)
    outl = pd.DataFrame(out_rows)
    outl.to_csv(TAB / "t0f_outliers.csv", index=False)
    stale = pd.DataFrame(stale_rows)
    stale.to_csv(TAB / "t0g_stale_runs.csv", index=False)

    # ------------------------------------------------------------------ 4. macro catalogue + coverage
    mrows = []
    for name, (fn, desc, src, freq, lag, vint) in A.macro_series().items():
        try:
            s = fn().dropna()
            s = s[s.index <= A.CUTOFF]
            per_end = s.index.max() + (pd.offsets.MonthEnd(0) if freq == "M" else
                                       pd.offsets.QuarterEnd(0) if freq == "Q" else pd.Timedelta(0))
            age = (A.CUTOFF - per_end).days
            lim = {"D": 45, "W": 45, "M": 45 + 31 * lag, "Q": 183}[freq]
            stt = "OK" if age <= lim else "WARN"
            note = "" if stt == "OK" else f"last period ends {per_end.date()} ({age} days before cut-off)"
            if name in PLAUSIBLE:
                lo, hi = PLAUSIBLE[name]
                bad = s[(s < lo) | (s > hi)]
                if len(bad):
                    stt = "FAIL"
                    note = (note + "; " if note else "") + f"{len(bad)} value(s) outside [{lo}, {hi}]: " + \
                        ", ".join(f"{d:%Y-%m} = {v:g}" for d, v in bad.items())[:160]
            if name == "USREC":
                note = "evaluation only, never a feature"
            mrows.append(dict(series=name, description=desc, source=src, freq=freq, first=s.index.min().date(),
                              last=s.index.max().date(), obs=len(s), pub_lag_months=lag, vintages=vint,
                              status=stt, notes=note))
        except Exception as e:  # noqa: BLE001
            mrows.append(dict(series=name, description=desc, source=src, freq=freq, first="", last="", obs=0,
                              pub_lag_months=lag, vintages=vint, status="FAIL", notes=str(e)[:100]))
    macro = pd.DataFrame(mrows)
    macro.to_csv(PROC / "macro_catalog.csv", index=False)
    macro.to_csv(TAB / "t0h_macro_coverage.csv", index=False)

    rev = A.alfred_revisions()
    rev.to_csv(TAB / "t0i_alfred_revisions.csv", index=False)
    weo_all = pd.concat([S.weo("ngdp_rpch").assign(variable="real GDP growth"),
                         S.weo("pcpi_pch").assign(variable="CPI inflation")])
    weo_all.to_csv(PROC / "weo_forecasts.csv", index=False)
    weo = A.weo_summary()
    weo.to_csv(TAB / "t0j_weo_summary.csv", index=False)
    sha = A.checksums()
    sha.to_csv(TAB / "t0k_checksums.csv", index=False)

    # ------------------------------------------------------------------ 5. markdown report
    n = series.status.value_counts().to_dict()
    nm = macro.status.value_counts().to_dict()
    cols = ["series", "description", "source", "first", "last", "pct_missing", "longest_gap", "stale_max",
            "outliers", "reconciliation", "status", "notes"]
    lines = [
        "# Table 0. Data audit (spec section 2c)",
        "",
        f"Generated {datetime.now():%Y-%m-%d %H:%M} by `05_audit.py` from the raw files in `data/` (cut-off {A.CUTOFF.date()}).",
        "Rules fixed in advance in DECISIONS.md (D5, D6, D13, D16); post-hoc audit fixes disclosed in D17. Detail tables: `t0a`–`t0l` CSVs in this folder.",
        "",
        f"**Market series:** {len(series)} audited: {n.get('OK', 0)} OK, {n.get('WARN', 0)} WARN, {n.get('FAIL', 0)} FAIL.  ",
        f"**Macro series:** {len(macro)} audited: {nm.get('OK', 0)} OK, {nm.get('WARN', 0)} WARN, {nm.get('FAIL', 0)} FAIL.  ",
        f"**Checksums:** {(sha.status == 'match').sum()} files match, {(sha.status == 'MISMATCH').sum()} mismatch, "
        f"{(sha.status == 'NOT LISTED').sum()} not listed.",
        "",
        "## 1. Coverage, gaps, stale prices, outliers (per series)",
        "",
        "Missing % counts weekdays (Mon-Fri) without a value, so exchange holidays count as missing (2-4% is normal). "
        "Longest gap is in weekdays, ignoring each series' first and last month. Stale = longest run of identical closes. "
        "Outliers = daily |r| > 15% (monthly series: > 4 robust SD).",
        "",
        md(series[cols]),
        "",
        "## 2. Cross-source reconciliation (monthly returns, common sample)",
        "",
        "OK = corr >= 0.98 and |annualised gap| <= 1.0 pp (0.3 pp for the same index from two vendors). "
        "WARN = corr >= 0.95 or gap within twice the limit. FAIL otherwise.",
        "",
        md(rec[["pair", "start", "end", "months", "corr", "ann_a", "ann_b", "gap_pp", "tracking_err_pp", "limit_pp",
                "status", "note"]], ".3f"),
        "",
        "## 3. Price vs total return",
        "",
        md(prtr),
        "",
        "## 4. Daily |return| > 15% and monthly outliers",
        "",
        md(outl) if len(outl) else "None.",
        "",
        "## 5. Stale-price runs (>= 5 identical closes; monthly series >= 3 identical month-ends)",
        "",
        md(stale) if len(stale) else "None.",
        "",
        "## 6. Time zones: why cross-region statistics use weekly or monthly returns",
        "",
        md(tz, ".3f"),
        "",
        "Same-day daily correlation with the US understates co-movement because India and Europe close before New York; "
        "the previous-day US return carries part of it. Weekly and monthly correlations don't have this problem, so no "
        "same-day cross-region signal is used.",
        "",
        "## 6b. Smoothing check: daily vs monthly volatility (2006+)",
        "",
        "A ratio well below 1 means daily returns understate risk (stale/rounded NAVs or slow-trading bonds). "
        "The baseline pipeline estimates volatility from daily returns, so a low ratio makes an asset look safer than it is.",
        "",
        md(sm, ".3f"),
        "",
        "## 7. Currency effect (unhedged conversion at the same-day FX close)",
        "",
        md(fx),
        "",
        "## 8. Macro series: coverage and publication lag (look-ahead control)",
        "",
        "Every macro input is lagged by `pub_lag_months` before it can enter a signal. Full list with sources in "
        "`data/processed/macro_catalog.csv`.",
        "",
        md(macro),
        "",
        "### ALFRED: how big are revisions? (first release vs value as of the cut-off, observations since 2000)",
        "",
        md(rev),
        "",
        "### IMF WEO historical forecasts (parsed from `data/manual/weohistorical.xlsx`)",
        "",
        md(weo),
        "",
        "## 9. Checksums",
        "",
        md(sha[sha.status != "match"]) if (sha.status != "match").any() else
        f"All {len(sha)} raw files listed in `data/**/SHA256.txt` match their checksums.",
        "",
    ]
    (TAB / "t0_data_audit.md").write_text("\n".join(lines))
    print(series.status.value_counts().to_string(), "\n")
    print(series[series.status != "OK"][["series", "status", "notes"]].to_string(), "\n")
    print(rec[["pair", "months", "corr", "gap_pp", "status"]].to_string(), "\n")
    print(prtr[["index", "ann_TR", "ann_PR", "gap_pp"]].to_string(), "\n")
    print(macro[macro.status != "OK"][["series", "status", "notes"]].to_string())
    print(rev.to_string())
    print(sha.status.value_counts().to_string())


if __name__ == "__main__":
    main()
