"""Validator for the Gemini dashboard commentary: one passing and five failing outputs (one per check).
Run: python -m tests.test_commentary_validator"""
import importlib.util
import json
from pathlib import Path

_spec = importlib.util.spec_from_file_location("make_commentary", Path(__file__).resolve().parents[1] / "docs" / "make_commentary.py")
mc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mc)

DATA = {
    "region": "Europe", "investor_profile": "Balanced",
    "as_of": {"signals_date": "27 Nov 2026", "holding_month": "Dec 2026", "backtest_window": "Jan 2006 to Nov 2026"},
    "human_framework": {"current_phase": "Recovery"},
    "ai_model": {"probability_of_turbulent_regime": "55%", "reading": "turbulent"},
    "strategies": [{"code": "S0", "name": "Buy-and-hold", "equity_weight_today": "45%", "sharpe_ratio": "0.43", "max_drawdown": "-34.1%"},
                   {"code": "S1", "name": "Human rules", "equity_weight_today": "55%", "sharpe_ratio": "0.57", "max_drawdown": "-22.9%"},
                   {"code": "S2", "name": "AI", "equity_weight_today": "38%", "sharpe_ratio": "0.46", "max_drawdown": "-31.0%"}],
    "differences": [
        {"name": "AI minus human rules (S2 - S1), Sharpe ratio", "value": "-0.112", "ci_level": "90%", "ci_low": "-0.176",
         "ci_high": "-0.036", "ci_excludes_zero": True, "keywords": [["ai", "s2"], ["human", "s1"]]},
        {"name": "Human rules minus buy-and-hold (S1 - S0), Sharpe ratio", "value": "+0.140", "ci_level": "90%", "ci_low": "-0.010",
         "ci_high": "+0.290", "ci_excludes_zero": False, "keywords": [["human", "s1"], ["buy-and-hold", "s0"]]},
    ],
}
GOOD = {
    "today": "On 27 Nov 2026 the human framework reads Recovery, while the AI gives a 55% probability of a turbulent regime. "
             "Equity is 45% under buy-and-hold, 55% under the human rules and 38% under the AI. "
             "This describes positions for Dec 2026 and says nothing about future returns.",
    "backtest": "From Jan 2006 to Nov 2026 the human rules had the best Sharpe ratio (return per unit of risk), 0.57, with a "
                "maximum drawdown (worst fall from a peak) of -22.9%. The AI trailed the human rules by -0.112, and this gap is "
                "statistically clear. Against buy-and-hold, the human rules gained +0.140, which is within the range of chance. "
                "In this sample, the codified human rules held up better than the AI.",
}


def run(out):
    return mc.validate(json.dumps(out) if isinstance(out, dict) else out, DATA)


def bad(field, old, new):
    o = dict(GOOD)
    assert old in o[field], old
    o[field] = o[field].replace(old, new)
    return o


def test():
    ok = run(GOOD)
    assert ok["passed"], ok
    cases = {
        "format": json.dumps({"today": GOOD["today"]}),                                        # missing field
        "numbers": bad("backtest", "0.57,", "0.6,"),                                             # rounded number
        "banned": bad("today", "says nothing about future returns", "investors should hold equity"),
        "significance": bad("backtest", "which is within the range of chance", "which is statistically significant"),
        "length": bad("backtest", "In this sample,", "In this sample, " + "and " * 60),
    }
    for check, out in cases.items():
        res = run(out)
        failed = [c for c in mc.CHECKS if not res[c]["passed"]]
        assert not res["passed"] and check in failed, (check, res)
        if check != "format":                       # format failure skips the rest; the others fail alone
            assert failed == [check], (check, failed)
    # buy-and-hold is a strategy name, not advice; a bare "buy" is banned
    assert run(bad("today", "Equity is", "Buy equity is"))["banned"]["passed"] is False
    print("test_commentary_validator: 1 passing and 5 failing examples behave as expected")


if __name__ == "__main__":
    test()
