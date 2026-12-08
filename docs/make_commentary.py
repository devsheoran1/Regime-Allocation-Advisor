"""Display-only GenAI commentary for the dashboard (Gemini), with a validator that always runs.

    python docs/make_commentary.py

Reads GEMINI_API_KEY from code/.env (never printed or logged). For each region it builds a compact
input from today.json and that region's Balanced rows of t35 (headline) and t36 (bootstrap
differences), with every number pre-formatted as a display string. The model writes two short
paragraphs; validate() checks format, numbers, banned words, significance wording and length.
One retry with the failed checks listed; after a second failure the field is dropped and the site
shows "Commentary unavailable". Everything (model id, prompt, input and its SHA-256, raw outputs,
validator results per attempt, final text) goes to docs/data/commentary.json.
No generated text ever feeds data, signals, weights or results. If the key is missing or the API
fails, commentary.json says so and the site hides the box.
"""
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
DATA = CODE / "docs" / "data"
TAB = CODE / "outputs" / "v2" / "tables"
API = "https://generativelanguage.googleapis.com/v1beta"

PROMPT = '''You are writing a short summary for an educational research dashboard that compares a human macro framework (Lumholdt's four business-cycle phases) with AI regime models for a {INVESTOR} investor in {REGION}. Readers are intelligent non-specialists.

Use ONLY the facts in DATA. Rules:
1. Every number you write must be copied exactly as it appears in DATA. Do not round, convert, add, subtract or compute anything new.
2. Describe, never advise: do not use buy, sell, should, recommend, consider, opportunity, or any instruction to the reader.
3. Do not predict: do not use will, expect, likely to, going forward, outlook, forecast.
4. Only call a difference "statistically clear" if its ci_excludes_zero is true; if false, say the difference "is within the range of chance".
5. Do not explain causes or name events, assets or data that are not in DATA.
6. Plain English. If you use a technical term (Sharpe ratio, drawdown), explain it in a few words the first time.

Return JSON with exactly two fields:
"today": max 90 words, 3 sentences: (a) what the human framework and the AI each say about the current regime, with dates; (b) how the four strategies' allocations differ today as a result; (c) one sentence on what this does not tell the reader.
"backtest": max 120 words, 4 sentences: (a) which strategy had the best risk-adjusted return (Sharpe) and its max drawdown; (b) human rules vs AI, with whether the difference is statistically clear; (c) how the strategies compare with buy-and-hold; (d) one plain takeaway about what the evidence shows, without advice.

DATA:
{DATA}
'''
REGION_TEXT = {"US": "the United States", "EU": "Europe", "IN": "India"}
REGION_NAME = {"US": "United States", "EU": "Europe", "IN": "India"}
FIELDS = ("today", "backtest")
MAX_WORDS = {"today": 90, "backtest": 120}
BANNED = ["buy", "sell", "should", "recommend", "consider", "opportunity", "will", "expect",
          "likely to", "going forward", "outlook", "forecast"]
# "Buy-and-hold" is the name of strategy S0 in DATA, not an instruction: it is exempt from "buy" (D55 i)
EXEMPT = re.compile(r"buy-and-hold", re.I)
MON = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?"
DATE_RE = re.compile(rf"\b\d{{1,2}} {MON} \d{{4}}\b|\b{MON} \d{{4}}\b|\b\d{{4}}-\d{{2}}(?:-\d{{2}})?\b")
NUM_RE = re.compile(r"(?<![A-Za-z0-9_.])[-+−]?\d[\d,]*(?:\.\d+)?%?")
SIG_RE = re.compile(r"statistically clear|\bsignificant(?:ly)?\b", re.I)
CHECKS = ("format", "numbers", "banned", "significance", "length")


# ------------------------------------------------------------------ validator
def _norm(tok):
    return tok.replace("−", "-").replace("%", "").replace("+", "").replace(",", "").strip()


def _strings(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v)
    elif isinstance(o, str):
        yield o


def _sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(\"'“])", text.strip()) if s]


def _refers(sentence, diff):
    """Does a sentence refer to this difference: its value or a CI bound, or both sides' names?"""
    toks = {_norm(t) for t in NUM_RE.findall(sentence)}
    if toks & {_norm(diff["value"]), _norm(diff["ci_low"]), _norm(diff["ci_high"])}:
        return True
    return all(any(re.search(rf"(?<![\w-]){re.escape(k)}(?![\w-])", sentence, re.I) for k in side) for side in diff["keywords"])


