"""Checks on paper/manuscript.md (CP4). Run after build_paper.py:   python paper/check_paper.py

(a) word counts: abstract and each body section (1 Introduction to 5 Use of generative AI), excluding
    headings, tables, table notes, figure lines and HTML comments (decision D61a);
(b) every number in the title, abstract and body text matches a frozen value (paper_numbers_v2.json or a
    frozen CSV in outputs/v2/tables, outputs/tables) at the precision shown, or is on the allow-list below;
    tables are generated from the frozen CSVs by build_paper.py and are not re-checked here;
(c) every reference-list entry is a ✅ entry of REFERENCES.md (first author + year) and is cited in the text,
    and every in-text citation year has a reference entry;
(d) no banned citation appears anywhere;
(e) 95% and 99% appear only where t50 is discussed (paragraph mentions t50) or in Table A4;
(f) prints the allow-list.
Exit code 1 if any check fails.
"""
import glob
import json
import re
import sys
from pathlib import Path

import pandas as pd

PAPER = Path(__file__).resolve().parent
CODE = PAPER.parent
CAPSTONE = CODE.parent
MS = (PAPER / "manuscript.md").read_text()

# ------------------------------------------------------------------ allow-list: number -> reason
ALLOW = {
    # design parameters fixed in DECISIONS (not results)
    "10 bp": "transaction cost per unit of turnover (D32/D44)",
    "50 bp": "cost sensitivity level reported in t35b",
    "2,000": "bootstrap resamples (D44)", "12 months": "mean bootstrap block (D44)", "90%": "pre-registered CI level (D44)",
    "95%": "t50 CI level (D58)", "99%": "t50 CI level (D58)",
    "20 datasets": "placebo datasets per region (D50)", "36 months": "gate inner window (D41/D48)", "2%": "gate threshold (D41)",
    "0.5": "shrinkage target / P_turb cap threshold (D41)", "2p − 1": "score map (D41)", "0.65": "inflation-overlay threshold (D41)",
    "1.1": "risk-check multiple of σ* (D41)", "10-month": "trend filter (Faber 2007; D41)", "21-day": "rolling window (D28/D41)",
    "20%": "turbulence / stress quantile (D41/D43)", "top 20%": "stress quantile (D41)", "bottom 20%": "event quantile (D43)",
    "15%": "outlier audit threshold (D17)", "three days": "forward-fill limit (D48)", "5%": "SAA weight per real-asset sleeve / ADF level (D39/D43 t43)",
    "25%": "alternatives / Permanent Portfolio weights (D38/D44)", "50%": "alternatives sleeve weight (D38)",
    "60/40": "benchmark name", "60/20": "benchmark name", "1/N": "benchmark name", "1-pp": "SAA equity step (D40)",
    "10%": "toggle weights (D42)", "0%": "toggle weights (D42)",
    "206": "ADF count from t43 (stationary at 5%)", "226": "ADF series count from t43", "469": "Deflated Sharpe trial count (t39)",
    "251": "decision dates Dec 2005-Oct 2026 (t35 window)",
    "15 minutes": "v2 run time (code/README)", "10 minutes": "look-ahead test run time (CHECKPOINTS)", "5 to 13 minutes": "v1 run time (CHECKPOINTS)",
    "1.5 months": "EU GMM mean turbulent spell (t31a)", "3.05 months": "US GMM mean turbulent spell (t31a)",
    "20 decision dates": "EU P_turb missing before the D52 fix (D52)", "18 months": "India stale macro months (t48)",
    "seven to eleven times": "S1/S0 Balanced turnover 2.34/0.22, 1.44/0.20, 3.31/0.29 (t35), in words",
    "ten percentage points": "S0 to S1 Balanced max-drawdown cut 9.3, 11.7, 9.7 pp (t35), in words",
    "most years": "HAR vol gate on in 71-100% of years 2006-2026 (t34d), in words",
    "823c828": "commit", "d727a9e": "commit", "a894a95": "commit", "3d71438": "commit", "2a87703": "commit", "6c9f4c2": "commit",
}
YEARS = range(1880, 2027)
SMALL_OK = {str(i) for i in range(0, 13)}          # counts and ordinals written as digits (sections, H1-H3, S0-S3 are letters+digit)


