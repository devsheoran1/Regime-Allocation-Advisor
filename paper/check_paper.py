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

On another draft:   python paper/check_paper.py path/to/draft.md
runs (a), (b), (c), (d), (e) on that markdown file and prints a report; the file is only read. Body = every
'#' or '##' section except the abstract, references and annexes; the word range is the course's 2,000-3,000.
"""
import glob
import json
import re
import sys
from pathlib import Path

import pandas as pd

PAPER = Path(__file__).resolve().parent
CODE = PAPER.parent
OWN = len(sys.argv) > 1                      # a draft other than the default manuscript
MS = (Path(sys.argv[1]) if OWN else PAPER / "manuscript.md").read_text()
LOW, HIGH = (2000, 3000) if OWN else (2600, 2900)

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
    for f in (glob.glob(str(CODE / "outputs" / "v2" / "tables" / "*.csv")) + glob.glob(str(CODE / "outputs" / "tables" / "*.csv"))
              + glob.glob(str(CODE / "outputs" / "v3" / "tables" / "*.csv"))):   # v3 frozen tables accepted too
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


def own_sections(text):
    """{heading: body} for '#' and '##' headings of any draft; text before the first heading is kept."""
    parts = re.split(r"^#{1,2} +(.+)$", re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S), flags=re.M)
    out = {"(before the first heading)": parts[0]}
    for i in range(1, len(parts), 2):
        out[parts[i].strip()] = out.get(parts[i].strip(), "") + parts[i + 1]
    return out


fails = []
S = own_sections(MS) if OWN else sections(MS)
abs_key = next((k for k in S if "abstract" in k.lower()), None)
ref_key = next((k for k in S if re.search(r"references|bibliography", k, re.I)), None)
body_keys = ([k for k in S if not re.search(r"abstract|references|bibliography|annex|appendix", k, re.I) and prose(S[k])]
             if OWN else [k for k in S if re.match(r"[1-5]\. ", k)])
abstract = prose(S[abs_key]) if abs_key else ""
body = {k: prose(S[k]) for k in body_keys}
found = re.search(r"^title:\s*\"?(.+?)\"?$", MS, re.M)
title = found.group(1) if found else ""

# ------------------------------------------------------------------ (a) word counts
print("(a) word counts")
wc_abs = len(abstract.split())
print(f"  Abstract: {wc_abs}  (limit 250)")
tot = 0
for k in body_keys:
    n = len(body[k].split()); tot += n
    print(f"  {k}: {n}")
print(f"  Body total: {tot}  (target {LOW:,}-{HIGH:,})")
if wc_abs > 250:
    fails.append(f"abstract {wc_abs} words")
if OWN and not abs_key:
    print("  no 'Abstract' heading found")
if not LOW <= tot <= HIGH:
    fails.append(f"body {tot} words")

# ------------------------------------------------------------------ (b) numbers
print("(b) numbers")
KV = known_values()
text = "\n".join([title, abstract] + [body[k] for k in body_keys])
for a in sorted(ALLOW, key=len, reverse=True):          # allow-listed phrases first
    # whole matches only: "0.5" must not swallow the start of "0.57" and leave it unchecked
    text = re.sub(rf"(?<![\d.,]){re.escape(a)}(?!\d|[.,]\d)", " ", text)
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
refs_md = (CODE / "research" / "REFERENCES.md").read_text()
ok_rows = [l for l in refs_md.splitlines() if l.startswith("| ") and "✅" in l]
if not ref_key:
    fails.append("no References heading")
    print("  no 'References' heading found")
ref_list = [re.sub(r"^(?:[-*]|\d+\.)\s+", "", p.strip()) for p in re.split(r"\n\s*\n|\n(?=[-*] |\d+\. )", S.get(ref_key, ""))]
# a person is "Surname, I."; anything else is an organisation, which may have no year
PERSON = r"^([^,(*]+), (?:[A-Z]\.)"
ref_list = [p for p in ref_list if re.match(r"^[A-Z][^*]*\(\d{4}\)|^[A-Z][^*(]*\. \*", p)]
cite_text = abstract + "\n" + "\n".join(body.values())
ref_keys = []
for r in ref_list:
    person = re.match(PERSON, r)
    sur = (person.group(1) if person else re.split(r" \(\d{4}\)|\. ", r)[0]).strip()
    found = None if r.startswith(sur + ". *") else re.search(r"\((\d{4})\)", r)
    yr = found.group(1) if found else ""
    names = [sur]
    if not person and sur.endswith((" Associates", " Team")):     # "Bridgewater (2012)", "Fidelity's ..."
        names.append(sur.split()[0])
    ref_keys += [(n, yr) for n in names]
    label = f"{sur} ({yr})" if yr else sur
    if not any(sur in l and (not yr or f"({yr})" in l) for l in ok_rows):
        fails.append(f"reference not ✅ in REFERENCES.md: {label}")
        print(f"  NOT ✅: {label}")
    tail = r"[^()]{0,80}?\(?" + yr if yr else r"\b"
    if not any(re.search(re.escape(n) + tail, cite_text) for n in names):
        fails.append(f"reference never cited: {label}")
        print(f"  not cited in text: {label}")
for mt in re.finditer(r"\((\d{4})\)|, (\d{4})[);]", cite_text):
    yr = mt.group(1) or mt.group(2)
    before = cite_text[max(0, mt.start() - 90):mt.start()]
    if not any(s in before and y == yr for s, y in ref_keys):
        fails.append(f"in-text citation without reference: …{before[-40:]}{yr}")
        print(f"  citation without reference: …{before[-40:]}{yr}")
print(f"  {len(ref_list)} references, all ✅ and cited" if not any("reference" in f or "citation" in f for f in fails) else "  see above")

# ------------------------------------------------------------------ (d) banned citations
print("(d) banned citations")
BANNED = [r"Tobin", r"Walsh", r"Gigio", r"Gargano", r"Giacco", r"Mehra", r"Bao\b", r"Rapach",
          r"Huang, Singh"]
hits = [b for b in BANNED if re.search(b, MS)]
if re.search(r"Hurst[^\n]*\d+\(\d+\)", MS):
    hits.append("Hurst with volume/pages")
print("  none" if not hits else f"  FOUND: {hits}")
if hits:
    fails.append(f"banned citations {hits}")

# ------------------------------------------------------------------ (e) CI level labels
print("(e) CI level labels")
bad = []
checked_keys = ([abs_key] if abs_key else []) + body_keys
# 95%/99% intervals exist in two frozen tables: t50 (v2) and t61, the v3 framework verdicts
t50_words = r"t50|t61|verdict table|stricter|confidence[- ]level" if OWN else r"t50|t61|verdict table"
LEVEL = r"(?<![\d.])9[59]%"                      # not the tail of a value such as 1.99%
for k in checked_keys:
    for p in prose_keep_paras(S[k]):
        if re.search(LEVEL, p) and not re.search(t50_words, p, re.I):
            bad.append(p[:90])
for k in S:
    if k.startswith("Annex"):
        for line in S[k].split("\n"):
            if re.search(LEVEL, line) and not (re.search(t50_words, line, re.I) or "Excl. zero" in line or line.startswith("| H")):
                bad.append(line[:90])
print("  95%/99% only with t50 or t61" if not bad else f"  outside t50/t61: {bad}")
if bad:
    fails.append("95/99% outside t50/t61")

if OWN:                                        # the headline and style rules belong to the default manuscript
    print("RESULT:", "PASS" if not fails else "FAIL: " + "; ".join(fails))
    sys.exit(1 if fails else 0)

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
