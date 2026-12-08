"""Build the paper from the frozen outputs (no model runs).

    python paper/build_paper.py          # fill tables in manuscript.md, copy figures, write .docx and .pdf

1. Every table in manuscript.md sits between <!-- TABLE:name --> and <!-- /TABLE:name --> and is
   rewritten here from the frozen CSVs (outputs/v2/tables, outputs/tables), so no table number is typed.
2. Figures used are copied to paper/figures/.
3. manuscript.docx via pandoc (reference.docx: 11-pt body, 1.15 spacing, normal margins).
4. manuscript.pdf: pandoc standalone HTML printed by Playwright Chromium (no LaTeX on this machine, D61b).
"""
import re
import shutil
import sys
from pathlib import Path

import pandas as pd

PAPER = Path(__file__).resolve().parent
CODE = PAPER.parent
TAB = CODE / "outputs" / "v2" / "tables"
V1TAB = CODE / "outputs" / "tables"
FIG = CODE / "outputs" / "v2" / "figures"
CAPSTONE = CODE.parent
MS = PAPER / "manuscript.md"
FIGS = ["f30_regime_timelines.png", "f33_cumulative_balanced.png", "f34_ce_diff_s2_s1.png",
        "dashboard_today.png", "dashboard_strategies.png"]
REG = {"US": "US", "EU": "Europe", "IN": "India"}
PROFILES = ["Conservative", "Balanced", "Growth", "Aggressive"]
SHORT = {"S0 Buy-and-hold SAA": "S0 Buy-and-hold", "S1 Human rules": "S1 Human"}
STRATS = ["S0 Buy-and-hold SAA", "S1 Human rules", "S2 AI", "S3 Man + Machine"]


def m(x, d=2):
    """Number with a real minus sign."""
    return f"{x:.{d}f}".replace("-", "−")


def s(x, d=2):
    return ("+" if x >= 0 else "−") + f"{abs(x):.{d}f}"


def ci(lo, hi, d=3):
    return f"{s(lo, d)} to {s(hi, d)}"


def md(df, caption, note):
    cols = list(df.columns)
    align = ["---:" if str(df[c].iloc[0])[:1] in "+−-0123456789" else "---" for c in cols]
    align[0] = "---"
    width = [min(60, max(len(str(c)), *(len(str(v)) for v in df[c]))) for c in cols]
    align = [a[:-1] + "-" * w + a[-1] if a.endswith(":") else a + "-" * w for a, w in zip(align, width)]
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join(align) + "|"]
    lines += ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    out = "\n".join(lines) + f"\n\nTable: {caption}\n\n*Note.* {note}"
    return out.replace("σ*", "σ\\*")


# ------------------------------------------------------------------ body tables
def t_data():
    rows = [
        ["Equity", "MSCI USA net TR", "MSCI Europe net TR", "MSCI India net TR", "MSCI; from 2001-01"],
        ["Short govt bond", "VFISX", "2y Bund, yield-built TR", "home cash rate (cash-like)", "Yahoo; Deutsche Bundesbank"],
        ["Medium govt bond", "VFITX", "5y Bund, yield-built TR", "none", "Yahoo; Deutsche Bundesbank"],
        ["Long govt bond", "VUSTX", "10y Bund, yield-built TR", "Nifty 10y G-Sec TRI (yield proxy before 2011-02)", "Yahoo; Deutsche Bundesbank; NSE Indices; IMF IFS"],
        ["Commodities", "PCRIX", "PCRIX in EUR", "PCRIX in INR", "Yahoo; Fed H.10 FX"],
        ["Gold", "GLD", "GLD in EUR", "GLD in INR", "Yahoo; Fed H.10 FX"],
        ["Alternatives", "25% MERFX, 25% ARBFX, 50% CVSIX", "same, in EUR", "same, in INR", "Yahoo; Fed H.10 FX"],
        ["Cash", "13-week T-bill yield", "3-month German interbank", "3-month rate, call money where missing", "Yahoo; FRED (OECD)"],
        ["Macro (growth, inflation)", "CFNAI, Fed surveys, payrolls, GDP, CPI, core PCE vs SPF", "EC ESI, industry confidence, HICP vs ECB SPF", "OECD CLI, IP, CPI", "ALFRED; Philadelphia Fed; European Commission; ECB; Eurostat; OECD; IMF IFS"],
    ]
    cov = pd.read_csv(TAB / "t30d_regional_coverage.csv")
    first = {r: cov[(cov.iloc[:, 0] == r) & (cov.iloc[:, 1] == "ALL")]["first month"].iloc[0] for r in REG}
    rows.append(["First month with every held asset", first["US"], first["EU"], first["IN"], "t30d"])
    df = pd.DataFrame(rows, columns=["Bucket", "US (USD)", "Europe (EUR)", "India (INR)", "Source"])
    return md(df, "Table 1. Assets, series and sources by home investor.",
              "Monthly home-currency returns; global sleeves converted unhedged. Backtest holding months Jan 2006 to Nov 2026 (251 decision dates); data quality grades in t30 (repository).")


