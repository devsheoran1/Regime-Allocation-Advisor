"""No-look-ahead test (CP2 engineering rule).

Every input dated after t (daily prices, monthly series, macro rows published after t, ALFRED
vintages published after t) is replaced by noise. Every feature, signal, probability, volatility
forecast, regime probability and portfolio weight dated <= t must be unchanged.

    python -m tests.test_no_lookahead            # about 6 minutes
"""
import sys

import numpy as np
import pandas as pd

from src import engine as E
from src.bundle import load_bundle, perturb
from src.study import signals_and_models

T = pd.Timestamp("2016-06-15")


def _cmp(a, b, what, fails, tol=1e-9):
    a, b = a.align(b, join="outer")
    a, b = a.astype(float), b.astype(float)
    bad = ~(np.isclose(a.values, b.values, atol=tol, rtol=1e-9, equal_nan=True))
    n = int(bad.sum())
    print(f"  {what:55s} {'OK' if n == 0 else f'FAIL ({n} values differ)'}  [{a.size} values]")
    if n:
        fails.append(what)


def _num(df):
    return df.select_dtypes(include=[np.number, bool])


def run(t=T):
    B = load_bundle()
    A = signals_and_models(offset=2, B=B)
    Pb = signals_and_models(offset=2, B=perturb(B, t))
    dd = A["dd"][A["dd"] <= t]
    fails = []
    _cmp(A["mac"]["raw"].loc[dd], Pb["mac"]["raw"].loc[dd], "macro inputs (real-time values)", fails)
    _cmp(A["mac"]["z"].loc[dd], Pb["mac"]["z"].loc[dd], "macro expanding z-scores", fails)
    for r in A["mac"]["quadrants"]:
        _cmp(_num(A["mac"]["quadrants"][r]).loc[dd], _num(Pb["mac"]["quadrants"][r]).loc[dd], f"quadrant probabilities {r}", fails)
        same = (A["mac"]["quadrants"][r]["label"].loc[dd] == Pb["mac"]["quadrants"][r]["label"].loc[dd]).all()
        print(f"  {'quadrant labels ' + r:55s} {'OK' if same else 'FAIL'}")
        if not same:
            fails.append(f"labels {r}")
        _cmp(_num(A["mac"]["survey"][r]).loc[dd], _num(Pb["mac"]["survey"][r]).loc[dd], f"survey rule {r}", fails)
        _cmp(A["reg"][r]["p_turb"].loc[dd], Pb["reg"][r]["p_turb"].loc[dd], f"GMM P(turbulent) {r}", fails)
        _cmp(A["reg"][r]["vix25"].loc[dd], Pb["reg"][r]["vix25"].loc[dd], f"VIX > 25 rule {r}", fails)
    sel = lambda df: df[df.index.get_level_values("date") <= t]
    _cmp(sel(A["tech"]), sel(Pb["tech"]), "technical features (all buckets)", fails)
    feats = [c for c in A["P"].columns if c not in ("y", "ret_next", "cash_next", "close", "bucket", "st_quad")]
    _cmp(sel(A["P"][feats]), sel(Pb["P"][feats]), "probability-model features and twin states", fails)
    pc = ["tw_mom", "tw_faber", "tw_quad", "twin", "LR", "GBM", "ensemble_raw", "p_final"]
    _cmp(sel(A["probs"][pc]), sel(Pb["probs"][pc]), "P(beats cash): twins, logistic, GBM, ensemble", fails)
    vc = ["EWMA", "HAR", "GBM", "Chronos", "ML_gated"]
    _cmp(sel(A["vols"][vc]), sel(Pb["vols"][vc]), "vol forecasts: EWMA, HAR, GBM, Chronos, gated", fails)
    ga, gb = A["pgate"][A["pgate"]["year"] <= t.year], Pb["pgate"][Pb["pgate"]["year"] <= t.year]
    _cmp(_num(ga), _num(gb), "probability ML gate decisions", fails)
    ga, gb = A["vgate"][A["vgate"]["year"] <= t.year], Pb["vgate"][Pb["vgate"]["year"] <= t.year]
    _cmp(_num(ga), _num(gb), "volatility ML gate decisions", fails)
    od = dd[dd >= pd.Timestamp("2005-12-01")]
    for kind in ["GLOBAL", "US", "EU", "IN"]:
        ca = E.Context(A["U"], A["dd"], A["probs"], A["vols"], A["reg"], kind)
        cb = E.Context(Pb["U"], Pb["dd"], Pb["probs"], Pb["vols"], Pb["reg"], kind)
        for p in E.PROFILES:
            for st in range(5):
                wa = pd.DataFrame({d: E.profile_weights(ca, d, p, st)[0] for d in od}).T
                wb = pd.DataFrame({d: E.profile_weights(cb, d, p, st)[0] for d in od}).T
                _cmp(wa, wb, f"weights {kind} {p} step {st}", fails)
            if kind == "GLOBAL":
                for kw in [dict(vt="whole"), dict(vt="none"), dict(no_leverage=True)]:
                    wa = pd.DataFrame({d: E.profile_weights(ca, d, p, 4, **kw)[0] for d in od}).T
                    wb = pd.DataFrame({d: E.profile_weights(cb, d, p, 4, **kw)[0] for d in od}).T
                    _cmp(wa, wb, f"weights {kind} {p} Full {kw}", fails)
        if kind == "GLOBAL":
            for st in range(5):
                wa = pd.DataFrame({d: E.rp_weights(ca, d, st)[0] for d in od}).T
                wb = pd.DataFrame({d: E.rp_weights(cb, d, st)[0] for d in od}).T
                _cmp(wa, wb, f"weights risk parity step {st}", fails)
    # the perturbation must actually bite after t (otherwise the test proves nothing)
    later = A["dd"][A["dd"] > t]
    moved = not np.allclose(A["probs"].loc[later, "p_final"].values, Pb["probs"].loc[later, "p_final"].values)
    print(f"  {'sanity: signals after t DO change':55s} {'OK' if moved else 'FAIL'}")
    if not moved:
        fails.append("perturbation had no effect")
    return fails


def test_no_lookahead():
    assert run() == []


if __name__ == "__main__":
    f = run()
    print("\nNO-LOOK-AHEAD TEST:", "PASSED" if not f else f"FAILED: {f}")
    sys.exit(1 if f else 0)