def known_values():
    vals = [e["value"] for e in json.loads((CODE / "outputs" / "v2" / "paper_numbers_v2.json").read_text())
            if isinstance(e.get("value"), (int, float))]
    for f in glob.glob(str(CODE / "outputs" / "v2" / "tables" / "*.csv")) + glob.glob(str(CODE / "outputs" / "tables" / "*.csv")):
        df = pd.read_csv(f)
        for c in df.columns:
            vals += pd.to_numeric(df[c], errors="coerce").dropna().tolist()
    S = set()
    for x in vals:
        for k in (1, 100):
            for d in range(0, 4):
                S.add((d, round(abs(x) * k, d)))
    return S


def sections(text):
    """{heading: body} for '## ' sections."""
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    return {parts[i].strip(): parts[i + 1] for i in range(1, len(parts), 2)}


def prose(block):
    out = []
    for line in block.split("\n"):
        t = line.strip()
        if (not t or t.startswith(("|", "#", "Table:", "*Note.*", "<!--", "![")) or t.startswith("```")):
            continue
        out.append(t)
    return "\n".join(out)


def paragraphs(block):
    return [p for p in prose_keep_paras(block)]


def prose_keep_paras(block):
    paras, cur = [], []
    for line in block.split("\n"):
        t = line.strip()
        if not t:
            if cur:
                paras.append(" ".join(cur)); cur = []
            continue
        if t.startswith(("|", "#", "Table:", "*Note.*", "<!--", "![")):
            continue
        cur.append(t)
    if cur:
        paras.append(" ".join(cur))
    return paras


fails = []
S = sections(MS)
body_keys = [k for k in S if re.match(r"[1-5]\. ", k)]
abstract = prose(S["Abstract"])
body = {k: prose(S[k]) for k in body_keys}
title = re.search(r"^title:\s*\"?(.+?)\"?$", MS, re.M).group(1)

# ------------------------------------------------------------------ (a) word counts
print("(a) word counts")
wc_abs = len(abstract.split())
print(f"  Abstract: {wc_abs}  (limit 250)")
tot = 0
for k in body_keys:
    n = len(body[k].split()); tot += n
    print(f"  {k}: {n}")
print(f"  Body total: {tot}  (target 2,600-2,900)")
if wc_abs > 250:
    fails.append(f"abstract {wc_abs} words")
if not 2600 <= tot <= 2900:
    fails.append(f"body {tot} words")

# ------------------------------------------------------------------ (b) numbers
print("(b) numbers")
KV = known_values()
text = "\n".join([title, abstract] + [body[k] for k in body_keys])
for a in sorted(ALLOW, key=len, reverse=True):          # allow-listed phrases first
    text = text.replace(a, " ")
text = re.sub(r"\(\d{4}\)|, \d{4}[);]|\b(19|20)\d{2}\b", " ", text)   # years
NUM = re.compile(r"(?<![\w.·/])[+−-]?\d[\d,]*(?:\.\d+)?(?![\w/])")
unmatched, n_checked = [], 0
for mt in NUM.finditer(text):
    tok = mt.group(0)
    raw = tok.lstrip("+−-").replace(",", "")
    if raw in SMALL_OK:
        continue
    n_checked += 1
    d = len(raw.split(".")[1]) if "." in raw else 0
    if (d, round(float(raw), d)) not in KV:
        unmatched.append(tok + "  …" + text[max(0, mt.start() - 40):mt.end() + 15].replace("\n", " ") + "…")
print(f"  checked {n_checked} numbers; unmatched {len(unmatched)}")
for u in unmatched:
    print("   ", u)
if unmatched:
    fails.append(f"{len(unmatched)} unmatched numbers")

