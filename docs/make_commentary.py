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
API = "https://generativelanguage.googleapis.com/v1beta"

PROMPT = '''You are writing the "Today's view" box on an educational research dashboard, for a {INVESTOR} investor in {REGION}. Readers are intelligent non-specialists.

Use ONLY the facts in DATA. Rules:
1. Every number and date you write must be copied exactly as it appears in DATA. Do not round, convert, add, subtract or compute anything new.
2. Describe, never advise: do not use buy, sell, should, recommend, consider, opportunity, or any instruction to the reader.
3. Do not predict: do not use will, expect, likely to, going forward, outlook, forecast.
4. Do not call anything statistically clear or significant.
5. Do not explain causes or name events, assets or data that are not in DATA.
6. Plain English, using the names exactly as DATA writes them.

Return JSON with exactly one field, "view": at most 2 sentences and at most 50 words in total.
Sentence 1: what the economy (the phase) and the markets (the AI turbulence probability) say, with the date.
Sentence 2: how the four managed strategies are positioned in equities today.

DATA:
{DATA}
'''
REGION_TEXT = {"US": "the United States", "EU": "Europe", "IN": "India"}
REGION_NAME = {"US": "United States", "EU": "Europe", "IN": "India"}
FIELDS = ("view",)
MAX_WORDS = {"view": 50}
MAX_SENTENCES = {"view": 2}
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
        fail("format", "output", f"fields {sorted(out) if isinstance(out, dict) else type(out).__name__}, need exactly view")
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
        if len(_sentences(text)) > MAX_SENTENCES[f]:
            fail("length", f, f"{len(_sentences(text))} sentences > {MAX_SENTENCES[f]}")
    res["fields"] = {f: f not in bad_fields for f in FIELDS}
    res["passed"] = all(res[c]["passed"] for c in CHECKS)
    return res


# ------------------------------------------------------------------ input
def build_input(region):
    """Today's facts only, every number already formatted as the site shows it."""
    today = json.loads((DATA / "today.json").read_text())
    meta = json.loads((DATA / "meta.json").read_text())
    T = today["regions"][region]
    W = T["weights"]["Balanced"]
    names = {"S0": "Buy-and-hold", "S1": "Human analyst", "S2": "AI model", "S3": "Human + AI"}
    phase = "Neutral (data not current)" if T["human_phase"].startswith("Neutral") else T["human_phase"]
    p = T["P_turb"]
    switches = [n for n, on in [("stress switch", T["stress_override"]), ("trend switch", T["below_10m_sma"]),
                                ("inflation overlay", T["inflation_overlay"] != "none")] if on]
    return {
        "region": REGION_NAME[region],
        "dates": {"signals_as_of": meta["signals_as_of"], "holding_month": meta["holding_month_label"]},
        "economy_phase_read_by_human_analyst": phase,
        "markets_ai_turbulence_probability": f"{round(100 * p)}%",
        "markets_reading": "Calm" if p < 0.4 else "Stressed" if p > 0.6 else "Uncertain",
        "human_analyst_active_safety_switches": switches or ["none"],
        "equity_weight_today": {names[k]: f"{round(100 * W[k].get('EQ', 0))}%" for k in names},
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
    try:
        r = requests.post(f"{API}/models/{model}:generateContent", json=body, headers={"x-goog-api-key": key}, timeout=60)
    except requests.exceptions.RequestException as e:
        raise RuntimeError(e.__class__.__name__)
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
                        print(f"{model}: {e}; trying the next model", flush=True)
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
