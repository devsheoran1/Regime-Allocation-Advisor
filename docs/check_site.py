"""Headless check of the dashboard v3 (Playwright, Chromium).

    python docs/check_site.py

Serves docs/ on a local port and checks: licensing whitelist (and that it rejects a fake index series) and
sizes; every page at 1280x800 and 375 px (no console errors, no failed fetches, no page-level horizontal
scroll, first view < 2 s); the risk-profile quiz; no internal labels on screen; every number on screen obeys
the display formats; 30 random numbers trace to the data; badges for all 12 market x profile combinations.
Screenshots go to outputs/v2/figures/dashboard_v3_*.png. Exit 1 on any failure.
"""
import functools
import http.server
import json
import random
import re
import sys
import threading
from pathlib import Path

import pandas as pd
from playwright.sync_api import sync_playwright

CODE = Path(__file__).resolve().parents[1]
DOCS = CODE / "docs"
TAB = CODE / "outputs" / "v2" / "tables"
FIG = CODE / "outputs" / "v2" / "figures"
sys.path.insert(0, str(DOCS))
import build_data  # noqa: E402

PAGES = ["home", "quiz", "options", "verdict", "regimes", "bonds", "alts", "lab", "forward", "methods"]
REGIONS, PROFILES = ["US", "EU", "IN"], ["Conservative", "Balanced", "Growth", "Aggressive"]
OPTS = [("bh", "S0 Buy-and-hold SAA"), ("hu", "S1 Human rules"), ("ai", "S2 AI"), ("mx", "S3 Man + Machine"),
        ("sf", "60/40"), ("aw", "Permanent")]
LABELS = re.compile(r"\bS[0-3]\b|\bSAA\b|P_turb|\bGMM\b|\bD\d{1,2}\b|\bt\d{2}[a-z]?\b")
MON = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*"
# fixed wording that contains digits: dates, option and benchmark descriptions, quiz wording, instrument names
ALLOWED_TEXT = [
    rf"\b\d{{1,2}} {MON} \d{{4}}\b", rf"\b{MON} (?:\d{{4}}\b)?", r"\b(?:19|20)\d\d\b", r"60/40", r"60/20", r"1/N",
    r"60% equities, 40% government bonds", r"25% each", r"In 9 of 10", r"\b(?:10|2|3)-(?:year|month)s?\b",
    r"\b(?:10|2)y\b", r"−(?:3m|2y)", r"\b3m\b", r"91-day", r"last 12 months", r"Question \d of 6",
    r"declined by 20%", r"Less than 3 years", r"3 to 5 years", r"5 to 10 years", r"More than 10 years", r"Up to \d\d%",
    r"\b(?:90|95|99)%", r"COVID-19",
]


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DOCS))
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/"


def go(pg, url, page, query=""):
    pg.goto("about:blank")
    pg.goto(f"{url}{query}#{page}")
    pg.wait_for_function(f"document.querySelector('#page').dataset.ready === '{page}'", timeout=15000)
    pg.wait_for_timeout(350)


# the text a reader sees: tables opened, chart labels collected apart. Left out: the raw Gemini trace, the
# Gemini sentence (its numbers are checked by the validator against DATA) and the one name-mapping table
TEXT_JS = """() => {
  document.querySelectorAll('details:not([data-raw])').forEach(d => d.open = true);
  const hidden = [...document.querySelectorAll('[data-raw], [data-mapping], [data-generated], .js-plotly-plot')];
  hidden.forEach(e => e.style.display = 'none');
  const text = document.body.innerText;
  hidden.forEach(e => e.style.display = '');
  const svg = [...document.querySelectorAll('.js-plotly-plot svg text')].map(e => e.textContent);
  return {text, svg: svg.join('\\n'), log: [...window.FMT_LOG]};
}"""


