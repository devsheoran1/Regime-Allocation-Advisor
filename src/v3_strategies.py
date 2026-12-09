"""v3 strategies (DECISIONS D73, D76, D78d): tilt mechanics, Clock rules, AI ranking (always on, with safety gate),
Perfect and Half foresight, All Weather (Bridgewater-style). One window for everything: holding months Jan 2006 - Nov 2026 (D76).
Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0).

Weights are decided at a decision date d (D25) from data dated <= d and held over the next month. Every statistic a strategy
uses (quadrant verdicts, sensitivities, IC gate) is computed on an expanding window ending at d.
"""
import numpy as np
import pandas as pd

from . import v2_engine as EN
from .engine import backtest
from .portfolio import erc_weights
from .v3_engine import ASSETS5
from .v3_quadrants import QUADS, analyse, build_region, verdict

PROFILES = EN.PROFILES
CLOCK_M = {"Recovery": {"EQ": 1.0}, "Overheat": {"COMM": 1.0}, "Stagflation": {"EQ": -1.0}, "Reflation": {"BD": 1.0}}
CLAIM = {"Recovery": ("EQ", "Recovery"), "Overheat": ("COMM", "Overheat"), "Stagflation": ("CASHRISK", "Stagflation"),
         "Reflation": ("BD_HOME", "Reflation")}          # D69h C1-C4
TILT_LIMIT = {"COMM": 0.05, "GOLD": 0.05, "ALT": 0.05}


# ============================================================================ tilt mechanics (D73b)
def apply_tilts(base, score, profile, bonds):
    """base: SAA weights incl. CASH; score: dict asset(EQ, BD, COMM, GOLD, ALT) -> [-1, 1]. Returns weights incl. CASH."""
    band = PROFILES[profile][3]
    lim = {"EQ": band, "BD": band, **TILT_LIMIT}
    w = {a: v for a, v in base.items() if a != "CASH"}
    tilt = {a: lim[a] * float(np.clip(score.get(a, 0.0), -1, 1)) for a in ASSETS5}
    w["EQ"] = max(w["EQ"] + tilt["EQ"], 0.0)
    for a in ("COMM", "GOLD", "ALT"):
        w[a] = float(np.clip(w[a] + tilt[a], 0.0, EN.REAL_MAX))
    sleeve = sum(base[b] for b in bonds)
    new_sleeve = max(sleeve + tilt["BD"], 0.0)
    for b in bonds:
        w[b] = new_sleeve / len(bonds) if sleeve <= 0 else base[b] * new_sleeve / sleeve
    excess = sum(w.values()) - 1                                          # cash would be negative: scale positive tilts down (D41)
    if excess > 1e-12:
        bd_new = sum(w[b] for b in bonds)
        cur = {"EQ": w["EQ"], "BD": bd_new, "COMM": w["COMM"], "GOLD": w["GOLD"], "ALT": w["ALT"]}
        b0 = {"EQ": base["EQ"], "BD": sleeve, "COMM": base["COMM"], "GOLD": base["GOLD"], "ALT": base["ALT"]}
        pos = {a: cur[a] - b0[a] for a in ASSETS5 if cur[a] > b0[a]}
        tot = sum(pos.values())
        f = max(0.0, 1 - excess / tot) if tot > 0 else 1.0
        for a, dv in pos.items():
            new = b0[a] + dv * f
            if a == "BD":
                for b in bonds:
                    w[b] = base[b] * new / sleeve if sleeve > 0 else new / len(bonds)
            else:
                w[a] = new
    w["CASH"] = 1 - sum(w.values())
    return w


