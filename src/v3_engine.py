"""v3 AI engine (DECISIONS D71, D72, D76, D78): cross-asset ranking models, walk-forward with embargo = horizon, inner
walk-forward CV, annual December refits. Post-v2 study, pre-registered in commit 11e0545 (amended in 15f4ee0).

For each region and horizon h (3 primary, 12 secondary) the panel has one row per (decision date, asset) with the frozen
features of D80 and the target y_h = compound asset return over the next h months minus compound home cash, demeaned across
the assets at the same date (D71b). A row dated s is used at decision date D only if m_s <= m_D - h - 1 (D71c).
"""
import warnings

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler

from .v3_features import ASSETS5, ASSET_FEATURES, DATE_FEATURES, REGIONS

warnings.filterwarnings("ignore")
SEED_V3 = 3600
MODELS = ["ridge", "gbm", "rf", "mlp"]
MIN_ROWS = 36            # D76c / D78b: usable rows per asset before it enters the ranking
MIN_FOLD_DATES = 24      # D72d: inner fold needs at least 24 training months
DATE_COLS = list(DATE_FEATURES)
ASSET_COLS = list(ASSET_FEATURES)

# D72c grids, indexed in this order (at most 6 each)
GRIDS = {
    "ridge": [{"alpha": a} for a in (1, 10, 100, 1e3, 1e4, 1e5)],
    "rf": [{"max_depth": d, "min_samples_leaf": l} for d in (3, 5) for l in (20, 50, 100)],
    "gbm": [{"max_depth": d, "l2": l} for d in (2, 3, 4) for l in (1, 10)],
    "mlp": [{"hidden": h, "alpha": a} for h in ((16,), (32, 16)) for a in (1e-3, 1e-2, 1e-1)],
}
DEFAULT = {"ridge": {"alpha": 1e3}, "rf": {"max_depth": 3, "min_samples_leaf": 100}, "gbm": {"max_depth": 2, "l2": 10},
           "mlp": {"hidden": (16,), "alpha": 1e-1}}          # D78c


# ============================================================================ panel
def monthly_assets(S, r):
    """Home-currency monthly returns of EQ, BD (home bond sleeve of D40), COMM, GOLD, ALT, and home cash."""
    VU = S["VU"]
    R = VU.R[r]
    M = pd.DataFrame({"EQ": R["EQ"], "BD": R[VU.bonds(r)].mean(axis=1, skipna=False), "COMM": R["COMM"], "GOLD": R["GOLD"],
                      "ALT": R["ALT"]})
    return M, R["CASH"]


class Panel:
    """Arrays for one region and horizon."""

    def __init__(self, S, FE, r, h):
        self.r, self.h = r, h
        self.dd = S["dd"]
        self.mi = np.array([p.ordinal for p in self.dd.to_period("M")])
        M, cash = monthly_assets(S, r)
        lr, lc = np.log1p(M), np.log1p(cash)
        cum = lr.rolling(h, min_periods=h).sum()
        cumc = lc.rolling(h, min_periods=h).sum()
        # target for decision date in month m: holding months m+1..m+h  -> rolling value at month m+h
        mp = self.dd.to_period("M")
        y = np.expm1(cum.reindex(mp + h).values) - np.expm1(cumc.reindex(mp + h).values)[:, None]
        self.Y = y                                                   # (n, 5) raw
        self.exists = M.reindex(mp).notna().values                   # asset has a return in the month of d
        self.Xd = FE["date"][r][DATE_COLS].values.astype(float)
        self.Xa = np.stack([FE["asset"][r][c][ASSETS5].values.astype(float) for c in ASSET_COLS], axis=-1)   # (n,5,4)
        self.n = len(self.dd)
        # features all-NaN for the region (e.g. India 10y-2y) are dropped
        self.keep_d = np.where(~np.isnan(self.Xd).all(axis=0))[0]
        self.Yd = self.Y - np.nanmean(self.Y, axis=1, keepdims=True)   # cross-sectional demeaning (D71b); recomputed per usable set below

    def usable(self, D):
        """Boolean (n,5): rows usable for training at decision index D (target known, m_s <= m_D - h - 1)."""
        ok = (self.mi <= self.mi[D] - self.h - 1)[:, None] & ~np.isnan(self.Y)
        return ok

    def eligible(self, D):
        """Assets in the ranking at D (D78b): at least MIN_ROWS usable rows and a return in the current month."""
        u = self.usable(D).sum(axis=0)
        return (u >= MIN_ROWS) & self.exists[D]

    def core_trained(self, D):
        e = self.usable(D).sum(axis=0)
        return bool(e[0] >= MIN_ROWS and e[1] >= MIN_ROWS)           # EQ and BD

    def target(self, rows_idx, assets_ok):
        """Demeaned target for the dates in rows_idx over the assets that are usable at that date."""
        Y = np.where(assets_ok[rows_idx], self.Y[rows_idx], np.nan)
        return Y - np.nanmean(Y, axis=1, keepdims=True)


