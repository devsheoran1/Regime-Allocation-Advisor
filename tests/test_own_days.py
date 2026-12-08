"""D52: a single holiday NaN must not blank more than that one day of a 21-day rolling output.
Run: python -m tests.test_own_days"""
import numpy as np
import pandas as pd

from src.signals import _eq_inputs, on_own_days


def test():
    cal = pd.bdate_range("2020-01-01", periods=300)
    px = pd.Series(100 * np.exp(np.cumsum(np.random.default_rng(0).normal(0, 0.01, len(cal)))), index=cal)
    hol = cal[150]
    px[hol] = np.nan
    old = _eq_inputs(px, cal, own_days=False)
    new = _eq_inputs(px, cal, own_days=True)
    warm = cal[cal > cal[30]]                    # past the 21-day warm-up
    assert old.loc[warm].isna().any(axis=1).sum() > 1          # the v1 path blanks ~22 rows
    assert new.loc[warm].isna().any(axis=1).sum() == 0         # the fix fills the holiday from the day before
    assert (new.loc[hol] == new.loc[cal[149]]).all()
    # the generic helper on a plain 21-day rolling window: at most the one holiday can be blank
    rv = on_own_days(px, lambda p: (p.pct_change() ** 2).rolling(21).mean(), cal)
    assert rv.loc[warm].isna().sum() <= 1
    # trading days away from the holiday equal a series that never had it
    clean = px.drop(hol)
    ref = _eq_inputs(clean, clean.index, own_days=False)
    assert np.allclose(new.drop(hol).loc[warm.drop(hol)], ref.loc[warm.drop(hol)])
    print("test_own_days: 5 checks passed")


if __name__ == "__main__":
    test()
