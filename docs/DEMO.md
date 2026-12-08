# 60-second demo (defense)

Start the site before the slot: `cd docs && python3 -m http.server 8765`, open http://localhost:8765,
profile **Balanced**. If anything fails, show the screenshots in `outputs/v2/figures/dashboard_*.png`
(same order as below; `dashboard_today_mobile.png` is the 375 px phone view).

| # | Click | Say (one sentence) | Fallback screenshot |
|---|---|---|---|
| 1 | **Today** (US selected; point at the three region tiles) | "For each region the human Lumholdt phase and the AI's turbulence probability sit side by side, and here is what each strategy holds this month because of them." | `dashboard_today.png` |
| 2 | **Human vs AI** → region **Europe** | "Same bands, data and costs: in Europe the AI tilts trail the human rules, and the bootstrap interval for that gap excludes zero, so it is not luck." | `dashboard_strategies.png` (US view; Europe numbers on the Evidence page) |
| 3 | **Regimes** → scroll to **Cross-region panel** | "The regions agree on the regime about three months in four, and when both are turbulent their equity markets move together, so diversification shrinks exactly when it is needed." | `dashboard_regimes.png` |
| 4 | **Evidence** (page title "Does the evidence agree?") | "Across the three hypotheses the AI is never clearly better: worse than the human read in Europe, no better in the US and India, and a placebo on pure noise shows what luck alone looks like." | `dashboard_evidence.png` |

Time check: about 15 seconds per stop. Do not switch profiles during the demo; every page follows the
profile chosen at the top.
