# Dashboard (GitHub Pages site)

A static, read-only site over the frozen v2.1 results (commit a894a95). Plain HTML, CSS and JavaScript,
no build step; Plotly.js (basic bundle) loads from a CDN. It never recomputes a result.

## Run it locally

```bash
cd docs
python -m http.server 8000
```

Then open http://localhost:8000. (Opening `index.html` directly from disk does not work: browsers block
`fetch` of local files.)

## Publish on GitHub Pages

1. Put the repository URL into `REPO_URL` in `docs/build_data.py` (the footer link) and rebuild the data.
2. Push the repository, then on GitHub: **Settings → Pages → Build and deployment → Deploy from a branch → `main` / `/docs` → Save.**
3. The site appears at `https://<user>.github.io/<repo>/` after a minute. `docs/.nojekyll` stops Jekyll from processing the files.

## Rebuild the data and the commentary

```bash
python run_all.py --dashboard          # = python docs/build_data.py: copy frozen outputs to docs/data, licensing + size checks
python docs/make_commentary.py         # optional: Gemini summary (needs GEMINI_API_KEY in .env), then rerun --dashboard
python -m tests.test_commentary_validator
python docs/check_site.py              # Playwright: every tab, console errors, quiz, screenshots, number spot check, phone width
```

`build_data.py` fails if any JSON key is off its whitelist, if a long numeric series sits under a key
that is not a portfolio NAV, a regime probability, a Monte Carlo fan or a lab grid metric (so no raw
index levels or raw monthly returns of MSCI, NSE/Nifty, Nareit, Cboe or AQR series are published),
if a file exceeds 5 MB, or if `docs/` exceeds 25 MB.

## Files

| Path | What it is |
| --- | --- |
| `index.html`, `css/style.css`, `js/app.js` | The site (nine pages, hash routing, lazy-loaded data per tab) |
| `data/*.json` | Built by `build_data.py` from `outputs/v2/dashboard` and `outputs/v2/tables` (plus v1 `t15a` for the appendix) |
| `data/commentary.json` | Gemini output with the full trace: model id, prompt, input and its SHA-256, raw outputs, validator results |
| `build_data.py` | Data build, licensing whitelist, size checks |
| `make_commentary.py` | Gemini call (temperature 0, JSON output) and the validator `validate(text_json, data_json)` |
| `check_site.py` | Headless QA; writes `outputs/v2/figures/dashboard_*.png` |
| `DEMO.md` | 60-second click path for the defense |

Header dates (market data, signals, backtest window) are read from the data, never typed. Every
"What it means" sentence is a template filled from the JSON at render time. The Gemini text is
display-only: it never feeds data, signals, weights or results.