def t_ips():
    P = {"Conservative": (7, "10–40%", 10, 10, 10, -12), "Balanced": (10, "30–60%", 15, 5, 6, -22),
         "Growth": (13, "50–80%", 15, 5, 4, -32), "Aggressive": (16, "65–85%", 20, 0, 2, -42)}
    df = pd.DataFrame([[p, f"{v[0]}%", v[1], f"±{v[2]} pp", f"{v[3]}%", v[4], f"{m(v[5], 0)}%"] for p, v in P.items()],
                      columns=["Profile", "Risk target σ*", "Equity range", "Tactical band", "Cash", "Risk aversion γ", "Max drawdown limit"])
    return md(df, "Table 2. Investment-policy profiles (decision D39), identical in every region.",
              "Commodities, gold and alternatives: SAA 5% each, tactical range 0–10% each. Annual SAA review each December.")


def t_h1():
    t = pd.read_csv(TAB / "t34_h1_classification.csv")
    e = pd.read_csv(TAB / "t34e_h1_bootstrap.csv")
    rows = []
    for r in REG:
        q = t[(t.region == r) & (t.target == "next-month turbulence")].set_index("forecast")
        x = e[(e.region == r) & (e.comparison == "Brier GMM - Brier Human")].iloc[0]
        v = "AI worse" if x["90% CI low"] > 0 else "AI better" if x["90% CI high"] < 0 else "AI no better"
        rows.append([REG[r], int(x["months"]), m(q.loc["AI: GMM P_turb", "event rate"], 3),
                     m(q.loc["Human: phase hit rate", "Brier"], 3), m(q.loc["AI: GMM P_turb", "Brier"], 3),
                     m(q.loc["AI: Markov switching (filtered)", "Brier"], 3), m(q.loc["Twin: VIX > 25 hit rate (v1)", "Brier"], 3),
                     s(x["diff"], 3), ci(x["90% CI low"], x["90% CI high"]), v])
    df = pd.DataFrame(rows, columns=["Region", "Months (common)", "Event rate", "Brier human", "Brier GMM", "Brier Markov",
                                     "Brier VIX > 25", "GMM − human", "90% CI", "Verdict"])
    return md(df, "Table 3. H1: next-month turbulence forecasts (Brier score, lower is better).",
              "Brier scores from t34 (all months each forecast exists); GMM − human difference and its 90% stationary block-bootstrap CI (2,000 resamples, mean block 12) from t34e on months where all forecasts exist.")


