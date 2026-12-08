"""One-month-ahead volatility forecasts, walk-forward with an embargo.

Three forecasters, from simplest to most flexible:
  EWMA : RiskMetrics exponential average, no estimation (the industry default)
  HAR  : Corsi (2009) heterogeneous autoregression in log volatility, pooled OLS
         with asset fixed effects
  LSTM : recurrent network on the last 63 days (src/lstm.py), if PyTorch is installed
  GBM  : histogram gradient boosting on HAR inputs plus VIX, term spread, recent
         return and the regime probability; hyper-parameters chosen inside each
         training window on its last two years (never on test data)

Refit each January on all rows whose 21-day target window closed before the refit
date (embargo), then forecast every month-end of that year.
"""
import itertools

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression

from . import config as C
from .regimes import refit_dates

HAR_X = ["lv_5", "lv_21", "lv_63"]
GBM_X = ["lv_5", "lv_21", "lv_63", "lv_126", "lv_ewma", "ret_21", "log_vix", "term", "p_turb", "asset_id"]
GRID = [dict(max_iter=m, max_leaf_nodes=l, learning_rate=0.05, min_samples_leaf=40, l2_regularization=1.0)
        for m, l in itertools.product([150, 400], [7, 15])]


def _har_design(df, assets):
    X = df[HAR_X].copy()
    for a in assets[1:]:
        X["fe_" + a] = (df.index.get_level_values("asset") == a).astype(float)
    return X


def _gbm(params):
    return HistGradientBoostingRegressor(categorical_features=[GBM_X.index("asset_id")],
                                         random_state=C.SEED, **params)


def _trainable(panel, days, cutoff_pos):
    """Rows whose target window ends before day position `cutoff_pos` (embargo)."""
    pos = pd.Series(np.arange(len(days)), index=days)
    d = panel.index.get_level_values("date")
    ok = pos.reindex(d).values + C.HORIZON < cutoff_pos
    return panel[ok]


def walk_forward_vol(panel, days, rebal_dates, first_oos, hist_prob, lstm=None):
    """Forecasts of annualised volatility at each rebalance date for each asset."""
    assets = list(panel.index.get_level_values("asset").unique())
    day_pos = pd.Series(np.arange(len(days)), index=days)
    preds, tuning, importances = [], [], None
    refits = refit_dates(days, first_oos)
    for i, d in enumerate(refits):
        end = refits[i + 1] if i + 1 < len(refits) else days[-1] + pd.Timedelta(days=1)
        # regime probability of training rows from the model in force at d
        pnl = panel.copy()
        hp = hist_prob[d]
        pnl["p_turb"] = hp.reindex(pnl.index.get_level_values("date")).values
        train = _trainable(pnl.dropna(), days, day_pos[d]).iloc[:: 1]
        train = train[train.index.get_level_values("date").isin(days[:: C.SAMPLE_EVERY])]
        test_dates = [t for t in rebal_dates if d <= t < end]
        if not test_dates:
            continue
        test = pnl.loc[pnl.index.get_level_values("date").isin(test_dates)]
        test = test.drop(columns="y").dropna()

        # HAR
        har = LinearRegression().fit(_har_design(train, assets), train["y"])
        s2_har = np.var(train["y"] - har.predict(_har_design(train, assets)))
        p_har = har.predict(_har_design(test, assets))

        # GBM: choose hyper-parameters on the last 2 years of the training window
        tr_dates = train.index.get_level_values("date")
        split = tr_dates.max() - pd.DateOffset(years=2)
        inner_tr = _trainable(train[tr_dates < split], days, day_pos[days[days >= split][0]])
        inner_va = train[tr_dates >= split]
        scores = []
        for g in GRID:
            m = _gbm(g).fit(inner_tr[GBM_X], inner_tr["y"])
            scores.append(np.mean((m.predict(inner_va[GBM_X]) - inner_va["y"]) ** 2))
        best = GRID[int(np.argmin(scores))]
        gbm = _gbm(best).fit(train[GBM_X], train["y"])
        s2_gbm = np.var(train["y"] - gbm.predict(train[GBM_X]))
        p_gbm = gbm.predict(test[GBM_X])
        row = {"refit": d.date(), "n_train": len(train), **{k: best[k] for k in ("max_iter", "max_leaf_nodes")},
               "inner_mse_best": round(min(scores), 4), "inner_mse_worst": round(max(scores), 4)}
        if lstm is not None:
            p_lstm, epochs, va_mse = lstm.fit_predict(train, test, split)
            row.update({"lstm_epochs": epochs, "lstm_val_mse": round(va_mse, 4)})
        tuning.append(row)
        if i == len(refits) - 1:
            importances = (gbm, train[GBM_X].iloc[-3000:], train["y"].iloc[-3000:])

        out = pd.DataFrame(index=test.index)
        out["EWMA"] = np.exp(test["lv_ewma"])
        # log-normal bias correction: E[vol] = exp(mu + s2/2)
        out["HAR"] = np.exp(p_har + s2_har / 2)
        out["GBM"] = np.exp(p_gbm + s2_gbm / 2)
        if lstm is not None:
            out["LSTM"] = p_lstm
        preds.append(out)
    return pd.concat(preds).sort_index(), pd.DataFrame(tuning), importances