def format_errors(name, got):
    text, out = got["text"], []
    for m in re.finditer(r"\d+\.\d{2,}%", text):
        out.append(f"{name}: percentage with too many decimals {m[0]!r}")
    for m in re.finditer(r"(?<![\w.\-–])-\d[\d.,]*", text + "\n" + got["svg"]):
        out.append(f"{name}: hyphen used as a minus sign {m[0]!r}")
    for m in re.finditer(r"([$€₹])(\d[\d,]*)(\.\d+)?(m|L| lakh)?", text):
        sym, digits, dec, unit = m.groups()
        if unit:
            continue
        n = int(digits.replace(",", ""))
        grouped = f"{n:,}"
        if sym == "₹" and n >= 1000:
            head, tail = str(n)[:-3], str(n)[-3:]
            grouped = re.sub(r"\B(?=(\d\d)+$)", ",", head) + "," + tail
        if dec or n % 5000 or digits.rstrip(",") != grouped:
            out.append(f"{name}: money not in the display format {m[0]!r}")
    rest = text
    for pattern in ALLOWED_TEXT:                 # fixed wording first, then everything format.js produced
        rest = re.sub(pattern, " ", rest)
    for s in sorted(got["log"], key=len, reverse=True):
        rest = re.sub(rf"(?<![\d.,]){re.escape(s)}(?!\d|[.,]\d)", " ", rest)
    for line in rest.splitlines():
        if re.search(r"\d", line):
            out.append(f"{name}: number not from format.js: {line.strip()[:90]!r}")
    return out


def number_pool():
    """Every number in the data files, the paper numbers, and the display arithmetic on the frozen NAVs."""
    pool = []

    def walk(o):
        if isinstance(o, bool):
            return
        if isinstance(o, (int, float)):
            pool.append(float(o))
        elif isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for f in (DOCS / "data").glob("*.json"):
        if f.name != "commentary.json":
            walk(json.loads(f.read_text()))
    walk([x["value"] for x in json.loads((CODE / "outputs" / "v2" / "paper_numbers_v2.json").read_text())])
    strat = json.loads((DOCS / "data" / "strategies.json").read_text())
    months = strat["months"]
    money = set()
    for r in REGIONS:
        for p in PROFILES + ["Benchmark"]:
            for nav in strat[r][p].values():
                money.add(round(200 * nav[-1]) * 5000)
                for a, b in build_data.CRISES.values():
                    pool.append(100 * (nav[months.index(b)] / nav[months.index(a) - 1] - 1))
    for x in pd.read_csv(TAB / "t42_forward_view.csv").to_dict("records"):
        for k in ("bad (5th pct) ann. %", "median ann. %", "good (95th pct) ann. %"):
            money.add(round(200 * (1 + x[k] / 100) ** 5) * 5000)
    return sorted(set(pool)), money


def traces(tok, pool, money):
    if tok[0] in "$€₹":
        return int(re.sub(r"\D", "", tok)) in money
    t = tok.replace("−", "-").replace("+", "").replace(",", "")
    pct = t.endswith("%")
    t = t.rstrip("%")
    d = len(t.split(".")[1]) if "." in t else 0
    v, half = float(t), 0.5 * 10 ** (-d) + 1e-9
    # sign-free comparison: tolerated declines are stored negative and shown as a size
    return any(abs(abs(x * s) - abs(v)) <= half for x in pool for s in ((1, 100) if pct else (1,)))


def expected_badges(r, p, strat, t35):
    nav = {k: (strat[r]["Benchmark"] if k in ("sf", "aw") else strat[r][p])[s][-1] for k, s in OPTS}
    names = {k: (f"Benchmark: {s}" if k in ("sf", "aw") else s) for k, s in OPTS}
    dd = {k: t35[(t35.region == r) & (t35.profile == p) & (t35.strategy == names[k])]["Max DD %"].iloc[0] for k, _ in OPTS}
    out = {max(nav, key=nav.get): "Highest final value"}
    calm = max(dd, key=dd.get)
    out.setdefault(calm, "Lowest drawdown overall")
    managed = max(["bh", "hu", "ai", "mx"], key=dd.get)
    if managed != calm:
        out.setdefault(managed, "Lowest drawdown, managed")
    return out