def t_perf():
    t = pd.read_csv(TAB / "t35_headline.csv")
    t = t[t.profile == "Balanced"]
    rows = []
    for r in REG:
        for st in STRATS + [f"Benchmark: {b}" for b in ["60/40", "Diversified 60/20", "Permanent", "1/N", "Risk parity"]]:
            x = t[(t.region == r) & (t.strategy == st)].iloc[0]
            rows.append([REG[r], SHORT.get(st, st.replace("Benchmark: ", "")), m(x["Sharpe"]), m(x["CAGR %"], 1), m(x["Vol %"], 1),
                         m(x["Max DD %"], 1), m(x["CE at profile gamma %"]), m(x["Turnover /yr"])])
    df = pd.DataFrame(rows, columns=["Region", "Strategy", "Sharpe", "CAGR %", "Vol %", "Max DD %", "CE % (γ = 6)", "Turnover /yr"])
    return md(df, "Table 4. Balanced profile, holding months Jan 2006 to Nov 2026, home currency, net of 10 bp costs.",
              "From t35. CE = certainty-equivalent excess return at γ = 6. Other profiles in Annex A.")


def t_diff():
    t = pd.read_csv(TAB / "t36_bootstrap_differences.csv")
    rows = []
    for r in REG:
        for c in ["S2 - S1", "S3 - S1", "S1 - S0", "S2 - S0"]:
            x = t[(t.region == r) & (t.profile == "Balanced") & (t.comparison == c)].iloc[0]
            rows.append([REG[r], c.replace(" - ", " − "), s(x["Sharpe diff"], 3), ci(x["Sharpe 90% CI low"], x["Sharpe 90% CI high"]),
                         s(x["CE diff (bp/yr)"], 0), ci(x["CE 90% CI low"], x["CE 90% CI high"], 0)])
    df = pd.DataFrame(rows, columns=["Region", "Comparison", "Sharpe diff", "Sharpe 90% CI", "CE diff (bp/yr)", "CE 90% CI (bp/yr)"])
    return md(df, "Table 5. H2 and H3, Balanced profile: differences with 90% block-bootstrap CIs.",
              "From t36: stationary block bootstrap of paired monthly excess returns, mean block 12 months, 2,000 resamples. An interval that excludes zero is a statistically clear difference at the pre-registered 90% level.")


# ------------------------------------------------------------------ annexes
def t_annexA():
    out = []
    t = pd.read_csv(TAB / "t35_headline.csv")
    rows = []
    for r in REG:
        for p in PROFILES:
            q = t[(t.region == r) & (t.profile == p)].set_index("strategy")
            rows.append([REG[r], p] + [f"{m(q.loc[st, 'Sharpe'])} / {m(q.loc[st, 'Max DD %'], 1)} / {m(q.loc[st, 'CE at profile gamma %'])}" for st in STRATS])
    out.append(md(pd.DataFrame(rows, columns=["Region", "Profile", "S0", "S1", "S2", "S3"]),
                  "Table A1. All profiles: Sharpe / max drawdown % / CE % at the profile's γ (t35).", "Net of 10 bp; holding months Jan 2006 to Nov 2026."))
    d = pd.read_csv(TAB / "t36_bootstrap_differences.csv")
    rows = []
    for r in REG:
        for p in PROFILES:
            q = d[(d.region == r) & (d.profile == p)].set_index("comparison")
            rows.append([REG[r], p] + [f"{s(q.loc[c, 'Sharpe diff'], 3)} [{ci(q.loc[c, 'Sharpe 90% CI low'], q.loc[c, 'Sharpe 90% CI high'])}]"
                                       for c in ["S2 - S1", "S3 - S1", "S1 - S0", "S2 - S0"]])
    out.append(md(pd.DataFrame(rows, columns=["Region", "Profile", "S2 − S1", "S3 − S1", "S1 − S0", "S2 − S0"]),
                  "Table A2. All profiles: Sharpe differences with 90% CIs (t36).", "CE differences for every row are in t36 and Figure 3."))
    g = pd.read_csv(TAB / "t41_toggles.csv")
    g = g[g.profile == "Balanced"]
    rows = [[x["toggle"], REG[x["region"]], x["strategy"], m(x["Sharpe"]), m(x["Max DD %"], 1), m(x["CE at profile gamma %"])] for _, x in g.iterrows()]
    out.append(md(pd.DataFrame(rows, columns=["Real-asset option", "Region", "Strategy", "Sharpe", "Max DD %", "CE %"]),
                  "Table A3. Real-asset toggles, Balanced profile (t41).", "Main specification (a) is 5% commodities and 5% gold (Table 4)."))
    c = pd.read_csv(TAB / "t50b_ci_level_counts.csv")
    out.append(md(c.rename(columns={"hypothesis": "Hypothesis", "region": "Region", "rows": "Rows", **{f"excl. zero at {k}": f"Excl. zero at {k}" for k in ("90%", "95%", "99%")}}).assign(Region=lambda x: x.Region.map(REG)),
                  "Table A4. Intervals that exclude zero at 90%, 95% and 99% (t50; added after the results, D58).",
                  "Same 2,000 bootstrap draws as t34e and t36; rows = Sharpe and CE comparisons per profile (H1: one Brier row). The 90% level is the pre-registered primary test."))
    return "\n\n".join(out)


