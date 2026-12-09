"""Headless check of dashboard v4 (Playwright, Chromium).

    python docs/check_v4.py          (system Python with Playwright; not the project venv)

Serves docs/ on a local port and checks, for every page at 1280 px and 375 px:
  * no console errors and no failed requests (the public CDN may be blocked; reported, not fatal);
  * no page-level horizontal scroll (wide tables scroll inside their own box);
  * every number on screen is a formatted string produced by format.js (window.FMT_LOG), or a date,
    a year or a fixed method constant (confidence levels, window lengths) from the whitelist below;
  * no internal labels on screen (report codes, table names, model ids, checkpoint codes).
Screenshots go to outputs/v3/figures/dashboard_v4_<page>_<width>.png. Exit 1 on any failure.
"""
import functools
import http.server
import json
import re
import sys
import threading
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
DOCS = CODE / "docs"
FIG = CODE / "outputs" / "v3" / "figures"
PAGES = ["home", "research", "today", "ai", "plan", "methods"]
WIDTHS = [(1280, 800), (375, 812)]
# Method constants that are part of the rules, not results (D86): confidence levels, window lengths, thresholds.
WHITELIST = {"90", "95", "99", "36", "12", "60", "75", "3", "10", "25", "50", "20", "1", "2", "4", "5",
             "22", "32", "42",  # the questionnaire's own answer wording (Up to 12/22/32/42%), as in the earlier questionnaire
             "0.33975", "0.33976",  # the fourth-decimal footnote on the methods page (D85 / D86)
             "40", "15", "30",
             "500", "100"}  # index and product names (S&P 500) and the leading indicator's own baseline (100)  # the 60/40 portfolio definition (a fixed benchmark weight, not a result)
DATE_RE = re.compile(r"(19|20)\d{2}|\b\d{1,2} (January|February|March|April|May|June|July|August|September|October|November|December) \d{4}")
NUM_RE = re.compile(r"[+\-−]?\d[\d,]*(?:\.\d+)?%?")
FORBIDDEN = re.compile(r"\b(D\d{2,3}|t\d{2}[a-z]?|S[0-3]|v[123]|CP\d+|HANDOFF|lab_[A-Z]{2}|N = \d+|checkpoint|prompt)\b|_[a-z]")


def bibliographic_numbers():
    """Numbers that belong to citations and course references (volumes, pages, sessions), not to results."""
    cards = json.loads((DOCS / "data" / "v4" / "research.json").read_text())
    keys = ["title", "venue", "citation_status", "authors", "sample_period", "chapter", "year"]
    text = " ".join(str(c.get(k, "")) for c in cards["cards"] for k in keys)
    return set(NUM_RE.findall(DATE_RE.sub(" ", text)))


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DOCS))
    handler.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/index.html"


def main():
    from playwright.sync_api import sync_playwright
    srv, base = serve()
    fails, report = [], []
    FIG.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for w, h in WIDTHS:
            page = browser.new_page(viewport={"width": w, "height": h})
            errors, failed = [], []
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("requestfailed", lambda r: failed.append(r.url))
            for name in PAGES:
                errors.clear()
                failed.clear()
                page.goto(f"{base}#{name}", wait_until="load")
                page.wait_for_selector("#page h1", timeout=15000)
                page.wait_for_timeout(600)
                text = page.evaluate("""() => { const c = document.getElementById('page').cloneNode(true);
                    c.querySelectorAll('.plot, svg, .brief').forEach(n => n.remove());   // the AI brief has its own validator (make_brief.py)
                    c.querySelectorAll('td,th,li,p,h1,h2,h3,span,button,a,div,abbr').forEach(n => n.after(' '));
                    return c.innerText; }""")  # chart axes are drawn by the plotting library, not by the formatter
                fmt = set(page.evaluate("Array.from(window.FMT_LOG || [])"))
                sw = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                tokens = [t for t in NUM_RE.findall(DATE_RE.sub(" ", text))]
                biblio = bibliographic_numbers()
                bad_num = sorted({t for t in tokens if t not in fmt and t.rstrip("%") not in WHITELIST and t not in WHITELIST
                                  and t.lstrip("+-−") not in biblio and t not in biblio})
                bad_lab = sorted({m.group(0) for m in FORBIDDEN.finditer(text)})
                tag = f"{name} {w}px"
                if errors:
                    fails.append(f"{tag}: console errors: {errors[:3]}")
                if sw > 2:
                    fails.append(f"{tag}: horizontal scroll {sw}px")
                if bad_num:
                    fails.append(f"{tag}: numbers not from the formatter: {bad_num[:12]}")
                if bad_lab:
                    fails.append(f"{tag}: internal labels on screen: {bad_lab[:12]}")
                if failed:
                    report.append(f"{tag}: blocked requests (not fatal): {len(failed)}")
                page.screenshot(path=str(FIG / f"dashboard_v4_{name}_{w}.png"), full_page=True)
                report.append(f"{tag}: {len(tokens)} numbers checked, {len(fmt)} formatted strings")
            page.close()
        # profile and region switches on the plan and AI pages
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto(f"{base}#today?r=EU", wait_until="load")
        page.wait_for_selector("#page h1", timeout=15000)
        if "Europe" not in page.inner_text("#page"):
            fails.append("today: region switch to Europe did not show")
        page.goto(f"{base}#plan", wait_until="load")
        page.wait_for_selector("#page h1", timeout=15000)
        for i, a in enumerate((0, 1, 2)):
            page.click(f'[data-q="{i}"][data-a="{a}"]')
            page.wait_for_timeout(150)
        page.wait_for_timeout(800)
        if "Edit profile" not in page.inner_text("#page"):
            fails.append("plan: answering every question did not show a profile")
        page.screenshot(path=str(FIG / "dashboard_v4_plan_done_1280.png"), full_page=True)
        if page.query_selector_all("#wealth-plot .main-svg") == []:
            fails.append("plan: the growth chart did not draw")
        # explorer click, Today slider and phase-explorer text must also be free of internal labels
        page.goto(f"{base}#research", wait_until="load")
        page.wait_for_selector(".quad", timeout=15000)
        page.click('[data-ph="Peak"]')
        page.wait_for_timeout(300)
        t = page.inner_text(".explorer")
        if FORBIDDEN.search(t) or re.search(r"\b[A-Z]{2,}_[A-Z]\b", t):
            fails.append(f"research explorer: internal label on screen: {t[:80]!r}")
        page.goto(f"{base}#today?r=IN", wait_until="load")
        page.wait_for_selector("#mslider", timeout=15000)
        page.evaluate("const s=document.getElementById('mslider'); s.value=0; s.dispatchEvent(new Event('input'))")
        page.wait_for_timeout(400)
        t = page.inner_text("#page")
        if "January 2006" not in t:
            fails.append("today: the month slider did not move to January 2006")
        if FORBIDDEN.search(t):
            fails.append("today (January 2006): internal label on screen")
        page.goto(f"{base}#home", wait_until="load")
        page.wait_for_selector("#scatter-plot .main-svg", timeout=15000)
        if errs:
            fails.append(f"plan switch errors: {errs[:2]}")
        browser.close()
    srv.shutdown()
    for line in report:
        print(line)
    if fails:
        print("\nFAILURES:")
        for f in fails:
            print(" -", f)
        sys.exit(1)
    print("\nALL CHECKS PASSED")


if __name__ == "__main__":
    main()
