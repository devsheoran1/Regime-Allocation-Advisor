# Dashboard (GitHub Pages site)

A static, read-only site over the frozen v2.1 results (commit a894a95). Plain HTML, CSS and JavaScript,
no build step; Plotly.js (basic bundle) loads from a CDN. It never recomputes a result.

## Run it locally

```bash
cd "/Users/dev/Desktop/IE - Masters/AI FOR FINANCE/Capstone/code/docs"
```

```bash
python3 -m http.server 8765
```

Then open http://localhost:8765 (if port 8765 is busy, use 8766 and open that port instead). (Opening `index.html` directly from disk does not work: browsers block
`fetch` of local files.)

## Publish on GitHub Pages

1. Put the repository URL into `REPO_URL` in `docs/build_data.py` (the footer link) and rebuild the data.
2. Push the repository, then on GitHub: **Settings → Pages → Build and deployment → Deploy from a branch → `main` / `/docs` → Save.**
3. The site appears at `https://<user>.github.io/<repo>/` after a minute. `docs/.nojekyll` stops Jekyll from processing the files.

## Rebuild the data and the commentary

```bash
python 08_download_macro.py            # only to refresh the public macro files in data/macro_snapshot/ (needs FRED_API_KEY)
python run_all.py --dashboard          # = python docs/build_data.py: copy frozen outputs to docs/data, licensing + size checks
python docs/make_commentary.py         # optional: Gemini "Today's view" (needs GEMINI_API_KEY in .env), then rerun --dashboard
python -m tests.test_commentary_validator
python docs/check_site.py              # headless checks + screenshots (needs Playwright with Chromium)
```

`build_data.py` fails if any JSON key is off its whitelist, if a long numeric series sits under a key
that is not a portfolio NAV, a regime probability, a Monte Carlo fan or a lab grid metric (so no raw
index levels or raw monthly returns of MSCI, NSE/Nifty, Nareit, Cboe or AQR series are published),
if a crisis return computed from the NAVs differs from the frozen sub-period table, if a file exceeds
5 MB, or if `docs/` exceeds 25 MB.

`check_site.py` checks every page at 1280 px and 375 px, the risk-profile quiz, that no internal label
is on screen, that every number came through `js/format.js`, that 30 random numbers trace to the data,
and the column badges for all 12 market and profile combinations.

## Pages

| Address | Page |
| --- | --- |
| `#home` | The question, three findings, market mood for the three markets |
| `#quiz` | Six questions, one per screen, giving a risk profile |
| `#options` | Four managed strategies and two benchmarks: table, evidence, growth chart, market mood, macro table, five-year range |
| `#verdict` | Four questions by three markets, with the numbers behind each answer |
| `#regimes`, `#bonds`, `#alts`, `#lab`, `#forward`, `#methods` | Explore the research |

The chosen market and profile are in the address (`?r=US&p=Balanced`), so links can be shared.

## Files

| Path | What it is |
| --- | --- |
| `index.html`, `css/site.css` | Page shell and styles |
| `js/format.js` | The only place numbers are formatted |
| `js/app.js`, `js/explore.js` | Guided pages and research pages (hash routing, data loaded on demand) |
| `data/*.json` | Built by `build_data.py` from `outputs/v2/dashboard` and `outputs/v2/tables` (plus v1 `t15a`) |
| `data/macro.json` | Public macro table, built by `macro_snapshot.py`; display only, feeds nothing |
| `data/commentary.json` | Gemini output with the full trace: model id, prompt, input and its SHA-256, raw outputs, validator results |
| `make_commentary.py` | Gemini call (temperature 0, JSON output) and the validator `validate(text_json, data_json)` |
| `check_site.py` | Headless QA; writes `outputs/v2/figures/dashboard_v3_*.png` |
| `DEMO.md` | 60-second click path for the defense |

## Design (D63, presentation only)

Inter with tabular figures; warm off-white page (#F7F6F3), white cards with 16 px radius; one accent,
navy #1F3A5F. Strategy colours are the same everywhere; benchmarks are dashed. Public names only on
screen: Buy-and-hold, Human analyst, AI model, Human + AI, 60/40, All-weather (the Methods page maps
them to the technical terms once). Header dates are read from the data. Every verdict word and every
summary sentence is computed from the data at render time. The Gemini text is display-only.
