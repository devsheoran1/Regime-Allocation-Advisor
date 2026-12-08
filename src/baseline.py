"""Daily returns of the original (CP0) study, kept as the 'baseline_v1' benchmark.

Runs the untouched CP0 code path (run_all.run_universe on data/prices_daily.csv) once and caches
the daily net returns of its strategies in outputs/baseline_v1/returns_daily.csv.
"""
import pandas as pd

from . import config as C

PATH = C.OUT / "baseline_v1" / "returns_daily.csv"


def baseline_returns(rebuild=False):
    if PATH.exists() and not rebuild:
        return pd.read_csv(PATH, index_col=0, parse_dates=True)
    import run_all
    from .data import load_prices
    core = run_all.run_universe(load_prices(), C.CORE, "core", {})
    df = pd.DataFrame(core["R"])
    df["rf"] = core["rf_"]
    PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(PATH)
    return df


if __name__ == "__main__":
    print(baseline_returns(rebuild=True).tail())
