"""Market regimes with a two-component Gaussian mixture (Lecture 4), fitted walk-forward.

Each January the mixture is refitted on all history up to that date (expanding window)
and used, unchanged, for the next twelve months. The component with the higher average
VIX is labelled "turbulent". The probability of the turbulent regime on day t depends
only on the inputs observed at the close of day t: a mixture has no smoothing step,
so no future information enters the probability.
"""
import numpy as np
import pandas as pd
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

from . import config as C


def refit_dates(index, first_oos):
    years = sorted({d.year for d in index if d >= first_oos})
    return [index[index >= pd.Timestamp(y, 1, 1)][0] for y in years]


def _fit(train, k=2):
    scaler = StandardScaler().fit(train)
    gm = GaussianMixture(k, covariance_type="full", n_init=5, random_state=C.SEED)
    gm.fit(scaler.transform(train))
    return scaler, gm


def walk_forward_regimes(inputs, first_oos, turb_col="log_vix"):
    """Returns
    prob : daily probability of the turbulent regime (out-of-sample, real time)
    hist : {refit date: probabilities of all days up to the end of that model's year},
           used to weight past days when estimating regime correlations
    log  : one row per refit
    """
    X = inputs.dropna()
    prob = pd.Series(np.nan, index=inputs.index)
    hist, log = {}, []
    dates = refit_dates(X.index, first_oos)
    for i, d in enumerate(dates):
        end = dates[i + 1] if i + 1 < len(dates) else X.index[-1] + pd.Timedelta(days=1)
        train = X.loc[: d - pd.Timedelta(days=1)].iloc[:: C.SAMPLE_EVERY]
        scaler, gm = _fit(train)
        turb = int(np.argmax(gm.means_[:, list(X.columns).index(turb_col)]))
        upto = X.loc[: end - pd.Timedelta(days=1)]
        p = pd.Series(gm.predict_proba(scaler.transform(upto))[:, turb], index=upto.index)
        live = p.loc[d:]
        prob.loc[live.index] = live
        hist[d] = p
        means = pd.DataFrame(scaler.inverse_transform(gm.means_), columns=X.columns)
        log.append({"refit": d.date(), "n_train": len(train),
                    "turbulent_share_train": float((gm.predict_proba(scaler.transform(train))[:, turb] > .5).mean()),
                    ("vix_calm" if turb_col == "log_vix" else f"{turb_col}_calm"): float(np.exp(means.loc[1 - turb, turb_col])),
                    ("vix_turbulent" if turb_col == "log_vix" else f"{turb_col}_turbulent"): float(np.exp(means.loc[turb, turb_col]))})
    return prob, hist, pd.DataFrame(log)


def bic_table(inputs, first_oos, ks=(1, 2, 3, 4)):
    """BIC of mixtures with k components on the first training window (model choice)."""
    X = inputs.dropna()
    train = X.loc[: first_oos - pd.Timedelta(days=1)].iloc[:: C.SAMPLE_EVERY]
    Z = StandardScaler().fit_transform(train)
    rows = []
    for k in ks:
        gm = GaussianMixture(k, covariance_type="full", n_init=5, random_state=C.SEED).fit(Z)
        rows.append({"components": k, "BIC": round(gm.bic(Z), 1)})
    return pd.DataFrame(rows)
