"""v3 research cards (CP6 prompt section 3; DECISIONS D69, D81): docs/data/research_cards.json.

Every verdict is read from a table (t61, t66-t69, v2 t34e), never written by hand; cards whose test is a v3 strategy or the
AI engine say "pending" until those tables exist. Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0).
Citation status comes from REFERENCES.md: only entries marked verified are shown as journal citations.
"""
import json

import numpy as np
import pandas as pd

from . import config as C
from .v3_names import PROJECT_LABEL, dq
from .v3_quadrants import REGIONS, verdict

TAB = C.OUT / "v3" / "tables"
V2 = C.OUT / "v2" / "tables"
OUT = C.ROOT / "docs" / "data" / "research_cards.json"
OK, PRACT, COURSE = "verified", "practitioner (verified)", "course reading"


def _read(name, d=TAB):
    p = d / f"{name}.csv"
    return pd.read_csv(p) if p.exists() else None


def _res(region, v, est=None, lo=None, hi=None, n=None, table="", row="", note="", robust=None, asset=None):
    f = lambda x: None if x is None or (isinstance(x, float) and not np.isfinite(x)) else round(float(x), 4)
    return {"region": region, "verdict": v, "estimate": f(est), "lo90": f(lo), "hi90": f(hi), "n": None if n is None else int(n),
            "table": table, "row": row, "note": note, "robust": robust, "asset": asset}


def t61_tests(ids):
    V = _read("t61_framework_verdicts")
    out = []
    for cid in ids:
        v = V[V.id == cid]
        if v.empty:
            continue
        res = []
        for _, r in v.iterrows():
            res.append(_res(r["region"], r["verdict"], r["estimate (% per month)"], r["CI90 low"], r["CI90 high"], r["n"],
                            "t61_framework_verdicts", f"{cid}/{r['region']}", "", r["robust"] == "yes", r["tested asset"]))
        out.append({"id": cid, "claim": v.iloc[0]["claim"], "unit": "percent per month", "regions": res})
    return out


def pending(why):
    return [{"id": "pending", "claim": "", "unit": "", "regions": [_res(r, "pending", note=why) for r in REGIONS]}]


def card(i, authors, year, title, venue, status, ref, sample, markets, assets, chapter, claim, use, our_test, tests, stars,
         tier, summary=None):
    return {"id": i, "authors": authors, "year": year, "title": title, "venue": venue, "citation_status": status, "ref_no": ref,
            "sample_period": sample, "markets": markets, "asset_classes": assets, "chapter": chapter, "claim": claim, "use": use,
            "our_test": our_test, "tests": tests, "stars": stars, "tier": tier, "summary": summary}


