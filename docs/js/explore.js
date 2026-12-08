/* "Explore the research": the six research pages, restyled for v3. Public strategy names only; long tables
   sit behind "Show the full table". Uses the helpers in app.js and the formats in format.js. */
"use strict";
(() => {
  const SUB = [["regimes", "Regimes"], ["bonds", "Bonds"], ["alts", "Alternatives"], ["lab", "Build your own"], ["forward", "Forward view"], ["methods", "Methods"]];
  const ASSET = { EQ: "Equity", BD_S: "Short bonds", BD_M: "Medium bonds", BD_L: "Long bonds", COMM: "Commodities", GOLD: "Gold", ALT: "Alternatives", CASH: "Cash" };
  const assetName = (a, r) => (a === "BD_S" && r === "IN") ? "T-bills (short)" : ASSET[a] || a;
  const PHASE = { Recovery: "#56B4E9", Expansion: "#009E73", Slowdown: "#E69F00", Downturn: "#D55E00", "Neutral (stale)": "#bbbbbb" };
  const PHASES = ["Recovery", "Expansion", "Slowdown", "Downturn"];
  const phaseName = s => s.replace("Neutral (stale)", "Neutral (data not current)");
  const CALM = "#56B4E9", TURB = "#D55E00";
  const TOGGLE = { "(b) 10% comm, 0% gold": [10, 0], "(c) 0% comm, 10% gold": [0, 10] };
  const toggleName = t => TOGGLE[t] ? `Commodities ${F.share(TOGGLE[t][0])}, gold ${F.share(TOGGLE[t][1])}` : t;
  const seriesName = s => s.startsWith("ALT sleeve") ? "Alternatives sleeve" : s;

  const full = body => `<details><summary>Show the full table</summary>${body}</details>`;
  const sec = (title, sub, body, means) => `<section class="sec" style="padding-top:48px"><h2>${title}</h2>${sub ? `<p class="sub">${sub}</p>` : ""}<div class="card">${body}</div>${means ? `<p class="means">${means}</p>` : ""}</section>`;

  function shell(el, page, title, lead, opts = {}) {
    el.innerHTML = `<nav class="subnav" aria-label="Research pages">${SUB.map(([k, l]) => `<a href="#${k}" class="${k === page ? "on" : ""}">${l}</a>`).join("")}</nav>
      <section class="page-head" style="padding-top:28px"><h1>${title}</h1><p class="lead">${lead}</p>
      <div class="pills" style="margin:20px 0 0">${opts.region === false ? "" : '<span class="seg" id="seg-r"></span>'}${opts.profile ? '<span class="seg" id="seg-p"></span>' : ""}</div></section><div id="body"></div>`;
    seg("seg-r", Object.keys(REGION).map(k => [k, REGION[k]]), S.r, k => { S.r = k; redraw(); });
    seg("seg-p", PROFILES.map(k => [k, k]), S.p, k => { S.p = k; redraw(); });
    return document.getElementById("body");
  }
  const bars = (name, x, y, color, fmt) => ({ type: "bar", name, x, y, customdata: y.map(fmt), marker: { color }, hovertemplate: `%{x}: %{customdata}<extra>${name}</extra>` });

  // ---------------------------------------------------------------- regimes
  function heat(corr, order, r) {
    const col = v => { const a = Math.min(1, Math.abs(v)), c = v >= 0 ? [214, 96, 77] : [67, 147, 195]; return `rgb(${c.map(x => Math.round(255 + (x - 255) * a)).join(",")})`; };
    return `<div class="scroll"><table class="heat"><tr><th></th>${order.map(a => `<th>${assetName(a, r)}</th>`).join("")}</tr>
      ${order.map(a => `<tr><th class="l">${assetName(a, r)}</th>${order.map(b => `<td style="background:${col(corr[a][b])}">${F.ratio(corr[a][b])}</td>`).join("")}</tr>`).join("")}</table></div>`;
  }
  PAGES.regimes = async el => {
    const [rg, cor, T] = await Promise.all([J("regimes"), J("correlations"), J("tables_regimes")]);
    const R = S.r, G = rg[R];
    const body = shell(el, "regimes", "Regimes", `Two readings of the market in ${IN_REGION[R]}: the AI model's monthly probability of turbulence and the human analyst's business-cycle phase.`);
    const sum = T.t31a.filter(r => r.region === R);
    const turb = sum.find(r => r.classifier === "AI regime" && r.state === "Turbulent");
    const order = ["EQ", "BD_S", "BD_M", "BD_L", "COMM", "GOLD", "ALT"].filter(a => cor[`${R}|Calm`][a]);
    const stats = T.t32a.filter(r => r.region === R);
    const sharpe = (cls, s) => order.map(a => (stats.find(r => r.classifier === cls && r.state === s && r.asset === a) || {}).Sharpe ?? null);
    const lags = ["-3", "-2", "-1", "+0", "+1", "+2", "+3"];
    const pairName = p => p.split("-").map(x => REGION[x]).join(" and ");
    const pairs = T.t33a.map(r => { const [a, b] = r.pair.split("-"); return { r, name: pairName(r.pair), ys: lags.map(l => r[`corr P_turb ${a}(t) vs ${b}(t${l})`]) }; });
    const pn = [...new Set(T.t33b.map(r => r.pair))];
    const corrOf = (p, a, s) => (T.t33b.find(r => r.pair === p && r.asset === a && r["joint state"] === s) || {})["corr (USD)"];
    body.innerHTML = `
    ${sec("Regime timeline", "AI probability of turbulence (line) above the human analyst's phase (coloured strip).", `<div id="ch-tl" class="chart" style="min-height:340px"></div>`,
      `The AI model called ${F.share(turb["% of months"])} of months turbulent, in spells of ${F.spell(turb["avg duration (months)"])} months on average.`)}
    ${sec("Months in each state", "", full(table(["Reading", "State", "Months", "Share", "Average spell (months)"], sum.map(r => [r.classifier === "AI regime" ? "AI model" : "Human analyst", phaseName(r.state), F.count(r.months), F.share(r["% of months"]), F.spell(r["avg duration (months)"])]), { left: [1] })))}
    ${sec("Asset Sharpe ratios, calm vs turbulent months", "By the AI model's reading.", `<div id="ch-ai" class="chart"></div>`)}
    ${sec("Asset Sharpe ratios by business-cycle phase", "By the human analyst's reading.", `<div id="ch-ph" class="chart"></div>`)}
    ${sec("Correlations in calm and turbulent months", "Monthly home-currency returns, split by the AI model's reading.",
      full(`<h3>Calm</h3>${heat(cor[`${R}|Calm`], order, R)}<h3 style="margin-top:20px">Turbulent</h3>${heat(cor[`${R}|Turbulent`], order, R)}`),
      `Equity and gold correlate ${F.ratio(cor[`${R}|Calm`].EQ.GOLD)} in calm months and ${F.ratio(cor[`${R}|Turbulent`].EQ.GOLD)} in turbulent months.`)}
    ${sec("Do the markets agree?", "How often two markets get the same AI reading, and Cohen's kappa (agreement beyond chance).",
      table(["Markets", "Same AI reading", "Cohen's kappa"], pairs.map(p => [p.name, F.share(p.r["% months same AI regime"]), F.ratio(p.r["Cohen's kappa"])])))}
    ${sec("Which market moves first?", "Correlation of the first market's turbulence probability with the second's, three months before to three months after.", `<div id="ch-lag" class="chart"></div>`)}
    ${sec("Diversification when both markets are turbulent", "Correlations between two markets, in US dollars.", `<div id="ch-both" class="chart"></div>`,
      `Equity correlations move from ${pn.map(p => `${F.ratio(corrOf(p, "equity", "both calm"))} to ${F.ratio(corrOf(p, "equity", "both turbulent"))} (${pairName(p)})`).join(", ")} when both turn turbulent.`)}`;
    const shapes = G.dates.map((d, i) => G.phase[i] && { type: "rect", xref: "x", yref: "paper", x0: d, x1: G.dates[i + 1] || d, y0: 0, y1: 0.07, fillcolor: PHASE[G.phase[i]], line: { width: 0 } }).filter(Boolean);
    const legend = Object.keys(PHASE).filter(p => G.phase.includes(p)).map(p => ({ x: [null], y: [null], type: "scatter", mode: "markers", marker: { symbol: "square", size: 11, color: PHASE[p] }, name: phaseName(p) }));
    plot("ch-tl", [{ x: G.dates, y: G.P_turb, name: "AI turbulence probability", mode: "lines", line: { color: "#2F6FDE", width: 1.6 }, customdata: G.P_turb.map(F.weight), hovertemplate: "%{x|%b %Y}: %{customdata}<extra></extra>" }].concat(legend),
      { height: 340, shapes, xaxis: { type: "date" }, yaxis: { range: [-0.1, 1.02], tickformat: ".0%" } });
    const x = order.map(a => assetName(a, R));
    plot("ch-ai", [bars("Calm", x, sharpe("AI regime", "Calm"), CALM, F.ratio), bars("Turbulent", x, sharpe("AI regime", "Turbulent"), TURB, F.ratio)], { barmode: "group", height: 300 });
    plot("ch-ph", PHASES.map(p => bars(p, x, sharpe("Human phase", p), PHASE[p], F.ratio)), { barmode: "group", height: 300 });
    plot("ch-lag", pairs.map((p, i) => ({ x: ["3 before", "2 before", "1 before", "same month", "1 after", "2 after", "3 after"], y: p.ys, name: p.name, mode: "lines+markers", line: { color: ["#1F3A5F", "#8a919c", "#56B4E9"][i] }, customdata: p.ys.map(F.ratio), hovertemplate: "%{x}: %{customdata}<extra></extra>" })), { height: 280 });
    const cats = pn.flatMap(p => ["equity", "long bond"].map(a => `${p} ${a}`));
    plot("ch-both", [["both calm", CALM], ["both turbulent", TURB]].map(([s, c]) => bars(s, cats, pn.flatMap(p => ["equity", "long bond"].map(a => corrOf(p, a, s))), c, F.ratio)), { barmode: "group", height: 280 });
  };

  // ---------------------------------------------------------------- bonds
  PAGES.bonds = async el => {
    const T = await J("tables_bonds"), R = S.r;
    const body = shell(el, "bonds", "Bonds", `Did long bonds beat short bonds in a given state? Long minus short return a year, by the state at the decision date.`);
    const rows = T.t40.filter(r => r.region === R), of = c => rows.filter(r => r.classifier === c);
    const ai = of("AI regime"), ph = of("human phase"), px = of("phase x inflation overlay");
    const g = s => (ai.find(r => r.state === s) || {})["long minus short % ann."];
    const best = ph.reduce((a, b) => b["long minus short % ann."] > a["long minus short % ann."] ? b : a);
    body.innerHTML = `
    ${R === "IN" ? '<div class="callout">No medium-tenor Indian bond index with a long history was accessible; India uses a long bond and T-bills.</div>' : ""}
    ${sec("By the AI model's reading", "", `<div id="ch-b-ai" class="chart"></div>`, `Long bonds beat short bonds by ${F.chg(g("Turbulent"))} a year after a turbulent reading and by ${F.chg(g("Calm"))} after a calm one.`)}
    ${sec("By the human analyst's phase", "", `<div id="ch-b-ph" class="chart"></div>`, `The best phase for long bonds was ${phaseName(best.state)} (${F.chg(best["long minus short % ann."])} a year over ${F.count(best.months)} months).`)}
    ${sec("By phase and inflation reading", "Small groups are noisy: read them as description, not as a rule.",
      full(table(["State", "Months", "Short", "Medium", "Long", "Long minus short"], px.map(r => [phaseName(r.state).replace(" | ", ", inflation "), F.count(r.months), F.chg(r["BD_S excess % ann."]), F.chg(r["BD_M excess % ann."]), F.chg(r["BD_L excess % ann."]), F.chg(r["long minus short % ann."])]))))}`;
    const draw = (id, rs, color) => plot(id, [bars("Long minus short", rs.map(r => phaseName(r.state)), rs.map(r => r["long minus short % ann."]), rs.map(color), F.chg)], { height: 260, showlegend: false, yaxis: { ticksuffix: "%" } });
    draw("ch-b-ai", ai, r => r.state === "Calm" ? CALM : TURB);
    draw("ch-b-ph", ph, r => PHASE[r.state] || "#bbb");
  };

  // ---------------------------------------------------------------- alternatives, factors, sectors
  PAGES.alts = async el => {
    const T = await J("tables_alts"), R = S.r;
    const body = shell(el, "alts", "Alternatives", "How the alternatives sleeve, equity factors and sectors behaved in each regime and phase.", { profile: true });
    const ser = T.t44.map(r => r.series), b = T.t44b.filter(r => r["region regime"] === R), fac = T.t45.filter(r => r.region === R);
    const sl = T.t44.find(r => r.series.startsWith("ALT sleeve"));
    const worst = fac.reduce((a, x) => x["Turb-Calm"] < a["Turb-Calm"] ? x : a);
    const tog = T.t41.filter(r => r.region === R && r.profile === S.p);
    const months = s => String(s).replace(/\d{4}-\d{2}/g, monthName);
    body.innerHTML = `
    <div class="callout info"><b>Descriptive only.</b> These tables describe history; they are not tested, and no strategy uses them.</div>
    ${sec("Alternatives", `Monthly, US dollars; correlation with ${REGION[R]} equity in home currency.`,
      full(table(["Series", "Sample", "Return a year", "Volatility", "Sharpe", "Largest drawdown", "Skew", "Correlation with equity"],
        T.t44.map(r => [seriesName(r.series), `${months(r.first)} – ${months(r.last)}`, F.chg(r["CAGR %"]), F.pct(r["vol %"]), F.ratio(r.Sharpe), F.chg(r["MaxDD %"]), F.ratio(r.skew), F.ratio(r[`corr ${R} equity`])]), { left: [1] })),
      `The alternatives sleeve had a Sharpe ratio of ${F.ratio(sl.Sharpe)} and a largest drawdown of ${F.chg(sl["MaxDD %"])}; its correlation with US equity is ${F.ratio(sl["corr US equity"])}, so it diversified less than its name suggests.`)}
    ${sec("Alternatives by AI reading", "Return above cash a year.", `<div id="ch-alt" class="chart"></div>`)}
    ${sec("Factors and sectors by regime and phase", "Return above cash a year.",
      `<div id="ch-fac" class="chart"></div>${full(table(["Series", "All", "Calm", "Turbulent", "Turbulent minus calm", ...PHASES], fac.map(r => [r.series, F.chg(r.all), F.chg(r.Calm), F.chg(r.Turbulent), F.chg(r["Turb-Calm"]), ...PHASES.map(p => F.chg(r[p]))])))}`,
      `${worst.series} has the largest turbulent-minus-calm gap (${F.chg(worst["Turb-Calm"])} a year).`)}
    ${sec("Commodities and gold: other splits", `${S.p} profile. The main study holds both; these are the two alternatives tested.`,
      full(table(["Split", "Strategy", "Return a year", "Volatility", "Sharpe", "Largest drawdown"], tog.map(r => [toggleName(r.toggle), PUBLIC[r.strategy] || r.strategy, F.chg(r["CAGR %"]), F.pct(r["Vol %"]), F.ratio(r.Sharpe), F.chg(r["Max DD %"])]), { left: [1] })))}`;
    const names = ser.map(seriesName);
    plot("ch-alt", [["Calm", CALM], ["Turbulent", TURB]].map(([s, c]) => bars(s, names, ser.map(x => (b.find(r => r.series === x && r.state === s) || {})["excess ret % ann"] ?? null), c, F.chg)),
      { barmode: "group", height: 380, legend: { y: 1.12 }, yaxis: { ticksuffix: "%" }, xaxis: { tickangle: -30 } });
    plot("ch-fac", [bars("Turbulent minus calm", fac.map(r => r.series), fac.map(r => r["Turb-Calm"]), fac.map(r => r["Turb-Calm"] >= 0 ? "#009E73" : TURB), F.chg)],
      { height: 320, showlegend: false, yaxis: { ticksuffix: "%" }, xaxis: { tickangle: -40 } });
  };

  // ---------------------------------------------------------------- build your own
  const mixName = m => m.startsWith("60/40") ? "60/40" : m.startsWith("Permanent") ? "All-weather" : m === "1/N" ? "Equal weight"
    : m.startsWith("Hindsight max CAGR") ? `Hindsight: highest return, drawdown above ${F.share(-20)}`
    : m.startsWith("Hindsight min vol") ? `Hindsight: lowest volatility, cash at most ${F.share(20)}` : m.startsWith("Hindsight max Sharpe") ? "Hindsight: highest Sharpe" : m;
  PAGES.lab = async el => {
    const R = S.r;
    const [L, T] = await Promise.all([J("lab_" + R), J("tables_lab")]);
    const body = shell(el, "lab", "Build your own", `Mix the assets of an investor in ${IN_REGION[R]} in steps of ten points and see how that mix would have done against every other mix.`);
    const A = L.assets, M = L.grid_metrics, N = L.grid_weights.length;
    if (!L._idx) { L._idx = new Map(L.grid_weights.map((g, i) => [g.join(","), i])); L._sorted = Float64Array.from(M.Sharpe.filter(F.ok)).sort(); }
    const below = (s, eq) => { let lo = 0, hi = L._sorted.length; while (lo < hi) { const m = (lo + hi) >> 1; if (L._sorted[m] < s || (eq && L._sorted[m] === s)) lo = m + 1; else hi = m; } return lo; };
    const c = T.t46.filter(r => r.region === R), c6040 = c.find(r => r.mix.startsWith("60/40"));
    const saa = T.t35.filter(r => r.region === R && r.strategy === "S0 Buy-and-hold SAA");
    const start = () => A.map(a => Math.round(10 * (c6040["w " + a] || 0)) * 10);
    S.mix = S.mix || {};
    let w = S.mix[R] && L._idx.has(S.mix[R].join(",")) ? S.mix[R] : (S.mix[R] = start());
    body.innerHTML = `
    <div class="callout"><b>Hindsight warning.</b> This describes the past; it does not choose anything. ${F.count(N)} mixes, rebalanced monthly, net of trading costs, ${monthName(L.sample[0].slice(0, 7))} to ${monthName(L.sample[1].slice(0, 7))}.</div>
    <section class="sec g2" style="padding-top:24px">
      <div class="card"><h3>Your mix</h3><p class="sub">Cash takes whatever is left.</p><div class="sliders">${A.map((a, i) => `<div class="slider-row"><span>${assetName(a, R)}</span>
        <input type="range" min="0" max="100" step="10" value="${w[i]}" id="sl-${a}" ${a === "CASH" ? "disabled" : ""} aria-label="${assetName(a, R)} weight"><span class="v" id="v-${a}"></span></div>`).join("")}</div><div class="stats" id="lab-stats"></div></div>
      <div class="card"><h3>Where it sits</h3><p class="sub">Every mix by volatility and return (grey), yours (navy) and reference portfolios.</p><div id="ch-lab" class="chart" style="min-height:380px"></div></div></section>
    ${sec("Reference mixes", "", full(table(["Mix", "Return a year", "Volatility", "Sharpe", "Largest drawdown", "Share of mixes with a lower Sharpe"], c.map(r => [mixName(r.mix), F.chg(r["CAGR %"]), F.pct(r["Vol %"]), F.ratio(r.Sharpe), F.chg(r["Max DD %"]), F.share(r["pct of grid with lower Sharpe"])]))
      + table(["Buy-and-hold in the backtest", "Return a year", "Volatility", "Sharpe", "Largest drawdown"], saa.map(r => [r.profile, F.chg(r["CAGR %"]), F.pct(r["Vol %"]), F.ratio(r.Sharpe), F.chg(r["Max DD %"])]))))}`;
    const draw = () => {
      const i = L._idx.get(w.join(",")), s = M.Sharpe[i];
      const pct = F.ok(s) ? F.shareRange(Math.round(100 * below(s, false) / N), Math.round(100 * below(s, true) / N)) : F.NA;
      document.getElementById("lab-stats").innerHTML = [["Return a year", F.chg(M["CAGR %"][i])], ["Volatility", F.pct(M["Vol %"][i])], ["Sharpe ratio", F.ratio(s)],
        ["Largest drawdown", F.chg(M["Max DD %"][i])], ["Average worst month", F.chg(M["CVaR 5% %"][i])], ["Mixes with a lower Sharpe", pct]].map(([k, v]) => `<div><p class="k">${k}</p><p class="v">${v}</p></div>`).join("");
      A.forEach((a, k) => { document.getElementById("v-" + a).textContent = F.share(w[k]); document.getElementById("sl-" + a).value = w[k]; });
      const pts = (name, rs, label, marker) => ({ type: "scatter", mode: "markers", name, x: rs.map(r => r["Vol %"]), y: rs.map(r => r["CAGR %"]), marker,
        customdata: rs.map(r => `${label(r)}: return ${F.chg(r["CAGR %"])}, volatility ${F.pct(r["Vol %"])}`), hovertemplate: "%{customdata}<extra></extra>" });
      plot("ch-lab", [
        { type: "scatter", mode: "markers", x: M["Vol %"], y: M["CAGR %"], marker: { size: 3, color: "rgba(120,128,140,0.16)" }, name: "All mixes", hoverinfo: "skip" },
        pts("Reference mixes", c, r => mixName(r.mix), { size: 9, color: "#3a414c", symbol: "diamond" }),
        pts("Buy-and-hold profiles", saa, r => r.profile, { size: 9, color: "#8a919c", symbol: "square" }),
        pts("Your mix", [{ "Vol %": M["Vol %"][i], "CAGR %": M["CAGR %"][i] }], () => "Your mix", { size: 15, color: "#1F3A5F", line: { color: "#fff", width: 2 } }),
      ], { height: 380, xaxis: { type: "linear", ticksuffix: "%" }, yaxis: { type: "linear", ticksuffix: "%" } });
    };
    A.filter(a => a !== "CASH").forEach(a => {
      document.getElementById("sl-" + a).oninput = e => {
        const k = A.indexOf(a), ci = A.indexOf("CASH");
        const others = A.reduce((sum, x, j) => sum + (x === a || x === "CASH" ? 0 : w[j]), 0);
        const v = Math.min(+e.target.value, 100 - others);
        w[k] = v; if (ci >= 0) w[ci] = 100 - others - v;
        draw();
      };
    });
    draw();
  };

  // ---------------------------------------------------------------- forward view
  PAGES.forward = async el => {
    const [mc, T] = await Promise.all([J("montecarlo"), J("tables_forward")]);
    const R = S.r, P = S.p;
    const managed = OPTIONS.filter(o => !o.bench), o = managed.find(x => x.k === S.fan) || managed[0];
    const body = shell(el, "forward", "Forward view", `Five-year scenarios for a ${P} investor in ${IN_REGION[R]}, built from each strategy's own past returns.`, { profile: true });
    const fan = mc.fans[`${R} | ${P} | ${o.w}`];
    const row = T.t42.find(r => r.region === R && r.profile === P && r.strategy === o.t);
    const cal = T.t42b.find(r => r.region === R && r.profile === P && r.strategy === o.t);
    body.innerHTML = `
    <div class="callout"><b>Scenario range, not a forecast.</b> Past monthly returns are resampled in blocks, weighted towards months that looked like today (AI turbulence probability ${F.weight(row["P_turb today"])}).</div>
    <div class="pills" style="margin:20px 0 0"><span class="seg" id="seg-fan"></span></div>
    ${sec(`What ${F.start(R)} could become: ${o.name}`, "Median path, the middle half of scenarios (dark) and nine in ten (light).", `<div id="ch-fan" class="chart" style="min-height:380px"></div>`,
      `The median scenario returns ${F.chg(row["median ann. %"])} a year; the bad case ${F.chg(row["bad (5th pct) ann. %"])} and the good case ${F.chg(row["good (95th pct) ann. %"])}.`)}
    ${sec("Scenario statistics", "", full(table(["Measure", "Value"], [["Chance of a loss over five years", F.share(row["P(loss over 5y) %"])], ["Bad case, return a year", F.chg(row["bad (5th pct) ann. %"])], ["Median, return a year", F.chg(row["median ann. %"])],
        ["Good case, return a year", F.chg(row["good (95th pct) ann. %"])], ["Median largest drawdown", F.chg(row["median max DD %"])], ["Chance the drawdown exceeds your limit", F.share(row["P(max DD worse than tolerance) %"])]])),
      `Checked on ${F.count(cal.starts)} past start months, actual five-year outcomes fell inside the band ${F.share(cal.coverage_pct)} of the time (target ${F.share(90)}), below it ${F.share(cal.below_pct)} and above it ${F.share(cal.above_pct)}.`)}`;
    seg("seg-fan", managed.map(x => [x.k, x.name]), o.k, k => { S.fan = k; redraw(); });
    const x = fan[0].map((_, i) => i + 1);
    const rgba = a => `rgba(${[1, 3, 5].map(i => parseInt(o.color.slice(i, i + 2), 16)).join(",")},${a})`;
    const band = (lo, hi, c, name) => [{ x, y: fan[hi], mode: "lines", line: { width: 0 }, showlegend: false, hoverinfo: "skip" },
      { x, y: fan[lo], mode: "lines", line: { width: 0 }, fill: "tonexty", fillcolor: c, name, hoverinfo: "skip" }];
    const top = Math.max(...fan[4]), ticks = [];
    for (let v = 1; v <= top * 1.05; v += top > 4 ? 1 : 0.5) ticks.push(v);
    plot("ch-fan", band(0, 4, rgba(0.13), "Nine in ten").concat(band(1, 3, rgba(0.3), "Middle half"),
      [{ x, y: fan[2], mode: "lines", line: { color: o.color, width: 2.2 }, name: "Median", customdata: fan[2].map(v => F.money(R, v)), hovertemplate: "month %{x}: %{customdata}<extra></extra>" }]),
      { height: 380, margin: { l: 56, r: 12, t: 12, b: 44 }, xaxis: { title: { text: "months ahead" } }, yaxis: { tickvals: ticks, ticktext: ticks.map(v => F.compact(R, v)) } });
  };

  // ---------------------------------------------------------------- methods
  PAGES.methods = async el => {
    const [meta, T] = await Promise.all([J("meta"), J("tables_methods")]);
    const body = shell(el, "methods", "Methods", "How data become signals, signals become weights, and weights become the results on this site.", { region: false });
    const stale = (T.t31a.find(x => x.region === "IN" && x.state === "Neutral (stale)") || {}).months;
    const HYP = { H1: "Spotting stress: AI vs human", H2: "Tilts: AI or blend vs human", H3: "Human or AI vs buy-and-hold", "H3 (S0 vs benchmark)": "Buy-and-hold vs benchmarks" };
    const list = items => `<ul class="list">${items.map(x => `<li>${x}</li>`).join("")}</ul>`;
    body.innerHTML = `
    ${sec("The pipeline", "", list([
      "<b>Data.</b> Monthly home-currency returns, first-release macro data and daily market series, only what was dated on or before each decision date.",
      "<b>Human analyst.</b> Lumholdt's four business-cycle phases, an inflation overlay, a stress switch and a trend switch.",
      "<b>AI model.</b> Regime probabilities from each market's own data, logistic and gradient-boosting return models, machine-learning volatility forecasts.",
      "<b>Gate.</b> The AI model tilts only when its return models beat a simple rule-based twin on past data; otherwise its return tilt is zero.",
      "<b>Weights.</b> Tilts stay inside the risk profile's bands and pass a risk check. Human + AI averages the two sets of signals.",
      "<b>Evaluation.</b> Returns net of costs, bootstrap intervals, a test for luck, a placebo on pure noise and scenario simulation."]))}
    ${sec("Names used on this site", "", `<div data-mapping>${table(["Name here", "Technical term"], [["Buy-and-hold", "S0, strategic asset allocation (SAA)"], ["Human analyst", "S1, codified Lumholdt rules"], ["AI model", "S2, Gaussian mixture (GMM) regimes with gated return models"], ["Human + AI", "S3, equal blend of S1 and S2 signals"], ["AI turbulence probability", "P_turb"], ["All-weather", "Permanent Portfolio"]], { left: [1] })}</div>`)}
    ${sec("Risk profiles", "", table(["Profile", "Target volatility", "Equity range", "Tactical band (points)", "Cash", "Largest tolerated decline"], PROFILES.map(p => { const x = meta.profiles[p]; return [p, F.share(x.sigma), F.shareRange(x.eq_lo, x.eq_hi), `±${F.count(x.band)}`, F.share(x.cash), F.share(-x.maxdd)]; })))}
    ${sec("Protection against look-ahead", "", list(["Models are refit each January on past data only.", "Macro data enter at first release, with publication lags.", "Weights decided at month end trade the next day; costs apply to every non-cash holding.", "A test scrambles all data after a cut-off date and checks that nothing dated before it moves.", "Every variant tried is counted in the test for luck."]))}
    ${sec("Do the results hold at stricter confidence?", "Number of intervals that exclude zero. The pre-registered level is 90%; stricter levels were added afterwards and can only remove results.",
      full(table(["Question", "Market", "Tests", "At 90%", "At 95%", "At 99%"], T.t50b.map(x => [HYP[x.hypothesis] || x.hypothesis, REGION[x.region], F.count(x.rows), ...["90%", "95%", "99%"].map(l => F.count(x[`excl. zero at ${l}`]))]), { left: [1] })))}
    ${sec("Placebo: what does noise look like?", "Simulated datasets with unpredictable returns, run through the same pipeline. The range of Sharpe gaps (AI model minus Buy-and-hold) that luck alone produces.",
      full(table(["Market", "AI return gate open on noise", "Noise range, low", "Noise range, high"], T.t47.map(x => [REGION[x.region], F.share(x["any gate on % (mean)"]), F.diff(x["S2-S0 p5"]), F.diff(x["S2-S0 p95"])]))))}
    ${sec("Limitations", "", list([
      "The regional design was drawn up after a first, global design had been run.",
      `India's macro data are not current for part of the sample: the human analyst reads "Neutral" in ${F.count(stale)} months.`,
      "India has no medium-tenor bond index with a long history, so it holds a long bond and T-bills.",
      "A data bug that blanked inputs around holidays was fixed before the results were frozen, and the before and after were logged.",
      "The alternatives sleeve moves with equity more than its name suggests, and one of its funds is a relative-value fund rather than pure convertible arbitrage."]))}
    ${sec("First design, kept as a robustness check", "One global portfolio of nine asset classes with volatility targeting. Frozen and reported unchanged.",
      full(table(["Profile", "Strategy", "Return a year", "Volatility", "Sharpe", "Largest drawdown"], T.v1.map(x => [x.profile, x.strategy, F.chg(x["CAGR %"]), F.pct(x["Vol %"]), F.ratio(x.Sharpe), F.chg(x["Max DD %"])]), { left: [1] })))}
    ${sec("Use of generative AI", "", list(["<b>Claude (Anthropic)</b> was used for coding assistance and review. Every design choice and result was checked by the author.",
      "<b>Gemini (Google)</b> writes the short \"Today's view\" text. Every number in it is checked against the data and the full trace is shown. No generated text enters any data, signal, weight or result."]))}
    <p class="note">Raw index levels and returns of licensed series are not published here; only portfolio values and summary statistics.</p>`;
  };
})();