# ============================================================================ expanding-window verdicts for Clock rules (D69j)
class ClockVerdicts:
    """Verdicts of C1-C4 for one region, recomputed at every December decision date on labelled months whose holding month
    closed before that date; held for the next 12 decisions. 'insufficient' keeps the tilt on; only 'fails' switches it off."""

    def __init__(self, S, r, B=2000):
        self.D, self.X = build_region(S, r)
        self.r, self.B, self.cache = r, B, {}

    def at(self, d):
        dec = d if d.month == 12 else pd.Timestamp(year=d.year - (d.month != 12), month=12, day=1)
        key = dec.year if d.month == 12 else d.year - 1
        if key not in self.cache:
            self.cache[key] = self._compute(pd.Timestamp(year=key, month=12, day=1))
        return self.cache[key]

    def _compute(self, dec):
        from .v3_quadrants import REGIONS, _members
        r, D, X = self.r, self.D, self.X
        closed = D.index < dec.to_period("M")                    # holding month before the month of the December decision date
        bd = "BD_L" if r == "IN" else "BD_M"
        ri = REGIONS.index(r)
        out = {}
        for q, (asset, key) in CLAIM.items():
            col = bd if asset == "BD_HOME" else asset
            ok = closed & (~D["stale"].values) & np.isin(D["lab"].values, QUADS) & X[col].notna().values
            if ok.sum() < 36:
                out[q] = "insufficient"
                continue
            lab, P = D["lab"].values[ok], D[[f"p_{k}" for k in QUADS]].values[ok]
            M = _members(lab, P, "hard")
            pos = np.array([p.ordinal for p in D.index[ok]])
            seed = 6000 + 100 * ri + ["EQ", "BD_S", "BD_M", "BD_L", "DUR", "COMM", "GOLD", "ALT", "CASHRISK", "RE"].index(col)
            rows = analyse(X[col].values[ok], M, M, pos, seed, self.B)
            row = [x for x in rows if x["key"] == key][0]
            out[q] = verdict(row, +1)
        return out


# ============================================================================ scores -> weights
def clock_score(p, off):
    """p: dict quadrant -> probability; off: set of quadrants whose tilt is switched off."""
    s = {a: 0.0 for a in ASSETS5}
    for q in QUADS:
        if q in off:
            continue
        for a, v in CLOCK_M[q].items():
            s[a] += p[q] * v
    return s


def ai_score(row, elig):
    """Ensemble scores (5,) with NaN where not eligible -> demeaned, divided by the largest absolute value."""
    s = np.where(elig & np.isfinite(row), row, np.nan)
    if np.isfinite(s).sum() < 2:
        return {a: 0.0 for a in ASSETS5}
    s = s - np.nanmean(s)
    m = np.nanmax(np.abs(s))
    if m <= 0:
        return {a: 0.0 for a in ASSETS5}
    s = s / m
    return {a: (0.0 if np.isnan(v) else float(v)) for a, v in zip(ASSETS5, s)}


def weights_frame(S, r, profile, dates, scorefn):
    """DataFrame (dates x sub-assets, no CASH) of strategy weights; scorefn(d) -> score dict (or None for Buy-and-hold)."""
    VU = S["VU"]
    bonds = VU.bonds(r)
    saa_p = S["saa"][(r, "a")][profile]
    rows = {}
    for d in dates:
        base = EN.saa_at(saa_p, d)
        sc = scorefn(d)
        w = dict(base) if sc is None else apply_tilts(base, sc, profile, bonds)
        rows[d] = {a: v for a, v in w.items() if a != "CASH"}
    return pd.DataFrame(rows).T.fillna(0.0)


def run_bt(S, r, W, cost_bps=10):
    R = S["VU"].R[r]
    return backtest(W, R, R["CASH"], cost_bps=cost_bps)


# ============================================================================ gate (D73f)
def gate_open(ic, d_index, dd, h=3, n=36):
    """ic: Series of realised rank ICs indexed by decision date (OOS ensemble scores). Open at date d only if the latest n ICs whose
    3-month target closed before d (m_s <= m_d - h - 1) have mean > 0 and Newey-West (lag h-1) t > 1."""
    m_d = d_index.to_period("M")
    ok = ic.dropna()
    ok = ok[[x.to_period("M") <= m_d - h - 1 for x in ok.index]]
    if len(ok) < n:
        return False
    x = ok.iloc[-n:].values
    if x.mean() <= 0:
        return False
    import statsmodels.api as sm
    res = sm.OLS(x, np.ones(n)).fit(cov_type="HAC", cov_kwds={"maxlags": h - 1})
    return bool(res.tvalues[0] > 1)


