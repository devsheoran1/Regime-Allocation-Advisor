"""Validator for the Gemini "Today's view": one passing and five failing outputs (one per check).
Run: python -m tests.test_commentary_validator"""
import importlib.util
import json
from pathlib import Path

_spec = importlib.util.spec_from_file_location("make_commentary", Path(__file__).resolve().parents[1] / "docs" / "make_commentary.py")
mc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mc)

DATA = {
    "region": "Europe", "dates": {"signals_as_of": "27 Nov 2026", "holding_month": "Dec 2026"},
    "economy_phase_read_by_human_analyst": "Recovery", "markets_ai_turbulence_probability": "55%",
    "markets_reading": "Uncertain", "human_analyst_active_safety_switches": ["stress switch"],
    "equity_weight_today": {"Buy-and-hold": "45%", "Human analyst": "30%", "AI model": "38%", "Human + AI": "36%"},
}
GOOD = {"view": "On 27 Nov 2026 the economy reads Recovery, while the AI gives a 55% probability of turbulence. "
                "Equity is 45% for Buy-and-hold, 30% for the Human analyst, 38% for the AI model and 36% for Human + AI."}


def run(out):
    return mc.validate(json.dumps(out) if isinstance(out, dict) else out, DATA)


def bad(old, new):
    assert old in GOOD["view"], old
    return {"view": GOOD["view"].replace(old, new)}


def test():
    ok = run(GOOD)
    assert ok["passed"], ok
    cases = {
        "format": json.dumps({"today": GOOD["view"]}),                          # wrong field
        "numbers": bad("55%", "56%"),                                            # number not in DATA
        "banned": bad("Equity is", "Investors should note equity is"),
        "significance": bad("while the AI gives", "while the AI gives a statistically significant"),
        "length": bad("Equity is", "Equity is " + "and " * 30),                  # more than 50 words
    }
    for check, out in cases.items():
        res = run(out)
        failed = [c for c in mc.CHECKS if not res[c]["passed"]]
        assert not res["passed"] and check in failed, (check, res)
        if check != "format":                       # format failure skips the rest; the others fail alone
            assert failed == [check], (check, failed)
    assert run(bad("Equity is", "Positions follow. Equity is"))["length"]["passed"] is False   # three sentences
    # buy-and-hold is a strategy name, not advice; a bare "buy" is banned
    assert run(bad("Equity is", "Buy now: equity is"))["banned"]["passed"] is False
    print("test_commentary_validator: 1 passing and 5 failing examples behave as expected")


if __name__ == "__main__":
    test()
