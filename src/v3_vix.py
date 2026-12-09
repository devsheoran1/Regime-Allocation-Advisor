"""Exploratory: VIX against local turbulence (DECISIONS D88, item 6). Descriptive, in-sample; no strategy uses it.
Writes outputs/v3/tables/t85_vix_vs_turbulence.* and t86_vix_episodes.*. Frozen numbers are not changed.
"""
import pickle

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

from . import config as C
from . import v2_signals as SG

OUT = C.OUT / "v3" / "tables"
REG = ["US", "EU", "IN"]
EPISODES = {"2008-09 financial crisis": ("2007-10", "2009-03"), "2011 euro-area crisis": ("2011-07", "2011-12"),
            "2020 pandemic": ("2020-02", "2020-04"), "2022": ("2022-01", "2022-12")}


def run():
    S = pickle.loads((C.OUT / "v2" / "cache" / "signals.pkl").read_bytes())
    dd = [d for d in S["dd"] if d in set(S["od"])]
    dd = pd.DatetimeIndex(dd)
    VU = S["VU"]
    T = SG.turbulence_target(VU, dd)
    vix = pd.Series(S["B"]["daily"]["VIX"].reindex(dd).ffill().values, index=dd)
    rows, ep_rows = [], []
    for r in REG:
        y = T[r]["turb"]
        rv = S["eqs"][r]["rv21"].reindex(dd)
        ok = y.notna() & vix.notna() & rv.notna()
        yy = y[ok].astype(int).values
        vv = vix[ok].values
        rr = rv[ok].values
        rule = (vv > 25).astype(int)
        tp = int(((rule == 1) & (yy == 1)).sum())
        fp = int(((rule == 1) & (yy == 0)).sum())
        fn = int(((rule == 0) & (yy == 1)).sum())
        tn = int(((rule == 0) & (yy == 0)).sum())
        prec = tp / (tp + fp) if tp + fp else np.nan
        rec = tp / (tp + fn) if tp + fn else np.nan
        far = fp / (fp + tn) if fp + tn else np.nan
        base = yy.mean()
        row = {"country": r, "months": int(ok.sum()), "turbulent months (%)": 100 * base,
               "VIX above 25 rule: precision (%)": 100 * prec, "VIX above 25 rule: recall (%)": 100 * rec,
               "VIX above 25 rule: false-alarm rate (%)": 100 * far, "VIX above 25 rule: AUC": roc_auc_score(yy, vv)}
        X = {"VIX only": np.c_[vv], "local realised volatility only": np.c_[rr], "both together": np.c_[vv, rr]}
        for name, Xm in X.items():
            mu, sd = Xm.mean(axis=0), Xm.std(axis=0)
            Z = (Xm - mu) / sd
            m = LogisticRegression(C=1.0, max_iter=1000).fit(Z, yy)
            p = m.predict_proba(Z)[:, 1]
            row[f"logistic, {name}: AUC"] = roc_auc_score(yy, p)
            if name == "both together":
                row["logistic, both: coef VIX (per s.d.)"] = m.coef_[0][0]
                row["logistic, both: coef local volatility (per s.d.)"] = m.coef_[0][1]
        rows.append(row)
        for ename, (a, b) in EPISODES.items():
            mask = (ok[ok].index >= pd.Period(a, "M").start_time) & (ok[ok].index <= pd.Period(b, "M").end_time) if False else None
            idx = y[ok].index
            sel = (idx >= pd.Timestamp(a)) & (idx <= pd.Timestamp(b) + pd.offsets.MonthEnd(0))
            if sel.sum() == 0:
                continue
            ye, re_ = yy[sel], rule[sel]
            ep_rows.append({"country": r, "episode": ename, "months": int(sel.sum()), "turbulent months": int(ye.sum()),
                            "turbulent months flagged by VIX above 25": int(((ye == 1) & (re_ == 1)).sum()),
                            "months flagged by VIX above 25": int(re_.sum())})
    df = pd.DataFrame(rows).set_index("country")
    ep = pd.DataFrame(ep_rows)
    df.to_csv(OUT / "t85_vix_vs_turbulence.csv")
    ep.to_csv(OUT / "t86_vix_episodes.csv", index=False)
    note = ("Exploratory, added after the v3 freeze (D88 item 6). Target: next-month turbulence of the study (D43). Descriptive, "
            "in-sample: no strategy and no threshold is tuned. The VIX above 25 rule is the study's rule with its fixed threshold. "
            "AUC = area under the curve (0.5 is no skill). Logistic models use standardised predictors. "
            "Sample: the months with a complete turbulence target and both predictors. For Europe and the United States this is the same 251 months as the frozen table; "
            "for India it is 251 months against the 232 in the frozen turbulence table, which also drops months without a phase reading, so the India rows are not the frozen rows.")
    (OUT / "t85_vix_vs_turbulence.md").write_text("# t85 VIX against local turbulence (exploratory, D88 item 6)\n\n" + note + "\n\n" + df.T.to_markdown(floatfmt=".3f") + "\n")
    (OUT / "t86_vix_episodes.md").write_text("# t86 VIX rule in four episodes (exploratory, D88 item 6)\n\n" + note + "\n\n" + ep.to_markdown(index=False, floatfmt=".0f") + "\n")
    print(df.T.round(3).to_string())
    print(ep.to_string(index=False))


if __name__ == "__main__":
    run()
