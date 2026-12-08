/* Man vs Machine dashboard (v3): plain JS, no build step. Reads only docs/data/*.json (frozen v2.1 outputs
   plus the display-only public macro snapshot). Every number is formatted by js/format.js and every verdict
   word is computed from the data at render time. */
"use strict";

// ------------------------------------------------------------------ names
const REGION = { US: "United States", EU: "Euro area", IN: "India" };
const IN_REGION = { US: "the United States", EU: "the euro area", IN: "India" };
const CCY = { US: "USD", EU: "EUR", IN: "INR" };
const PROFILES = ["Conservative", "Balanced", "Growth", "Aggressive"];
const MONTH = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const monthName = ym => `${MONTH[+ym.slice(5, 7) - 1]} ${ym.slice(0, 4)}`;
// the six public options: s = key in strategies.json, t = name in the frozen tables, w = key in today.json
const OPTIONS = [
  { k: "bh", name: "Buy-and-hold", s: "S0 Buy-and-hold SAA", t: "S0 Buy-and-hold SAA", w: "S0", color: "#3D4451", desc: "Strategic mix, rebalanced, no tactical tilts" },
  { k: "hu", name: "Human analyst", s: "S1 Human rules", t: "S1 Human rules", w: "S1", color: "#C9641A", desc: "Tactical tilts from Lumholdt's business-cycle phases" },
  { k: "ai", name: "AI model", s: "S2 AI", t: "S2 AI", w: "S2", color: "#2F6FDE", desc: "Tactical tilts from machine-learning regime signals" },
  { k: "mx", name: "Human + AI", s: "S3 Man + Machine", t: "S3 Man + Machine", w: "S3", color: "#13877A", desc: "Tactical tilts from an equal blend of both signals" },
  { k: "sf", name: "60/40", s: "60/40", t: "Benchmark: 60/40", t38: "60/40", color: "#7A818C", bench: true, eq: 0.6, desc: "60% equities, 40% government bonds" },
  { k: "aw", name: "All-weather", s: "Permanent", t: "Benchmark: Permanent", t38: "Permanent", color: "#7B5BB8", bench: true, eq: 0.25, desc: "25% each in equities, long bonds, gold and cash" },
];
const byKey = k => OPTIONS.find(o => o.k === k);
// public names for every strategy label that appears in a frozen table
const PUBLIC = { "Benchmark: Diversified 60/20": "Diversified 60/20", "Benchmark: 1/N": "Equal weight", "Benchmark: Risk parity": "Risk parity" };
OPTIONS.forEach(o => { PUBLIC[o.t] = o.name; PUBLIC[o.s] = o.name; });
const CRISES = [
  { a: "2007-10", b: "2009-03", row: "Global financial crisis (Oct 2007 – Mar 2009)", tag: "Financial crisis" },
  { a: "2020-02", b: "2020-04", row: "COVID-19 shock (Feb – Apr 2020)", tag: "COVID-19" },
  { a: "2022-01", b: "2022-12", row: "2022 rate shock (Jan – Dec 2022)", tag: "2022" },
];

// ------------------------------------------------------------------ state (market and profile live in the URL)
const S = { r: "US", p: "Balanced", sel: "hu", proof: false, open: null, fan: "hu", quiz: { step: 0, a: [] } };
(() => {
  const q = new URLSearchParams(location.search);
  if (REGION[q.get("r")]) S.r = q.get("r");
  if (PROFILES.includes(q.get("p"))) S.p = q.get("p");
})();
function syncURL(hash) { history.replaceState(null, "", `?r=${S.r}&p=${S.p}${hash || location.hash}`); }