def main():
    fails = []
    # licensing and size
    errs = []
    for f in (DOCS / "data").glob("*.json"):
        build_data.licensing_check(json.loads(f.read_text()), "", errs, fname=f.name)
    fake = []
    build_data.licensing_check({"msci_usa_index_level": [100.0 + i for i in range(30)]}, "", fake, fname="fake.json")
    files = [p for p in DOCS.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    total, biggest = sum(p.stat().st_size for p in files), max(p.stat().st_size for p in files)
    if errs or not fake or total > 25e6 or biggest > 5e6:
        fails.append(f"licensing/size: errors {errs[:3]}, fake rejected {bool(fake)}, total {total}, largest {biggest}")
    print(f"licensing: {len(errs)} violations, fake index rejected: {bool(fake)}; docs {total / 1e6:.1f} MB, largest {biggest / 1e6:.2f} MB")

    strat = json.loads((DOCS / "data" / "strategies.json").read_text())
    t35 = pd.read_csv(TAB / "t35_headline.csv")
    srv, url = serve()
    errors, texts = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()

        def watch(pg):
            pg.on("console", lambda m: m.type == "error" and errors.append(f"console: {m.text}"))
            pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
            pg.on("response", lambda r: r.status >= 400 and errors.append(f"fetch {r.url} {r.status}"))
            pg.on("requestfailed", lambda r: r.url.startswith("http") and errors.append(f"request failed: {r.url} {r.failure}"))
        pg = b.new_page(viewport={"width": 1280, "height": 800})
        watch(pg)
        go(pg, url, "home")
        first = pg.evaluate("performance.getEntriesByName('first-contentful-paint')[0]?.startTime || 0")
        ready = pg.evaluate("performance.now()") - 350
        print(f"first view: painted {first / 1000:.2f} s, content ready {ready / 1000:.2f} s")
        if ready > 2000:
            fails.append(f"first view took {ready / 1000:.2f} s")

        # quiz
        for answers, want, capped in [([0, 0, 0, 0, 0, 0], "Conservative", False), ([1, 3, 3, 3, 3, 3], "Aggressive", False),
                                      ([2, 3, 3, 3, 3, 0], "Conservative", True)]:
            go(pg, url, "quiz")
            for a in answers:
                pg.locator(".opt").nth(a).click()
                pg.wait_for_timeout(80)
            pg.wait_for_selector("#q-profile")
            got, cap = pg.inner_text("#q-profile"), pg.locator("#q-cap").count() > 0
            texts.append(("quiz result", pg.evaluate(TEXT_JS)))
            pg.click("text=See your options")
            pg.wait_for_selector("#cmp")
            r = REGIONS[answers[0]]
            carried = f"r={r}" in pg.url and f"p={want}" in pg.url
            ok = got == want and cap == capped and carried
            print(f"quiz {answers} -> {got}, cap note {cap}, URL carries choice {carried}: {'OK' if ok else 'FAIL'}")
            if not ok:
                fails.append(f"quiz {answers}: {got} cap={cap} url={pg.url}")

        # every page, every market, with the hidden parts opened
        for name in PAGES:
            for r in (REGIONS if name not in ("home", "quiz", "methods") else ["US"]):
                go(pg, url, name, f"?r={r}&p=Balanced")
                if name == "options":
                    pg.click("#proof")
                    pg.wait_for_timeout(300)
                    for k in ("sf", "mx"):
                        pg.click(f".chips [data-sel='{k}']")
                        pg.wait_for_timeout(300)
                        texts.append((f"options {r} {k}", pg.evaluate(TEXT_JS)))
                if name == "verdict":
                    for i in range(4):
                        pg.click(f"[data-row='{i}']")
                        pg.wait_for_timeout(150)
                        texts.append((f"verdict {r} row {i}", pg.evaluate(TEXT_JS)))
                texts.append((f"{name} {r}", pg.evaluate(TEXT_JS)))
        # badges
        bad_badges = 0
        for r in REGIONS:
            for prof in PROFILES:
                go(pg, url, "options", f"?r={r}&p={prof}")
                shown = pg.eval_on_selector_all("#cmp .head", "els => els.map(e => [e.dataset.sel, e.querySelector('.badge').innerText.trim()])")
                got = {k: v for k, v in shown if v}
                want = expected_badges(r, prof, strat, t35)
                if got != want:
                    bad_badges += 1
                    fails.append(f"badges {r} {prof}: shown {got}, expected {want}")
                texts.append((f"options {r} {prof}", pg.evaluate(TEXT_JS)))
        print(f"badges: {12 - bad_badges}/12 combinations match the recomputation")

        # screenshots (1280x800)
        def shot(name, full=False):
            pg.screenshot(path=str(FIG / f"dashboard_v3_{name}.png"), full_page=full)

        def at(selector):
            pg.evaluate(f"window.scrollTo(0, document.querySelector('{selector}').getBoundingClientRect().top + scrollY - 12)")
            pg.wait_for_timeout(250)
        go(pg, url, "home"); shot("landing")
        go(pg, url, "quiz"); pg.locator(".opt").nth(0).click(); pg.wait_for_timeout(200); shot("quiz_question")
        for a in (2, 2, 2, 2, 1):
            pg.locator(".opt").nth(a).click(); pg.wait_for_timeout(80)
        pg.wait_for_selector("#q-profile"); shot("quiz_result")
        go(pg, url, "options", "?r=US&p=Balanced"); shot("options_top")
        at("#s-chart"); pg.mouse.move(700, 300); pg.wait_for_timeout(300); shot("options_chart")
        pg.mouse.move(0, 0); at("#s-mood"); shot("options_mood")
        at("#macro"); shot("options_macro")
        at("#s-forward"); shot("options_forward")
        go(pg, url, "verdict", "?r=US&p=Balanced"); pg.click("[data-row='1']"); pg.wait_for_timeout(300); shot("verdict")
        go(pg, url, "regimes", "?r=US&p=Balanced"); shot("explore_regimes")

        # phone width
        mob = b.new_page(viewport={"width": 375, "height": 812})
        watch(mob)
        wide = []
        for name in PAGES:
            for r in REGIONS:
                go(mob, url, name, f"?r={r}&p=Balanced")
                sw = mob.evaluate("document.documentElement.scrollWidth")
                if sw > 376:
                    wide.append(f"{name} {r} ({sw}px)")
                if name == "home" and r == "US":
                    mob.screenshot(path=str(FIG / "dashboard_v3_mobile_landing.png"), full_page=True)
        fails += [f"phone: horizontal scroll on {w}" for w in wide]
        print(f"phone 375 px: {len(wide)} pages with horizontal scroll")
        b.close()
    srv.shutdown()

    # internal labels, formats, number trace
    labels = sorted({f"{n}: {m[0]}" for n, t in texts for m in LABELS.finditer(t["text"] + "\n" + t["svg"])})
    fmt = sorted({e for n, t in texts for e in format_errors(n.split()[0], t)})
    fails += [f"internal label on screen, {x}" for x in labels] + fmt
    print(f"internal-label scan: {len(labels)} hits; format scan: {len(fmt)} problems ({len(texts)} page states)")
    pool, money = number_pool()
    tokens = sorted({(n.split()[0], m[0]) for n, t in texts for s in t["log"] for m in [re.search(r"[$€₹][\d,]*\d(?![\d,]*(?:m|L| lakh))|[−+]?\d[\d,]*(?:\.\d+)?%?", s)]
                     if m and "lakh" not in s and not re.search(r"\d(m|L)$", s) and s in t["text"]})
    random.seed(7)
    sample = random.sample(tokens, 30)
    untraced = [(n, t) for n, t in sample if not traces(t, pool, money)]
    fails += [f"untraced number on {n}: {t}" for n, t in untraced]
    print(f"number trace: {30 - len(untraced)}/30 (from {len(tokens)} distinct numbers on screen)")
    fails += sorted(set(errors))
    print(f"console/fetch errors: {len(errors)}")
    if fails:
        print(f"FAILED ({len(fails)}):\n  " + "\n  ".join(fails[:40]))
        sys.exit(1)
    print("site check OK")


if __name__ == "__main__":
    main()
