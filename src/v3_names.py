"""v3 display names (DECISIONS D68, D75). One place, so a rename is a one-line change.

Internal keys stay D27's (Recovery, Overheat, Stagflation, Reflation); the UI shows DISPLAY only.
A quadrant is a state of the D27 growth and inflation scores, not an NBER-dated recession.
"""

QUADS = ["Recovery", "Overheat", "Stagflation", "Reflation"]            # D27 internal keys
DISPLAY = {"Recovery": "Recovery", "Overheat": "Expansion", "Stagflation": "Peak", "Reflation": "Recession"}
CLOCK_TERM = {"Recovery": "Recovery", "Overheat": "Overheat", "Stagflation": "Stagflation", "Reflation": "Reflation"}
AXES = {"Recovery": ("up", "down"), "Overheat": ("up", "up"), "Stagflation": ("down", "up"),
        "Reflation": ("down", "down")}                                    # (growth, inflation)
STAGE = {"Recovery": "trough to early cycle", "Overheat": "mid to late cycle",
         "Stagflation": "late cycle to contraction", "Reflation": "contraction to trough"}

# output-gap rule states (v2 S1, D41): shown only as "OG cycle: ..." in strategy detail
OG_PHASES = ["Recovery", "Expansion", "Slowdown", "Downturn"]
OG_LABEL = {p: f"OG cycle: {p}" for p in OG_PHASES}

# public strategy names (the UI never shows S-numbers)
STRATEGY = {"S0": "Buy-and-hold", "S1": "Output-gap cycle rules", "S2": "AI model (v2)",
            "clock": "Clock rules", "ai_on": "AI ranking, always on", "ai_gate": "AI ranking, with safety gate",
            "perfect": "Perfect foresight (upper bound)", "half": "Half foresight (upper bound)",
            "60/40": "60/40", "div": "Diversified 60/20", "perm": "Permanent Portfolio (Browne)",
            "aw": "All Weather (Bridgewater-style)", "aw_unlev": "All Weather (Bridgewater-style), unlevered",
            "1/N": "1/N", "rp": "Risk parity"}

# assets (public names)
ASSET = {"EQ": "Home equity", "BD_S": "Short government bonds", "BD_M": "Medium government bonds",
         "BD_L": "Long government bonds", "DUR": "Long minus short bonds", "COMM": "Commodities", "GOLD": "Gold",
         "ALT": "Alternatives", "CASHRISK": "Cash versus risky assets", "RE": "US real estate (REITs)",
         "CASH": "Cash"}

# D75: FRED INDIR3TIB01STM is the OECD 3-month interbank rate, not a 91-day T-bill
INDIA_CASH_LABEL = "3-month interbank rate (OECD, via FRED)"
PROJECT_LABEL = "post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0)"


def dq(q):
    """Display name of an internal quadrant key (non-quadrant labels pass through)."""
    return DISPLAY.get(q, q)
