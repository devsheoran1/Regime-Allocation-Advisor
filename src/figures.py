"""Paper figures f10-f20 (static PNG). Palette: fixed categorical order, one hue for magnitude,
two hues + grey midpoint for polarity, one y-axis per panel (dataviz rules)."""
import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd

from . import config as C
from . import engine as E

SER = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
SEQ = LinearSegmentedColormap.from_list("seq", ["#eaf2fc", "#257de0", "#0b3d78"])
DIV = LinearSegmentedColormap.from_list("div", ["#f47230", "#f2f2f2", "#257de0"])
plt.rcParams.update({"figure.dpi": 140, "axes.grid": True, "grid.color": GRID, "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 8, "axes.edgecolor": INK2, "text.color": INK,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "lines.linewidth": 1.6,
                     "legend.frameon": False})


def _save(fig, name):
    C.FIG.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(C.FIG / f"{name}.png")
    plt.close(fig)


def _ts(bt):
    return bt.index.to_timestamp(how="end")


def make(S, cp2, BT, W, lab, mc, Gd):
    dd = S["dd"]
    od = dd[(dd >= "2005-12-01") & (dd <= "2026-10-31")]
    # f10 quadrant probabilities per region (stacked areas, one panel each)
    fig, axs = plt.subplots(3, 1, figsize=(8, 6), sharex=True)
    for ax, (r, q) in zip(axs, S["mac"]["quadrants"].items()):
        q = q.loc[od]
        cols = ["p_Recovery", "p_Overheat", "p_Stagflation", "p_Reflation"]
        ax.stackplot(q.index, q[cols].T.values, colors=SER[:4], labels=[c[2:] for c in cols], alpha=.9, lw=0)
        ax.set_ylim(0, 1); ax.set_title(f"{r}: real-time quadrant probabilities", loc="left")
    axs[0].legend(ncol=4, loc="upper left", fontsize=7)
    _save(fig, "f10_quadrant_probabilities")
    # f11 regime probability and its twins (US), two panels, one axis each
    reg = S["reg"]["US"]
    fig, axs = plt.subplots(2, 1, figsize=(8, 4), sharex=True)
    axs[0].fill_between(od, 0, reg["p_turb"].loc[od], color=SER[0], lw=0, label="GMM P(turbulent)")
    axs[0].step(od, reg["vix25"].loc[od] * 0.98, color=SER[1], lw=1, where="post", label="VIX > 25")
    sv = S["mac"]["survey"]["US"]["elevated"].reindex(od).astype(float)
    axs[0].step(od, sv * 0.9, color=SER[2], lw=1, where="post", label="Survey z3 < -1.0")
    axs[0].set_ylim(0, 1.05); axs[0].legend(ncol=3, fontsize=7, loc="upper right"); axs[0].set_title("US regime signals", loc="left")
    axs[1].plot(od, S["B"]["daily"]["VIX"].reindex(od), color=INK2, lw=1); axs[1].set_title("VIX at the decision date", loc="left")
    _save(fig, "f11_regime_signals")
    # f12 reliability of the shrunk probability ensemble
    rel = cp2["reliability"]
    fig, ax = plt.subplots(figsize=(4, 4))
    ax.plot([.25, .75], [.25, .75], color=INK2, lw=1, ls="--", label="perfect calibration")
    ax.plot(rel["mean_p"], rel["observed"], "o-", color=SER[0], ms=5, label="gated ensemble (shrunk)")
    for _, r in rel.iterrows():
        ax.annotate(f"n={int(r['n'])}", (r["mean_p"], r["observed"]), fontsize=6, color=INK2, xytext=(3, -8), textcoords="offset points")
    ax.set_xlabel("forecast P(beats cash)"); ax.set_ylabel("observed frequency"); ax.legend(fontsize=7)
    ax.set_title("Reliability, 2006-2026", loc="left")
    _save(fig, "f12_reliability")
    # f13 ML gate timeline
    pg, vg = S["pgate"].set_index("year"), S["vgate"].set_index("year")
    rows = {"P: logistic": pg["LR on"], "P: GBM": pg["GBM on"], "Vol: HAR": vg["HAR on"], "Vol: GBM": vg["GBM on"],
            "Vol: Chronos": vg["Chronos on"]}
    M = pd.DataFrame(rows).T.astype(float)
    fig, ax = plt.subplots(figsize=(8, 2.4))
    ax.imshow(M.values, cmap=LinearSegmentedColormap.from_list("g", ["#f2f2f2", SER[0]]), aspect="auto", vmin=0, vmax=1)
    ax.set_yticks(range(len(M))); ax.set_yticklabels(M.index); ax.set_xticks(range(len(M.columns)))
    ax.set_xticklabels(M.columns, rotation=90); ax.grid(False)
    ax.set_title("ML gate: switched on (blue) or twin runs (grey), by year", loc="left")
    _save(fig, "f13_ml_gate")
    # f14 growth and drawdown, Balanced vs benchmarks
    show = ["Balanced | +probability tilt (Full)", "Balanced | Strategic", "60/40", "1/N", "RP", "baseline_v1 (VT: GBM + regimes)"]
    lbl = ["Balanced Full", "Balanced strategic", "60/40", "1/N", "Risk parity", "baseline_v1"]
    fig, axs = plt.subplots(2, 1, figsize=(8, 5.5), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    for k, l, c in zip(show, lbl, SER):
        w = (1 + BT[k]["ret"]).cumprod()
        axs[0].plot(_ts(BT[k]), w, color=c, label=l, lw=2 if "Full" in k else 1.2)
        axs[1].plot(_ts(BT[k]), 100 * (w / w.cummax() - 1), color=c, lw=1.2)
    axs[0].set_yscale("log")
    axs[0].yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda y, _: f"{y:g}"))
    axs[0].yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); axs[0].legend(fontsize=7, ncol=3); axs[0].set_title("Growth of 1, net of costs (log)", loc="left")
    axs[1].set_title("Drawdown %", loc="left")
    _save(fig, "f14_growth_drawdown")
    # f15 ablation ladder (Sharpe), one small panel per profile
    fig, axs = plt.subplots(1, 5, figsize=(10, 2.8), sharey=True)
    for ax, p in zip(axs, list(E.PROFILES) + ["Risk parity"]):
        steps = E.STEPS if p != "Risk parity" else E.RP_STEPS
        keys = [f"{p} | {s}" for s in steps] if p != "Risk parity" else steps
        sh = [E.stats(BT[k])["Sharpe"] for k in keys]
        ax.bar(range(5), sh, color=SER[0], width=.7)
        ax.set_xticks(range(5)); ax.set_xticklabels(["base", "+VT", "+reg", "+MLvol", "+tilt"], rotation=45)
        ax.set_title(p, loc="left")
    axs[0].set_ylabel("Sharpe 2006-2026")
    _save(fig, "f15_ablation_ladder")
    # f16 start-year rank heatmap
    rk = lab["rank"]
    fig, ax = plt.subplots(figsize=(9, 5))
    im = ax.imshow(rk.values, cmap=SEQ.reversed(), aspect="auto")
    ax.set_yticks(range(len(rk))); ax.set_yticklabels(rk.index)
    ax.set_xticks(range(len(rk.columns))); ax.set_xticklabels(rk.columns, rotation=60, ha="right"); ax.grid(False)
    for i in range(rk.shape[0]):
        for j in range(rk.shape[1]):
            ax.text(j, i, int(rk.values[i, j]), ha="center", va="center", fontsize=6, color=INK if rk.values[i, j] > 5 else "white")
    ax.set_title("Allocation Lab (hindsight): Sharpe rank from start year to Nov 2026 (1 = best)", loc="left")
    _save(fig, "f16_lab_startyear_rank")
    # f17 archetype heatmap, USD, CE mean with hatching where median MaxDD breaches tolerance
    a = lab["arche"]
    a = a[a["currency"] == "USD"]
    piv = a.pivot_table(index=["profile", "horizon (y)"], columns="mix", values="CE mean %", sort=False)
    hat = a.pivot_table(index=["profile", "horizon (y)"], columns="mix", values="hatched (breaches tolerance)", sort=False)
    fig, ax = plt.subplots(figsize=(10, 5))
    v = np.nanmax(np.abs(piv.values))
    ax.imshow(piv.values, cmap=DIV, vmin=-v, vmax=v, aspect="auto")
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            if hat.values[i, j]:
                ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, fill=False, hatch="///", edgecolor=INK2, lw=0))
            ax.text(j, i, f"{piv.values[i, j]:.1f}", ha="center", va="center", fontsize=6)
    ax.set_yticks(range(len(piv))); ax.set_yticklabels([f"{p} {h}y" for p, h in piv.index])
    ax.set_xticks(range(len(piv.columns))); ax.set_xticklabels(piv.columns, rotation=60, ha="right"); ax.grid(False)
    ax.set_title("Investor archetypes (USD): bootstrap certainty-equivalent %, hatched = median MaxDD beyond tolerance", loc="left")
    _save(fig, "f17_lab_archetypes")
    # f18 Monte Carlo fan chart, Balanced strategic, 10 years
    f = mc["fan"]["Balanced | strategic"]
    x = np.arange(1, f.shape[1] + 1) / 12
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.fill_between(x, f[0], f[4], color=SER[0], alpha=.15, lw=0, label="5-95%")
    ax.fill_between(x, f[1], f[3], color=SER[0], alpha=.35, lw=0, label="25-75%")
    ax.plot(x, f[2], color=SER[0], label="median")
    ax.axhline(1, color=INK2, lw=.8)
    ax.set_xlabel("years"); ax.legend(fontsize=7, loc="upper left")
    ax.set_title(f"Balanced strategic mix, 10y Monte Carlo (regime-conditional, P(turb) now {mc['p_now']:.2f})", loc="left")
    _save(fig, "f18_mc_fan")
    # f19 calibration: realised 5y wealth vs predicted 5-95% band
    cal = mc["cal"]
    c = cal[cal["profile"] == "Balanced"]
    t = pd.PeriodIndex(c["start"], freq="M").to_timestamp()
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.fill_between(t, c["p5"], c["p95"], color=SER[0], alpha=.2, lw=0, label="predicted 5-95%")
    ax.plot(t, c["realised"], color=SER[1], label="realised 5y wealth")
    ax.legend(fontsize=7); ax.set_title("Monte Carlo calibration, Balanced strategic, by start month", loc="left")
    _save(fig, "f19_mc_calibration")
    # f20 guardrail timeline
    Gb = Gd.drop(columns=[c for c in Gd if "Harvey" in c or "LLM" in c]).astype(float)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.imshow(Gb.T.values, aspect="auto", cmap=LinearSegmentedColormap.from_list("f", ["#f2f2f2", SER[7]]), vmin=0, vmax=1,
              interpolation="nearest")
    ax.set_yticks(range(Gb.shape[1])); ax.set_yticklabels(Gb.columns, fontsize=6)
    ticks = [i for i, d in enumerate(Gb.index) if d.month == 12 and d.year % 2 == 0]
    ax.set_xticks(ticks); ax.set_xticklabels([Gb.index[i].year + 1 for i in ticks]); ax.grid(False)
    ax.set_title("Guardrails fired (red) by month", loc="left")
    _save(fig, "f20_guardrails")
