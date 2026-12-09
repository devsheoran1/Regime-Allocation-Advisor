"""Exploratory decomposition of the Permanent Portfolio (DECISIONS D87 item 4), Balanced profile, per country.
Written to outputs/v3/tables/t83_permanent_decomposition.*. Frozen numbers are not changed.
"""
import pickle
import sys

import numpy as np
import pandas as pd

from . import config as C
from . import v2_data as V
from . import v2_engine as EN
from .engine import backtest, stats
from .v3_features import load_extra
from .v3_names import ASSET

OUT = C.OUT / "v3" / "tables"
REGIONS = ["US", "EU", "IN"]
GFC = (pd.Period("2008-09", "M"), pd.Period("2009-06", "M"))
COVID = (pd.Period("2020-02", "M"), pd.Period("2020-04", "M"))
GAMMA = 6          # Balanced profile (D39)
BASE = {"EQ": 0.25, "BD_L": 0.25, "GOLD": 0.25}   # the Permanent Portfolio as the study defines it (D41 benchmark)


def weights(variant):
    w = dict(BASE)
    if variant == "gold to cash":
        w["GOLD"] = 0.0
    if variant == "long bonds to cash":
        w["BD_L"] = 0.0
    return w


def bt_for(S, r, w, cost=10):
    VU = S["VU"]
    R = VU.R[r]
    od = [d for d in S["dd"] if d in set(S["od"])]
    names = [a for a in w if w[a] != 0]
    rows = {d: {a: w[a] for a in names} for d in od}
    Wdf = pd.DataFrame(rows).T.reindex(columns=names).fillna(0.0)
    cols = list(names)
    Rr = R.copy()
    return backtest(Wdf, Rr, R["CASH"], cost_bps=cost)


def policy_rising_months(EX, r, index):
    """Holding months that fall in calendar years where the policy rate rose over the year (year end above year start)."""
    p = EX["policy"][r].sort_index()
    years = {}
    for y in sorted(set(i.year for i in index)):
        s = p[(p.index.year == y)]
        if len(s) >= 2 and s.iloc[-1] > s.iloc[0]:
            years[y] = True
    return np.array([i.year in years for i in index]), sorted(years)


def metrics(bt, label, region, drop=None, keep=None):
    b = bt
    if drop is not None:
        b = b[~b.index.isin(drop)]
    if keep is not None:
        b = b[b.index.isin(keep)]
    st = stats(b, GAMMA)
    return {"country": region, "variant": label, "months": len(b), "Sharpe": st["Sharpe"],
            "CE at Balanced gamma % a year": st["CE (profile gamma) %"], "CAGR %": st["CAGR %"], "Max DD %": st["Max DD %"]}


def run():
    S = pickle.loads((C.OUT / "v2" / "cache" / "signals.pkl").read_bytes())
    V2 = pickle.loads((C.OUT / "v2" / "cache" / "v2_state.pkl").read_bytes())["BT"]
    EX = load_extra()
    rows = []
    for r in REGIONS:
        base_bt = bt_for(S, r, weights("as is"))
        mix = V2[(r, "Balanced", "S0")]
        mix_ce = stats(mix, GAMMA)["CE (profile gamma) %"]
        idx = base_bt.index
        gfc = [m for m in idx if GFC[0] <= m <= GFC[1]]
        covid = [m for m in idx if COVID[0] <= m <= COVID[1]]
        rising_mask, rising_years = policy_rising_months(EX, r, idx)
        rising = list(idx[rising_mask])
        variants = [
            ("as is (10 bp)", bt_for(S, r, weights("as is"), 10), None, None, None),
            ("gold to cash", bt_for(S, r, weights("gold to cash"), 10), None, None, None),
            ("long bonds to cash", bt_for(S, r, weights("long bonds to cash"), 10), None, None, None),
            ("excluding Sep 2008 to Jun 2009", bt_for(S, r, weights("as is"), 10), gfc, None, None),
            ("excluding Feb to Apr 2020", bt_for(S, r, weights("as is"), 10), covid, None, None),
            ("only years the policy rate rose", bt_for(S, r, weights("as is"), 10), None, rising, None),
            ("50 bp costs", bt_for(S, r, weights("as is"), 50), None, None, None),
        ]
        for label, bt, drop, keep, _ in variants:
            m = metrics(bt, label, r, drop=drop, keep=keep)
            # the strategic mix over the same months, so every difference compares like with like
            sub_mix = mix.copy()
            if drop is not None:
                sub_mix = sub_mix[~sub_mix.index.isin(drop)]
            if keep is not None:
                sub_mix = sub_mix[sub_mix.index.isin(keep)]
            m["CE minus strategic mix (Balanced) % a year"] = m["CE at Balanced gamma % a year"] - stats(sub_mix, GAMMA)["CE (profile gamma) %"]
            m["policy rising years"] = ", ".join(str(y) for y in rising_years) if keep is not None else ""
            rows.append(m)
        mix_row = metrics(mix, "strategic mix (frozen, reference)", r)
        mix_row["CE minus strategic mix (Balanced) % a year"] = 0.0
        mix_row["policy rising years"] = ""
        rows.append(mix_row)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "t83_permanent_decomposition.csv", index=False)
    note = ("Exploratory, added after the v3 freeze (D87 item 4). The Permanent Portfolio (a quarter each in equity, long bonds, "
            "gold and cash), Balanced profile, per country. Each row changes one thing. The reference row is the frozen strategic "
            "mix over the same months. Certainty-equivalent return at the Balanced risk aversion (gamma 6), net of costs. The policy-rising years use "
            "the BIS policy-rate series (D75): a year counts when the rate at year end is above the rate at the start of the year.")
    (OUT / "t83_permanent_decomposition.md").write_text("# t83 Permanent Portfolio decomposition (exploratory, D87 item 4)\n\n" + note + "\n\n" +
                                                         df.to_markdown(index=False, floatfmt=".3f") + "\n")
    print(df.round(3).to_string(index=False))
    return df


if __name__ == "__main__":
    run()