def validate(text_json, data_json):
    """Run the five checks. text_json: the model's raw output (str). data_json: the DATA dict (or str).
    Returns {check: {"passed", "detail"}, "fields": {field: passed all checks}, "passed": bool}."""
    data = json.loads(data_json) if isinstance(data_json, str) else data_json
    res = {c: {"passed": True, "detail": ""} for c in CHECKS}
    bad_fields = set()

    def fail(check, field, detail):
        res[check]["passed"] = False
        res[check]["detail"] = (res[check]["detail"] + "; " if res[check]["detail"] else "") + f"{field}: {detail}"
        bad_fields.add(field)

    # (a) format
    try:
        out = json.loads(text_json)
    except (json.JSONDecodeError, TypeError) as e:
        out = None
        fail("format", "output", f"not JSON ({e.__class__.__name__})")
    if out is not None and (not isinstance(out, dict) or set(out) != set(FIELDS)):
        fail("format", "output", f"fields {sorted(out) if isinstance(out, dict) else type(out).__name__}, need exactly today, backtest")
        out = None
    if out is None:
        for c in CHECKS[1:]:
            res[c] = {"passed": False, "detail": "not checked: format failed"}
        res["fields"] = {f: False for f in FIELDS}
        res["passed"] = False
        return res
    for f in FIELDS:
        if not isinstance(out[f], str) or not out[f].strip():
            fail("format", f, "empty or not a string")

    allowed_dates, allowed_nums = set(), set()
    for s in _strings(data):
        if DATE_RE.fullmatch(s.strip()):
            allowed_dates.add(s.strip())
        allowed_dates.update(DATE_RE.findall(s))
        allowed_nums.add(_norm(s))
        allowed_nums.update(_norm(t) for t in NUM_RE.findall(DATE_RE.sub(" ", s)))
    diffs = data.get("differences", [])
    any_true = any(d["ci_excludes_zero"] is True for d in diffs)

    for f in FIELDS:
        text = out[f] if isinstance(out[f], str) else ""
        # (b) numbers and dates
        unmatched = [d for d in DATE_RE.findall(text) if d not in allowed_dates]
        unmatched += [t for t in NUM_RE.findall(DATE_RE.sub(" ", text)) if _norm(t) not in allowed_nums]
        if unmatched:
            fail("numbers", f, "unmatched " + ", ".join(repr(u) for u in unmatched))
        # (c) banned words
        clean = EXEMPT.sub(" ", text)
        hits = [w for w in BANNED if re.search(rf"\b{re.escape(w)}\b", clean, re.I)]
        if hits:
            fail("banned", f, "found " + ", ".join(hits))
        # (d) significance wording
        for s in _sentences(text):
            if SIG_RE.search(s):
                if not any_true:
                    fail("significance", f, f"significance wording but every ci_excludes_zero is false: {s[:80]!r}")
                elif not any(d["ci_excludes_zero"] is True and _refers(s, d) for d in diffs):
                    fail("significance", f, f"significance wording not tied to a difference whose CI excludes zero: {s[:80]!r}")
        # (e) length
        nw = len(text.split())
        if nw > MAX_WORDS[f]:
            fail("length", f, f"{nw} words > {MAX_WORDS[f]}")
    res["fields"] = {f: f not in bad_fields for f in FIELDS}
    res["passed"] = all(res[c]["passed"] for c in CHECKS)
    return res


# ------------------------------------------------------------------ input
def _pct(x, d=1):
    return f"{x:.{d}f}%"


def _sg(x, d=3):
    return f"{x:+.{d}f}"


def build_input(region):
    import pandas as pd
    today = json.loads((DATA / "today.json").read_text())
    meta = json.loads((DATA / "meta.json").read_text())
    t35 = pd.read_csv(TAB / "t35_headline.csv")
    t36 = pd.read_csv(TAB / "t36_bootstrap_differences.csv")
    T = today["regions"][region]
    W = T["weights"]["Balanced"]
    names = {"S0": "Buy-and-hold", "S1": "Human rules", "S2": "AI", "S3": "Man + machine (50/50 blend of S1 and S2)"}
    full = {"S0": "S0 Buy-and-hold SAA", "S1": "S1 Human rules", "S2": "S2 AI", "S3": "S3 Man + Machine"}
    rows = []
    for k in ["S0", "S1", "S2", "S3"]:
        w = W[k]
        r = t35[(t35.region == region) & (t35.profile == "Balanced") & (t35.strategy == full[k])].iloc[0]
        rows.append({
            "code": k, "name": names[k],
            "equity_weight_today": f"{round(100 * w.get('EQ', 0))}%",
            "bond_weight_today": f"{round(100 * sum(v for a, v in w.items() if a.startswith('BD_')))}%",
            "real_asset_weight_today": f"{round(100 * (w.get('COMM', 0) + w.get('GOLD', 0)))}%",
            "sharpe_ratio": f"{r['Sharpe']:.2f}", "annual_return_cagr": _pct(r["CAGR %"]),
            "max_drawdown": _pct(r["Max DD %"]), "certainty_equivalent_return": _pct(r["CE at profile gamma %"], 2),
        })
    diffs = []
    for comp, label, kw in [("S2 - S1", "AI minus human rules (S2 - S1), Sharpe ratio", (("ai", "s2"), ("human", "s1"))),
                            ("S1 - S0", "Human rules minus buy-and-hold (S1 - S0), Sharpe ratio", (("human", "s1"), ("buy-and-hold", "s0")))]:
        r = t36[(t36.region == region) & (t36.profile == "Balanced") & (t36.comparison == comp)].iloc[0]
        lo, hi = r["Sharpe 90% CI low"], r["Sharpe 90% CI high"]
        diffs.append({"name": label, "value": _sg(r["Sharpe diff"]), "ci_level": "90%", "ci_low": _sg(lo), "ci_high": _sg(hi),
                      "ci_excludes_zero": bool((lo > 0 and hi > 0) or (lo < 0 and hi < 0)), "keywords": [list(k) for k in kw]})
    return {
        "region": REGION_NAME[region], "investor_profile": "Balanced",
        "as_of": {"signals_date": meta["signals_as_of"], "holding_month": meta["holding_month_label"],
                  "market_data_through": meta["market_data_through"],
                  "backtest_window": f"{meta['backtest_start']} to {meta['backtest_end']}"},
        "human_framework": {"name": "Lumholdt four business-cycle phases", "current_phase": T["human_phase"]},
        "ai_model": {"name": "Gaussian mixture regime model", "probability_of_turbulent_regime": f"{round(100 * T['P_turb'])}%",
                     "reading": "turbulent" if T["P_turb"] >= 0.5 else "calm"},
        "strategies": rows,
        "differences": diffs,
        "costs": "net of trading costs",
    }


