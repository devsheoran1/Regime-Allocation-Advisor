# 60-second demo (defense), dashboard v4

Start the site before the slot: `cd docs && python3 -m http.server 8765`, open http://localhost:8765.
If anything fails, show the screenshots in `outputs/v3/figures/dashboard_v4_*.png` (same order).

| # | Click | Say (one sentence) | Fallback screenshot |
|---|---|---|---|
| 1 | **Home**: the three framework cards | "Three classic frameworks, tested country by country: most claims hold only in part." | `dashboard_v4_home_1280.png` |
| 2 | One finding card ("Weak growth + rising prices: cash wins") | "This one holds in the US and Europe with a clear range, and not in India." | `dashboard_v4_home_1280.png` |
| 3 | **Your plan**: United States, 3 to 10 years, 25% | "Three questions give a Balanced profile; the tolerated decline sets the cap." | `dashboard_v4_plan_done_1280.png` |
| 4 | Scroll the growth chart and the three cards | "The base portfolio, and what the Cycle-based tilt and the AI would tilt today." | `dashboard_v4_plan_done_1280.png` |
| 5 | **Inside the AI**: shuffle test box | "Against 100 shuffled runs the AI's skill stands out only in the US, and only just." | `dashboard_v4_ai_1280.png` |

Time check: about 12 seconds per stop.
Side stops if there is time: **Today** (month slider, market snapshot tiles) and **Research** (phase explorer).