# ------------------------------------------------------------------ (c) citations
print("(c) citations")
refs_md = (CAPSTONE / "REFERENCES.md").read_text()
ok_rows = [l for l in refs_md.splitlines() if l.startswith("| ") and "✅" in l]
ref_list = [p.strip() for p in S["References"].split("\n\n") if re.match(r"^[A-Z][^*]*\(\d{4}\)", p.strip())]
cite_text = abstract + "\n" + "\n".join(body.values())
ref_keys = []
for r in ref_list:
    sur = re.match(r"^([^,]+),", r).group(1).strip()
    yr = re.search(r"\((\d{4})\)", r).group(1)
    ref_keys.append((sur, yr))
    if not any(sur in l and f"({yr})" in l for l in ok_rows):
        fails.append(f"reference not ✅ in REFERENCES.md: {sur} {yr}")
        print(f"  NOT ✅: {sur} ({yr})")
    if not re.search(re.escape(sur) + r"[^()]{0,80}?\(?" + yr, cite_text):
        fails.append(f"reference never cited: {sur} {yr}")
        print(f"  not cited in text: {sur} ({yr})")
for mt in re.finditer(r"\((\d{4})\)|, (\d{4})[);]", cite_text):
    yr = mt.group(1) or mt.group(2)
    before = cite_text[max(0, mt.start() - 90):mt.start()]
    if not any(s in before and y == yr for s, y in ref_keys):
        fails.append(f"in-text citation without reference: …{before[-40:]}{yr}")
        print(f"  citation without reference: …{before[-40:]}{yr}")
print(f"  {len(ref_list)} references, all ✅ and cited" if not any("reference" in f or "citation" in f for f in fails) else "  see above")

# ------------------------------------------------------------------ (d) banned citations
print("(d) banned citations")
BANNED = [r"Tobin", r"Walsh", r"Gigio", r"Gargano", r"Giacco", r"Mehra", r"Bao\b", r"Sheikh", r"Rapach",
          r"Huang, Singh", r"Ilmanen", r"Bridgewater", r"Greetham", r"Fidelity"]
hits = [b for b in BANNED if re.search(b, MS)]
if re.search(r"Hurst[^\n]*\d+\(\d+\)", MS):
    hits.append("Hurst with volume/pages")
print("  none" if not hits else f"  FOUND: {hits}")
if hits:
    fails.append(f"banned citations {hits}")

# ------------------------------------------------------------------ (e) CI level labels
print("(e) CI level labels")
bad = []
for k in ["Abstract"] + body_keys:
    for p in prose_keep_paras(S[k]):
        if re.search(r"\b9[59]%", p) and "t50" not in p:
            bad.append(p[:90])
for k in S:
    if k.startswith("Annex"):
        for line in S[k].split("\n"):
            if re.search(r"\b9[59]%", line) and not ("t50" in line or "Excl. zero" in line or line.startswith("| H")):
                bad.append(line[:90])
print("  95%/99% only with t50" if not bad else f"  outside t50: {bad}")
if bad:
    fails.append("95/99% outside t50")

# ------------------------------------------------------------------ headline and style
HL = "transparent human framework used for protection beat AI regime models used for return"
n_hl = MS.lower().count(HL.lower())
print(f"headline sentence occurrences: {n_hl} (allowed: title, abstract last sentence, intro contribution, conclusion first)")
if n_hl > 4:
    fails.append("headline overused")
style = []
for w in ["delve", "crucial", "pivotal", "landscape", "not just", "—", "?"]:
    for k in ["Abstract"] + body_keys:
        if w in (abstract if k == "Abstract" else body[k]).lower():
            style.append(f"{w!r} in {k}")
for k in ["Abstract"] + body_keys:
    if re.search(r"\brobust\b", (abstract if k == "Abstract" else body[k]).lower()):
        style.append(f"'robust' in {k}")
print("style: clean" if not style else f"style: {style}")
if style:
    fails.append("style words")

# ------------------------------------------------------------------ (f) allow-list
print("(f) allow-list (numbers not matched to a frozen value, with the reason)")
for a, why in ALLOW.items():
    print(f"  {a:>24}  {why}")
print(f"  {'years 1880-2026':>24}  dates and citation years")
print(f"  {'0-12':>24}  small counts and ordinals written as digits")

print("RESULT:", "PASS" if not fails else "FAIL: " + "; ".join(fails))
sys.exit(1 if fails else 0)