# ============================================================================ design matrices
def design(P, idx, assets, kind, fit=None):
    """Rows for dates idx x assets (list of asset positions). Returns X (n_rows,k) and a fit object (imputer/scaler stats)."""
    Xd = P.Xd[np.ix_(idx, P.keep_d)]                                  # (t, d)
    Xa = P.Xa[idx][:, assets, :]                                      # (t, a, 4)
    t, a = len(idx), len(assets)
    dum = np.eye(5)[assets]                                           # (a, 5)
    D = np.repeat(Xd[:, None, :], a, axis=1)                          # (t, a, d)
    base = np.concatenate([D, Xa, np.repeat(dum[None], t, axis=0)], axis=2)
    if kind == "ridge":                                               # date features x asset dummies (D72b)
        inter = (D[:, :, :, None] * dum[None, :, None, :]).reshape(t, a, -1)
        base = np.concatenate([base, inter], axis=2)
    X = base.reshape(t * a, -1)
    if kind == "gbm":
        return X, None                                                # native missing values
    if fit is None:                                                   # median imputation + scaling fit on the training rows
        med = np.nanmedian(np.where(np.isfinite(X), X, np.nan), axis=0)
        med = np.where(np.isnan(med), 0.0, med)
        Xi = np.where(np.isnan(X), med, X)
        sc = StandardScaler().fit(Xi)
        fit = (med, sc)
    med, sc = fit
    Xi = np.where(np.isnan(X), med, X)
    return (sc.transform(Xi) if kind in ("ridge", "mlp") else Xi), fit


def make_model(kind, cfg, seed, i=0):
    if kind == "ridge":
        return Ridge(alpha=cfg["alpha"])
    if kind == "gbm":
        return HistGradientBoostingRegressor(learning_rate=0.05, max_iter=150, min_samples_leaf=50, max_depth=cfg["max_depth"],
                                             l2_regularization=cfg["l2"], early_stopping=False, random_state=seed)
    if kind == "rf":
        return RandomForestRegressor(n_estimators=300, max_features=0.33, max_depth=cfg["max_depth"],
                                     min_samples_leaf=cfg["min_samples_leaf"], random_state=seed, n_jobs=1)
    return MLPRegressor(hidden_layer_sizes=cfg["hidden"], alpha=cfg["alpha"], early_stopping=True, validation_fraction=0.15,
                        max_iter=300, learning_rate_init=1e-3, solver="adam", random_state=seed + i)


class Fitted:
    def __init__(self, kind, cfg, P, idx, assets, y, seed):
        self.kind, self.P = kind, P
        X, self.fit = design(P, idx, assets, kind)
        ok = np.isfinite(y.reshape(-1))
        self.dead = ~np.isfinite(X[ok]).any(axis=0) if kind == "gbm" else None     # all-missing in training: constant 0
        if self.dead is not None and self.dead.any():
            X = X.copy()
            X[:, self.dead] = 0.0
        n_seed = 3 if kind == "mlp" else 1
        self.models = []
        for i in range(n_seed):
            m = make_model(kind, cfg, seed, i)
            m.fit(X[ok], y.reshape(-1)[ok])
            self.models.append(m)

    def predict(self, idx, assets):
        X, _ = design(self.P, idx, assets, self.kind, self.fit)
        if self.dead is not None and self.dead.any():
            X = X.copy()
            X[:, self.dead] = 0.0
        return np.mean([m.predict(X) for m in self.models], axis=0).reshape(len(idx), len(assets))


def rank_ic(score, y):
    ok = np.isfinite(score) & np.isfinite(y)
    if ok.sum() < 3 or np.nanstd(score[ok]) == 0:
        return np.nan
    return spearmanr(score[ok], y[ok])[0]


# ============================================================================ one refit (December D)
def train_idx(P, D, upto_shift=0):
    """Dates usable for training at D, optionally only those at or before month m_D - upto_shift."""
    ok = P.mi <= P.mi[D] - P.h - 1 - upto_shift
    return np.where(ok & (P.mi >= P.mi.min()))[0]


def tune(P, kind, D, seed):
    """Inner walk-forward CV (D72d). Returns (config, logrows, oof) with oof = list of (date idx, asset idx, z-score)."""
    grid = GRIDS[kind]
    elig = P.eligible(D)
    assets = list(np.where(elig)[0])
    use = P.usable(D) & elig[None, :]
    last_usable = np.where(use.any(axis=1))[0].max()
    block_end_m = P.mi[last_usable]
    folds = []
    for j in range(3):
        v_hi, v_lo = block_end_m - 12 * j, block_end_m - 12 * j - 11
        vidx = np.where((P.mi >= v_lo) & (P.mi <= v_hi) & use.any(axis=1))[0]
        tidx = np.where((P.mi <= v_lo - P.h - 1) & use.any(axis=1))[0]
        if len(tidx) < MIN_FOLD_DATES or len(vidx) == 0:
            continue
        folds.append((tidx, vidx))
    if not folds:
        return DEFAULT[kind], None, None
    best, best_ic, best_oof = None, -np.inf, None
    for ci, cfg in enumerate(grid):
        ics, oof = [], []
        for tidx, vidx in folds:
            tr_assets = [a for a in assets if use[tidx, a].sum() >= 12] or assets
            y = P.target(tidx, use)[:, tr_assets]
            f = Fitted(kind, cfg, P, tidx, tr_assets, y, seed)
            sc = f.predict(vidx, tr_assets)
            for k, i in enumerate(vidx):
                yy = np.where(use[i, tr_assets], P.Y[i, tr_assets], np.nan)
                ics.append(rank_ic(sc[k], yy))
                z = (sc[k] - np.nanmean(sc[k])) / (np.nanstd(sc[k]) or 1.0)
                oof += [(i, a, zz) for a, zz in zip(tr_assets, z)]
        m = np.nanmean(ics)
        if m > best_ic + 1e-12:
            best, best_ic, best_oof, best_i = cfg, m, oof, ci
    return best, {"config_index": best_i, "inner_ic": best_ic, "folds": len(folds)}, best_oof


