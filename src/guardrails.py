"""Research guardrails (spec 8, D19, D32) and the Deflated Sharpe ratio (Bailey & Lopez de Prado 2014).

Guardrails are diagnostics: they are computed at every decision date from information known then,
shown as badges, and counted in the paper. They never change the main result's weights (D32).
"""
import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis

from . import config as C

EULER = 0.5772156649


class Trials:
    """Every distinct backtest variant tried in CP2/CP2b (DSR trial count, D32)."""

    def __init__(self):
        self.rows = {}

    def add(self, name, ret, cash):
        ex = (ret - cash).dropna()
        if len(ex) < 24:
            return
        self.rows[name] = {"variant": name, "months": len(ex), "SR monthly": ex.mean() / ex.std(),
                           "Sharpe (ann.)": ex.mean() / ex.std() * np.sqrt(12)}

    def frame(self):
        return pd.DataFrame(self.rows.values()).set_index("variant")


def deflated_sharpe(ex, n_trials, sr_var):
    """Probability that the true Sharpe is above the best of n_trials unskilled ones (monthly units)."""
    ex = np.asarray(ex)
    T = len(ex)
    sr = ex.mean() / ex.std(ddof=1)
    sr0 = np.sqrt(sr_var) * ((1 - EULER) * norm.ppf(1 - 1 / n_trials) + EULER * norm.ppf(1 - 1 / (n_trials * np.e)))
    g3, g4 = skew(ex), kurtosis(ex, fisher=False)
    z = (sr - sr0) * np.sqrt(T - 1) / np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2)
    return float(norm.cdf(z)), float(sr0 * np.sqrt(12))


def trailing_sharpe(r, cash, m, n=60):
    x = (r - cash).loc[:m - 1].iloc[-n:]
    return x.mean() / x.std() * np.sqrt(12) if len(x) >= n else np.nan


def compute(dates, S, mac, probs, U, trials_df, main):
    """One row per decision date; True = the guardrail fired. S: dict of backtests (holding-month frames)."""
    full, novt, notilt, oneN = S[main["full"]], S[main["full_novt"]], S[main["notilt"]], S["1/N"]
    W = U.weekly("USD")
    raw = mac["raw"]
    p_final = probs["p_final"]
    clim = probs[["y", "close"]].copy()
    rows = []
    n_trials = len(trials_df)
    sr_var = trials_df["SR monthly"].var()
    for d in dates:
        m = d.to_period("M")
        g = {}
        sm, su = trailing_sharpe(full["ret"], full["cash"], m), trailing_sharpe(novt["ret"], novt["cash"], m)
        g["Vol scaling not paying (Moreira-Muir; Cederburg)"] = bool(sm < su) if not np.isnan(sm + su) else np.nan
        g["Vol scaling on non-risk assets (Harvey) - main design"] = False
        g["Vol scaling on non-risk assets (Harvey) - whole-portfolio variant"] = True
        x = W[["EQ_US", "GOV_US"]].loc[:d].dropna().iloc[-52:]
        corr = x.corr().iloc[0, 1]
        core = raw["US_COREPCE_YOY"].get(d, np.nan)
        g["Bonds not a reliable hedge (Campbell-Pflueger-Viceira)"] = bool(corr > 0 or core > 3)
        cpi = raw["US_CPI_YOY_FR"]
        i = cpi.index.get_loc(d)
        g["Inflation regime (Neville et al.)"] = bool(cpi.iloc[i] >= 5 and i >= 3 and cpi.iloc[i] > cpi.iloc[i - 3])
        # break-even cost of the tilt, trailing 60 months
        a = full.loc[:m - 1].iloc[-60:]
        b = notilt.loc[:m - 1].iloc[-60:]
        if len(a) == 60:
            ga = a["ret"] + a["turnover"] * C.COST_BPS / 1e4
            gb = b["ret"] + b["turnover"] * C.COST_BPS / 1e4
            dg, dt = (ga - gb).mean(), (a["turnover"] - b["turnover"]).mean()
            be = dg / dt * 1e4 if dt > 1e-9 else (np.inf if dg > 0 else -np.inf)
            g["Tilt edge below costs (Avramov et al.)"] = bool(be < 25)
        else:
            g["Tilt edge below costs (Avramov et al.)"] = np.nan
        # Brier skill of the return model, trailing 36 months, vs expanding climatology
        known = probs[(probs["close"] < d) & probs["y"].notna()]
        recent = known[known.index.get_level_values("date") >= d - pd.DateOffset(months=36)]
        if len(recent) >= 100:
            base = known.groupby(level="bucket")["y"].mean()
            cl = recent.index.get_level_values("bucket").map(base).values
            bs = 1 - np.mean((recent["p_final"] - recent["y"]) ** 2) / np.mean((cl - recent["y"]) ** 2)
            g["No predictability (Welch-Goyal; Israel-Kelly-Moskowitz)"] = bool(bs <= 0)
        else:
            g["No predictability (Welch-Goyal; Israel-Kelly-Moskowitz)"] = np.nan
        ex = (full["ret"] - full["cash"]).loc[:m - 1]
        if len(ex) >= 36:
            g["Sharpe could be luck (Deflated Sharpe < 0.95)"] = bool(deflated_sharpe(ex.values, n_trials, sr_var)[0] < 0.95)
        else:
            g["Sharpe could be luck (Deflated Sharpe < 0.95)"] = np.nan
        so, sn = trailing_sharpe(full["ret"], full["cash"], m), trailing_sharpe(oneN["ret"], oneN["cash"], m)
        g["Not beating 1/N (DeMiguel et al.)"] = bool(so < sn) if not np.isnan(so + sn) else np.nan
        for reg, q in mac["quadrants"].items():
            if d not in q.index or not q.loc[d, "valid"]:
                g[f"Low-confidence phase {reg}"] = np.nan
                continue
            j = q.index.get_loc(d)
            flip = j > 0 and q["label"].iloc[j] != q["label"].iloc[j - 1]
            g[f"Low-confidence phase {reg}"] = bool(q.loc[d, "p_max"] < 0.60 or flip)
        for reg, s in mac["survey"].items():
            z3 = s["z3"].get(d, np.nan)
            g[f"Recession risk elevated {reg} (survey z3 < -1.0)"] = bool(z3 < -1.0) if not np.isnan(z3) else np.nan
            g[f"Recession risk severe {reg} (survey z3 < -1.5)"] = bool(z3 < -1.5) if not np.isnan(z3) else np.nan
        g["LLM output in backtest (Gisbert Lecture 9)"] = False
        g["date"] = d
        rows.append(g)
    return pd.DataFrame(rows).set_index("date")


def fire_table(G):
    out = {}
    for c in G:
        s = G[c].dropna().astype(bool)
        out[c] = {"months evaluated": len(s), "months fired": int(s.sum()),
                  "% of months fired": 100 * s.mean() if len(s) else np.nan,
                  "first fired": s[s].index.min().date() if s.any() else "",
                  "last fired": s[s].index.max().date() if s.any() else "",
                  "fired at last date": bool(s.iloc[-1]) if len(s) else ""}
    return pd.DataFrame(out).T