def t_annexB():
    t = pd.read_csv(V1TAB / "t15a_headline.csv")
    k = t.columns[:2].tolist()
    rows = [[x[k[0]], x[k[1]], m(x["Sharpe"]), m(x["CAGR %"], 1), m(x["Vol %"], 1), m(x["Max DD %"], 1), m(x["CE at profile gamma %"])]
            for _, x in t.iterrows()]
    return md(pd.DataFrame(rows, columns=["Profile", "Strategy", "Sharpe", "CAGR %", "Vol %", "Max DD %", "CE %"]),
              "Table B1. v1 global design (frozen at d727a9e): one USD investor, nine global asset classes, volatility targeting with ML forecasts.",
              "From outputs/tables/t15a. Same holding window, 10 bp costs.")


def t_annexC():
    rows = []
    for line in (CAPSTONE / "DECISIONS.md").read_text().splitlines():
        mm = re.match(r"\| (D(\d+)) \| [\d-]+ \| (.*?) \| (.*) \|$", line)
        if not mm or int(mm.group(2)) < 27:
            continue
        txt = mm.group(3)
        b = re.search(r"\*\*(.+?)\*\*", txt)
        head = b.group(1) if b else txt
        head = re.sub(r"\((provisional[^)]*)\)\s*", "", head).strip(" .:")
        rest = re.sub(r"\*\*.*?\*\*", "", txt).strip(" .:")
        head = rest if (not head or rest.startswith(head)) else f"{head}: {rest}" if rest else head
        words = head.replace("|", "/").replace("**", "").split()
        rows.append([mm.group(1), " ".join(words[:22]) + (" …" if len(words) > 22 else "")])
    return md(pd.DataFrame(rows, columns=["Decision", "Summary"]), "Table C1. Decision log, D27 onward (one line each).",
              "Full text in DECISIONS.md (project folder). Earlier provisional decisions were confirmed by the author (D35, D51, D57); D60 and D61 are provisional.")


TABLES = {"data": t_data, "ips": t_ips, "h1": t_h1, "perf": t_perf, "diff": t_diff,
          "annexA": t_annexA, "annexB": t_annexB, "annexC": t_annexC}


def fill():
    text = MS.read_text()
    for name, fn in TABLES.items():
        pat = re.compile(rf"<!-- TABLE:{name} -->.*?(<!-- /TABLE:{name} -->|(?=\n#|\n!\[|\Z))", re.S)
        new = f"<!-- TABLE:{name} -->\n\n{fn()}\n\n<!-- /TABLE:{name} -->"
        text, k = pat.subn(lambda _: new, text, count=1)
        assert k == 1, name
    MS.write_text(text)


def figures():
    (PAPER / "figures").mkdir(exist_ok=True)
    for f in FIGS:
        shutil.copy2(FIG / f, PAPER / "figures" / f)