def build():
    cards = []
    s60 = _read("t60b_sensitivities")
    # ------------------------------------------------------------------ Tier A
    cards.append(card("greetham2004", "Greetham, T. & Hartnell, M.", 2004, "The Investment Clock", "Merrill Lynch (research report)",
        PRACT, 3, None, "Developed markets", "Equities, commodities, cash, bonds", "Frameworks",
        "Each phase of the growth and inflation cycle favours one asset class: Recovery equities, Expansion (Overheat) commodities, Peak (Stagflation) cash, Recession (Reflation) bonds.",
        ["S", "T"], "t61 claims C1 to C4 (asset against its own average in each phase, 90% interval); the Clock rules strategy trades the mapping (CP6d).",
        t61_tests(["C1", "C2", "C3", "C4"]), 5, "A"))
    cards.append(card("bridgewater2012", "Bridgewater Associates", 2012, "The All Weather Story", "Bridgewater Associates (practitioner paper)",
        PRACT, 2, None, "Developed markets", "Equities, bonds, commodities, gold", "Frameworks",
        "Assets respond to growth and inflation surprises; a portfolio balanced for equal risk across the four environments is robust.",
        ["S", "T"], "t61 axis contrasts B1 to B7 (mean in the two phases with the axis up minus the two with it down); All Weather (Bridgewater-style) strategy (CP6d).",
        t61_tests(["B1", "B2", "B3", "B4", "B5", "B6", "B7"]), 5, "A"))
    cards.append(card("fidelity", "Fidelity Asset Allocation Research Team", None, "The Business Cycle Approach to Asset Allocation",
        "Fidelity (practitioner paper)", PRACT, 4, "Sector study 1962-2016", "US", "Asset classes and sectors", "Frameworks",
        "Asset-class leadership rotates with the stage of the business cycle (early, mid, late, recession).",
        ["S", "C"], "Output-gap cycle rules (frozen v2 strategy, shown as Fidelity-style): claims O1 to O12 are the signs of its score table, each tested as the asset against its own average in that output-gap phase.",
        t61_tests([f"O{k}" for k in range(1, 13)]), 5, "A"))
    rows = []
    for r in REGIONS:
        x = s60[s60.region == r].set_index("asset")
        for a in ["Home equity", "Medium government bonds" if r != "IN" else "Long government bonds", "Commodities", "Gold"]:
            if a in x.index:
                z = x.loc[a]
                rows.append(_res(r, "descriptive", z["growth coef (% per month per z)"], None, None, z["n"], "t60b_sensitivities", f"{r}/{a}",
                                 f"{a}: growth {z['growth coef (% per month per z)']:+.2f} (t {z['growth t (NW 3)']:+.1f}), inflation {z['inflation coef (% per month per z)']:+.2f} (t {z['inflation t (NW 3)']:+.1f}), percent per month per unit of score",
                                 None, a))
    cards.append(card("imr2014", "Ilmanen, A., Maloney, T. & Ross, A.", 2014, "Exploring macroeconomic sensitivities: How investments respond to different economic environments",
        "Journal of Portfolio Management 40(3), 87-99", OK, 47, "1972-2013", "US and global", "Asset classes and style premia", "Session 11",
        "Asset classes and styles have distinct sensitivities to growth, inflation and other macro environments.", ["T"],
        "t60b: next-month excess return on the growth and inflation scores per asset and region (descriptive). Sign comparison with the paper is not claimed: its table was not checked.",
        [{"id": "t60b", "claim": "Sensitivity of each asset to the growth and inflation scores", "unit": "percent per month per unit of score", "regions": rows}], 5, "A"))
    cards.append(card("cooper2009", "Cooper, I. & Priestley, R.", 2009, "Time-varying risk premiums and the output gap", "Review of Financial Studies 22(7), 2801-2833",
        OK, 48, "G7, 1948-2005", "G7", "Stocks, bonds", "Session 11",
        "The output gap predicts stock and bond returns, in sample and out of sample.", ["F"],
        "Feature: Hamilton (2018) real-time output gap (US, euro area; India uses an OECD CLI proxy). Its weight in the AI ranking is reported in the AI engine page (CP6d).",
        pending("Feature built; its importance in the AI ranking is computed in CP6d."), 5, "A"))
    V66 = _read("t66_slope_growth")
    rows = []
    for _, r in V66.iterrows():
        if r["region"] == "IN":
            rows.append(_res("IN", "not tested", note="No long quarterly GDP series for India."))
        elif r["slope"] == "10y-3m":
            rows.append(_res(r["region"], r["verdict"], r["coef (pp growth per pp slope)"], r["90% low"], r["90% high"], r["quarters"], "t66_slope_growth",
                             f"{r['region']}/10y-3m", f"R2 {r['R2']:.3f}; 10y-2y: coefficient {V66[(V66.region == r['region']) & (V66.slope == '10y-2y')].iloc[0]['coef (pp growth per pp slope)']:+.2f}, verdict {V66[(V66.region == r['region']) & (V66.slope == '10y-2y')].iloc[0]['verdict']}", None, "GDP growth"))
    cards.append(card("harvey1989", "Harvey, C.", 1989, "Forecasts of economic growth from the bond and stock markets", "Financial Analysts Journal 45(5), 38-45 (and Harvey 1988, JFE 22(2), 305-333)",
        OK, 50, "1953-1989", "US", "Government bonds, stocks", "Session 10",
        "The yield-curve slope predicts economic growth better than stock-market variables.", ["F", "T"],
        "t66: next-four-quarter real GDP growth on the 10y-3m slope, 1997 onward, Newey-West interval; the slope is also a feature in the AI ranking.",
        [{"id": "t66", "claim": "Next-year GDP growth rises with the slope", "unit": "percentage points of growth per point of slope", "regions": rows}], 5, "A"))
    V67 = _read("t67_stock_bond_corr")
    rows = [_res(r["region"], r["verdict"], r["difference (down minus up)"], r["90% low"], r["90% high"], min(r["months inflation down"], r["months inflation up"]),
                 "t67_stock_bond_corr", r["region"], f"Correlation {r['corr inflation down']:+.2f} when inflation is falling, {r['corr inflation up']:+.2f} when rising", None, r["bond"]) for _, r in V67.iterrows()]
    cards.append(card("ilmanen2003", "Ilmanen, A.", 2003, "Stock-bond correlations", "Journal of Fixed Income 13(2), 55-66", OK, 31, "From 1926", "US", "Stocks, bonds", "Session 11",
        "The stock-bond correlation is lower when inflation is low.", ["F", "G", "T"],
        "t67: correlation of home equity and home bonds in inflation-down minus inflation-up months (bootstrap interval). The 36-month correlation is a feature; the existing correlation guardrail stays.",
        [{"id": "t67", "claim": "Correlation is lower when inflation is falling", "unit": "difference in correlation", "regions": rows}], 5, "A"))
    V68 = _read("t68_tail_correlations")
    tests = []
    for lab, sel in [("Home equity against home bonds", V68[V68.against == "Home bonds"]), ("Home equity against commodities", V68[V68.against == "Commodities"]),
                     ("Home equity against gold", V68[V68.against == "Gold"]), ("Home equity against alternatives", V68[V68.against == "Alternatives"])]:
        rs = []
        for _, r in sel.iterrows():
            reg = r["pair"].split()[0]
            rs.append(_res(reg, r["verdict"], r["left minus right"], r["90% low"], r["90% high"], r["months in each tail"], "t68_tail_correlations", r["pair"] + " / " + r["against"],
                           f"Correlation {r['corr left tail']:+.2f} in the left tail, {r['corr right tail']:+.2f} in the right tail, {r['corr all months']:+.2f} overall", None, r["against"]))
        tests.append({"id": "t68", "claim": lab + ": correlation higher in the left tail", "unit": "difference in correlation", "regions": rs})
    rs = []
    for _, r in V68[V68["pair"].str.contains("USD")].iterrows():
        rs.append(_res("Pair", r["verdict"], r["left minus right"], r["90% low"], r["90% high"], r["months in each tail"], "t68_tail_correlations", r["pair"],
                       f"{r['pair']}: correlation {r['corr left tail']:+.2f} in the left tail, {r['corr right tail']:+.2f} in the right tail", None, r["against"]))
    tests.append({"id": "t68", "claim": "Regional equity markets: correlation higher in the left tail", "unit": "difference in correlation", "regions": rs})
    cards.append(card("page2018", "Page, S. & Panariello, R.", 2018, "When diversification fails", "Financial Analysts Journal 74(3), 19-32", OK, 51, None, "Developed markets", "Stocks, bonds, alternatives",
        "Session 5", "Diversification weakens in the left tail: correlations with stocks rise exactly when losses are large.", ["T", "G"],
        "t68: correlation in the worst 20% of equity months minus the best 20% (simple tail split, bootstrap interval); the guardrail badge uses the same idea.", tests, 5, "A"))
    H1 = _read("t34e_h1_bootstrap", V2)
    rows = []
    if H1 is not None:
        for _, r in H1[H1["comparison"] == "Brier GMM - Brier Human"].iterrows():
            reg = r["region"]
            row = {"n": r["months"], "spells": 99, "diff": r["diff"], "diff_lo90": r["90% CI low"], "diff_hi90": r["90% CI high"]}
            rows.append(_res(reg, verdict(row, -1), r["diff"], r["90% CI low"], r["90% CI high"], r["months"], "t34e_h1_bootstrap (v2, frozen)", reg,
                             "Brier loss on next-month turbulence: AI regime model minus human phase read; negative = AI better", None, "turbulence"))
    cards.append(card("kritzman2012", "Kritzman, M., Page, S. & Turkington, D.", 2012, "Regime shifts: Implications for dynamic strategies", "Financial Analysts Journal 68(3), 22-39", OK, 1,
        None, "Global", "Multi-asset", "Frameworks", "Statistical regime probabilities (turbulence, inflation, growth) add value to dynamic strategies.", ["F"],
        "Regime probabilities (GMM, D27 quadrant probabilities) are features. v2 test H1 (frozen): does the AI regime beat the human phase read at forecasting next-month turbulence? Verdict by the D69i rule on the frozen interval.",
        [{"id": "H1", "claim": "AI regime forecasts turbulence better than the human phase read", "unit": "Brier loss difference", "regions": rows}], 5, "A"))
    # ------------------------------------------------------------------ Tier B
    cards.append(card("lumholdt_s7", "Lumholdt, H.", 2018, "Strategic and Tactical Asset Allocation: An Integrated Approach (course Session 7, factor cyclicality)", "Palgrave Macmillan (book)",
        OK, "5b", None, "US", "Equity factors", "Session 7", "Factor returns differ by phase of the cycle; OECD CLI phases signal the cycle.", ["F", "T"],
        "OECD CLI level and 3-month change are features; factor returns by output-gap phase are in the frozen v2 table t45 (descriptive).",
        [{"id": "t45", "claim": "Factor returns by output-gap phase", "unit": "", "regions": [_res(r, "descriptive", note="See v2 table t45_factors_by_regime (descriptive, no test).", table="t45_factors_by_regime (v2)") for r in REGIONS]}], 4, "B"))
    cards.append(card("sheikh2012", "Sheikh, A. & Sun, Q.", 2012, "Regime change: Implications of macroeconomic shifts on asset class and portfolio performance", "Journal of Investing 21(3), 36-54",
        OK, 62, None, "US", "Asset classes", "Session 11", "Knowing the regime in advance is worth a lot; the value of foresight bounds what a regime model can earn.", ["S"],
        "Perfect foresight and Half foresight strategies (upper bounds, never investable), CP6d.", pending("Strategies computed in CP6d."), 4, "B"))
    cards.append(card("biswas2014", "Biswas, S.", 2014, "The output gap and expected security returns", "Review of Financial Economics 23(3), 131-140", OK, 52, None, "US", "Stocks",
        "Session 11", "The output gap carries information about expected returns; its effect interacts with volatility.", ["F"],
        "Feature: output gap multiplied by realised volatility. Importance reported in CP6d.", pending("Feature built; importance computed in CP6d."), 4, "B"))
    cards.append(card("taylor1993", "Taylor, J.", 1993, "Discretion versus policy rules in practice", "Carnegie-Rochester Conference Series on Public Policy 39, 195-214 (with Bernanke 2015, course reading)", OK, 53,
        None, "US", "Rates, all assets", "Session 9", "Policy rates follow inflation and the output gap; deviations signal policy that is easy or tight.", ["F"],
        "Feature: Taylor-rule gap (policy rate minus the rule), US and euro area; India with the BIS policy rate and the CLI-based gap, labelled proxy. Importance reported in CP6d.",
        pending("Feature built; importance computed in CP6d."), 4, "B"))
    cards.append(card("chua2009", "Chua, D., Kritzman, M. & Page, S.", 2009, "The myth of diversification (with Longin & Solnik 2001, JF 56(2), 649-676; Ang & Bekaert 2002, RFS 15(4), 1137-1187)",
        "Journal of Portfolio Management 36(1), 26-35", OK, 54, None, "Global", "Stocks, bonds", "Session 5",
        "Correlations rise in turbulent markets and bear markets; diversification is weakest when it is needed.", ["T", "C"],
        "Same question as the Page and Panariello card: t68 tail correlations; v2 correlations by AI regime (t32b) are descriptive.", tests, 4, "B"))
    cards.append(card("asness2012", "Asness, C., Frazzini, A. & Pedersen, L.H. (with Anderson, Bianchi & Goldberg 2012)", 2012, "Leverage aversion and risk parity", "Financial Analysts Journal 68(1), 47-59 (Anderson et al.: 68(6), 75-93)",
        OK, 55, None, "Global", "Stocks, bonds, commodities", "Session 5", "Risk parity needs leverage to match equity-like returns, and its edge depends on the cost of leverage.", ["S", "T"],
        "All Weather (Bridgewater-style) levered and unlevered; cost-of-leverage sensitivity (CP6d, Tier B).", pending("Strategies computed in CP6d."), 4, "B"))
    cards.append(card("campbell1998", "Campbell, J. & Shiller, R.", 1998, "Valuation ratios and the long-run stock market outlook", "Journal of Portfolio Management 24(2), 11-26", OK, 57, None, "US", "Stocks",
        "Session 4", "The cyclically adjusted price-earnings ratio predicts long-run stock returns.", ["F"],
        "Not built: Shiller's public file stops in Sep 2023 and no free earnings series covers the rest of the window, so CAPE would be missing for 38 months and is dropped, not approximated (D80).",
        [{"id": "none", "claim": "", "unit": "", "regions": [_res(r, "not built", note="Data end Sep 2023.") for r in REGIONS]}], 4, "B"))
    cards.append(card("demiguel2009", "DeMiguel, V., Garlappi, L. & Uppal, R.", 2009, "Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?", "Review of Financial Studies 22(5), 1915-1953", OK, 13, None, "US", "Stocks",
        "Frameworks", "Optimised portfolios rarely beat the naive 1/N rule out of sample.", ["S"], "1/N is a benchmark in every comparison (CP6d).", pending("Benchmark computed in CP6d."), 4, "B"))
    guard = pd.read_csv(C.OUT / "tables" / "t19a_guardrail_fire_table.csv", index_col=0)
    inflr = guard.loc["Inflation regime (Neville et al.)"]
    cpv = guard.loc["Bonds not a reliable hedge (Campbell-Pflueger-Viceira)"]
    cards.append(card("neville2021", "Neville, H., Draaisma, T., Funnell, B., Harvey, C. & Van Hemert, O. (with Campbell, Pflueger & Viceira 2020)", 2021, "The best strategies for inflationary times", "Journal of Portfolio Management 47(8), 8-37 (CPV: Journal of Political Economy 128(8), 3148-3185)",
        OK, 10, None, "US", "Stocks, bonds, commodities", "Frameworks", "In high-inflation regimes stocks and bonds are weak and the stock-bond correlation turns positive.", ["G", "C"],
        "Existing guardrails (v1, frozen): the inflation-regime badge fired in " + f"{inflr['% of months fired']:.1f}% of months and the bonds-not-a-hedge badge in {cpv['% of months fired']:.1f}% (t19a).",
        [{"id": "t19a", "claim": "Guardrail fire rates", "unit": "percent of months", "regions": [_res("US", "descriptive", inflr["% of months fired"], None, None, inflr["months evaluated"], "t19a_guardrail_fire_table (v1)", "inflation regime", f"Inflation regime {inflr['% of months fired']:.1f}% of months; bonds not a hedge {cpv['% of months fired']:.1f}%")]}], 4, "B"))
    V69 = _read("t69_crisis_months")
    rs = []
    for _, r in V69[V69.asset == "Gold"].iterrows():
        rs.append(_res(r["region"], r["verdict (claim: above other months)"], r["difference"], r["90% low"], r["90% high"], r["crisis months"], "t69_crisis_months", f"{r['region']}/Gold",
                       f"Gold {r['mean in crisis (% per month)']:+.2f}% per month in the 13 crisis months against {r['mean in other months']:+.2f}% otherwise. Only 13 months, so no verdict (D69f)", None, "Gold"))
    cards.append(card("gold_commodities", "Gorton, G. & Rouwenhorst, K.G. (2006); Baur, D. & Lucey, B. (2010); Erb, C. & Harvey, C. (2013)", 2013, "Commodities and gold as hedges and safe havens",
        "Financial Analysts Journal 62(2), 47-68; Financial Review 45(2), 217-229; Financial Analysts Journal 69(4), 10-42", OK, "45, 43, 44", None, "US and global", "Commodities, gold",
        "Frameworks", "Commodity futures hedge inflation and diversify over the cycle; gold hedges on average and is a short-lived safe haven in crises.", ["T", "C"],
        "Commodities and gold by phase: claims C2, B2, B4, B5 (t61); gold in the 13 crisis months: t69.",
        t61_tests(["B2", "B4", "B5"]) + [{"id": "t69", "claim": "Gold does better in crisis months than in other months", "unit": "percent per month", "regions": rs}], 4, "B"))
    cards.append(card("momentum_carry", "Moskowitz, T., Ooi, Y.H. & Pedersen, L. (2012); Asness, C., Moskowitz, T. & Pedersen, L. (2013); Koijen, R. et al. (2018); Rouwenhorst, K.G. (1998)", 2012,
        "Time series momentum; value and momentum everywhere; carry; international momentum", "JFE 104(2), 228-250; JF 68(3), 929-985; JFE 127(2), 197-225; JF 53(1), 267-284", OK, "22, 23, 39, 59", None, "Global", "Stocks, bonds, commodities, gold",
        "Session 6", "Past 12-month returns (momentum) and carry predict returns across asset classes.", ["F"],
        "Features: 3- and 12-month momentum and own volatility per asset, bond carry. Importance reported in CP6d. Equity dividend-yield and commodity carry are not built (no free data).",
        pending("Features built; importance computed in CP6d."), 4, "B"))
    cards.append(card("dacunto2019", "D'Acunto, F., Prabhala, N. & Rossi, A.", 2019, "The promises and pitfalls of robo-advising", "Review of Financial Studies 32(5), 1983-2020", OK, 27, None, "India (robo-advisor)", "Household portfolios",
        "Advisor", "A robo-advisor helps undiversified investors and reduces behavioural biases, but gains are uneven.", ["C"], "Context for the Your IPS page; no test of ours.",
        [{"id": "none", "claim": "", "unit": "", "regions": [_res(r, "context only") for r in REGIONS]}], 4, "B"))
    return {"label": PROJECT_LABEL, "note": "Verdicts are read from the tables named in each result (D69i rule, 90% interval, full sample, descriptive); \"pending\" = computed with the AI engine.",
            "region_names": {"US": "United States", "EU": "Euro area", "IN": "India"}, "cards": cards}


def run():
    out = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    n = {}
    for c in out["cards"]:
        for t in c["tests"]:
            for r in t["regions"]:
                n[r["verdict"]] = n.get(r["verdict"], 0) + 1
    print(f"  wrote research_cards.json: {len(out['cards'])} cards; results by verdict {n}")


if __name__ == "__main__":
    run()
