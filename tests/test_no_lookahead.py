"""No-look-ahead test (CP2 engineering rule).

Every input dated after t (daily prices, monthly series, macro rows published after t, ALFRED
vintages published after t) is replaced by noise. Every feature, signal, probability, volatility
forecast, regime probability and portfolio weight dated <= t must be unchanged.

    python -m tests.test_no_lookahead            # about 6 minutes
    python -m tests.test_no_lookahead --v2       # v2 signals, SAA reviews and weights (D35-D48)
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


def run_v2(t=T):
    """v2 (DECISIONS D35-D48): every v2 signal, model output, SAA review and weight dated <= t."""
    from src import v2_data as V, v2_signals as SG, v2_engine as EN
    from src.v2_study import signals_v2, all_weights
    B = V.load_bundle_v2(load_bundle())
    A = signals_v2(B)
    Pb = signals_v2(perturb(B, t))
    dd = A["dd"][A["dd"] <= t]
    od = A["od"][A["od"] <= t]
    fails = []
    sel = lambda df: df[df.index.get_level_values("date") <= t]
    for r in V.REGIONS:
        _cmp(A["preg"][r]["p_turb"].loc[dd], Pb["preg"][r]["p_turb"].loc[dd], f"v2 GMM P(turbulent) {r}", fails)
        _cmp(_num(A["eqs"][r]).loc[dd], _num(Pb["eqs"][r]).loc[dd], f"v2 stress / trend inputs {r}", fails)
        _cmp(_num(A["S1"][r]).loc[dd], _num(Pb["S1"][r]).loc[dd], f"v2 S1 human scores {r}", fails)
        same = (A["S1"][r]["phase"].loc[dd] == Pb["S1"][r]["phase"].loc[dd]).all()
        print(f"  {'v2 human phase labels ' + r:55s} {'OK' if same else 'FAIL'}")
        if not same:
            fails.append(f"v2 phases {r}")
        pc = ["tw_mom", "tw_faber", "tw_quad", "twin", "LR", "GBM", "p_ai", "ml_always_raw"]
        _cmp(sel(A["probs"][r][pc]), sel(Pb["probs"][r][pc]), f"v2 AI probabilities (twins, LR, GBM, gated) {r}", fails)
        _cmp(_num(A["S2"][r]).loc[dd], _num(Pb["S2"][r]).loc[dd], f"v2 S2 AI scores {r}", fails)
        _cmp(A["S3"][r].loc[dd], Pb["S3"][r].loc[dd], f"v2 S3 combined scores {r}", fails)
        vc = ["EWMA", "HAR", "GBM", "ML_gated"]
        _cmp(sel(A["vols"][r][vc]), sel(Pb["vols"][r][vc]), f"v2 vol forecasts {r}", fails)
        for tg in EN.TOGGLES:
            for p in EN.PROFILES:
                rv = [d for d in A["saa"][(r, tg)][p] if d <= t]
                wa = pd.DataFrame({d: A["saa"][(r, tg)][p][d][0] for d in rv}).T
                wb = pd.DataFrame({d: Pb["saa"][(r, tg)][p][d][0] for d in rv}).T
                _cmp(wa, wb, f"v2 SAA reviews {r} {p} toggle {tg}", fails)
                Wa, Wb = all_weights(A, r, p, od, tg), all_weights(Pb, r, p, od, tg)
                for st in EN.STRATS:
                    _cmp(Wa[st], Wb[st], f"v2 weights {r} {p} {st} toggle {tg}", fails)
        for b in EN.BENCH:
            wa = pd.DataFrame({d: EN.bench_weights(A["VU"], r, b, A["rinp"][r][d]) for d in od}).T
            wb = pd.DataFrame({d: EN.bench_weights(Pb["VU"], r, b, Pb["rinp"][r][d]) for d in od}).T
            _cmp(wa, wb, f"v2 benchmark weights {r} {b}", fails)
    for nm, key in [("probability", "pgate"), ("volatility", "vgate")]:
        ga, gb = A[key][A[key]["year"] <= t.year], Pb[key][Pb[key]["year"] <= t.year]
        _cmp(_num(ga).reset_index(drop=True), _num(gb).reset_index(drop=True), f"v2 {nm} gate decisions (all regions)", fails)
    ma, mb = SG.markov_probs(A["VU"], A["dd"]), SG.markov_probs(Pb["VU"], Pb["dd"])
    for r in V.REGIONS:
        _cmp(ma[r][0].loc[dd], mb[r][0].loc[dd], f"v2 Markov switching P(high var) {r}", fails)
    later = A["dd"][A["dd"] > t]
    moved = not np.allclose(A["preg"]["EU"]["p_turb"].loc[later].values, Pb["preg"]["EU"]["p_turb"].loc[later].values,
                            equal_nan=True)
    print(f"  {'sanity: v2 signals after t DO change':55s} {'OK' if moved else 'FAIL'}")
    if not moved:
        fails.append("v2 perturbation had no effect")
    return fails


def run_v3(t=T):
    """v3 (DECISIONS D70-D81): every v3 feature, model score, gate state, quadrant verdict and strategy weight dated <= t
    must be unchanged when everything published after t is replaced by noise (v2 bundle, BIS and Eurostat, OECD CLI)."""
    from src import v3_features as F, v3_engine as E, v3_strategies as ST, v3_study as V3
    from src.v2_study import signals_v2
    from src import v2_data as V
    B = V.load_bundle_v2(load_bundle())
    ex = F.load_extra()
    A = signals_v2(B)
    Pb = signals_v2(perturb(B, t))
    exb = F.perturb_extra(ex, t)
    FA, FB = F.build(A, ex), F.build(Pb, exb)
    fails = []
    dd = A["dd"][A["dd"] <= t]
    od = [i for i, d in enumerate(A["dd"]) if d in set(A["od"]) and d <= t]
    od_dates = A["dd"][od]
    for r in V.REGIONS:
        _cmp(_num(FA["date"][r]).loc[dd], _num(FB["date"][r]).loc[dd], f"v3 date features {r}", fails, tol=1e-9)
        for k in FA["asset"][r]:
            _cmp(FA["asset"][r][k].loc[dd], FB["asset"][r][k].loc[dd], f"v3 asset feature {k} {r}", fails, tol=1e-9)
    kinds = ["ridge", "gbm"]
    for ri, r in enumerate(V.REGIONS):
        PA, PB = E.Panel(A, FA, r, 3), E.Panel(Pb, FB, r, 3)
        ens = []
        for mi, k in enumerate(kinds):
            sa, *_ = E.walk_forward(PA, k, ri, mi, od)
            sb, *_ = E.walk_forward(PB, k, ri, mi, od)
            ens.append((sa, sb))
            _cmp(pd.DataFrame(sa[od]), pd.DataFrame(sb[od]), f"v3 model scores {k} {r} (dates <= t)", fails, tol=1e-7)
        ea, eb = E.ensemble([x[0] for x in ens]), E.ensemble([x[1] for x in ens])
        _cmp(pd.DataFrame(ea[od]), pd.DataFrame(eb[od]), f"v3 ensemble scores {r}", fails, tol=1e-7)
        cva, cvb = ST.ClockVerdicts(A, r), ST.ClockVerdicts(Pb, r)
        for d in od_dates:
            if cva.at(d) != cvb.at(d):
                fails.append(f"clock verdicts {r} {d.date()}")
                break
        else:
            print(f"  {'v3 Clock verdicts ' + r + ' (every decision date)':55s} OK")
        for p in ["Balanced"]:
            Wa = ST.weights_frame(A, r, p, od_dates, lambda d: ST.clock_score({q: float(A["mac"]["quadrants"][r].loc[d, f"p_{q}"]) for q in ST.QUADS}, set()))
            Wb = ST.weights_frame(Pb, r, p, od_dates, lambda d: ST.clock_score({q: float(Pb["mac"]["quadrants"][r].loc[d, f"p_{q}"]) for q in ST.QUADS}, set()))
            _cmp(Wa, Wb, f"v3 Clock weights {r} {p}", fails, tol=1e-9)
            ga = ST.all_weather(A, r, p, od_dates, levered=True)[0]
            gb = ST.all_weather(Pb, r, p, od_dates, levered=True)[0]
            _cmp(ga, gb, f"v3 All Weather weights {r} {p}", fails, tol=1e-9)
            Ga = {d: ST.gate_open(E.ic_series(PA, ea, od).dropna(), d, A["dd"]) for d in od_dates}
            Gb = {d: ST.gate_open(E.ic_series(PB, eb, od).dropna(), d, Pb["dd"]) for d in od_dates}
            same = all(Ga[d] == Gb[d] for d in od_dates)
            print(f"  {'v3 safety gate states ' + r:55s} {'OK' if same else 'FAIL'}")
            if not same:
                fails.append(f"gate {r}")
    later = A["dd"][A["dd"] > t]
    moved = not np.allclose(FA["date"]["US"].loc[later, "p_turb"].values, FB["date"]["US"].loc[later, "p_turb"].values, equal_nan=True)
    print(f"  {'sanity: v3 features after t DO change':55s} {'OK' if moved else 'FAIL'}")
    if not moved:
        fails.append("v3 perturbation had no effect")
    return fails


def test_no_lookahead():
    assert run() == []


def test_no_lookahead_v2():
    assert run_v2() == []


if __name__ == "__main__":
    f = run_v3() if "--v3" in sys.argv else (run_v2() if "--v2" in sys.argv else run())
    print("\nNO-LOOK-AHEAD TEST:", "PASSED" if not f else f"FAILED: {f}")
    sys.exit(1 if f else 0)