# ------------------------------------------------------------------ Gemini
def api_key():
    env = CODE / ".env"
    if not env.exists():
        return None
    for line in env.read_text().splitlines():
        m = re.match(r"\s*GEMINI_API_KEY\s*=\s*(.*)", line)
        if m:
            return m.group(1).strip().strip("'\"") or None
    return None


def candidate_models(key):
    """gemini-2.0-flash if served, else stable gemini-X.Y-flash models, newest first."""
    import requests
    r = requests.get(f"{API}/models", params={"pageSize": 500}, headers={"x-goog-api-key": key}, timeout=30)
    r.raise_for_status()
    names = [m["name"].split("/")[-1] for m in r.json().get("models", [])
             if "generateContent" in m.get("supportedGenerationMethods", [])]
    stable = [n for n in names if re.fullmatch(r"gemini-\d+(\.\d+)?-flash", n)]
    stable.sort(key=lambda n: tuple(int(x) for x in re.findall(r"\d+", n)), reverse=True)
    return (["gemini-2.0-flash"] if "gemini-2.0-flash" in names else []) + [n for n in stable if n != "gemini-2.0-flash"]


def generate(key, model, prompt):
    import requests
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    r = requests.post(f"{API}/models/{model}:generateContent", json=body, headers={"x-goog-api-key": key}, timeout=120)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}")
    parts = r.json()["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts if not p.get("thought"))


def failed_list(res):
    return "; ".join(f"{c} ({res[c]['detail']})" for c in CHECKS if not res[c]["passed"])


def main():
    key = api_key()
    out = {"status": "missing", "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}
    if not key:
        (DATA / "commentary.json").write_text(json.dumps(out))
        print("GEMINI_API_KEY not found: commentary skipped, the site hides the box.")
        return
    try:
        models = candidate_models(key)
        model, regions = None, {}
        for region in ["US", "EU", "IN"]:
            data = build_input(region)
            data_txt = json.dumps(data, indent=1, ensure_ascii=False)
            prompt = PROMPT.replace("{REGION}", REGION_TEXT[region]).replace("{INVESTOR}", "Balanced").replace("{DATA}", data_txt)
            attempts, final = [], {f: None for f in FIELDS}
            suffix = ""
            for k in range(2):
                full = prompt + suffix
                while True:
                    model = model or models[0]
                    try:
                        raw = generate(key, model, full)
                        break
                    except RuntimeError as e:      # quota or unavailable: next model down the list
                        print(f"{model}: {e}; trying the next model")
                        models.remove(model)
                        model = None
                        if not models:
                            raise
                res = validate(raw, data)          # always, no exceptions
                attempts.append({"prompt_suffix": suffix, "raw": raw, "checks": {c: res[c] for c in CHECKS},
                                 "fields": res["fields"], "passed": res["passed"]})
                if res["passed"]:
                    break
                suffix = f"\n\nYour previous answer failed these checks: {failed_list(res)}. Fix them."
            # final text: the latest attempt in which that field passed every check; else unavailable
            for a in reversed(attempts):
                parsed = json.loads(a["raw"]) if a["checks"]["format"]["passed"] else {}
                for f in FIELDS:
                    if final[f] is None and a["fields"][f]:
                        final[f] = parsed[f]
            regions[region] = {"prompt": prompt, "input": data, "input_sha256": hashlib.sha256(data_txt.encode()).hexdigest(),
                               "attempts": attempts, "final": final}
            print(f"{region}: attempt 1 {'pass' if attempts[0]['passed'] else 'fail'}"
                  + (f", attempt 2 {'pass' if attempts[1]['passed'] else 'fail'}" if len(attempts) > 1 else "")
                  + f"; shown: {', '.join(f for f in FIELDS if final[f]) or 'none'}")
        out.update({"status": "ok", "model": model, "temperature": 0, "regions": regions})
        print(f"model: {model}")
    except Exception as e:                         # the site must still build: hide the box
        out.update({"status": "error", "error": f"{e.__class__.__name__}: {str(e)[:200]}"})
        print(f"commentary failed ({e.__class__.__name__}); the site hides the box.")
    (DATA / "commentary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
