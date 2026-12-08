"""P(bucket beats cash next month) and volatility models, each with its simple twin and the ML gate
(spec 5; DECISIONS D22, D23, D29, D30).

Refit schedule: the model used for the decisions of calendar year Y is fitted at the first decision
date of Y on rows whose target had closed before that date. The gate compares, inside that same
training window, an inner fit (rows closed before d - 36 months) with the twin over the last 36
months; the ML model runs in year Y only if its loss is at least 2% lower.
"""
import hashlib
import pickle
import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.preprocessing import StandardScaler

from . import config as C
from .universe import BUCKETS, REGION, LOCAL_CCY

GATE_MARGIN = 0.02        # D22
GATE_MONTHS = 36          # D22
SHRINK = 0.5              # D22: p_final = 0.5 + 0.5 (p - 0.5)
MIN_STATE = 24            # D29
FIRST_MODEL_YEAR = 2005


def shrink(p):
    return 0.5 + SHRINK * (p - 0.5)


def brier(p, y):
    return float(np.mean((np.asarray(p) - np.asarray(y)) ** 2))


def qlike(real_vol, fc_vol):
    ratio = real_vol ** 2 / fc_vol ** 2
    return ratio - np.log(ratio) - 1


def model_years(dates):
    yrs = sorted({d.year for d in dates if d.year >= FIRST_MODEL_YEAR})
    return {y: dates[dates.year == y][0] for y in yrs}


# ====================================================================== probabilities
def prob_panel(U, dates, tech, macro, reg):
    """Features, twin states and targets for every (decision date, bucket)."""
    dl = U.B["daily"]
    mk = pd.DataFrame({"log_vix": np.log(dl["VIX"]), "baa10y": dl["BAA10Y"], "t10y2y": dl["T10Y2Y"],
                       "t10y3m": dl["T10Y3M"], "nfci": dl["NFCI"]}).reindex(dates)
    mk["sahm"] = macro["raw"]["SAHM"].reindex(dates)
    rows = []
    for b in BUCKETS:
        r = REGION[b]
        q = macro["quadrants"][r]
        f = tech.xs(b, level="bucket").reindex(dates).copy()
        f["growth_score"], f["infl_score"] = q["growth_score"].reindex(dates), q["inflation_score"].reindex(dates)
        f["p_turb"] = reg[r]["p_turb"].reindex(dates)
        f = f.join(mk)
        f["st_mom"] = np.sign(f["mom_12_1x"]).where(f["mom_12_1x"].notna())
        f["st_faber"] = np.sign(f["sma10_gap"]).where(f["sma10_gap"].notna())
        f["st_quad"] = q["label"].where(q["valid"]).reindex(dates)
        # target: next month's local-currency return above local cash (D29)
        ccy = LOCAL_CCY[r]
        nxt = [d.to_period("M") + 1 for d in dates]
        rr = U.ret_local[b].reindex(nxt).values
        cc = U.cash_m[ccy].reindex(nxt).values
        f["ret_next"], f["cash_next"] = rr, cc
        f["y"] = np.where(np.isnan(rr) | np.isnan(cc), np.nan, (rr > cc).astype(float))
        f["close"] = [(p).to_timestamp(how="end").normalize() for p in nxt]
        f["bucket"] = b
        rows.append(f)
    P = pd.concat(rows)
    P.index.name = "date"
    return P.reset_index().set_index(["date", "bucket"]).sort_index()


FEATS = None


def _features(P):
    tech = ["mom_1m", "mom_3m", "mom_12m", "mom_12_1x", "sma10_gap", "ma50_200", "dist_52wh", "rsi14",
            "macd", "bb_pctb", "rv_13w", "volvol"]
    mac = ["growth_score", "infl_score", "p_turb", "log_vix", "baa10y", "t10y2y", "t10y3m", "nfci", "sahm"]
    X = P[tech + mac].copy()
    for b in BUCKETS[1:]:
        X["is_" + b] = (P.index.get_level_values("bucket") == b).astype(float)
    return X


