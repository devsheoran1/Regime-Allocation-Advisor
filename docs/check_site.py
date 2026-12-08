"""Headless check of the dashboard (Playwright, Chromium).

    python docs/check_site.py

Serves docs/ on a local port, then: loads every tab (no console errors, every JSON fetch OK),
tests the questionnaire with three answer sets, saves 1280x800 screenshots to
outputs/v2/figures/dashboard_<page>.png (plus a 375 px full-page dashboard_today_mobile.png), and spot-checks 20 random numbers shown on the site
against paper_numbers_v2.json and the docs/data JSON. Exit 1 on any failure.
"""
import functools
import http.server
import json
import random
import re
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

CODE = Path(__file__).resolve().parents[1]
DOCS = CODE / "docs"
FIG = CODE / "outputs" / "v2" / "figures"
PAGES = ["today", "strategies", "regimes", "bonds", "alts", "lab", "forward", "evidence", "methods"]
QUIZ = [([1, 1, 1, 1, 1], "Conservative"), ([4, 4, 4, 4, 4], "Aggressive"), ([4, 4, 4, 4, 1], "Conservative")]


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DOCS))
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/"


def numbers_pool():
    """Every number in the site's data files and in paper_numbers_v2.json."""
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
        if f.name.startswith("lab_"):
            continue  # grid metrics: checked separately (too many values)
        walk(json.loads(f.read_text()))
    walk([x["value"] for x in json.loads((CODE / "outputs" / "v2" / "paper_numbers_v2.json").read_text())])
    return sorted(set(pool))


def traces(tok, pool):
    t = tok.replace("−", "-").replace("+", "").replace(",", "")
    pct = t.endswith("%")
    t = t.rstrip("%")
    d = len(t.split(".")[1]) if "." in t else 0
    v = float(t)
    half = 0.5 * 10 ** (-d) + 1e-9
    for x in pool:
        for scale in ((1, 100) if pct or d == 0 else (1,)):
            if abs(round(x * scale, d) - v) <= half and abs(x * scale - v) <= half * 1.0001:
                return True
    return False


def main():
    srv, url = serve()
    errors, fails = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 800})
        pg.on("console", lambda m: m.type == "error" and errors.append(f"console: {m.text}"))
        pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        pg.on("response", lambda r: (".json" in r.url and r.status != 200) and errors.append(f"fetch {r.url} {r.status}"))
        pg.on("requestfailed", lambda r: errors.append(f"request failed: {r.url}"))
        pg.goto(url + "#today")
        pg.wait_for_function("window.Plotly && document.querySelector('#ch-weights .main-svg')", timeout=15000)
        first_view_ms = pg.evaluate("performance.now()")
        print(f"first view (Today, chart drawn): {first_view_ms / 1000:.2f} s")
        if pg.locator("#ai-box").count() == 0:
            print("note: Gemini box hidden (commentary.json status is not ok)")
        status = pg.inner_text("#status")
        if "Market data through" not in status or "REPO" in status:
            fails.append(f"header: {status}")
        # questionnaire
        for ans, want in QUIZ:
            for i, a in enumerate(ans, 1):
                pg.select_option(f"#q{i}", str(a))
            got = pg.inner_text("#q-profile")
            cap = pg.locator("#q-capnote").count() > 0
            ok = got == want and (cap == (ans == [4, 4, 4, 4, 1]))
            print(f"quiz {ans} -> {got} (cap note {cap}) {'OK' if ok else 'FAIL'}")
            if not ok:
                fails.append(f"quiz {ans}: got {got}, want {want}")
        # pages
        texts = {}
        for name in PAGES:
            pg.goto(url + "#" + name)
            pg.wait_for_function("!document.querySelector('#page .loading')", timeout=15000)
            pg.wait_for_timeout(700)
            if pg.locator("#page .callout:has-text('Could not load')").count():
                fails.append(f"page {name} failed to load")
            pg.screenshot(path=str(FIG / f"dashboard_{name}.png"))
            texts[name] = pg.eval_on_selector_all("#page td, #page .n", "els => els.map(e => e.innerText)")
        # one pass per region on the Strategies and Today pages for errors
        for r in ["EU", "IN"]:
            pg.goto(url + "#strategies")
            pg.click(f"#seg-region button[data-k='{r}']")
            pg.wait_for_timeout(400)
            for tg in ["b", "c", "a"]:
                pg.click(f"#seg-toggle button[data-k='{tg}']")
                pg.wait_for_timeout(250)
        pg.click("#seg-region button[data-k='US']")
        # phone width: no horizontal page scroll on any page
        mob = b.new_page(viewport={"width": 375, "height": 812})
        mob.on("pageerror", lambda e: errors.append(f"pageerror (mobile): {e}"))
        for name in PAGES:
            mob.goto(url + "#" + name)
            mob.wait_for_function("!document.querySelector('#page .loading')", timeout=15000)
            mob.wait_for_timeout(400)
            if name == "today":
                mob.screenshot(path=str(FIG / "dashboard_today_mobile.png"), full_page=True)
            sw = mob.evaluate("document.documentElement.scrollWidth")
            if sw > 376:
                fails.append(f"mobile: {name} scrolls horizontally ({sw}px)")
        print("mobile (375 px): checked every page for horizontal scroll")
        b.close()
    srv.shutdown()

    # spot check: 20 random numbers shown on the site
    pool = numbers_pool()
    tokens = []
    for name, cells in texts.items():
        for c in cells:
            for tok in re.findall(r"(?<![\w.])[−+-]?\d[\d,]*(?:\.\d+)?%?", c):
                if re.fullmatch(r"(19|20)\d\d", tok) or tok in ("90%",):
                    continue
                tokens.append((name, tok, c))
    random.seed(7)
    sample = random.sample(tokens, 20)
    bad = [(n, t, c) for n, t, c in sample if not traces(t, pool)]
    print(f"spot check: {20 - len(bad)}/20 numbers trace to the JSON (from {len(tokens)} numbers on screen)")
    for n, t, c in bad:
        fails.append(f"untraced number on {n}: {t!r} in {c!r}")
    for e in errors:
        fails.append(e)
    print(f"pages: {len(PAGES)} loaded, screenshots in outputs/v2/figures/dashboard_*.png; console/fetch errors: {len(errors)}")
    if fails:
        print("FAILED:\n  " + "\n  ".join(fails[:30]))
        sys.exit(1)
    print("site check OK")


if __name__ == "__main__":
    main()