const cache = {};
function J(name) {
  if (!cache[name]) {
    cache[name] = fetch(`data/${name}.json`).then(r => {
      if (!r.ok) throw new Error(`data/${name}.json: HTTP ${r.status}`);
      return r.json();
    });
  }
  return cache[name];
}
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// ------------------------------------------------------------------ shared pieces
function seg(id, items, cur, onPick) {
  const el = document.getElementById(id);
  if (!el) return;
  el.innerHTML = items.map(([k, label]) => `<button type="button" data-k="${esc(k)}" class="${k === cur ? "on" : ""}" aria-pressed="${k === cur}">${label}</button>`).join("");
  el.querySelectorAll("button").forEach(b => b.onclick = () => onPick(b.dataset.k));
}
function table(head, rows, opts = {}) {
  const cls = i => (i === 0 || (opts.left || []).includes(i)) ? "l" : "";
  return `<div class="scroll"><table><thead><tr>${head.map((h, i) => `<th class="${cls(i)}">${h}</th>`).join("")}</tr></thead>
    <tbody>${rows.map(r => `<tr>${r.map((c, i) => `<td class="${cls(i)}">${c}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}
const AX = { gridcolor: "#EFECE6", zeroline: false, showline: false, ticks: "", automargin: true, tickfont: { size: 12, color: "#5B6270" } };
function plot(id, traces, layout = {}) {
  const el = document.getElementById(id);
  if (!el) return;
  if (!window.Plotly) { el.innerHTML = '<p class="note">The chart library did not load.</p>'; return; }
  const base = { margin: { l: 56, r: 12, t: 12, b: 36 }, font: { family: "Inter, system-ui, sans-serif", size: 13, color: "#14171C" },
    paper_bgcolor: "#fff", plot_bgcolor: "#fff", hovermode: "closest", legend: { orientation: "h", y: -0.18, x: 0, font: { size: 12 } },
    hoverlabel: { font: { size: 12 }, bgcolor: "#fff", bordercolor: "#D6D2CA" } };
  const l = Object.assign(base, layout);
  l.xaxis = Object.assign({}, AX, layout.xaxis);
  l.yaxis = Object.assign({}, AX, layout.yaxis);
  Plotly.react(el, traces, l, { displayModeBar: false, responsive: true });
}

// traffic lights (display rules only)
const phaseLight = ph => ({ Expansion: ["green", "Expansion"], Recovery: ["green", "Recovery"], Slowdown: ["amber", "Slowdown"],
  Downturn: ["red", "Downturn"] }[ph] || ["grey", "Neutral (data not current)"]);
const marketLight = p => p < 0.4 ? ["green", "Calm"] : p > 0.6 ? ["red", "Stressed"] : ["amber", "Uncertain"];
const excl0 = (lo, hi) => lo > 0 || hi < 0;
const BRIER_TIP = "Brier score differences are small, so they are shown with three decimals.";

// ------------------------------------------------------------------ router
const PAGES = {};
const NAV_OF = { quiz: "mix", options: "mix", verdict: "verdict" };
let current = "home";
async function render(keepScroll) {
  const next = (location.hash || "#home").slice(1);
  const same = next === current;
  current = PAGES[next] ? next : "home";
  document.querySelectorAll("#nav a").forEach(a => a.classList.toggle("on", a.dataset.nav === (NAV_OF[current] || (current === "home" ? "" : "explore"))));
  const el = document.getElementById("page"), y = window.scrollY;
  if (!same || keepScroll !== true) el.innerHTML = '<div class="loading">Loading…</div>';
  try {
    await PAGES[current](el);
  } catch (e) {
    console.error(e);
    el.innerHTML = `<div class="callout">Could not load this page: ${esc(e.message)}</div>`;
  }
  window.scrollTo(0, keepScroll === true ? y : 0);
  el.dataset.ready = current;
}
const redraw = () => { syncURL(); render(true); };
window.addEventListener("hashchange", () => render());
document.addEventListener("DOMContentLoaded", () => {
  J("meta").then(m => {
    document.getElementById("status").textContent = `Market data through ${m.market_data_through} · Signals as of ${m.signals_as_of}`;
    document.getElementById("repo-link").href = m.repo_url;
  }).catch(e => console.error(e));
  render();
});

// ================================================================== LANDING
PAGES.home = async el => {
  const [meta, today, T] = await Promise.all([J("meta"), J("today"), J("tables_verdict")]);
  const regs = Object.keys(REGION);
  const list = a => a.length > 1 ? a.slice(0, -1).join(", ") + " and " + a[a.length - 1] : a[0] || "";
  // 1 spotting stress (Brier difference, AI minus human)
  const h1 = regs.map(r => ({ r, x: T.t34e.find(x => x.region === r && x.comparison === "Brier GMM - Brier Human") }));
  const worse = h1.filter(o => o.x["90% CI low"] > 0).map(o => IN_REGION[o.r]), better = h1.filter(o => o.x["90% CI high"] < 0).map(o => IN_REGION[o.r]);
  const t1 = better.length === 0 ? "The AI was no better at spotting market stress" : better.length === 3 ? "The AI spotted market stress better" : `The AI spotted stress better only in ${list(better)}`;
  // 2 protection (Balanced drawdowns)
  const row = (r, s) => T.t35.find(x => x.region === r && x.profile === "Balanced" && x.strategy === s);
  const dd = regs.map(r => ({ r, a: row(r, "S0 Buy-and-hold SAA")["Max DD %"], b: row(r, "S1 Human rules")["Max DD %"] }));
  const smaller = dd.filter(d => d.b > d.a);
  const extra = regs.filter(r => T.t36.find(x => x.region === r && x.profile === "Balanced" && x.comparison === "S1 - S0")["Sharpe 90% CI low"] > 0);
  const t2 = smaller.length === 3 ? "The human analyst had smaller drawdowns than buy-and-hold" : `The human analyst had smaller drawdowns in ${list(smaller.map(d => IN_REGION[d.r]))}`;
  // 3 best Sharpe of everything tested (Balanced)
  const best = regs.map(r => T.t35.filter(x => x.region === r && x.profile === "Balanced").reduce((a, b) => b.Sharpe > a.Sharpe ? b : a));
  const names = [...new Set(best.map(b => PUBLIC[b.strategy]))];
  const t3 = names.length === 1 ? `A simple ${names[0].toLowerCase()} mix earned the most per unit of risk` : "Simple benchmarks earned the most per unit of risk";
  const card = (k, h, b) => `<article class="card finding"><p class="k">${k}</p><h3>${h}</h3><p class="b">${b}</p></article>`;

  el.innerHTML = `
  <section class="hero">
    <p class="eyebrow">Working paper · Dev Sheoran · IE Business School, Master in Finance · December 2026</p>
    <h1>Can AI read the market better than a human analyst?</h1>
    <p class="lead">A human macro framework and a set of AI models got the same money, the same risk limits and the same data, from ${meta.backtest_start} to ${meta.backtest_end}, for investors in the United States, the euro area and India.</p>
    <div class="actions"><a class="btn" href="#quiz">Find your mix</a><a class="btn alt" href="#verdict">See the verdict</a></div>
  </section>
  <section class="g3">
    ${card("Spotting market stress", t1, `${worse.length ? `Clearly worse in ${list(worse)}. ` : ""}<abbr title="${BRIER_TIP}">Forecast error</abbr>, AI minus human (above zero means the AI was worse): ${h1.map(o => `${REGION[o.r]} ${F.brier(o.x.diff)}`).join(", ")}.`)}
    ${card("Protection", t2, `Largest drawdown, Balanced profile, buy-and-hold then human analyst: ${dd.map(d => `${REGION[d.r]} ${F.chg(d.a)} → ${F.chg(d.b)}`).join(", ")}. ${extra.length ? `Clearly higher risk-adjusted return in ${list(extra.map(r => IN_REGION[r]))}.` : "No clear gain in risk-adjusted return."}`)}
    ${card("Best risk-adjusted result", t3, `Highest Sharpe ratio of everything tested, Balanced profile: ${best.map((b, i) => `${REGION[regs[i]]} ${F.ratio(b.Sharpe)}`).join(", ")}. A result helped by gold's long rally.`)}
  </section>
  <section class="sec">
    <h2>Market mood today</h2>
    <p class="sub">Decision date ${meta.signals_as_of}, for ${meta.holding_month_label}.</p>
    <div class="g3">${regs.map(r => {
      const t = today.regions[r], e = phaseLight(t.human_phase), m = marketLight(t.P_turb);
      return `<div class="card"><h3>${REGION[r]}</h3>
        <p class="mood-row"><span class="dot ${e[0]}"></span><span>The economy says <b>${e[1]}</b></span></p>
        <p class="mood-row"><span class="dot ${m[0]}"></span><span>The markets say <b>${m[1]} (${F.weight(t.P_turb)})</b></span></p></div>`;
    }).join("")}</div>
  </section>`;
};

// ================================================================== RISK PROFILE
const QUESTIONS = [
  ["Which is your home market?", ["United States (USD)", "Euro area (EUR)", "India (INR)"], "Results are shown in your home currency."],
  ["What is your investment horizon?", ["Less than 3 years", "3 to 5 years", "5 to 10 years", "More than 10 years"], "Longer horizons allow more time to recover from declines."],
  ["If your portfolio declined by 20% over a few months, how would you respond?", ["Sell all holdings", "Reduce my exposure", "Hold my positions", "Invest more"], "Your likely reaction in a downturn matters more than your stated preference."],
  ["How much of this portfolio do you expect to withdraw within three years?", ["More than half", "Between a quarter and a half", "Less than a quarter", "None"], "Money needed soon should carry less risk."],
  ["How would you describe your investment experience?", ["No prior experience", "Deposits and mutual funds", "Direct holdings of equities and bonds", "Active investing through several market cycles"], "Experience of a full market cycle helps with drawdowns."],
  ["What is the largest one-year decline you could tolerate?", ["Up to 12%", "Up to 22%", "Up to 32%", "Up to 42%"], "This sets the ceiling on your profile."],
];
const PROFILE_LINE = {
  Conservative: "You put the protection of capital first and accept slower growth for smaller declines.",
  Balanced: "You accept moderate declines in exchange for steadier long-run growth.",
  Growth: "You accept deeper declines in exchange for higher long-run growth.",
  Aggressive: "You accept large declines in pursuit of the highest long-run growth.",
};
function scoreQuiz(ans) {   // ans: scores 1..4 for questions 2 to 6
  const total = ans.reduce((a, b) => a + b, 0);
  const byTotal = total <= 8 ? 0 : total <= 12 ? 1 : total <= 16 ? 2 : 3;
  const cap = ans[4] - 1;
  return { total, profile: PROFILES[Math.min(byTotal, cap)], binds: cap < byTotal };
}

PAGES.quiz = async el => {
  const meta = await J("meta"), Q = S.quiz;
  const done = Q.step >= QUESTIONS.length;
  if (!done) {
    const [title, opts, hint] = QUESTIONS[Q.step];
    el.innerHTML = `<div class="quiz">
      <div class="quiz-top"><span>Question ${Q.step + 1} of ${QUESTIONS.length}</span>${Q.step ? '<button type="button" class="linkbtn" id="back">← Back</button>' : '<a class="linkbtn" href="#home">← Back</a>'}</div>
      <div class="bar"><i style="width:${Math.round(100 * (Q.step + 1) / QUESTIONS.length)}%"></i></div>
      <h1>${title}</h1><p class="hint">${hint}</p>
      <div class="opts">${opts.map((o, i) => `<button type="button" class="opt ${Q.a[Q.step] === i ? "on" : ""}" data-i="${i}">${o}</button>`).join("")}</div></div>`;
    el.querySelectorAll(".opt").forEach(b => b.onclick = () => {
      const i = +b.dataset.i;
      Q.a[Q.step] = i;
      if (Q.step === 0) S.r = Object.keys(REGION)[i];
      Q.step += 1;
      if (Q.step >= QUESTIONS.length) S.p = scoreQuiz(Q.a.slice(1).map(x => x + 1)).profile;
      redraw();
    });
    const back = document.getElementById("back");
    if (back) back.onclick = () => { Q.step -= 1; redraw(); };
    return;
  }
  const res = scoreQuiz(Q.a.slice(1).map(x => x + 1)), x = meta.profiles[res.profile];
  el.innerHTML = `<div class="quiz">
    <p class="eyebrow">${REGION[S.r]} (${CCY[S.r]})</p>
    <h1 style="margin-top:0;font-size:40px">Your risk profile: <span id="q-profile">${res.profile}</span></h1>
    <p class="lead">${PROFILE_LINE[res.profile]}</p>
    ${res.binds ? `<p class="capnote" id="q-cap">Your answer on the largest decline you could tolerate caps your profile at ${res.profile}.</p>` : ""}
    <div class="g3 tiles">
      <div class="tile"><p class="k">Maximum tolerated decline</p><p class="v">${F.share(-x.maxdd)}</p></div>
      <div class="tile"><p class="k">Equity range</p><p class="v">${F.shareRange(x.eq_lo, x.eq_hi)}</p></div>
      <div class="tile"><p class="k">Target volatility</p><p class="v">${F.share(x.sigma)} a year</p></div>
    </div>
    <div class="actions"><a class="btn" href="#options">See your options</a><button type="button" class="btn alt" id="again">Start again</button></div></div>`;
  document.getElementById("again").onclick = () => { S.quiz = { step: 0, a: [] }; redraw(); };
};

// ================================================================== YOUR OPTIONS
function optionData(meta, strat, T, today, r, p) {
  const months = strat.months;
  const rows = OPTIONS.map(o => {
    const nav = o.bench ? strat[r].Benchmark[o.s] : strat[r][p][o.s];
    const st = T.t35.find(x => x.region === r && x.profile === p && x.strategy === o.t);
    const crisis = CRISES.map(c => 100 * (nav[months.indexOf(c.b)] / nav[months.indexOf(c.a) - 1] - 1));
    return { o, nav, st, crisis, final: nav[nav.length - 1], eq: o.bench ? o.eq : today.regions[r].weights[p][o.w].EQ || 0,
      within: st["Max DD %"] >= meta.profiles[p].maxdd };
  });
  // badges: at most one per column, in this order of priority
  const top = (list, v) => list.reduce((a, b) => v(b) > v(a) ? b : a);
  const give = (d, text) => { if (!d.badge) d.badge = text; };
  const dd = d => d.st["Max DD %"];
  give(top(rows, d => d.final), "Highest final value");
  const calm = top(rows, dd);
  give(calm, "Lowest drawdown overall");
  const managed = top(rows.filter(d => !d.o.bench), dd);
  if (managed !== calm) give(managed, "Lowest drawdown, managed");
  return rows;
}

function compareTable(rows, meta, r, p) {
  const cls = d => `${d.o.bench ? "bench" : ""} ${d.o.k === S.sel ? "sel" : ""}`;
  const line = (label, fn, first) => `<tr class="${first ? "first" : ""}"><th scope="row">${label}</th>${rows.map(d => `<td class="${cls(d)}" data-col="${d.o.k}">${fn(d)}</td>`).join("")}</tr>`;
  const limit = F.share(-meta.profiles[p].maxdd);
  return `<div class="scroll"><table class="cmp" id="cmp">
    <colgroup><col class="lab">${rows.map(() => "<col>").join("")}</colgroup>
    <thead><tr class="grp"><th></th><th colspan="4">Managed strategies</th><th colspan="2" class="bench">Benchmarks</th></tr>
    <tr class="heads"><th></th>${rows.map(d => `<th class="${cls(d)}"><button type="button" class="head" data-sel="${d.o.k}" aria-pressed="${d.o.k === S.sel}">
      <span class="badge">${d.badge ? `<i>${d.badge}</i>` : ""}</span>
      <span class="name"><span class="sw" style="background:${d.o.color}"></span>${d.o.name}</span>
      <span class="desc">${d.o.desc}</span></button></th>`).join("")}</tr></thead>
    <tbody>
      ${line(`Value of ${F.start(r)} invested in January 2006`, d => F.money(r, d.final), true)}
      ${line("Return per year", d => F.chg(d.st["CAGR %"]))}
      ${line("Largest drawdown", d => F.chg(d.st["Max DD %"]))}
      ${line(`Within your ${limit} loss limit`, d => d.within ? '<span class="yes">✓ Yes</span>' : '<span class="no">✗ No</span>')}
      ${CRISES.map((c, i) => line(c.row, d => F.chg(d.crisis[i]))).join("")}
      ${line("Equity allocation today", d => F.weight(d.eq))}
    </tbody></table></div>`;
}

// every tested Sharpe gap among the managed options, as "a minus b"
function gap(T, r, p, a, b) {
  const code = o => o.w;
  const find = c => T.t36.find(x => x.region === r && x.profile === p && x.comparison === c);
  let x = find(`${code(a)} - ${code(b)}`);
  if (x) return { d: x["Sharpe diff"], lo: x["Sharpe 90% CI low"], hi: x["Sharpe 90% CI high"] };
  x = find(`${code(b)} - ${code(a)}`);
  return x ? { d: -x["Sharpe diff"], lo: -x["Sharpe 90% CI high"], hi: -x["Sharpe 90% CI low"] } : null;
}

function proofBox(rows, T, r, p) {
  const hu = byKey("hu"), bh = byKey("bh");
  const cell = (d, base) => {
    if (d.o.bench || d.o === base) return F.NA;
    const g = gap(T, r, p, d.o, base);
    return g ? `${F.diff(g.d)}<br><small>${F.diff(g.lo)} to ${F.diff(g.hi)}</small>` : "<small>Not tested</small>";
  };
  const pairs = [["hu", "bh"], ["ai", "bh"], ["ai", "hu"], ["mx", "hu"]].map(([a, b]) => ({ a: byKey(a), b: byKey(b), g: gap(T, r, p, byKey(a), byKey(b)) }));
  const clear = pairs.filter(x => excl0(x.g.lo, x.g.hi));
  const sentence = clear.length
    ? `Clear at 90% confidence: ${clear.map(x => `${x.g.d > 0 ? x.a.name : x.b.name} ahead of ${x.g.d > 0 ? x.b.name : x.a.name}`).join("; ")}.${clear.length < pairs.length ? " The other tested gaps are within the range of chance." : ""}`
    : "Every tested gap in Sharpe ratio is within the range of chance at 90% confidence.";
  const line = (label, fn) => `<tr><th scope="row">${label}</th>${rows.map(d => `<td class="${d.o.bench ? "bench" : ""}">${fn(d)}</td>`).join("")}</tr>`;
  return `<div class="card" style="margin-top:16px"><h3>How do we know?</h3>
    <p class="sub">${sentence} The Sharpe ratio is return above cash per unit of risk.</p>
    <div class="scroll"><table class="cmp"><colgroup><col class="lab">${rows.map(() => "<col>").join("")}</colgroup>
    <thead><tr><th></th>${rows.map(d => `<th class="${d.o.bench ? "bench" : ""}">${d.o.name}</th>`).join("")}</tr></thead><tbody>
    ${line("Sharpe ratio", d => F.ratio(d.st.Sharpe))}
    ${line("Volatility a year", d => F.pct(d.st["Vol %"]))}
    ${line("Sharpe gap vs Human analyst, with 90% interval", d => cell(d, hu))}
    ${line("Sharpe gap vs Buy-and-hold, with 90% interval", d => cell(d, bh))}
    </tbody></table></div>
    <p class="note"><a class="linkbtn" href="#verdict">Full tests in the verdict →</a></p></div>`;
}

function growthChart(rows, months, r) {
  const traces = rows.map(d => ({ x: months, y: d.nav, name: d.o.name, mode: "lines", opacity: d.o.k === S.sel ? 1 : 0.6,
    customdata: d.nav.map(v => F.money(r, v)), hovertemplate: `${d.o.name}: %{customdata}<extra></extra>`,
    line: { color: d.o.color, width: d.o.k === S.sel ? 3.4 : 1.4, dash: d.o.bench ? "dash" : "solid" } }));
  const max = Math.max(...rows.map(d => Math.max(...d.nav)));
  const step = max > 12 ? 4 : max > 6 ? 2 : 1;
  const ticks = [];
  for (let v = step; v <= max * 1.05; v += step) ticks.push(v);
  if (step > 1) ticks.unshift(1);
  const narrow = window.innerWidth < 600;
  plot("ch-growth", traces, { height: narrow ? 320 : 400, showlegend: false, hovermode: "x unified", margin: { l: 52, r: 8, t: 8, b: 28 },
    xaxis: { type: "date", hoverformat: "%b %Y", showgrid: false },
    yaxis: { tickvals: ticks, ticktext: ticks.map(v => F.compact(r, v)) },
    shapes: CRISES.map(c => ({ type: "rect", xref: "x", yref: "paper", x0: `${c.a}-01`, x1: `${c.b}-28`, y0: 0, y1: 1, fillcolor: "#14171C", opacity: 0.06, line: { width: 0 }, layer: "below" })),
    annotations: CRISES.map((c, i) => ({ x: `${i === 0 ? "2008-07" : i === 1 ? "2020-03" : "2022-07"}-01`, yref: "paper", y: 1, yanchor: "top", showarrow: false, text: narrow && i ? "" : c.tag, font: { size: 11, color: "#6B7280" } })) });
}

function switches(t) {
  const on = [];
  if (t.stress_override) on.push("the stress switch (market swings are in their highest fifth)");
  if (t.below_10m_sma) on.push("the trend switch (equities are below their 10-month average)");
  if (t.inflation_overlay !== "none") on.push(`the inflation overlay (inflation reads ${t.inflation_overlay})`);
  return on.length ? `The human analyst's active safety switches: ${on.join("; ")}.` : "None of the human analyst's safety switches (stress, trend, inflation overlay) is active.";
}

function todaysView(com, r) {
  const c = com && com.status === "ok" && com.regions && com.regions[r];
  if (!c || !c.final.view) return "";
  const attempts = c.attempts.map((a, i) => `<p><b>Attempt ${["one", "two"][i]}</b> (${a.passed ? "passed" : "failed"})</p><pre>${esc(a.raw)}</pre>
    <p>${Object.entries(a.checks).map(([k, v]) => `${k}: ${v.passed ? "pass" : "FAIL"}`).join(" · ")}</p>`).join("");
  return `<div class="today" id="ai-box"><h3>Today's view<small>AI-generated summary (Gemini), every number checked against the data</small></h3>
    <p class="note" style="margin-top:0">Equity weights quoted here are for the Balanced profile.</p>
    <p class="view" data-generated>${esc(c.final.view)}</p>
    <details data-raw><summary>Show trace</summary><p>Model <code>${esc(com.model)}</code>, generated ${esc(com.generated_at)}, temperature 0. Input SHA-256 <code>${esc(c.input_sha256)}</code>.</p>
    <p><b>Prompt</b></p><pre>${esc(c.prompt)}</pre>${attempts}<p>Display only: no generated text feeds any data, signal, weight or result.</p></details></div>`;
}

// one rule-based sentence per column group of the macro table
function macroSentences(cols, region) {
  const get = k => cols.find(c => c.key === k);
  const vals = c => c.values.filter(v => v !== null);
  const last = c => vals(c)[vals(c).length - 1];
  const before = (c, n) => vals(c)[Math.max(0, vals(c).length - 1 - n)];
  const trend = (now, then, up, down) => now > then + 0.05 ? up : now < then - 0.05 ? down : "unchanged";
  const k = region.toLowerCase();
  const out = [];
  if (region === "IN") {
    const g = get("in_gdp"), c = get("in_cli");
    out.push(["Growth", `Real GDP grew ${F.pct(last(g))} on a year earlier in the latest quarter, and the leading indicator is ${last(c) >= 100 ? "above" : "below"} its long-run average and ${trend(last(c), before(c, 3), "rising", "falling")}.`]);
  } else {
    const g = get(`${k}_gdp`), gp = get(`${k}_gap`);
    out.push(["Growth", `Real GDP ${last(g) >= 0 ? "grew" : "shrank"} at an annualised ${F.pct(Math.abs(last(g)))} in the latest quarter, with output ${last(gp) >= 0 ? "above" : "below"} potential.`]);
    const u = get(`${k}_unemp`);
    out.push(["Labour market", `Unemployment is ${F.pct(last(u))}, ${trend(last(u), vals(u)[0], "up from", "down from")} ${F.pct(vals(u)[0])} at the start of the window.`]);
  }
  const target = region === "IN" ? 4 : 2, inf = get(region === "EU" ? "eu_hicp" : `${k}_cpi`);
  out.push(["Inflation", `Headline inflation is ${last(inf) > target ? "above" : "at or below"} the ${F.pct(target)} target and ${trend(last(inf), before(inf, 3), "rising", "falling")} over three months.`]);
  if (region !== "IN") {
    const rate = get(region === "US" ? "us_ffr" : "eu_dfr"), ty = get(`${k}_taylor`);
    out.push(["Policy", `The policy rate (${F.pct(last(rate))}) is ${last(rate) < last(ty) ? "below" : "above"} the Taylor rule rate (${F.pct(last(ty))}).`]);
  }
  const sl = get(region === "IN" ? "in_slope" : `${k}_s102`);
  out.push(["Rates and curve", `The yield curve slopes ${last(sl) >= 0 ? "upward" : "downward"} (${F.bps(last(sl))} bps) and is ${last(sl) > vals(sl)[0] ? "steeper" : "flatter"} than at the start of the window.`]);
  return out;
}

function macroTable(macro, r) {
  const cols = macro[r];
  const groups = [];
  cols.forEach(c => { const g = groups[groups.length - 1]; if (g && g.name === c.group) g.n++; else groups.push({ name: c.group, n: 1 }); });
  const first = c => cols.findIndex(x => x.group === c.group) === cols.indexOf(c) ? "gs" : "";
  const fmt = (c, v) => v === null ? "" : c.unit === "bps" ? F.bps(v) : c.unit === "level" ? F.level(v)
    : /gdp|gap|cpi|core|hicp|_ip/.test(c.key) ? F.chg(v) : F.pct(v);
  return `<h3 style="margin-top:40px">The numbers behind today's read</h3>
  <p class="sub">Public macro data for the last 12 months, newest at the bottom. Quarterly and annual series appear in their release month. Display only: none of this feeds a signal or a result.</p>
  <div class="scroll"><table class="macro" id="macro">
    <thead><tr class="grp"><th></th>${groups.map(g => `<th class="gs" colspan="${g.n}">${g.name}</th>`).join("")}</tr>
    <tr><th class="l">Month</th>${cols.map(c => `<th class="${first(c)}"><abbr title="${esc(c.note)}">${c.label}${c.unit === "bps" ? " (bps)" : ""}</abbr></th>`).join("")}</tr></thead>
    <tbody>${macro.months.map((m, i) => `<tr><td class="l">${monthName(m)}</td>${cols.map(c => `<td class="${first(c)}">${fmt(c, c.values[i])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
  <p class="note">Equity and commodity index data are licensed and not shown; see the strategy results above.</p>
  <ul class="list">${macroSentences(cols, r).map(([g, s]) => `<li><b>${g}.</b> ${s}</li>`).join("")}</ul>`;
}

function likeToday(rows, T, t, r, p) {
  const phase = t.human_phase, ai = t.P_turb > 0.5 ? "Turbulent" : "Calm";
  const find = (d, cls, state) => T.t38.find(x => x.region === r && x.classifier === cls && x.state === state
    && x.profile === (d.o.bench ? "Benchmark" : p) && x.strategy === (d.o.bench ? d.o.t38 : d.o.t));
  const lines = [
    { label: phase.startsWith("Neutral") ? "Economy: data not current" : `Economy in ${phase.toLowerCase()}`, cls: "Human phase", state: phase },
    { label: `AI reading ${ai.toLowerCase()}`, cls: "AI regime", state: ai },
  ].map(l => Object.assign(l, { x: rows.map(d => find(d, l.cls, l.state)) }));
  const m = lines[1].x, bh = m[0]["mean excess % ann."], hu = m[1]["mean excess % ann."];
  const stay = bh > hu ? "favoured staying invested" : "did not favour staying invested";
  return `<h3 style="margin-top:40px">Last time conditions looked like this</h3>
    <p class="sub">Average yearly return above cash in months with today's reading, 2006 to 2026.</p>
    <div class="scroll"><table class="cmp" id="like"><colgroup><col class="lab">${rows.map(() => "<col>").join("")}</colgroup>
    <thead><tr><th></th>${rows.map(d => `<th class="${d.o.bench ? "bench" : ""} ${d.o.k === S.sel ? "sel" : ""}">${d.o.name}</th>`).join("")}</tr></thead>
    <tbody>${lines.map(l => `<tr><th scope="row">${l.label}<br><small>${l.x[0] ? F.count(l.x[0].months) : 0} months</small></th>${rows.map((d, i) =>
      `<td class="${d.o.bench ? "bench" : ""} ${d.o.k === S.sel ? "sel" : ""}">${l.x[i] ? F.chg(l.x[i]["mean excess % ann."]) : F.NA}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
    <p class="means">Months the AI read as ${ai.toLowerCase()} ${stay}: Buy-and-hold averaged ${F.chg(bh)} a year above cash, against ${F.chg(hu)} for the Human analyst.</p>`;
}

function forward(T, r, p) {
  const o = byKey(S.sel);
  const head = `<h2>What could happen next</h2><p class="sub">Five years ahead for <b>${o.name}</b>, starting from today's market mood. Scenario range, not a forecast.</p>`;
  if (o.bench) return `${head}<div class="card"><p class="future">Not simulated in this study.</p><p class="note">Pick a managed strategy in the table to see its range.</p></div>`;
  const x = T.t42.find(v => v.region === r && v.profile === p && v.strategy === o.t);
  const g = a => Math.pow(1 + a / 100, 5);
  const lo = g(x["bad (5th pct) ann. %"]), mid = g(x["median ann. %"]), hi = g(x["good (95th pct) ann. %"]);
  const a = Math.min(0.8, lo), b = hi * 1.05, pos = v => 100 * (v - a) / (b - a);
  return `${head}<div class="card" id="future">
    <p class="future">In 9 of 10 simulated futures, ${F.start(r)} ends between <b>${F.money(r, lo)}</b> and <b>${F.money(r, hi)}</b> after five years; the middle outcome is <b>${F.money(r, mid)}</b>. Chance of ending below the starting amount: ${F.share(x["P(loss over 5y) %"])}.</p>
    <div class="range" aria-hidden="true"><span class="axis"></span><span class="span" style="left:${pos(lo)}%;width:${pos(hi) - pos(lo)}%;background:${o.color}"></span>
      <span class="zero" style="left:${pos(1)}%"></span><span class="mid" style="left:${pos(mid)}%;background:${o.color}"></span></div>
    <div class="range-labels"><span>Low: ${F.money(r, lo)}</span><span>Middle: ${F.money(r, mid)}</span><span>High: ${F.money(r, hi)}</span></div>
    <p class="note">The thin grey line marks the starting amount.</p></div>`;
}

PAGES.options = async el => {
  const [meta, strat, T, today, macro, com] = await Promise.all([J("meta"), J("strategies"), J("tables_options"), J("today"), J("macro"), J("commentary").catch(() => null)]);
  const r = S.r, p = S.p, t = today.regions[r];
  const rows = optionData(meta, strat, T, today, r, p);
  const e = phaseLight(t.human_phase), m = marketLight(t.P_turb);
  syncURL();
  el.innerHTML = `
  <section class="page-head">
    <div class="pills"><span class="seg" id="seg-r"></span><span class="seg" id="seg-p"></span><a class="linkbtn" href="#quiz">Change answers</a></div>
    <h1>Your options, tested from January 2006 to November 2026</h1>
    <p class="lead">Same starting amount, same risk limits, same costs: four ways to manage your mix, and two benchmarks.</p>
  </section>
  <section style="padding-top:24px">${compareTable(rows, meta, r, p)}
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;margin-top:12px">
      <p class="note" style="margin:0">Monthly data, net of trading costs. Click a column to follow it down the page.</p>
      <button type="button" class="linkbtn" id="proof" aria-expanded="${S.proof}">${S.proof ? "Hide the details" : "How do we know?"}</button></div>
    ${S.proof ? proofBox(rows, T, r, p) : ""}</section>
  <section class="sec" id="s-chart"><h2>What ${F.start(r)} became, 2006 to 2026</h2>
    <p class="sub">Shaded bands are the three stress periods. Benchmarks are dashed; the thick line is <b>${byKey(S.sel).name}</b>.</p>
    <div class="card" style="padding:20px"><div id="ch-growth" class="chart"></div>
      <div class="chips">${OPTIONS.map(o => `<button type="button" data-sel="${o.k}" class="${o.k === S.sel ? "on" : ""}"><span class="sw" style="background:${o.color}"></span>${o.name}</button>`).join("")}</div></div></section>
  <section class="sec" id="s-mood"><h2>Market mood today</h2>
    <p class="sub">${REGION[r]}, decision date ${meta.signals_as_of}, for ${meta.holding_month_label}.</p>
    <div class="g2">
      <div class="card"><p class="sub" style="margin:0">The economy says</p><p class="light"><span class="dot ${e[0]}"></span>${e[1]}</p><p class="note">The human analyst's business-cycle phase.</p></div>
      <div class="card"><p class="sub" style="margin:0">The markets say</p><p class="light"><span class="dot ${m[0]}"></span>${m[1]} · ${F.weight(t.P_turb)}</p><p class="note">The AI model's probability of a turbulent market.</p></div>
    </div>
    <p class="means">${switches(t)}</p>
    ${todaysView(com, r)}
    ${macroTable(macro, r)}
    ${likeToday(rows, T, t, r, p)}</section>
  <section class="sec" id="s-forward">${forward(T, r, p)}</section>`;
  seg("seg-r", Object.keys(REGION).map(k => [k, REGION[k]]), r, k => { S.r = k; redraw(); });
  seg("seg-p", PROFILES.map(k => [k, k]), p, k => { S.p = k; redraw(); });
  el.querySelectorAll("[data-sel]").forEach(b => b.onclick = () => { S.sel = b.dataset.sel; redraw(); });
  document.getElementById("proof").onclick = () => { S.proof = !S.proof; redraw(); };
  growthChart(rows, strat.months, r);
};

// ================================================================== THE VERDICT
PAGES.verdict = async el => {
  const [meta, T] = await Promise.all([J("meta"), J("tables_verdict")]);
  const p = S.p, regs = Object.keys(REGION);
  const stat = (r, s) => T.t35.find(x => x.region === r && x.profile === p && x.strategy === s);
  const cmp = (r, c) => T.t36.find(x => x.region === r && x.profile === p && x.comparison === c);
  const at99 = (h, r, c, metric) => T.t50.find(x => x.hypothesis === h && x.region === r && x.comparison === c && x.metric === metric && (h === "H1" || x.profile === p))["99% verdict"] === "excludes zero";
  const cell = (icon, word, detail) => ({ icon, word, detail });
  const CH = { yes: "✓", no: "✗", eq: "≈" };

  const rows = [
    { q: "Did the AI spot market stress better?", how: `<abbr title="${BRIER_TIP}">Forecast error (Brier score)</abbr> for next-month turbulence, AI minus human. Above zero means the AI was worse. Same for every risk profile.`,
      cells: regs.map(r => {
        const x = T.t34e.find(v => v.region === r && v.comparison === "Brier GMM - Brier Human"), lo = x["90% CI low"], hi = x["90% CI high"];
        const v = hi < 0 ? ["yes", "Yes"] : lo > 0 ? ["no", "Worse"] : ["eq", "No better"];
        return cell(v[0], v[1], `${F.brier(x.diff)}<br>90% interval:<br>${F.brier(lo)} to ${F.brier(hi)}${at99("H1", r, "Brier GMM - Brier Human", "Brier diff") ? "<br>Holds at 99%" : ""}`);
      }) },
    { q: "Did the AI's tilts beat the human analyst's tilts?", how: `Sharpe ratio, AI model minus Human analyst, ${p} profile. Same limits, data and costs.`,
      cells: regs.map(r => {
        const x = cmp(r, "S2 - S1"), lo = x["Sharpe 90% CI low"], hi = x["Sharpe 90% CI high"];
        const v = lo > 0 ? ["yes", "Yes"] : hi < 0 ? ["no", "Worse"] : ["eq", "Within chance"];
        return cell(v[0], v[1], `${F.diff(x["Sharpe diff"])}<br>90% interval:<br>${F.diff(lo)} to ${F.diff(hi)}${at99("H2", r, "S2 - S1", "Sharpe diff") ? "<br>Holds at 99%" : ""}`);
      }) },
    { q: "Did the human analyst protect better than buy-and-hold?", how: `Largest drawdown, ${p} profile, buy-and-hold then Human analyst. The drawdown is observed, not tested; below it is the tested Sharpe gap.`,
      cells: regs.map(r => {
        const a = stat(r, "S0 Buy-and-hold SAA")["Max DD %"], b = stat(r, "S1 Human rules")["Max DD %"], x = cmp(r, "S1 - S0");
        const lo = x["Sharpe 90% CI low"], hi = x["Sharpe 90% CI high"];
        return cell(b > a ? "yes" : "no", b > a ? "Smaller drawdown" : "Larger drawdown",
          `${F.chg(a)} → ${F.chg(b)}<br>Sharpe gap ${F.diff(x["Sharpe diff"])}<br>90% interval:<br>${F.diff(lo)} to ${F.diff(hi)}<br>${excl0(lo, hi) ? "Clear at 90%" : "Within chance"}`);
      }) },
    { q: "Did anything beat all of them?", how: `Highest Sharpe ratio of every strategy and benchmark tested, ${p} profile. A ranking, not a significance test.`,
      cells: regs.map(r => {
        const all = T.t35.filter(x => x.region === r && x.profile === p);
        const b = all.reduce((u, v) => v.Sharpe > u.Sharpe ? v : u);
        const bench = b.strategy.startsWith("Benchmark");
        return cell(bench ? "yes" : "eq", PUBLIC[b.strategy], `Sharpe ${F.ratio(b.Sharpe)}<br>Buy-and-hold ${F.ratio(stat(r, "S0 Buy-and-hold SAA").Sharpe)}`);
      }) },
  ];
  const total = lv => T.t50b.reduce((s, x) => s + x[`excl. zero at ${lv}`], 0);
  const survive = T.t50.filter(x => x.hypothesis !== "H1 (info)" && x["99% verdict"] === "excludes zero").map(x => {
    if (x.hypothesis === "H1") return `${REGION[x.region]}: the AI was ${x.point > 0 ? "worse" : "better"} at spotting stress`;
    const [a, b] = x.comparison.split(" - ").map(c => ({ S0: "Buy-and-hold", S1: "Human analyst", S2: "AI model", S3: "Human + AI" }[c] || c));
    return `${REGION[x.region]} ${x.profile}: ${a} ${x.point > 0 ? "ahead of" : "behind"} ${b} (${x.metric.startsWith("CE") ? "risk-adjusted return" : "Sharpe ratio"})`;
  });
  const passed = T.t39.filter(x => x["Deflated Sharpe probability"] > 0.95).length;
  const trials = F.count(T.t39[0]["trials N"]);
  const dsr = passed ? `${F.count(passed)} results passed the test for luck after counting all ${trials} variants tried (Deflated Sharpe ratio above 95%).`
    : `No strategy passed the test for luck at 95% after counting all ${trials} variants tried (Deflated Sharpe ratio).`;
  const tile = (k, v, c) => `<div class="card count"><p class="sub" style="margin:0">${k}</p><p class="v">${v}</p><p class="note">${c}</p></div>`;

  syncURL();
  el.innerHTML = `
  <section class="page-head">
    <h1>Did the AI beat the human analyst?</h1>
    <p class="lead">Four questions, three markets, ${meta.backtest_start} to ${meta.backtest_end}. Click a question to see the numbers.</p>
    <div class="pills" style="margin:20px 0 0"><span class="seg" id="seg-p"></span></div>
  </section>
  <section class="scroll" style="margin-top:24px"><div class="score">
    <div class="vrow vhead"><span></span>${regs.map(r => `<span>${REGION[r]}</span>`).join("")}</div>
    ${rows.map((row, i) => `<button type="button" class="vrow" data-row="${i}" aria-expanded="${S.open === i}">
        <span class="vq">${row.q}<small>${S.open === i ? "Hide the numbers" : "Show the numbers"}</small></span>
        ${row.cells.map(c => `<span class="vc"><span class="ic ${c.icon}">${CH[c.icon]}</span><span>${c.word}</span></span>`).join("")}</button>
      ${S.open === i ? `<div class="vrow vdetail"><div>${row.how}</div>${row.cells.map(c => `<div>${c.detail}</div>`).join("")}</div>` : ""}`).join("")}
  </div></section>
  <section class="g3" style="margin-top:32px">
    ${tile("Clear at 90%", `<span id="c90">${F.count(total("90%"))}</span>`, "The study's pre-registered standard.")}
    ${tile("Still clear at 95%", `<span id="c95">${F.count(total("95%"))}</span>`, "A stricter, common academic standard.")}
    ${tile("Still clear at 99%", `<span id="c99">${F.count(total("99%"))}</span>`, "The strictest level checked.")}
  </section>
  <p class="means">Still clear at 99%: ${survive.join("; ")}.</p>
  <p class="note">Counts cover every tested comparison, all markets and risk profiles. ${dsr}</p>`;
  seg("seg-p", PROFILES.map(k => [k, k]), p, k => { S.p = k; redraw(); });
  el.querySelectorAll("[data-row]").forEach(b => b.onclick = () => { const i = +b.dataset.row; S.open = S.open === i ? null : i; redraw(); });
};