def refit(P, kind, D, seed, frozen=None):
    """Fit the model for decision date D (a December). Returns dict with the model, assets and the tuning log."""
    elig = P.eligible(D)
    if not P.core_trained(D):
        return None
    if frozen is None:
        cfg, log, oof = tune(P, kind, D, seed)
    else:
        cfg, log, oof = frozen, None, None
    tidx = train_idx(P, D)
    use = P.usable(D) & elig[None, :]
    assets = [a for a in range(5) if elig[a]]
    y = P.target(tidx, use)[:, assets]
    f = Fitted(kind, cfg, P, tidx, assets, y, seed)
    return {"f": f, "assets": assets, "cfg": cfg, "log": log, "oof": oof, "D": D}


def walk_forward(P, kind, region_index, model_index, od, frozen_cfg=None, shuffle_seed=None):
    """December refits and monthly scores over the decision dates od (indices into P.dd).
    Returns scores (n,5) with NaN where no model/asset, the tuning log rows and the OOF list per December."""
    seed = SEED_V3 + 10 * region_index + model_index
    S_ = np.full((P.n, 5), np.nan)
    logs, oofs, models = [], {}, {}
    decs = [i for i in od if P.dd[i].month == 12]
    for k, D in enumerate(decs):
        end = decs[k + 1] if k + 1 < len(decs) else od[-1] + 1
        fz = None if frozen_cfg is None else frozen_cfg.get(D)
        if shuffle_seed is not None:
            m = refit_shuffled(P, kind, D, seed, fz, shuffle_seed)
        else:
            m = refit(P, kind, D, seed, fz)
        if m is None:
            logs.append({"date": P.dd[D], "region": P.r, "model": kind, "horizon": P.h, "config": None, "note": "model not yet trained"})
            continue
        dates = [i for i in od if D <= i < end]
        for i in dates:
            elig = [a for a in m["assets"] if P.exists[i, a]]
            sc = m["f"].predict([i], m["assets"])[0]
            for a, s in zip(m["assets"], sc):
                if a in elig:
                    S_[i, a] = s
        lg = m["log"] or {}
        logs.append({"date": P.dd[D], "region": P.r, "model": kind, "horizon": P.h, "config": str(m["cfg"]),
                     "inner IC": lg.get("inner_ic", np.nan), "folds": lg.get("folds", 0),
                     "note": "default configuration (no inner fold, D78c)" if m["log"] is None and frozen_cfg is None else "",
                     "train dates": int(len(train_idx(P, D))), "assets": "".join(ASSETS5[a][0] for a in m["assets"])})
        oofs[D], models[D] = m["oof"], m
    return S_, logs, oofs, models


def refit_shuffled(P, kind, D, seed, cfg, shuffle_seed):
    """Placebo (D73l): targets shuffled across assets within each date, configuration frozen at the real run's choice."""
    if not P.core_trained(D):
        return None
    elig = P.eligible(D)
    tidx = train_idx(P, D)
    use = P.usable(D) & elig[None, :]
    assets = [a for a in range(5) if elig[a]]
    y = P.target(tidx, use)[:, assets].copy()
    rng = np.random.default_rng(shuffle_seed + D)
    for i in range(len(y)):
        ok = np.where(np.isfinite(y[i]))[0]
        y[i, ok] = y[i, rng.permutation(ok)]
    f = Fitted(kind, cfg or DEFAULT[kind], P, tidx, assets, y, seed)
    return {"f": f, "assets": assets, "cfg": cfg, "log": None, "oof": None, "D": D}


# ============================================================================ ensemble and IC
def zscore_rows(S_):
    mu = np.nanmean(S_, axis=1, keepdims=True)
    sd = np.nanstd(S_, axis=1, keepdims=True)
    return np.where(sd > 0, (S_ - mu) / np.where(sd > 0, sd, 1), np.where(np.isnan(S_), np.nan, 0.0))


def ensemble(score_list):
    Z = np.stack([zscore_rows(s) for s in score_list], axis=0)
    with np.errstate(all="ignore"):
        return np.nanmean(Z, axis=0)


def ic_series(P, S_, od):
    """Realised rank IC of the scores against the raw target at each date in od (needs >= 3 assets with a score and a target)."""
    out = {}
    for i in od:
        out[P.dd[i]] = rank_ic(S_[i], P.Y[i])
    return pd.Series(out)
