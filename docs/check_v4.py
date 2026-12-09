"""Headless check of dashboard v4 (Playwright, Chromium).

    python docs/check_v4.py          (system Python with Playwright; not the project venv)

Serves docs/ on a local port and checks, for every page at six screen sizes (SIZES):
  * no console errors and no failed requests (the public CDN may be blocked; reported, not fatal);
  * no page-level horizontal scroll (wide tables scroll inside their own box);
  * no text outside its box and no overlapping blocks;
  * every number on screen is a formatted string produced by format.js (window.FMT_LOG), or a date,
    a year or a fixed method constant (confidence levels, window lengths) from the whitelist below;
  * no internal labels on screen (report codes, table names, model ids, checkpoint codes).
Screenshots go to outputs/v3/figures/check_v4/<page>_<width>x<height>.png; the 1440x900 ones are also copied to
outputs/v3/figures/dashboard_v4_<page>_1440.png, the fallback pictures for the demo. Exit 1 on any failure.
"""
import functools
import http.server
import json
import re
import shutil
import sys
import threading
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
DOCS = CODE / "docs"
FIG = CODE / "outputs" / "v3" / "figures"
PAGES = ["home", "research", "today", "ai", "plan", "methods"]
SHOTS = FIG / "check_v4"
SIZES = [(1280, 800), (1440, 900), (1920, 1080), (1024, 768), (844, 390), (390, 844)]
DESKTOP = {(1280, 800), (1440, 900)}
# text must stay inside the nearest box around it; blocks that sit side by side or stacked must not overlap
LAYOUT_JS = """() => {
  const out = [], seen = el => { const s = getComputedStyle(el), r = el.getBoundingClientRect(); return s.visibility !== 'hidden' && s.display !== 'none' && r.width > 1 && r.height > 1; };
  const name = el => el.tagName.toLowerCase() + (typeof el.className === 'string' && el.className ? '.' + el.className.trim().split(/\\s+/).join('.') : '');
  const page = document.getElementById('page');
  const walk = document.createTreeWalker(page, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const t = walk.currentNode, p = t.parentElement;
    if (!t.nodeValue.trim() || p.closest('.plot,svg,select,option,.pop,[hidden],details:not([open]) > :not(summary),.srow,.tl-name,.measure')) continue;
    const box = p.closest('td,th,button,.card,.itile,.tile,.stat,.chip,.tbox,.steps li');
    if (!box || !seen(p)) continue;
    const range = document.createRange(); range.selectNodeContents(t);
    const b = box.getBoundingClientRect();
    for (const r of range.getClientRects()) {
      if (r.width && (r.left < b.left - 2 || r.right > b.right + 2 || r.top < b.top - 3 || r.bottom > b.bottom + 3)) {
        out.push('text outside ' + name(box) + ': ' + t.nodeValue.trim().slice(0, 40)); break; }
    }
  }
  for (const parent of [page, ...page.querySelectorAll('*')]) {
    if (parent.closest('.plot,svg,.measure,.tl-track,table')) continue;
    const kids = [...parent.children].filter(k => { const s = getComputedStyle(k); return seen(k) && s.display !== 'inline' && !['absolute','fixed','sticky'].includes(s.position); });
    for (let i = 0; i < kids.length; i++) for (let j = i + 1; j < kids.length; j++) {
      const a = kids[i].getBoundingClientRect(), b = kids[j].getBoundingClientRect();
      if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 2 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 2)
        out.push('overlap: ' + name(kids[i]) + ' and ' + name(kids[j]));
    }
  }
  return [...new Set(out)];
}"""
ROWS_JS = """() => [...document.querySelectorAll('.finding .frow')].map(row => {
  const x = [...row.querySelectorAll('.fmain,.frange,.fcheck')].map(n => n.getBoundingClientRect().left);
  return x.length ? Math.max(...x) - Math.min(...x) : 99; })"""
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
    SHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for w, h in SIZES:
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
                tag = f"{name} {w}x{h}"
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
                layout = page.evaluate(LAYOUT_JS)
                if layout:
                    fails.append(f"{tag}: layout: {layout[:6]}")
                if name == "home" and (w, h) in DESKTOP:
                    gaps = page.evaluate(ROWS_JS)
                    if not gaps or max(gaps) > 2:
                        fails.append(f"{tag}: finding rows do not line up: {gaps}")
                page.screenshot(path=str(SHOTS / f"{name}_{w}x{h}.png"), full_page=True)
                if (w, h) == (1440, 900):
                    shutil.copy(SHOTS / f"{name}_{w}x{h}.png", FIG / f"dashboard_v4_{name}_{w}.png")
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
        for w, h in SIZES:
            page.set_viewport_size({"width": w, "height": h})
            page.wait_for_timeout(500)
            if page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth") > 2:
                fails.append(f"plan with answers {w}x{h}: horizontal scroll")
            layout = page.evaluate(LAYOUT_JS)
            if layout:
                fails.append(f"plan with answers {w}x{h}: layout: {layout[:6]}")
            page.screenshot(path=str(SHOTS / f"plan_done_{w}x{h}.png"), full_page=True)
            if (w, h) == (1440, 900):
                shutil.copy(SHOTS / f"plan_done_{w}x{h}.png", FIG / f"dashboard_v4_plan_done_{w}.png")
        page.set_viewport_size({"width": 1280, "height": 800})
        if page.query_selector_all("#wealth-plot .main-svg") == []:
            fails.append("plan: the growth chart did not draw")
        # explorer click, Today slider and phase-explorer text must also be free of internal labels
        page.goto(f"{base}#research", wait_until="load")
        page.wait_for_selector(".quad", timeout=15000)
        page.click('.quad[data-v="Peak"]')
        page.wait_for_timeout(500)
        t = page.inner_text(".evidence")
        if FORBIDDEN.search(t) or re.search(r"\b[A-Z]{2,}_[A-Z]\b", t):
            fails.append(f"research evidence: internal label on screen: {t[:80]!r}")
        if len(page.query_selector_all(".strip .card")) != 3 or not page.query_selector_all("td.ph-on"):
            fails.append("research: choosing a phase did not fill the strip and mark its column")
        rows, tags = page.query_selector_all(".srow"), page.eval_on_selector_all(".srow .ptag", "n => n.map(x => x.textContent)")
        if len(rows) < 2 or len(tags) != len(rows) or set(tags) != {"Claim tested for this phase", "Related to this phase"}:
            fails.append(f"research: phase list should hold tested and related studies, each labelled: {len(rows)} rows, {set(tags)}")
        for w, h in SIZES:
            page.set_viewport_size({"width": w, "height": h})
            page.wait_for_timeout(300)
            if page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth") > 2:
                fails.append(f"research with a phase {w}x{h}: horizontal scroll")
            layout = page.evaluate(LAYOUT_JS)
            if layout:
                fails.append(f"research with a phase {w}x{h}: layout: {layout[:6]}")
            page.screenshot(path=str(SHOTS / f"research_phase_{w}x{h}.png"), full_page=True)
        page.goto(f"{base}#today?r=IN", wait_until="load")
        page.wait_for_selector("#mslider", timeout=15000)
        page.evaluate("const s=document.getElementById('mslider'); s.value=0; s.dispatchEvent(new Event('input'))")
        page.wait_for_timeout(400)
        t = page.inner_text("#page")
        if "January 2006" not in t:
            fails.append("today: the month slider did not move to January 2006")
        if FORBIDDEN.search(t):
            fails.append("today (January 2006): internal label on screen")
        # moving the month must not move the page: same width, and every block below the slider stays put
        tops = """() => ({ w: document.documentElement.scrollWidth, y: [...document.querySelectorAll('#page section, #page section .card, #page .slider')]
            .filter(n => !n.closest('.measure')).map(n => Math.round(n.getBoundingClientRect().top + window.scrollY)) })"""
        for w, h in sorted(DESKTOP):
            page.set_viewport_size({"width": w, "height": h})
            for name in ("ai", "today"):
                for region in ("US", "EU", "IN"):
                    page.goto(f"{base}#{name}?r={region}", wait_until="load")
                    page.wait_for_selector("#mslider", timeout=15000)
                    page.wait_for_timeout(1500)
                    top = int(page.get_attribute("#mslider", "max"))
                    first, worst = None, 0
                    for k in range(10):
                        page.evaluate(f"const s=document.getElementById('mslider'); s.value={round(k * top / 9)}; s.dispatchEvent(new Event('input'))")
                        page.wait_for_timeout(120)
                        now = page.evaluate(tops)
                        first = first or now
                        if now["w"] != first["w"] or len(now["y"]) != len(first["y"]):
                            worst = 999
                        else:
                            worst = max([worst] + [abs(a - b) for a, b in zip(now["y"], first["y"])])
                    if worst > 2:
                        fails.append(f"{name} {region} {w}x{h}: page moves {worst}px when the month changes")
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
