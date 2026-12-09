"""AI market brief per country (Gemini with Google Search grounding). Display only; run at build time, never from the browser.

    .venv/bin/python docs/make_brief.py

Input: our current phase, probabilities, turbulence, indicator readings and the base / cycle-based / AI-guided weights of a
Balanced investor, all from the dashboard data. The validator drops any sentence that (a) states a number about our data that is
not in the input, (b) makes an outside claim with no link from the search grounding, or (c) reads as advice. Prompt, raw answer,
sources and the validator's decisions are written to docs/data/v4/brief.json. Nothing generated feeds a model or a result.
The key is read from code/.env and is never printed.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

import requests

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE / "docs"))
from make_commentary import API, DATE_RE, NUM_RE, _norm, _sentences, api_key, candidate_models   # noqa: E402

DATA = CODE / "docs" / "data" / "v4"
REG = {"US": "United States", "EU": "Europe (euro area)", "IN": "India"}
ASSET = {"EQ": "home equity", "BD": "government bonds", "COMM": "commodities", "GOLD": "gold", "ALT": "global alternatives", "CASH": "cash"}
PHASE = {"Recovery": "Recovery", "Overheat": "Expansion", "Stagflation": "Peak", "Reflation": "Recession", "Neutral": "Neutral (data not current)"}
ADVICE = re.compile(r"\b(buy|sell|should|recommend\w*|we advise|opportunit\w+)\b", re.I)
OURS = re.compile(r"\b(our|the) (model|tilts?|portfolio|weights?)\b|\bour\b", re.I)

PROMPT = '''You are writing a short market brief for the {REGION} page of an educational research website. Today is {TODAY}. Use Google Search for anything that is not in OUR DATA.

OUR DATA (a research model's readings, latest month; "pp" means percentage points):
{DATA}

Write exactly this layout, in plain English for a non-specialist, at most 150 words in total:
SUMMARY
Three sentences on how markets in {REGION} look now.
MISSING
- Up to three one-sentence bullets: things our model may be missing.
DIFFER
- One or two one-sentence bullets: where recent professional outlooks differ from our tilts.

Rules: every statement about the outside world must come from your search results. A sentence that uses a number from OUR DATA must begin with "Our model" and copy the number exactly as written. Never give advice: do not use buy, sell, should, recommend or opportunity. No headings other than the three words above, no bold, no links in the text.'''


def pct(x):
    return f"{round(100 * x)}%"


def build_input(r):
    H = json.loads((DATA / "today_history.json").read_text())
    I = json.loads((DATA / "ips.json").read_text())["regions"][r]
    R = H["regions"][r]
    s = {k: v[-1] for k, v in R["series"].items()}
    W = I["profiles"]["Balanced"]
    ind = {name: f"{s[k]:.2f}{unit}" for k, name, unit in
           [("policy", "policy rate", "%"), ("y10", "10-year government yield", "%"), ("cpi", "inflation, year on year", "%"),
            ("gap", "output gap", "%"), ("cli", "leading indicator", "")] if s.get(k) is not None}
    return {"month": H["months"][-1], "economic_phase": PHASE[R["label"][-1]],
            "phase_probabilities": {n: pct(s[k]) for n, k in [("Recovery", "pR"), ("Expansion", "pE"), ("Peak", "pP"), ("Recession", "pC")]},
            "chance_of_a_turbulent_month_next": pct(s["p_turb"]), "indicators": ind,
            "balanced_investor_weights": {label: {ASSET[a]: pct(W[k][a]) for a in ASSET} for k, label in
                                          [("saa", "base portfolio"), ("clock", "cycle-based tilt"), ("ai", "AI-guided tilt (record-checked)")]}}


def call(key, model, prompt):
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}], "tools": [{"google_search": {}}],
            "generationConfig": {"temperature": 0}}
    r = requests.post(f"{API}/models/{model}:generateContent", json=body, headers={"x-goog-api-key": key}, timeout=90)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}")
    c = r.json()["candidates"][0]
    text = "".join(p.get("text", "") for p in c["content"]["parts"] if not p.get("thought"))
    g = c.get("groundingMetadata") or {}
    if not text or not g.get("groundingChunks"):
        raise RuntimeError("no grounded answer")
    return text, g


def real_url(uri):
    try:
        loc = requests.head(uri, allow_redirects=False, timeout=15).headers.get("location")
        return loc if loc and loc.startswith("http") else uri
    except requests.exceptions.RequestException:
        return uri


def validate(text, grounding, data):
    """Return (show, sources, dropped). A kept sentence carries the indices of the sources that support it."""
    allowed = {_norm(t) for t in NUM_RE.findall(DATE_RE.sub(" ", json.dumps(data)))}
    chunks = grounding["groundingChunks"]
    supports = []
    for s in grounding.get("groundingSupports", []):
        seg = (s.get("segment") or {}).get("text", "")
        a = text.find(seg) if seg else -1
        if a >= 0:
            supports.append((a, a + len(seg), s.get("groundingChunkIndices", [])))
    parts = re.split(r"^\W*(SUMMARY|MISSING|DIFFER)\W*$", text, flags=re.M)
    sections = {parts[i]: parts[i + 1] for i in range(1, len(parts) - 1, 2)}
    show, used, dropped, pos = {"summary": [], "missing": [], "differ": []}, [], [], 0
    for name in ("SUMMARY", "MISSING", "DIFFER"):
        block = sections.get(name, "")
        units = _sentences(" ".join(block.split("\n"))) if name == "SUMMARY" else [ln for ln in block.split("\n") if ln.strip()]
        for u in units:
            u = re.sub(r"^\s*[-*•]\s*", "", u).replace("**", "").strip()
            a = text.find(u[:40], pos)
            if a < 0:
                a = text.find(u[:40])
            b = a + len(u)
            ids = sorted({i for x, y, ix in supports if a >= 0 and min(b, y) - max(a, x) > 15 for i in ix if i < len(chunks)})
            nums = {_norm(t) for t in NUM_RE.findall(DATE_RE.sub(" ", u))}
            ours = bool(OURS.search(u))
            if ADVICE.search(u):
                dropped.append((u, "reads as advice"))
            elif ours and not nums <= allowed:
                dropped.append((u, "a number about our data does not match the input"))
            elif not ids and not (ours and u.startswith("Our model") and nums and nums <= allowed and name == "SUMMARY"):
                dropped.append((u, "outside claim without a link from the search"))
            else:
                show[name.lower()].append({"text": u, "sources": ids[:3]})
                used += ids[:3]
    order = sorted(set(used))
    sources = [{"title": chunks[i]["web"].get("title", "source"), "url": real_url(chunks[i]["web"]["uri"])} for i in order]
    for rows in show.values():
        for x in rows:
            x["sources"] = [order.index(i) for i in x["sources"]]
    return show, sources, dropped


def main():
    out = {"status": "missing"}
    key = api_key()
    try:
        if not key:
            raise RuntimeError("no GEMINI_API_KEY in code/.env")
        last = json.loads((CODE / "docs" / "data" / "commentary.json").read_text()).get("model")
        models = ([last] if last else []) + [m for m in candidate_models(key) if m != last]
        regions, used_model = {}, None
        for r, name in REG.items():
            data = build_input(r)
            prompt = PROMPT.replace("{REGION}", name).replace("{TODAY}", date.today().strftime("%d %B %Y")).replace("{DATA}", json.dumps(data, indent=1))
            for model in models[:3]:                               # three attempts at most
                try:
                    text, g = call(key, model, prompt)
                    break
                except (RuntimeError, KeyError, requests.exceptions.RequestException) as e:
                    print(f"{r}: {model}: {e.__class__.__name__} {str(e)[:60]}")
            else:
                print(f"{r}: no brief")
                continue
            used_model = model
            show, sources, dropped = validate(text, g, data)
            kept = sum(len(v) for v in show.values())
            regions[r] = {"input": data, "prompt": prompt, "response": text, "queries": g.get("webSearchQueries", []),
                          "model": model, "show": show if show["summary"] else None, "sources": sources,
                          "dropped": [{"text": t, "why": w} for t, w in dropped],
                          "check_summary": f"{kept} sentences shown, {len(dropped)} removed" +
                                           ("" if not dropped else ": " + "; ".join(sorted({w for _, w in dropped})))}
            print(f"{r}: {model}: {regions[r]['check_summary']}; {len(sources)} sources; words shown {sum(len(x['text'].split()) for v in show.values() for x in v)}")
        if regions:
            out = {"status": "ok", "date": str(date.today()), "model": used_model, "regions": regions}
    except Exception as e:                                         # the site must still build: the box is hidden
        out = {"status": "error", "error": f"{e.__class__.__name__}: {str(e)[:200]}"}
        print("brief failed:", out["error"])
    (DATA / "brief.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