def twin_probs(P):
    """Laplace-smoothed expanding hit rate of each bucket given each twin's state (D29)."""
    out = pd.DataFrame(index=P.index, columns=["tw_mom", "tw_faber", "tw_quad"], dtype=float)
    for b, g in P.groupby(level="bucket"):
        g = g.droplevel("bucket")
        dates, close, y = g.index, g["close"].values, g["y"].values
        for col, st in [("tw_mom", "st_mom"), ("tw_faber", "st_faber"), ("tw_quad", "st_quad")]:
            s = g[st].values
            vals = []
            for i, d in enumerate(dates):
                known = (close < np.datetime64(d)) & ~np.isnan(y)
                K, N = y[known].sum(), known.sum()
                base = (K + 1) / (N + 2)
                if pd.isna(s[i]):
                    vals.append(base); continue
                same = known & (s == s[i])
                n = same.sum()
                vals.append((y[same].sum() + 1) / (n + 2) if n >= MIN_STATE else base)
            out.loc[(dates, b), col] = vals
    out["twin"] = out[["tw_mom", "tw_faber", "tw_quad"]].mean(axis=1)
    return out


def _lr():
    return LogisticRegression(C=1.0, max_iter=2000)


def _gbc():
    return HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=7, min_samples_leaf=50,
                                          l2_regularization=1.0, random_state=C.SEED)


def _fit_predict(kind, Xtr, ytr, Xte):
    keep = Xtr.columns[Xtr.notna().sum() >= 10]          # a feature with no history yet is left out
    Xtr, Xte = Xtr[keep], Xte[keep]
    if kind == "LR":
        sc = StandardScaler().fit(Xtr)
        f = lambda X: np.nan_to_num(sc.transform(X), nan=0.0)
        m = _lr().fit(f(Xtr), ytr)
        return m.predict_proba(f(Xte))[:, 1]
    m = _gbc().fit(Xtr, ytr)
    return m.predict_proba(Xte)[:, 1]


def prob_models(P, dates, feats=None):
    """Walk-forward ML probabilities, gate log and the shrunk ensemble. feats: feature builder (v2 passes its own)."""
    X = (feats or _features)(P)
    tw = twin_probs(P)
    pred = pd.DataFrame(index=P.index, columns=["LR", "GBM"], dtype=float)
    gate, on = [], {}
    d_idx = P.index.get_level_values("date")
    close = P["close"]
    years = model_years(dates)
    for Y, R in years.items():
        test = d_idx.year == Y
        tr = (close < R) & P["y"].notna()
        lo = R - pd.DateOffset(months=GATE_MONTHS)
        inner = (close < lo) & P["y"].notna()
        val = tr & (d_idx >= lo)
        row = {"year": Y, "refit": R.date(), "n_train": int(tr.sum()), "n_val": int(val.sum())}
        tw_b = brier(tw.loc[val, "twin"], P.loc[val, "y"])
        row["Brier twin"] = tw_b
        for kind in ["LR", "GBM"]:
            pv = _fit_predict(kind, X[inner], P.loc[inner, "y"], X[val])
            b = brier(pv, P.loc[val, "y"])
            row[f"Brier {kind} (inner)"] = b
            row[f"{kind} on"] = bool(b <= (1 - GATE_MARGIN) * tw_b)
            on[(Y, kind)] = row[f"{kind} on"]
            pred.loc[test, kind] = _fit_predict(kind, X[tr], P.loc[tr, "y"], X[test])
        gate.append(row)
    ens = []
    for (d, b), r in tw.iterrows():
        comps = [r["twin"]] + [pred.loc[(d, b), k] for k in ["LR", "GBM"] if on.get((d.year, k), False)]
        ens.append(np.mean(comps))
    out = tw.join(pred)
    out["ensemble_raw"] = ens
    out["p_final"] = shrink(out["ensemble_raw"])
    out["n_ml_on"] = [sum(on.get((d.year, k), False) for k in ["LR", "GBM"]) for d in out.index.get_level_values("date")]
    out = out.join(P[["y", "ret_next", "cash_next", "close"]])
    return out, pd.DataFrame(gate)


# ====================================================================== volatility (weekly, D18/D30)
EWMA_W = 0.734
VOL_USD = ["EQ_US", "EQ_EU", "EQ_IN", "GOV_US", "CR_US", "BD_US", "BD_EU", "COMM", "RE", "ALT"]
VOL_LOCAL = [("EQ_EU", "EUR"), ("RE", "EUR"), ("EQ_IN", "INR"), ("RE", "INR")]
HAR_X = ["lv1", "lv4", "lv13"]
GBM_X = ["lv1", "lv4", "lv13", "lv26", "lewma", "ret4", "log_vix", "term", "p_turb", "asset_id"]