def reference_docx(path):
    from docx import Document
    from docx.shared import Pt, Cm
    import pypandoc
    pypandoc.convert_text("x", "docx", format="md", outputfile=str(path))   # pandoc's default styles
    d = Document(str(path))
    for st in d.styles:
        try:
            if st.font is not None and st.name in ("Normal", "Body Text", "First Paragraph", "Compact"):
                st.font.size = Pt(11)
                st.paragraph_format.line_spacing = 1.15
        except AttributeError:
            pass
    for st in ("Table", "Compact"):
        try:
            d.styles[st].font.size = Pt(9)
        except KeyError:
            pass
    for sec in d.sections:
        sec.top_margin = sec.bottom_margin = Cm(2.54)
        sec.left_margin = sec.right_margin = Cm(2.54)
    d.save(str(path))


CSS = """
body { font-family: Georgia, 'Times New Roman', serif; font-size: 11pt; line-height: 1.45; max-width: 17cm; margin: 0 auto; color: #111; }
h1.title { font-size: 19pt; line-height: 1.25; margin-bottom: 4pt; } p.author, p.date { margin: 2pt 0; font-size: 11pt; }
h2 { font-size: 13.5pt; margin-top: 18pt; break-after: avoid; } h2[id^="annex-a"] { break-before: page; } h3 { break-after: avoid; } h3 { font-size: 11.5pt; margin-top: 12pt; }
table { border-collapse: collapse; font-family: Arial, sans-serif; font-size: 7.6pt; margin: 8pt 0 2pt; width: 100%; page-break-inside: auto; }
th, td { border-bottom: 0.5pt solid #bbb; padding: 2.5pt 4pt; vertical-align: top; } th { border-bottom: 1pt solid #333; text-align: left; }
tr { page-break-inside: avoid; } table { break-inside: avoid; } thead { display: table-header-group; } caption { caption-side: top; text-align: left; font-weight: bold; font-family: Arial, sans-serif; font-size: 9pt; margin-bottom: 3pt; }
figure { margin: 10pt 0; page-break-inside: avoid; } figcaption { font-size: 9pt; font-style: italic; } img { max-width: 100%; }
p > em:first-child { font-size: 9pt; } code { font-size: 9pt; }
"""


def build():
    import pypandoc
    ref = PAPER / "reference.docx"
    reference_docx(ref)
    pypandoc.convert_file(str(MS), "docx", outputfile=str(PAPER / "manuscript.docx"),
                          extra_args=[f"--reference-doc={ref}", f"--resource-path={PAPER}"])
    css = PAPER / "paper.css"
    css.write_text(CSS)
    html = PAPER / "manuscript.html"
    pypandoc.convert_file(str(MS), "html5", outputfile=str(html),
                          extra_args=["--standalone", "--embed-resources", f"--css={css}", f"--resource-path={PAPER}",
                                      "--metadata", "lang=en"])
    try:
        import playwright  # noqa: F401
        pdf(html)
    except ImportError:   # Playwright lives in the system python3 on this machine, not in .venv
        import subprocess
        subprocess.run(["python3", __file__, "--pdf-only"], check=True)
    for f in (html, css, ref):
        f.unlink()
    print("built paper/manuscript.docx and paper/manuscript.pdf")


def pdf(html=PAPER / "manuscript.html"):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(html.resolve().as_uri())
        pg.pdf(path=str(PAPER / "manuscript.pdf"), format="A4", print_background=True,
               margin={"top": "2.2cm", "bottom": "2.2cm", "left": "2cm", "right": "2cm"},
               display_header_footer=True, header_template="<span></span>",
               footer_template='<div style="font-size:8px;width:100%;text-align:center;color:#666"><span class="pageNumber"></span></div>')
        b.close()


if __name__ == "__main__":
    if "--pdf-only" in sys.argv:
        pdf()
        sys.exit()
    fill()
    figures()
    if "--tables-only" not in sys.argv:
        build()
