"""v2 paper figures f30-f34 (static PNG, outputs/v2/figures). Same palette and style as figures.py."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .figures import SER, INK2, DIV          # noqa: F401  (sets the shared rcParams)
from .v2_study import FIG, _hold

PHASE_COL = {"Recovery": "#00b894", "Expansion": "#257de0", "Slowdown": "#f2a600", "Downturn": "#ec4647",
             "Neutral (stale)": "#cccccc", "None": "#eeeeee"}
REG_NAME = {"US": "US (USD)", "EU": "Europe (EUR)", "IN": "India (INR)"}


def _save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)


def f30_timelines(S):
    od = S["od"]
    fig, axes = plt.subplots(3, 1, figsize=(8, 6.5), sharex=True)
    for ax, r in zip(axes, ["US", "EU", "IN"]):
        ph = S["S1"][r]["phase"].loc[od]
        for d, p in ph.items():
            ax.axvspan(d, d + pd.offsets.MonthEnd(1), color=PHASE_COL.get(p, "#eeeeee"), alpha=.35, lw=0)
        ax.plot(od, S["preg"][r]["p_turb"].loc[od], color="#191919", lw=1.1, label="AI P(turbulent)")
        ax.axhline(.5, color=INK2, lw=.6, ls=":")
        ax.set_ylim(0, 1)
        ax.set_title(f"{REG_NAME[r]}: AI regime probability over the human phase (shading)", loc="left")
    hs = [plt.Rectangle((0, 0), 1, 1, color=c, alpha=.5) for k, c in PHASE_COL.items() if k != "None"]
    axes[0].legend(hs + [plt.Line2D([], [], color="#191919")], [k for k in PHASE_COL if k != "None"] + ["P_turb"],
                   ncol=6, fontsize=6.5, loc="upper left", bbox_to_anchor=(0, 1.32))
    _save(fig, "f30_regime_timelines")


def f31_corr_heatmaps(t32b):
    regs = ["US", "EU", "IN"]
    fig, axes = plt.subplots(3, 2, figsize=(7.5, 10))
    for i, r in enumerate(regs):
        for j, st in enumerate(["Calm", "Turbulent"]):
            ax = axes[i, j]
            try:
                x = t32b.xs((r, st), level=["region", "state"])["corr"].unstack("b")
            except KeyError:
                ax.axis("off"); continue
            x = x.loc[x.index, x.index]
            ax.imshow(x.values, cmap=DIV, vmin=-1, vmax=1)
            ax.set_xticks(range(len(x))); ax.set_xticklabels(x.columns, rotation=90, fontsize=6)
            ax.set_yticks(range(len(x))); ax.set_yticklabels(x.index, fontsize=6)
            ax.grid(False)
            for a in range(len(x)):
                for b in range(len(x)):
                    v = x.values[a, b]
                    if not np.isnan(v):
                        ax.text(b, a, f"{v:.1f}", ha="center", va="center", fontsize=5)
            ax.set_title(f"{REG_NAME[r]}: {st.lower()} months", loc="left")
    _save(fig, "f31_correlations_calm_vs_turbulent")


def f32_cross_region(P):
    fig, ax = plt.subplots(figsize=(8, 3))
    for k, r in enumerate(["US", "EU", "IN"]):
        ax.plot(P.index, P[r], color=SER[k], lw=1, label=REG_NAME[r])
    ax.axhline(.5, color=INK2, lw=.6, ls=":")
    ax.set_ylim(0, 1)
    ax.set_title("AI P(turbulent) by region, each from its own market data", loc="left")
    ax.legend(ncol=3, fontsize=7)
    _save(fig, "f32_cross_region_pturb")


def f33_cumulative(BT):
    fig, axes = plt.subplots(3, 1, figsize=(8, 8))
    lines = [("S0", "S0 Buy-and-hold SAA"), ("S1", "S1 Human rules"), ("S2", "S2 AI"), ("S3", "S3 Man + Machine"),
             ("60/40", "60/40"), ("Diversified 60/20", "Diversified 60/20")]
    for ax, r in zip(axes, ["US", "EU", "IN"]):
        for k, (key, lab) in enumerate(lines):
            bt = BT[(r, "Balanced", key)] if key.startswith("S") else BT[(r, "Benchmark", key)]
            w = (1 + bt["ret"]).cumprod()
            ax.plot(w.index.to_timestamp(), w.values, color=SER[k], lw=1.1 if key.startswith("S") else .9,
                    ls="-" if key.startswith("S") else "--", label=lab)
        ax.set_yscale("log")
        ax.set_title(f"{REG_NAME[r]}: growth of 1, Balanced profile, net of 10 bp", loc="left")
    axes[0].legend(ncol=3, fontsize=6.5)
    _save(fig, "f33_cumulative_balanced")


def f34_ce_diff(t36):
    x = t36.xs("S2 - S1", level="comparison")
    fig, ax = plt.subplots(figsize=(8, 3.2))
    labels, k = [], 0
    for i, r in enumerate(["US", "EU", "IN"]):
        for p in ["Conservative", "Balanced", "Growth", "Aggressive"]:
            row = x.loc[(r, p)]
            ax.errorbar(k, row["CE diff (bp/yr)"], yerr=[[row["CE diff (bp/yr)"] - row["CE 90% CI low"]],
                                                       [row["CE 90% CI high"] - row["CE diff (bp/yr)"]]],
                        fmt="o", color=SER[i], ms=4, capsize=2)
            labels.append(f"{r}\n{p[:4]}")
            k += 1
    ax.axhline(0, color=INK2, lw=.8)
    ax.set_xticks(range(k)); ax.set_xticklabels(labels, fontsize=6.5)
    ax.set_ylabel("bp per year")
    ax.set_title("H2: certainty-equivalent difference, S2 AI minus S1 human rules (90% block-bootstrap CI)", loc="left")
    _save(fig, "f34_ce_diff_s2_s1")