def vol_series(U):
    W = U.weekly("USD")
    S = {s: W[s] for s in VOL_USD}
    for s, c in VOL_LOCAL:
        S[f"{s}@{c}"] = U.weekly(c)[s]
    return pd.DataFrame(S)


def vol_panel(U, Wser, regp):
    dl = U.B["daily"]
    wk = lambda s: s.resample("W-FRI").last()
    vix, term = np.log(wk(dl["VIX"])), wk(dl["TNX"] - dl["IRX"])
    pt = wk(regp)
    rows = []
    for k, s in enumerate(Wser.columns):
        r = Wser[s].dropna()
        f = pd.DataFrame(index=r.index)
        r2 = r ** 2
        f["lv1"] = np.log(np.sqrt(52 * r2) + 1e-4)
        f["lv4"] = np.log(np.sqrt(52 * r2.rolling(4).mean()) + 1e-4)
        f["lv13"] = np.log(np.sqrt(52 * r2.rolling(13).mean()) + 1e-4)
        f["lv26"] = np.log(np.sqrt(52 * r2.rolling(26).mean()) + 1e-4)
        f["lewma"] = np.log(np.sqrt(52 * r2.ewm(alpha=1 - EWMA_W, adjust=False).mean()) + 1e-4)
        f["ret4"] = r.rolling(4).sum()
        f["log_vix"], f["term"], f["p_turb"] = vix.reindex(f.index), term.reindex(f.index), pt.reindex(f.index)
        f["asset_id"] = k
        fwd = r2.rolling(4).mean().shift(-4)     # weeks t+1..t+4, summed forward so no later rounding leaks back (D34)
        f["y"] = np.log(np.sqrt(52 * fwd) + 1e-4)
        f["tclose"] = f.index + pd.Timedelta(weeks=4)
        f["series"] = s
        rows.append(f.iloc[26:])
    Pn = pd.concat(rows)
    Pn.index.name = "week"
    return Pn.reset_index().set_index(["week", "series"]).sort_index()


def _week_of(d, weeks):
    w = weeks[weeks <= d]
    return w[-1] if len(w) else pd.NaT


class Chronos:
    """Chronos-Bolt (small), zero-shot (D23). Forecasts are cached by the exact input window."""

    def __init__(self, cache_path):
        import torch
        from chronos import BaseChronosPipeline
        torch.manual_seed(C.SEED)
        path = C.ROOT / "models" / "chronos-bolt-small"
        if not (path / "model.safetensors").exists():
            from huggingface_hub import snapshot_download
            snapshot_download("amazon/chronos-bolt-small", local_dir=str(path))
        self.pipe = BaseChronosPipeline.from_pretrained(str(path), device_map="cpu", dtype=torch.float32)
        self.torch = torch
        self.cache_path = cache_path
        self.cache = pickle.loads(cache_path.read_bytes()) if cache_path.exists() else {}

    def forecast(self, contexts):
        keys = [hashlib.sha1(np.ascontiguousarray(c, dtype=np.float64).tobytes()).hexdigest() for c in contexts]
        todo = [i for i, k in enumerate(keys) if k not in self.cache]
        if todo:
            ctx = [self.torch.tensor(contexts[i][-2048:], dtype=self.torch.float32) for i in todo]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                q, _ = self.pipe.predict_quantiles(ctx, prediction_length=4,
                                                   quantile_levels=[.1, .2, .3, .4, .5, .6, .7, .8, .9])
            v = q[:, 3, :].mean(dim=1).numpy()          # mean of the 9 quantiles at step 4
            for i, val in zip(todo, v):
                self.cache[keys[i]] = float(val)
        return np.array([self.cache[k] for k in keys])

    def save(self):
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        self.cache_path.write_bytes(pickle.dumps(self.cache))


def chronos_vols(Wser, dates, chronos):
    """Annualised vol forecast at each decision date from the weekly 4-week rolling variance."""
    rv4 = 52 * (Wser ** 2).rolling(4).mean()
    out = {}
    for d in dates:
        w = _week_of(d, rv4.index)
        ctx, names = [], []
        for s in Wser.columns:
            c = rv4[s].loc[:w].dropna().values
            if len(c) >= 52:
                ctx.append(c); names.append(s)
        if ctx:
            v = chronos.forecast(ctx)
            out[d] = dict(zip(names, np.sqrt(np.maximum(v, 1e-8))))
    return pd.DataFrame(out).T


