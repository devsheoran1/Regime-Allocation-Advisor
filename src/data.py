"""Load the price snapshot and build returns, the risk-free rate and the state variables."""
import numpy as np
import pandas as pd

from . import config as C


def load_prices(path=C.DATA):
    px = pd.read_csv(path, index_col=0, parse_dates=True).sort_index()
    px = px[~px.index.duplicated()]
    return px


def build_panel(px, assets):
    """Daily simple returns of the assets, daily risk-free rate and state variables.

    Calendars differ (gold futures trade on some US fund holidays), so prices are
    forward-filled for at most 3 days before returns are taken. Rows before every
    asset has a price are dropped: no backfilling, which would leak future prices.
    """
    p = px[assets].ffill(limit=3)
    start = max(p[a].first_valid_index() for a in assets)
    p = p.loc[start:].dropna(how="any")
    rets = p.pct_change().iloc[1:]
    # Guard against data errors (e.g. a futures roll): clip absurd daily moves
    rets = rets.clip(-0.25, 0.25)

    idx = rets.index
    # 13-week T-bill discount yield (percent) -> daily simple rate
    irx = px["^IRX"].reindex(idx).ffill() / 100.0
    rf = (1 + irx.fillna(0)) ** (1 / 252) - 1
    state = pd.DataFrame(index=idx)
    state["vix"] = px["^VIX"].reindex(idx).ffill()
    state["term"] = (px["^TNX"] - px["^IRX"]).reindex(idx).ffill()
    return rets, rf, state


def month_ends(index):
    s = pd.Series(index, index=index)
    return pd.DatetimeIndex(s.groupby([index.year, index.month]).last().values)
