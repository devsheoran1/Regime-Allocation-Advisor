# 60-second demo (defense)

Start the site before the slot: `cd docs && python3 -m http.server 8765`, open http://localhost:8765.
If anything fails, show the screenshots in `outputs/v2/figures/dashboard_v3_*.png` (same order).

| # | Click | Say (one sentence) | Fallback screenshot |
|---|---|---|---|
| 1 | **Landing** | "I gave a human macro framework and AI models the same money, limits and data, and asked which reads the market better." | `dashboard_v3_landing.png` |
| 2 | **Find your mix**, answer quickly (United States, then the third option each time, then "Up to 22%") | "Six questions put you in one of four risk profiles, and your largest tolerated decline caps it." | `dashboard_v3_quiz_result.png` |
| 3 | **See your options**, click **Human analyst** | "The human rules had a smaller drawdown than buy-and-hold, but ended with less money, and the risk-adjusted gaps are within chance." | `dashboard_v3_options_top.png`, `dashboard_v3_options_chart.png` |
| 4 | Scroll to **Market mood today** and the macro table | "Today the economy reads one way and markets another, and these are the public numbers behind it." | `dashboard_v3_options_mood.png`, `dashboard_v3_options_macro.png` |
| 5 | **The verdict**, open the second question | "The AI was never clearly better, and in Europe it was worse even at 99% confidence." | `dashboard_v3_verdict.png` |

Time check: about 12 seconds per stop.