def vol_models(U, Wser, dates, regp, chronos=None):
    Pn = vol_panel(U, Wser, regp)
    weeks = Pn.index.get_level_values("week").unique().sort_values()
    # decision-date rows: the last complete week <= d
    dmap = {d: _week_of(d, weeks) for d in dates}
    D = []
    for d, w in dmap.items():
        if pd.isna(w):
            continue
        x = Pn.xs(w, level="week").copy()
        x["date"] = d
        D.append(x)
    D = pd.concat(D).reset_index().set_index(["date", "series"]).sort_index()
    out = pd.DataFrame(index=D.index)
    out["EWMA"] = np.exp(D["lewma"])
    out["real"] = np.exp(D["y"])
    out["tclose"] = D["tclose"]
    if chronos is not None:
        cv = chronos_vols(Wser, dates[dates >= pd.Timestamp(FIRST_MODEL_YEAR - 3, 1, 1)], chronos)
        out["Chronos"] = cv.stack().reindex(out.index)
    out["HAR"], out["GBM"] = np.nan, np.nan
    gate = []
    ml = ["HAR", "GBM"] + (["Chronos"] if chronos is not None else [])
    on = {}
    d_idx = out.index.get_level_values("date")
    for Y, R in model_years(dates).items():
        tr = Pn[(Pn["tclose"] < R)].dropna(subset=["y"] + HAR_X)
        test = d_idx.year == Y
        lo = R - pd.DateOffset(months=GATE_MONTHS)
        inner = Pn[Pn["tclose"] < lo].dropna(subset=["y"] + HAR_X)
        val = (d_idx >= lo) & (out["tclose"] < R) & out["real"].notna()
        row = {"year": Y, "refit": R.date(), "n_train": len(tr), "n_val": int(val.sum())}
        q_ew = qlike(out.loc[val, "real"], out.loc[val, "EWMA"]).mean()
        row["QLIKE EWMA"] = q_ew
        for kind in ["HAR", "GBM"]:
            pv = _vol_fit_predict(kind, inner, D[val])
            row[f"QLIKE {kind} (inner)"] = qlike(out.loc[val, "real"], pv).mean()
            out.loc[test, kind] = _vol_fit_predict(kind, tr, D[test])
        if chronos is not None:
            ok = val & out["Chronos"].notna()
            row["QLIKE Chronos"] = qlike(out.loc[ok, "real"], out.loc[ok, "Chronos"]).mean()
            row["QLIKE EWMA (Chronos rows)"] = qlike(out.loc[ok, "real"], out.loc[ok, "EWMA"]).mean()
        for m in ml:
            ref = row["QLIKE EWMA (Chronos rows)"] if m == "Chronos" else q_ew
            loss = row["QLIKE Chronos"] if m == "Chronos" else row[f"QLIKE {m} (inner)"]
            row[f"{m} on"] = bool(loss <= (1 - GATE_MARGIN) * ref)
            on[(Y, m)] = row[f"{m} on"]
        gate.append(row)
    gated = []
    for (d, s), r in out.iterrows():
        act = [r[m] for m in ml if on.get((d.year, m), False) and not np.isnan(r[m])]
        gated.append(np.mean(act) if act else r["EWMA"])
    out["ML_gated"] = gated
    out["n_ml_on"] = [sum(on.get((d.year, m), False) for m in ml) for d in d_idx]
    return out, pd.DataFrame(gate)


def _vol_fit_predict(kind, train, test):
    if kind == "HAR":
        def design(df):
            X = df[HAR_X].copy()
            for s in sorted(train.index.get_level_values("series").unique())[1:]:
                X["fe_" + s] = (df.index.get_level_values("series") == s).astype(float)
            return X
        m = LinearRegression().fit(design(train), train["y"])
        s2 = np.var(train["y"] - m.predict(design(train)))
        return np.exp(m.predict(design(test)) + s2 / 2)
    cols = [c for c in GBM_X if train[c].notna().sum() >= 10]      # e.g. p_turb exists from 2003 only
    m = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=100,
                                      l2_regularization=1.0, categorical_features=[cols.index("asset_id")],
                                      random_state=C.SEED).fit(train[cols], train["y"])
    s2 = np.var(train["y"] - m.predict(train[cols]))
    return np.exp(m.predict(test[cols]) + s2 / 2)