# ============================================================================ All Weather (D73i, D78d)
def all_weather(S, r, profile, dates, levered=True):
    """Weights frame (non-cash legs; leverage means a sum above 1) and a log of the construction path used each month."""
    VU = S["VU"]
    D, X = build_region(S, r)                                              # holding-month outcomes and scores at the decision date
    bonds = VU.bonds(r)
    R = VU.R[r]
    M = pd.DataFrame({"EQ": R["EQ"], "BD": R[bonds].mean(axis=1, skipna=False), "COMM": R["COMM"], "GOLD": R["GOLD"]})
    ex = M.sub(R["CASH"], axis=0)
    sig_t = PROFILES[profile][0]
    quad = S["mac"]["quadrants"][r]
    rows, log = {}, {}
    for d in dates:
        m = d.to_period("M")
        past = ex[ex.index < m]                                           # complete months before d
        avail = [a for a in ex.columns if past[a].dropna().shape[0] >= 36]
        # sensitivities: next-month excess return (holding month m_s + 1 <= m - 1) on the scores at decision date s
        hist = D[(D.index <= m - 1)]                                      # holding months already closed (index = holding month)
        ok_s = ~hist["stale"].values & hist["growth_score"].notna().values & hist["infl_score"].notna().values
        betas, path = {}, "all weather"
        if len(avail) == 4 and ok_s.sum() >= 36:
            for a in avail:
                y = ex[a].reindex(hist.index).values
                ok = ok_s & np.isfinite(y)
                if ok.sum() < 36:
                    betas = {}
                    break
                Z = np.column_stack([np.ones(ok.sum()), hist["growth_score"].values[ok], hist["infl_score"].values[ok]])
                b = np.linalg.lstsq(Z, y[ok], rcond=None)[0]
                betas[a] = (b[1], b[2])
        w_unit = None
        if len(betas) == 4:
            vol = past[avail].iloc[-36:].std() * np.sqrt(12)
            baskets = {}
            for q, (sg, sp) in {"Recovery": (1, -1), "Overheat": (1, 1), "Stagflation": (-1, 1), "Reflation": (-1, -1)}.items():
                mem = [a for a in avail if betas[a][0] * sg + betas[a][1] * sp > 0]
                if mem:
                    iv = np.array([1 / vol[a] for a in mem])
                    baskets[q] = dict(zip(mem, iv / iv.sum()))
            if baskets:
                hist36 = past[avail].iloc[-36:]
                B = pd.DataFrame({q: sum(hist36[a] * wa for a, wa in bw.items()) for q, bw in baskets.items()})
                if len(B.columns) == 1:
                    wq = np.array([1.0])
                else:
                    wq = erc_weights(B.cov().values * 12)
                w_unit = {a: 0.0 for a in avail}
                for (q, bw), wqk in zip(baskets.items(), wq):
                    for a, wa in bw.items():
                        w_unit[a] += wqk * wa
        if w_unit is None:                                                 # D78d fallback: ERC over the assets available
            path = "ERC fallback"
            if len(avail) < 2:
                rows[d], log[d] = {}, "no assets"
                continue
            cov = past[avail].iloc[-36:].cov().values * 12
            w_unit = dict(zip(avail, erc_weights(cov)))
        tot = sum(w_unit.values())
        w_unit = {a: v / tot for a, v in w_unit.items()}
        port = sum(past[a].iloc[-36:] * w for a, w in w_unit.items())
        sig = float(port.std() * np.sqrt(12))
        k = sig_t / sig if sig > 0 else 1.0
        k = min(k, 1.5) if levered else min(k, 1.0)
        w = {a: v * k for a, v in w_unit.items()}
        out = {}
        for a, v in w.items():
            if a == "BD":
                for b in bonds:
                    out[b] = v / len(bonds)
            else:
                out[a] = v
        rows[d], log[d] = out, f"{path}; k={k:.2f}"
    return pd.DataFrame(rows).T.fillna(0.0), pd.Series(log)


# ============================================================================ metrics (D73j)
def full_stats(bt, profile):
    from .engine import stats
    g, mdd = PROFILES[profile][5], PROFILES[profile][6]
    st = stats(bt, g)
    wealth = (1 + bt["ret"]).cumprod()
    dd = wealth / wealth.cummax() - 1
    st["Loss-limit breach rate %"] = 100 * float((dd < mdd).mean())
    st["Cost drag %/yr"] = st["Turnover /yr"] * 10 / 100
    return st
