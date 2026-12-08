/* Human vs AI dashboard: plain JS, no build step. Reads only docs/data/*.json (frozen v2.1 outputs).
   Every number on screen is read from those files; sentences are templates filled at render time. */
"use strict";

// ------------------------------------------------------------------ constants
const REGIONS = { US: "United States (USD)", EU: "Europe (EUR)", IN: "India (INR)" };
const CCY = { US: "USD", EU: "EUR", IN: "INR" };
const REGION_SHORT = { US: "US", EU: "Europe", IN: "India" };
const PROFILES = ["Conservative", "Balanced", "Growth", "Aggressive"];
const STRATS = ["S0 Buy-and-hold SAA", "S1 Human rules", "S2 AI", "S3 Man + Machine"];
const SHORT = { "S0 Buy-and-hold SAA": "S0", "S1 Human rules": "S1", "S2 AI": "S2", "S3 Man + Machine": "S3" };
const PLAIN = { S0: "buy-and-hold (S0)", S1: "human rules (S1)", S2: "AI (S2)", S3: "man + machine (S3)" };
const BENCH = ["60/40", "Diversified 60/20", "Permanent", "1/N", "Risk parity"];
// Strategies: Okabe-Ito colour-blind-safe hues, the same on every page; benchmarks: muted greys with dash patterns
const ACCENT = "#1f3a5f";
const COL = {
  "S0 Buy-and-hold SAA": "#5b6472", "S1 Human rules": "#E69F00", "S2 AI": "#0072B2", "S3 Man + Machine": "#009E73",
  "60/40": "#8a919c", "Diversified 60/20": "#a3a9b2", "Permanent": "#6e7681", "1/N": "#b8bdc4", "Risk parity": "#959ca6",
};
const DASH = { "60/40": "dash", "Diversified 60/20": "dot", "Permanent": "dashdot", "1/N": "longdash", "Risk parity": "longdashdot" };
const FONT = '"Inter", system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif';
const ASSET_NAME = { EQ: "Equity", BD_S: "Short bonds", BD_M: "Medium bonds", BD_L: "Long bonds", COMM: "Commodities",
  GOLD: "Gold", ALT: "Alternatives", CASH: "Cash" };
const ASSET_COL = { EQ: "#0072B2", BD_S: "#a6cee3", BD_M: "#56B4E9", BD_L: "#1f5f8b", COMM: "#E69F00", GOLD: "#9C6B30",
  ALT: "#CC79A7", CASH: "#bbbbbb" };
const PHASE_COL = { Recovery: "#56B4E9", Expansion: "#009E73", Slowdown: "#E69F00", Downturn: "#D55E00", "Neutral (stale)": "#bbbbbb" };
const PHASES = ["Recovery", "Expansion", "Slowdown", "Downturn"];
const TOGGLE_T41 = { b: "(b) 10% comm, 0% gold", c: "(c) 0% comm, 10% gold" };
const CRISES = [["GFC Oct07-Mar09", "2007-10", "2009-03", "Global financial crisis, Oct 2007 – Mar 2009"],
                ["COVID Feb-Apr 2020", "2020-02", "2020-04", "COVID crash, Feb – Apr 2020"],
                ["2022", "2022-01", "2022-12", "2022 (stocks and bonds fell together)"]];

// ------------------------------------------------------------------ state
const S = { region: "US", profile: "Balanced", toggle: "a", fanStrat: "S2" };
try { Object.assign(S, JSON.parse(localStorage.getItem("hva_state") || "{}")); } catch (e) { /* private mode */ }
function save() { try { localStorage.setItem("hva_state", JSON.stringify(S)); } catch (e) { /* ignore */ } }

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

// ------------------------------------------------------------------ formatting
const isNum = x => typeof x === "number" && isFinite(x);
const f = (x, d = 2) => isNum(x) ? x.toFixed(d).replace("-", "−") : "–";
const sg = (x, d = 2) => isNum(x) ? (x >= 0 ? "+" : "−") + Math.abs(x).toFixed(d) : "–";
const pc = (x, d = 1) => isNum(x) ? f(x, d) + "%" : "–";
const w = x => isNum(x) ? Math.round(x * 100) + "%" : "0%";
const n = s => `<span class="n">${s}</span>`;
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const assetName = (a, r) => (a === "BD_S" && r === "IN") ? "T-bills (short)" : ASSET_NAME[a] || a;
const ciTxt = (lo, hi, d = 3) => `90% CI ${sg(lo, d)} to ${sg(hi, d)}`;
const excl0 = (lo, hi) => (lo > 0 && hi > 0) || (lo < 0 && hi < 0);
const monthEnd = ym => ym;  // plotly reads "YYYY-MM"

const sgc = (x, d = 2) => isNum(x) ? `<span class="${x > 0 ? "pos" : x < 0 ? "neg" : ""}">${sg(x, d)}</span>` : "–";
const shows = t => t ? `<p class="shows"><b>What this shows:</b> ${t}</p>` : "";
const means = t => t ? `<p class="means"><b>What it means:</b> ${t}</p>` : "";
// page section: h2, one line "what this shows", the chart/table in a card, one line "what it means" beneath
const sec = (title, sh, body, mn, id = "") => `<section class="sec"${id ? ` id="${id}"` : ""}><h2>${title}</h2>${shows(sh)}<div class="card">${body}</div>${means(mn)}</section>`;
// card inside a grid: h3 title, same pattern
const box = (title, sh, body, mn, cls = "") => `<div class="card ${cls}"><h3>${title}</h3>${shows(sh)}${body}${means(mn)}</div>`;
const grid = (cols, items, title = "") => `<section class="sec">${title ? `<h2 style="margin-bottom:24px">${title}</h2>` : ""}<div class="grid${cols}">${items.join("")}</div></section>`;
const kpi = (k, v, c, word = false) => `<div class="kpi"><div class="k">${k}</div><div class="v${word ? " word" : ""}">${v}</div><div class="c">${c}</div></div>`;
function head(title, lead) {
  document.getElementById("page-head").innerHTML = `<h1>${title}</h1>${lead ? `<p class="lead">${lead}</p>` : ""}`;
}
function table(head, rows, opts = {}) {
  const th = head.map((h, i) => `<th class="${i === 0 || (opts.left || []).includes(i) ? "l" : ""}">${h}</th>`).join("");
  const tr = rows.map(r => `<tr class="${r.hl ? "hl" : ""}">` + (r.cells || r).map((c, i) =>
    `<td class="${i === 0 || (opts.left || []).includes(i) ? "l" : ""}">${c}</td>`).join("") + "</tr>").join("");
  return `<div class="tbl-wrap"><table><thead><tr>${th}</tr></thead><tbody>${tr}</tbody></table></div>`;
}
function deep(a, b) {
  const o = Array.isArray(a) ? a.slice() : Object.assign({}, a);
  for (const k in b) o[k] = (b[k] && typeof b[k] === "object" && !Array.isArray(b[k]) && a[k] && typeof a[k] === "object") ? deep(a[k], b[k]) : b[k];
  return o;
}
const AX = { gridcolor: "#efede9", zerolinecolor: "#cfcac2", showline: true, linecolor: "#d6d2cb", mirror: false, ticks: "", automargin: true,
  tickfont: { size: 12, color: "#5b6472" }, title: { font: { size: 12, color: "#5b6472" } } };
const BASE = {
  margin: { l: 56, r: 16, t: 12, b: 44 }, font: { family: FONT, size: 13, color: "#14171c" },
  paper_bgcolor: "#fff", plot_bgcolor: "#fff", legend: { orientation: "h", y: -0.18, x: 0, font: { size: 12 } },
  xaxis: AX, yaxis: Object.assign({}, AX, { showline: true }),
  hovermode: "closest", hoverlabel: { font: { family: FONT, size: 12 }, bgcolor: "#fff", bordercolor: "#d6d2cb" },
};
function plot(id, traces, layout = {}) {
  const el = document.getElementById(id);
  if (!el) return;
  if (!window.Plotly) { el.innerHTML = '<p class="note">The chart library (Plotly, from a CDN) did not load.</p>'; return; }
  Plotly.react(el, traces, deep(JSON.parse(JSON.stringify(BASE)), layout), { displayModeBar: false, responsive: true });
}
function seg(id, items, cur, onPick) {
  const el = document.getElementById(id);
  el.innerHTML = items.map(([k, label]) => `<button type="button" data-k="${esc(k)}" class="${k === cur ? "on" : ""}">${label}</button>`).join("");
  el.querySelectorAll("button").forEach(b => b.onclick = () => onPick(b.dataset.k));
}

// ------------------------------------------------------------------ shell
const PAGES = {};
let current = "today";
const SHOW_PROFILE = new Set(["today", "strategies", "forward"]);
const SHOW_REGION = new Set(["today", "strategies", "regimes", "bonds", "alts", "lab", "forward"]);

function controls() {
  seg("seg-region", Object.keys(REGIONS).map(r => [r, REGION_SHORT[r]]), S.region, r => { S.region = r; save(); render(); });
  seg("seg-profile", PROFILES.map(p => [p, p]), S.profile, p => { S.profile = p; save(); render(); });
  document.getElementById("ctl-profile").style.display = SHOW_PROFILE.has(current) ? "" : "none";
  document.getElementById("controls").style.display = SHOW_REGION.has(current) ? "" : "none";
}
async function render() {
  current = (location.hash || "#today").slice(1);
  if (!PAGES[current]) current = "today";
  document.querySelectorAll("#nav a").forEach(a => a.classList.toggle("on", a.dataset.page === current));
  controls();
  const el = document.getElementById("page");
  el.innerHTML = '<div class="loading">Loading…</div>';
  try {
    await PAGES[current](el);
  } catch (e) {
    console.error(e);
    el.innerHTML = `<div class="callout">Could not load this page: ${esc(e.message)}</div>`;
  }
}
async function header() {
  const m = await J("meta");
  document.getElementById("status").innerHTML =
    `Market data through <b>${m.market_data_through}</b> &nbsp;·&nbsp; Signals as of <b>${m.signals_as_of}</b> &nbsp;·&nbsp; Backtest <b>${m.backtest_start} – ${m.backtest_end}</b>`;
  document.getElementById("repo-link").href = m.repo_url;
}
window.addEventListener("hashchange", render);
document.addEventListener("DOMContentLoaded", () => { header().catch(e => console.error(e)); render(); });

// ================================================================== 1 TODAY
const QUIZ = [
  ["Investment horizon", ["Less than 3 years", "3–5 years", "5–10 years", "More than 10 years"]],
  ["If your portfolio fell 20% in a few months, you would…", ["Sell everything", "Sell some", "Hold", "Buy more"]],
  ["Need to draw income from this portfolio in the next 3 years", ["Most of it", "Some", "A little", "None"]],
  ["Investing experience", ["None", "Funds or deposits only", "Stocks and bonds", "Active investor, several cycles"]],
  ["Largest one-year loss you could accept", ["12%", "22%", "32%", "42%"]],
];
function scoreQuiz(ans) {   // ans: five scores 1..4
  const total = ans.reduce((a, b) => a + b, 0);
  const byTotal = total <= 8 ? 0 : total <= 12 ? 1 : total <= 16 ? 2 : 3;
  const cap = ans[4] - 1;
  const idx = Math.min(byTotal, cap);
  return { total, byTotal: PROFILES[byTotal], cap: PROFILES[cap], profile: PROFILES[idx], binds: cap < byTotal };
}
window.scoreQuiz = scoreQuiz;

function commentaryBox(com, r) {
  if (!com || com.status !== "ok" || !com.regions || !com.regions[r]) return "";
  const c = com.regions[r];
  const para = (k, label) => `<p><b>${label}.</b> ${c.final[k] ? esc(c.final[k]) : '<span class="note">Commentary unavailable.</span>'}</p>`;
  const attempts = c.attempts.map((a, i) => {
    const checks = Object.entries(a.checks).map(([k, v]) => `${k}: ${v.passed ? "pass" : "FAIL"}${v.detail ? " (" + esc(v.detail) + ")" : ""}`).join("<br>");
    return `<p><b>Attempt ${i + 1}</b> (${a.passed ? "passed" : "failed"})</p><pre>${esc(a.raw)}</pre><p>${checks}</p>`;
  }).join("");
  return `<section class="sec"><div class="ai-box" id="ai-box">
    <div class="ai-title">AI-generated summary · Gemini · numbers checked against the data</div>
    ${para("today", "Today")}${para("backtest", "Backtest")}
    <details class="trace"><summary>Show trace</summary>
      <p>Model <code>${esc(com.model)}</code>, generated ${esc(com.generated_at)}, temperature 0. Input SHA-256 <code>${esc(c.input_sha256)}</code>.</p>
      <p><b>Prompt</b></p><pre>${esc(c.prompt)}</pre>
      <p><b>Input data</b></p><pre>${esc(JSON.stringify(c.input, null, 1))}</pre>
      <p><b>Validator results</b> (format, numbers, banned words, significance, length)</p>${attempts}
    </details>
    <p class="note">Display only: no generated text feeds any data, signal, weight or result.</p>
  </div></section>`;
}

PAGES.today = async el => {
  const [t, meta, com] = await Promise.all([J("today"), J("meta"), J("commentary").catch(() => null)]);
  const R = S.region, P = S.profile, T = t.regions[R], W = T.weights[P];
  const turb = T.P_turb >= 0.5;
  const strip = Object.keys(REGIONS).map(r => {
    const x = t.regions[r];
    return `<div class="cell ${r === R ? "on" : ""}" data-r="${r}"><div class="kicker">${REGIONS[r]}</div>
      Human phase <b>${x.human_phase}</b> · AI ${n(Math.round(x.P_turb * 100) + "%")} turbulent</div>`;
  }).join("");
  const flags = [
    `Growth score ${T.growth_score >= T.growth_score_3m_ago ? "rising" : "falling"} and ${T.growth_score >= 0 ? "above" : "below"} zero`,
    `Inflation overlay: ${T.inflation_overlay === "none" ? "off" : T.inflation_overlay + " inflation"}`,
    `Stress override (local equity volatility in its top 20%): ${T.stress_override ? "on" : "off"}`,
    `Trend filter (equity below its 10-month average): ${T.below_10m_sma ? "on" : "off"}`,
  ];
  const assets = ["EQ", "BD_S", "BD_M", "BD_L", "COMM", "GOLD", "ALT", "CASH"].filter(a => STRATS.some(s => W[SHORT[s]][a]));
  const ys = STRATS.map(s => s.replace(" SAA", ""));
  const traces = assets.map(a => ({
    type: "bar", orientation: "h", name: assetName(a, R), y: ys, x: STRATS.map(s => (W[SHORT[s]][a] || 0) * 100),
    marker: { color: ASSET_COL[a] }, hovertemplate: `${assetName(a, R)}: %{x:.0f}%<extra>%{y}</extra>`,
  }));
  const rows = assets.map(a => [assetName(a, R), ...STRATS.map(s => w(W[SHORT[s]][a]))]);
  const eq = k => w(W[k].EQ);
  const pr = meta.profiles[P];

  head("Today", `Where each region stands at the last decision date (${meta.signals_as_of}, for the holding month ${meta.holding_month_label}), and what each strategy holds as a result.`);
  const eqDiff = Math.round(W.S1.EQ * 100) - Math.round(W.S0.EQ * 100);
  el.innerHTML = `
  <div class="kpis">
    ${kpi(`Human phase, ${REGION_SHORT[R]}`, T.human_phase, `Lumholdt four phases; growth score ${T.growth_score >= T.growth_score_3m_ago ? "rising" : "falling"}, ${T.growth_score >= 0 ? "above" : "below"} zero`, true)}
    ${kpi(`AI turbulence probability, ${REGION_SHORT[R]}`, n(Math.round(T.P_turb * 100) + "%"), `Gaussian mixture on ${REGION_SHORT[R]} market data; reads <b>${turb ? "turbulent" : "calm"}</b>`)}
    ${kpi("AI return-model gate", T.ai_gate_on ? "Open" : "Closed", T.ai_gate_on ? "the models beat their simple twin this year" : "the models did not beat their simple twin, so AI return tilts are zero", true)}
    ${kpi(`Equity, human rules (${P})`, n(eq("S1")), `vs ${n(eq("S0"))} buy-and-hold (${eqDiff === 0 ? "no change" : (eqDiff > 0 ? "+" : "−") + Math.abs(eqDiff) + " pp"})`)}
  </div>
  ${commentaryBox(com, R)}
  <section class="sec"><h2>All three regions</h2>${shows("the human phase and the AI turbulence probability side by side; click a region to select it.")}<div class="strip">${strip}</div></section>
  ${grid(2, [
    box("Human framework (detail)", "Lumholdt's four phases from the real-time growth score, plus the overlays.",
      `<div class="big"><span class="pill" style="background:${PHASE_COL[T.human_phase]}26;border-color:${PHASE_COL[T.human_phase]}">${T.human_phase}</span></div>
      <ul class="flags">${flags.map(x => `<li>${x}</li>`).join("")}</ul>`),
    box("AI regime model (detail)", `a Gaussian mixture fitted on ${REGION_SHORT[R]} market data only.`,
      `<div class="big">${n(Math.round(T.P_turb * 100) + "%")} <small>probability of a turbulent regime</small></div>
      <ul class="flags"><li>Read: <b>${turb ? "turbulent" : "calm"}</b> (above or below 50%)</li>
      <li>AI return-model gate this year: ${T.ai_gate_on ? "open (models beat their simple twin)" : "closed (models did not beat their simple twin, so AI return tilts are zero)"}</li></ul>`),
  ])}
  ${sec(`Today's weights: ${P} investor, ${REGION_SHORT[R]}`, `portfolio weights for the holding month ${meta.holding_month_label} under the four strategies.`,
    `<div id="ch-weights" class="chart small"></div>${table(["Asset", ...STRATS.map(s => SHORT[s])], rows)}`,
    `equity is ${n(eq("S0"))} under ${PLAIN.S0}, ${n(eq("S1"))} under ${PLAIN.S1}, ${n(eq("S2"))} under ${PLAIN.S2} and ${n(eq("S3"))} under ${PLAIN.S3}; cash takes up what the tilts remove (${n(w(W.S0.CASH))} to ${n(w(W.S1.CASH))} for S0 vs S1).`)}
  <section class="sec" id="quiz-card"><h2>Find your profile</h2>${shows("answer five questions; the result sets the investor profile on every page. You can also pick a profile directly at the top.")}
  <div class="card">
    <div class="quiz">${QUIZ.map(([q, opts], i) => `<div><label for="q${i + 1}">Q${i + 1}. ${q}</label>
      <select id="q${i + 1}"><option value="">Choose…</option>${opts.map((o, j) => `<option value="${j + 1}">${o}</option>`).join("")}</select></div>`).join("")}</div>
    <div class="qres" id="q-result">Answer all five questions to see your profile.</div>
    <details style="margin-top:24px"><summary>How this works</summary>
      ${table(["Question", "Scores 1", "2", "3", "4"], QUIZ.map(([q, o], i) => [`Q${i + 1} ${q}`, ...o]), { left: [1, 2, 3, 4] })}
      <p class="note">Total 5–8 = Conservative; 9–12 = Balanced; 13–16 = Growth; 17–20 = Aggressive.
      <b>Loss cap:</b> the profile can never be riskier than the one implied by Q5 alone (1 = Conservative, 2 = Balanced, 3 = Growth, 4 = Aggressive),
      because Q5 matches the profiles' maximum-drawdown limits (${PROFILES.map(p => n(meta.profiles[p].maxdd + "%")).join(" / ")}).</p>
      <div style="height:16px"></div>
      ${table(["Profile", "Risk target σ*", "Equity range", "Tactical band", "Cash", "Risk aversion γ", "Max drawdown limit"],
        PROFILES.map(p => { const x = meta.profiles[p]; return [p, n(x.sigma + "%"), `${n(x.eq_lo + "%")}–${n(x.eq_hi + "%")}`, `±${n(x.band)} pp`, n(x.cash + "%"), n(x.gamma), n(x.maxdd + "%")]; }))}
      <p class="note">Selected now: ${P} (σ* ${pr.sigma}%, γ ${pr.gamma}).</p>
    </details>
  </div></section>`;
  el.querySelectorAll(".strip .cell").forEach(c => c.onclick = () => { S.region = c.dataset.r; save(); render(); });
  const narrow = window.innerWidth < 600;
  plot("ch-weights", traces, { barmode: "stack", height: narrow ? 380 : 260, margin: { l: narrow ? 104 : 130 }, xaxis: { range: [0, 100], ticksuffix: "%", showline: false },
    yaxis: { autorange: "reversed", showline: false }, legend: narrow ? { y: -0.18, orientation: "h", font: { size: 11 } } : { y: -0.22 }, bargap: 0.35 });
  const sel = [1, 2, 3, 4, 5].map(i => document.getElementById("q" + i));
  const upd = () => {
    const ans = sel.map(s => +s.value);
    const out = document.getElementById("q-result");
    if (ans.some(a => !a)) { out.textContent = "Answer all five questions to see your profile."; return; }
    const q = scoreQuiz(ans);
    out.innerHTML = `Total score <b>${q.total}</b> → <b id="q-profile">${q.profile}</b>` +
      (q.binds ? `<br><span class="note" id="q-capnote">Loss cap applied: your total points to ${q.byTotal}, but your answer to Q5 limits you to ${q.cap}.</span>` : "") +
      ` <button class="primary" id="q-apply" type="button">Use ${q.profile}</button>`;
    document.getElementById("q-apply").onclick = () => { S.profile = q.profile; save(); render(); };
  };
  sel.forEach(s => s.onchange = upd);
};

// ================================================================== 2 STRATEGIES
PAGES.strategies = async el => {
  const [st, tg, T, meta] = await Promise.all([J("strategies"), J("toggles"), J("tables_strategies"), J("meta")]);
  const R = S.region, P = S.profile, tog = S.toggle;
  const nav = tog === "a" ? st[R][P] : tg[tog][R][P];
  const months = st.months;
  const traces = STRATS.map(s => ({ x: months, y: nav[s], name: s, mode: "lines", line: { color: COL[s], width: s === "S0 Buy-and-hold SAA" ? 2.4 : 1.9 },
      hovertemplate: `${SHORT[s]}: %{y:.2f} ${CCY[R]}<extra>%{x|%b %Y}</extra>` }))
    .concat(BENCH.map(b => ({ x: months, y: st[R].Benchmark[b], name: b, mode: "lines", line: { color: COL[b], width: 1.4, dash: DASH[b] },
      hovertemplate: `${b}: %{y:.2f} ${CCY[R]}<extra>%{x|%b %Y}</extra>`,
      visible: ["60/40", "Permanent"].includes(b) ? true : "legendonly" })));
  // stats rows
  const t35 = T.t35.filter(r => r.region === R && r.profile === P);
  const main = tog === "a" ? t35.filter(r => STRATS.includes(r.strategy)) :
    T.t41.filter(r => r.toggle === TOGGLE_T41[tog] && r.region === R && r.profile === P);
  const bench = t35.filter(r => r.strategy.startsWith("Benchmark: "));
  const statRows = main.concat(bench).map(r => ({ hl: false, cells: [
    r.strategy.startsWith("Benchmark: ") ? `<span class="swatch dash" style="border-color:${COL[r.strategy.replace("Benchmark: ", "")]}"></span>${r.strategy.replace("Benchmark: ", "")}`
      : `<span class="swatch" style="background:${COL[r.strategy]}"></span>${r.strategy}`,
    pc(r["CAGR %"]), pc(r["Vol %"]), f(r.Sharpe), pc(r["Max DD %"]), pc(r["CE at profile gamma %"], 2), f(r["Turnover /yr"]) ] }));
  const best = main.reduce((a, b) => (b.Sharpe > a.Sharpe ? b : a));
  statRows[main.indexOf(best)].hl = true;
  // bootstrap
  const comps = ["S2 - S1", "S1 - S0", "S2 - S0"];
  const t36 = comps.map(c => T.t36.find(r => r.region === R && r.profile === P && r.comparison === c));
  const d21 = t36[0];
  const verdict = r => excl0(r["Sharpe 90% CI low"], r["Sharpe 90% CI high"]) ? "the interval excludes zero (statistically clear)" : "the interval includes zero (within the range of chance)";
  const label = { "S2 - S1": "AI minus human", "S1 - S0": "Human minus buy-and-hold", "S2 - S0": "AI minus buy-and-hold" };
  const tl = meta.toggle_labels;

  head("Human vs AI", `Four ways to run the same ${P} portfolio in ${REGIONS[R]}: buy-and-hold (S0), the human Lumholdt rules (S1), the AI regime and return models (S2), and a 50/50 blend (S3). All are monthly, net of 10 bp costs, with the same bands and data.`);
  const mr = k => main.find(r => r.strategy === STRATS[k]);
  el.innerHTML = `
  <div class="kpis">
    ${kpi("Highest Sharpe of S0–S3", SHORT[best.strategy], `Sharpe ratio ${n(f(best.Sharpe))} (${tl[tog]})`, true)}
    ${kpi("Sharpe, human rules (S1)", n(f(mr(1).Sharpe)), `vs ${n(f(mr(0).Sharpe))} buy-and-hold and ${n(f(mr(2).Sharpe))} AI`)}
    ${kpi("Max drawdown, human rules (S1)", n(pc(mr(1)["Max DD %"])), `vs ${n(pc(mr(0)["Max DD %"]))} buy-and-hold (S0)`)}
    ${tog === "a" ? kpi("AI minus human, Sharpe", n(sg(d21["Sharpe diff"], 3)), `${n(ciTxt(d21["Sharpe 90% CI low"], d21["Sharpe 90% CI high"]))}`)
      : kpi("Sharpe, AI (S2)", n(f(mr(2).Sharpe)), `vs ${n(f(mr(1).Sharpe))} human rules; intervals exist for the default real-asset mix only`)}
  </div>
  <div class="controls sub-controls" style="margin-top:40px"><div><span class="ctl-label">Real assets in the SAA (the 5% alternatives sleeve is unchanged)</span>
    <span class="seg" id="seg-toggle"></span></div></div>
  ${sec(`Growth of 1 ${CCY[R]}`, "cumulative net return of each strategy and five benchmarks (grey, dashed). Click a legend entry to show or hide a line.",
    `<div id="ch-cum" class="chart" style="min-height:400px"></div>`,
    `${n(SHORT[best.strategy])} had the best risk-adjusted return (Sharpe ratio ${n(f(best.Sharpe))}, return per unit of volatility) with a worst peak-to-trough fall of ${n(pc(best["Max DD %"]))}.`)}
  ${sec(`Statistics, ${tl[tog]}`, `annual return (CAGR), volatility, Sharpe ratio, maximum drawdown, certainty-equivalent return at the profile's risk aversion (γ = ${meta.profiles[P].gamma}) and turnover per year.`,
    table(["Strategy", "CAGR", "Vol", "Sharpe", "Max DD", "CE (γ)", "Turnover /yr"], statRows),
    `the highlighted row has the highest Sharpe of S0–S3. ${tog === "a" ? "" : "Benchmarks do not use the SAA's real-asset split, so their rows are the same under every option."}`)}
  ${tog === "a" ? sec("Is the difference real?", "the Sharpe ratio difference between two strategies with its 90% block-bootstrap interval (2,000 resamples). An interval that crosses zero means the difference is within the range of chance.",
      `<div id="ch-boot" class="chart small"></div>` +
      table(["Comparison", "Sharpe diff", "90% CI", "CE diff (bp/yr)", "90% CI"], t36.map(r => [label[r.comparison] + ` (${r.comparison.replace(" - ", " − ")})`,
        sgc(r["Sharpe diff"], 3), `${sg(r["Sharpe 90% CI low"], 3)} to ${sg(r["Sharpe 90% CI high"], 3)}`, sgc(r["CE diff (bp/yr)"], 0), `${sg(r["CE 90% CI low"], 0)} to ${sg(r["CE 90% CI high"], 0)}`])),
      `AI minus human is ${n(sg(d21["Sharpe diff"], 3))} (${n(ciTxt(d21["Sharpe 90% CI low"], d21["Sharpe 90% CI high"]))}): ${verdict(d21)}.`)
    : sec("Is the difference real?", "", `<p class="note" style="margin:0">Bootstrap intervals were computed for the default real-asset mix (${tl.a}) only. Switch the option above back to see them.</p>`)}
  ${sec("Crisis replays", "each strategy rebased to 1 at the start of three stress windows (60/40 grey, dashed).",
    `<div class="grid3">${CRISES.map((c, i) => `<div><h3>${c[3]}</h3><div id="ch-cr${i}" class="chart small"></div><div class="note" id="cr-note${i}"></div></div>`).join("")}</div>`,
    tog === "a" && P === "Balanced" ? "total returns over each window (Balanced profile, from the subperiod table) are listed under each chart." : "the charts follow the selected profile and option; the subperiod table with exact window returns covers the Balanced profile with the default mix.")}`;
  seg("seg-toggle", ["a", "b", "c"].map(k => [k, tl[k]]), tog, k => { S.toggle = k; save(); render(); });
  plot("ch-cum", traces, { height: 400, yaxis: { title: { text: `growth of 1 ${CCY[R]}` } }, xaxis: { showline: true }, legend: { y: -0.12 } });
  if (tog === "a") {
    const yl = t36.map(r => label[r.comparison]);
    plot("ch-boot", [{ type: "scatter", mode: "markers", y: yl, x: t36.map(r => r["Sharpe diff"]), marker: { size: 10, color: ACCENT },
      error_x: { type: "data", symmetric: false, array: t36.map(r => r["Sharpe 90% CI high"] - r["Sharpe diff"]),
        arrayminus: t36.map(r => r["Sharpe diff"] - r["Sharpe 90% CI low"]), color: ACCENT, thickness: 2, width: 6 },
      hovertemplate: "%{y}: Sharpe difference %{x:+.3f}<extra></extra>" }],
      { height: 210, margin: { l: 180 }, xaxis: { zeroline: true, zerolinewidth: 1.5, title: { text: "Sharpe difference (90% CI)" } }, yaxis: { autorange: "reversed", showline: false }, showlegend: false });
  }
  CRISES.forEach(([key, a, b], i) => {
    const i0 = months.indexOf(a), i1 = months.indexOf(b);
    const xs = [months[i0 - 1]].concat(months.slice(i0, i1 + 1));
    const series = STRATS.map(s => [s, nav[s]]).concat([["60/40", st[R].Benchmark["60/40"]]]);
    plot(`ch-cr${i}`, series.map(([s, y]) => ({ x: xs, y: y.slice(i0 - 1, i1 + 1).map(v => v / y[i0 - 1]), name: SHORT[s] || s, mode: "lines",
      line: { color: COL[s], width: 1.7, dash: s === "60/40" ? DASH["60/40"] : "solid" }, hovertemplate: `${SHORT[s] || s}: %{y:.3f} (start = 1)<extra>%{x|%b %Y}</extra>` })),
      { height: 260, showlegend: true, legend: { y: -0.28, font: { size: 11 } }, margin: { l: 44, b: 36 }, xaxis: { tickformat: "%b %y" } });
    if (tog === "a" && P === "Balanced") {
      const rr = T.t37.filter(r => r.region === R && r.period === key);
      document.getElementById(`cr-note${i}`).innerHTML = "Total return: " + STRATS.concat(["60/40"]).map(s => {
        const r = rr.find(x => x.strategy === s); return `${SHORT[s] || s} ${n(pc(r["total return %"]))}`; }).join(" · ");
    }
  });
};

// ================================================================== 3 REGIMES
function heat(corr, order, r) {
  const col = v => {
    const a = Math.min(1, Math.abs(v));
    const [c0, c1] = v >= 0 ? [[255, 255, 255], [214, 96, 77]] : [[255, 255, 255], [67, 147, 195]];
    return `rgb(${c0.map((x, i) => Math.round(x + (c1[i] - x) * a)).join(",")})`;
  };
  const head = `<tr><th></th>${order.map(a => `<th>${a}</th>`).join("")}</tr>`;
  const body = order.map(a => `<tr><th>${assetName(a, r)}</th>${order.map(b => `<td style="background:${col(corr[a][b])}">${f(corr[a][b])}</td>`).join("")}</tr>`).join("");
  return `<div class="tbl-wrap"><table class="heat">${head}${body}</table></div>`;
}
PAGES.regimes = async el => {
  const [rg, cor, T] = await Promise.all([J("regimes"), J("correlations"), J("tables_regimes")]);
  const R = S.region, G = rg[R];
  const sum = T.t31a.filter(r => r.region === R);
  const ai = sum.filter(r => r.classifier === "AI regime"), hu = sum.filter(r => r.classifier === "Human phase");
  const turb = ai.find(r => r.state === "Turbulent");
  const shapes = [];
  for (let i = 0; i < G.dates.length; i++) {
    const x1 = i + 1 < G.dates.length ? G.dates[i + 1] : G.dates[i];
    if (!G.phase[i]) continue;
    shapes.push({ type: "rect", xref: "x", yref: "paper", x0: G.dates[i], x1, y0: 0, y1: 0.07, fillcolor: PHASE_COL[G.phase[i]], line: { width: 0 } });
  }
  const phaseLegend = Object.keys(PHASE_COL).filter(p => G.phase.includes(p)).map(p => ({ x: [null], y: [null], type: "scatter", mode: "markers",
    marker: { symbol: "square", size: 11, color: PHASE_COL[p] }, name: p }));
  const order = Object.keys(cor[`${R}|Calm`]).sort((a, b) => ["EQ", "BD_S", "BD_M", "BD_L", "COMM", "GOLD", "ALT"].indexOf(a) - ["EQ", "BD_S", "BD_M", "BD_L", "COMM", "GOLD", "ALT"].indexOf(b));
  const a32 = T.t32a.filter(r => r.region === R);
  const assets = order;
  const bars = (cls, states) => states.map(s => ({ type: "bar", name: s, x: assets.map(a => assetName(a, R)),
    y: assets.map(a => (a32.find(r => r.classifier === cls && r.state === s && r.asset === a) || {}).Sharpe ?? null),
    marker: { color: s === "Calm" ? "#56B4E9" : s === "Turbulent" ? "#D55E00" : PHASE_COL[s] } }));
  const eqC = a32.find(r => r.classifier === "AI regime" && r.state === "Calm" && r.asset === "EQ");
  const eqT = a32.find(r => r.classifier === "AI regime" && r.state === "Turbulent" && r.asset === "EQ");
  const ceq = (s, a, b) => cor[`${R}|${s}`][a] && cor[`${R}|${s}`][a][b];
  const bondL = order.includes("BD_L") ? "BD_L" : order.find(a => a.startsWith("BD"));
  // cross-region
  const lags = ["-3", "-2", "-1", "+0", "+1", "+2", "+3"];
  const pairs = T.t33a.map(r => { const [a, b] = r.pair.split("-"); return { r, a, b, ys: lags.map(l => r[`corr P_turb ${a}(t) vs ${b}(t${l})`]) }; });
  const usEu = pairs[0];
  const t33b = T.t33b;
  const pairNames = [...new Set(t33b.map(r => r.pair))];
  const corrOf = (p, a, s) => (t33b.find(r => r.pair === p && r.asset === a && r["joint state"] === s) || {})["corr (USD)"];

  head("Regimes", `Two ways of reading the market in ${REGIONS[R]}: the AI's monthly probability of a turbulent regime, and the human Lumholdt phase.`);
  el.innerHTML = `
  ${sec("Regime timeline", "the AI turbulence probability at each decision date (line) above the human phase (coloured strip at the bottom).",
    `<div id="ch-tl" class="chart" style="min-height:360px"></div>`,
    `the AI called ${n(pc(turb["% of months"], 0))} of months turbulent, in spells of ${n(f(turb["avg duration (months)"], 1))} months on average; human phases last ${hu.filter(r => r.state !== "Neutral (stale)").map(r => n(f(r["avg duration (months)"], 1))).join(", ")} months (${hu.filter(r => r.state !== "Neutral (stale)").map(r => r.state).join(", ")}).`)}
  ${grid(2, [
    box("Months in each state", "how often each state occurs and how long a spell lasts.",
      table(["Classifier", "State", "Months", "Share", "Avg spell"], sum.map(r => [r.classifier, r.state, r.months, pc(r["% of months"]), f(r["avg duration (months)"], 1)]), { left: [1] })),
    box("Asset Sharpe ratios, calm vs turbulent (AI)", "each asset's annualised Sharpe ratio in months the AI labelled calm or turbulent.",
      `<div id="ch-ai-assets" class="chart small"></div>`,
      `equity's excess return is ${n(pc(eqC["mean excess % ann."]))} a year in calm months and ${n(pc(eqT["mean excess % ann."]))} in turbulent months, with volatility ${n(pc(eqC["vol % ann."]))} vs ${n(pc(eqT["vol % ann."]))}.`),
  ], "How often, and what each state is worth")}
  ${sec("Asset Sharpe ratios by human phase", "each asset's Sharpe ratio in months of each Lumholdt phase.", `<div id="ch-ph-assets" class="chart small"></div>`)}
  ${sec("Correlations: calm vs turbulent months (AI regime)", "monthly home-currency return correlations between asset classes in each AI state.",
    `<div class="grid2"><div><h3 style="margin-bottom:12px">Calm</h3>${heat(cor[`${R}|Calm`], order, R)}</div><div><h3 style="margin-bottom:12px">Turbulent</h3>${heat(cor[`${R}|Turbulent`], order, R)}</div></div>
    <p class="note">Correlations by human phase were not part of the frozen study outputs; the phase view above uses Sharpe ratios instead.</p>`,
    `the equity–long bond correlation is ${n(f(ceq("Calm", "EQ", bondL)))} in calm months and ${n(f(ceq("Turbulent", "EQ", bondL)))} in turbulent months; equity–gold ${n(f(ceq("Calm", "EQ", "GOLD")))} vs ${n(f(ceq("Turbulent", "EQ", "GOLD")))}.`)}
  ${grid(2, [
    box("Do the regions agree?", "how often two regions' AI models give the same regime, and Cohen's kappa (agreement beyond chance; 0 = chance, 1 = perfect).",
      table(["Pair", "Same AI regime", "Cohen's kappa"], pairs.map(p => [p.r.pair, pc(p.r["% months same AI regime"]), f(p.r["Cohen's kappa"])])),
      `the pairs agree in ${pairs.map(p => `${p.r.pair} ${n(pc(p.r["% months same AI regime"], 0))}`).join(", ")} of months, with kappa ${pairs.map(p => n(f(p.r["Cohen's kappa"]))).join(", ")}.`),
    box("Lead-lag of turbulence probabilities", "correlation of the first region's P_turb at month t with the second region's at t−3 … t+3.",
      `<div id="ch-lag" class="chart small"></div>`,
      `for US–Europe the correlation is ${n(f(usEu.ys[2]))} with Europe at t−1, ${n(f(usEu.ys[3]))} at the same month and ${n(f(usEu.ys[4]))} at t+1.`),
  ], "Cross-region panel")}
  ${sec("Diversification when both regions are turbulent", "equity and long-bond correlations between two regions (in USD) in months when both AI models say calm vs both say turbulent.",
    `<div id="ch-both" class="chart small"></div>`,
    `equity correlations rise from ${pairNames.map(p => `${n(f(corrOf(p, "equity", "both calm")))} to ${n(f(corrOf(p, "equity", "both turbulent")))} (${p})`).join(", ")}: diversification across regions shrinks when it is needed most.`)}`;

  plot("ch-tl", [{ x: G.dates, y: G.P_turb, name: "AI P(turbulent)", mode: "lines", line: { color: "#0072B2", width: 1.6 } }].concat(phaseLegend),
    { height: 340, shapes, yaxis: { range: [-0.1, 1.02], tickformat: ".0%", title: { text: "P(turbulent)" } }, legend: { y: -0.14 } });
  plot("ch-ai-assets", bars("AI regime", ["Calm", "Turbulent"]), { barmode: "group", height: 300, legend: { y: -0.4 }, xaxis: { tickangle: -30 }, yaxis: { title: { text: "Sharpe" } } });
  plot("ch-ph-assets", bars("Human phase", PHASES), { barmode: "group", height: 280, yaxis: { title: { text: "Sharpe" } } });
  plot("ch-lag", pairs.map((p, i) => ({ x: lags.map(l => "t" + l), y: p.ys, name: p.r.pair, mode: "lines+markers", line: { color: [ACCENT, "#8a919c", "#56B4E9"][i], width: 2 }, marker: { size: 6 }, connectgaps: false, hovertemplate: `${p.r.pair} %{x}: %{y:.2f}<extra></extra>` })),
    { height: 250, yaxis: { title: { text: "correlation" } } });
  const cats = pairNames.flatMap(p => ["equity", "long bond"].map(a => `${p} ${a}`));
  plot("ch-both", ["both calm", "both turbulent"].map((s, i) => ({ type: "bar", name: s, x: cats,
    y: pairNames.flatMap(p => ["equity", "long bond"].map(a => corrOf(p, a, s))), marker: { color: i ? "#D55E00" : "#56B4E9" } })),
    { barmode: "group", height: 260, yaxis: { title: { text: "correlation" } } });
};

// ================================================================== 4 BONDS
PAGES.bonds = async el => {
  const T = await J("tables_bonds");
  const R = S.region, rows = T.t40.filter(r => r.region === R);
  const px = rows.filter(r => r.classifier === "phase x inflation overlay");
  const ph = rows.filter(r => r.classifier === "human phase"), aiR = rows.filter(r => r.classifier === "AI regime");
  const g = s => (aiR.find(r => r.state === s) || {})["long minus short % ann."];
  const bar = (rs, color) => [{ type: "bar", x: rs.map(r => `${r.state} (${r.months} m)`), y: rs.map(r => r["long minus short % ann."]), marker: { color: rs.map(r => typeof color === "function" ? color(r) : color) }, hovertemplate: "%{x}: %{y:.1f}% a year<extra></extra>" }];
  const best = ph.reduce((a, b) => (b["long minus short % ann."] > a["long minus short % ann."] ? b : a));
  head("Bonds and duration", `Does it pay to hold long bonds instead of short ones in a given state? Long-minus-short bond excess return, % a year, by the state at the decision date (${REGIONS[R]}).`);
  el.innerHTML = `
  ${R === "IN" ? '<div class="callout">No medium-tenor Indian bond index with history before 2018 was accessible; India uses a long bond and T-bills.</div>' : ""}
  ${grid(2, [
    box("By AI regime", "long-minus-short bond return in months the AI called calm vs turbulent.", `<div id="ch-b-ai" class="chart small"></div>`,
      `long bonds beat short bonds by ${n(pc(g("Turbulent")))} a year after a turbulent signal and by ${n(pc(g("Calm")))} after a calm one.`),
    box("By human phase", "the same spread by Lumholdt phase (labels give the number of months).", `<div id="ch-b-ph" class="chart small"></div>`,
      `the best phase for duration was ${best.state} (${n(pc(best["long minus short % ann."]))} a year over ${n(best.months)} months).`),
  ], "Long minus short, by state")}
  ${sec("By human phase × inflation overlay", "the spread split by whether the inflation overlay read high, low or none (no signal) inflation.",
    `<div id="ch-b-px" class="chart" style="min-height:340px"></div>
    ${table(["State", "Months", "Short", "Medium", "Long", "Long − short"], px.map(r => [r.state, r.months, pc(r["BD_S excess % ann."]), pc(r["BD_M excess % ann."]), pc(r["BD_L excess % ann."]), pc(r["long minus short % ann."])]))}`,
    "small cells (few months) are noisy; read them as description, not as a rule.")}`;
  plot("ch-b-ai", bar(aiR, r => r.state === "Calm" ? "#56B4E9" : "#D55E00"), { height: 240, yaxis: { ticksuffix: "%" }, showlegend: false });
  plot("ch-b-ph", bar(ph, r => PHASE_COL[r.state] || "#bbb"), { height: 260, yaxis: { ticksuffix: "%" }, showlegend: false });
  plot("ch-b-px", bar(px, r => PHASE_COL[r.state.split(" | ")[0]] || "#bbb"), { height: 330, yaxis: { ticksuffix: "%" }, showlegend: false, xaxis: { tickangle: -35 } });
};

// ================================================================== 5 ALTERNATIVES, FACTORS, SECTORS
PAGES.alts = async el => {
  const T = await J("tables_alts");
  const R = S.region;
  const ck = `corr ${R} equity`;
  const ser = T.t44.map(r => r.series);
  const b = T.t44b.filter(r => r["region regime"] === R);
  const fac = T.t45.filter(r => r.region === R);
  const sl = T.t44.find(r => r.series.startsWith("ALT sleeve"));
  const worst = fac.reduce((a, x) => (x["Turb-Calm"] < a["Turb-Calm"] ? x : a));
  const bestF = fac.reduce((a, x) => (x["Turb-Calm"] > a["Turb-Calm"] ? x : a));
  head("Alternatives, factors and sectors", "How the alternatives sleeve, equity factors and sectors behaved in each regime and phase.");
  el.innerHTML = `
  <div class="callout info"><b>Descriptive only.</b> These tables describe history; they are not tested, and no strategy uses them.</div>
  ${sec("Alternatives (monthly, USD)", `return, risk and correlation with ${REGION_SHORT[R]} equity (converted to ${REGION_SHORT[R]} currency) for each alternative.`,
    table(["Series", "Sample", "CAGR", "Vol", "Sharpe", "Max DD", "Skew", `Corr ${REGION_SHORT[R]} equity`],
      T.t44.map(r => [r.series, `${r.first} – ${r.last}`, pc(r["CAGR %"]), pc(r["vol %"]), f(r.Sharpe), pc(r["MaxDD %"]), f(r.skew), f(r[ck])]), { left: [1] }),
    `the 5% ALT sleeve had a Sharpe ratio of ${n(f(sl.Sharpe))} and a worst drawdown of ${n(pc(sl["MaxDD %"]))}, but its correlation with US equity is ${n(f(sl["corr US equity"]))}, so it diversified less than its name suggests.`)}
  ${sec(`Alternatives by ${REGION_SHORT[R]} AI regime`, `excess return a year in months the ${REGION_SHORT[R]} AI model called calm vs turbulent.`, `<div id="ch-alt" class="chart small"></div>`)}
  ${sec(`Factors and sectors by regime and phase (${REGION_SHORT[R]})`, "mean excess return (% a year) of equity factors and sectors in each AI state and human phase.",
    `<div id="ch-fac" class="chart"></div>
    ${table(["Series", "Sample", "All", "Calm", "Turbulent", "Turb − calm", ...PHASES], fac.map(r => [r.series, r.sample, f(r.all, 1), f(r.Calm, 1), f(r.Turbulent, 1), sgc(r["Turb-Calm"], 1), ...PHASES.map(p => f(r[p], 1))]), { left: [1] })}`,
    `${worst.series} has the largest turbulent-minus-calm gap (${n(pc(worst["Turb-Calm"]))} a year) and ${bestF.series} the most positive (${n(pc(bestF["Turb-Calm"]))}).`)}`;
  plot("ch-alt", ["Calm", "Turbulent"].map((s, i) => ({ type: "bar", name: s, x: ser, y: ser.map(x => (b.find(r => r.series === x && r.state === s) || {})["excess ret % ann"] ?? null),
    marker: { color: i ? "#D55E00" : "#56B4E9" } })), { barmode: "group", height: 400, legend: { y: -0.62 }, yaxis: { ticksuffix: "%" }, xaxis: { tickangle: -25 } });
  plot("ch-fac", [{ type: "bar", x: fac.map(r => r.series), y: fac.map(r => r["Turb-Calm"]), marker: { color: fac.map(r => r["Turb-Calm"] >= 0 ? "#009E73" : "#D55E00") },
    hovertemplate: "%{x}: %{y:.1f}% a year<extra>turbulent − calm</extra>" }], { height: 300, yaxis: { ticksuffix: "%", title: { text: "turbulent − calm" } }, xaxis: { tickangle: -35 }, showlegend: false });
};

// ================================================================== 6 BUILD YOUR OWN
PAGES.lab = async el => {
  const R = S.region;
  const [L, T] = await Promise.all([J("lab_" + R), J("tables_lab")]);
  const A = L.assets, M = L.grid_metrics, N = L.grid_weights.length;
  if (!L._idx) {
    L._idx = new Map(L.grid_weights.map((g, i) => [g.join(","), i]));
    L._sorted = Float64Array.from(M.Sharpe.filter(isNum)).sort();
  }
  const below = (s, eq) => { let lo = 0, hi = L._sorted.length; while (lo < hi) { const m = (lo + hi) >> 1; if (L._sorted[m] < s || (eq && L._sorted[m] === s)) lo = m + 1; else hi = m; } return lo; };
  // grid Sharpe ratios are stored at 2 decimals, so ties are shown as a range: strictly lower .. lower or equal
  const pctRange = s => { if (!isNum(s)) return "–"; const a = Math.round(100 * below(s, false) / N), b = Math.round(100 * below(s, true) / N); return a === b ? a + "%" : `${a}–${b}%`; };
  const c4 = T.t46.filter(r => r.region === R);
  const c6040 = c4.find(r => r.mix.startsWith("60/40")), perm = c4.find(r => r.mix.startsWith("Permanent"));
  const saa = T.t35.filter(r => r.region === R && r.strategy === "S0 Buy-and-hold SAA");
  const key = "lab_" + R;
  if (!S[key]) S[key] = A.map(a => Math.round(10 * (c6040["w " + a] || 0)) * 10);
  let wts = S[key];
  if (!L._idx.has(wts.join(","))) wts = S[key] = A.map(a => Math.round(10 * (c6040["w " + a] || 0)) * 10);
  head("Build your own", `Mix the ${REGION_SHORT[R]} investor's assets in 10% steps and see how that mix would have done, against every other mix on the grid.`);
  el.innerHTML = `
  <div class="callout"><b>Hindsight warning.</b> ${esc(L.hindsight_warning)} Sample ${L.sample[0]} to ${L.sample[1]}; ${n(N.toLocaleString("en-US"))} mixes.</div>
  ${grid(2, [
    box(`Your mix (${REGION_SHORT[R]})`, "weights in 10% steps; cash takes whatever is left so the mix sums to 100%.",
      `<div class="sliders" id="sliders"></div><div class="stats" id="lab-stats"></div><p class="means" id="lab-means"></p>`),
    box("Where it sits in the grid", "every grid mix by volatility and annual return (grey), your mix (navy), and reference portfolios.",
      `<div id="ch-lab" class="chart" style="min-height:380px"></div>
      <p class="note">The four SAA profile points come from the backtest (S0 buy-and-hold, annual SAA reviews, Jan 2006 onwards), so their sample differs from the grid's. The Permanent portfolio (25% each) is not on the 10% grid.</p>`,
      `60/40 beats ${n(pc(c6040["pct of grid with lower Sharpe"], 0))} of the grid on Sharpe and the Permanent portfolio ${n(pc(perm["pct of grid with lower Sharpe"], 0))}.`),
  ])}
  ${sec("Reference mixes", "standard mixes on the same sample, and the four SAA profiles from the backtest.",
    table(["Mix", "CAGR", "Vol", "Sharpe", "Max DD", "Beats % of grid (Sharpe)"], c4.map(r => [r.mix, pc(r["CAGR %"]), pc(r["Vol %"]), f(r.Sharpe), pc(r["Max DD %"]), pc(r["pct of grid with lower Sharpe"])]))
      + table(["SAA profile (S0, backtest)", "CAGR", "Vol", "Sharpe", "Max DD"], saa.map(r => [r.profile, pc(r["CAGR %"]), pc(r["Vol %"]), f(r.Sharpe), pc(r["Max DD %"])])))}`;
  const nonCash = A.filter(a => a !== "CASH");
  document.getElementById("sliders").innerHTML = A.map((a, i) => `<div class="slider-row"><span>${assetName(a, R)}</span>
    <input type="range" min="0" max="100" step="10" value="${wts[i]}" id="sl-${a}" ${a === "CASH" ? "disabled" : ""} aria-label="${assetName(a, R)} weight">
    <span class="v" id="v-${a}">${wts[i]}%</span></div>`).join("");
  const draw = () => {
    const i = L._idx.get(wts.join(","));
    const s = M.Sharpe[i], pct = pctRange(s);
    document.getElementById("lab-stats").innerHTML = [["CAGR", pc(M["CAGR %"][i])], ["Volatility", pc(M["Vol %"][i])], ["Sharpe", f(s)],
      ["Max drawdown", pc(M["Max DD %"][i])], ["CVaR 5% (month)", pc(M["CVaR 5% %"][i])], ["Beats (Sharpe)", pct + " of grid"]]
      .map(([k, v]) => `<div><div class="k">${k}</div><div class="v">${v}</div></div>`).join("");
    document.getElementById("lab-means").innerHTML = `<b>What it means:</b> this mix's Sharpe ratio is higher than ${n(pct)} of the grid (a range because grid Sharpe ratios are stored rounded, so ties are possible). Remember the grid ranks the past with hindsight; it does not pick a winner for the future.`;
    A.forEach((a, k) => { document.getElementById("v-" + a).textContent = wts[k] + "%"; document.getElementById("sl-" + a).value = wts[k]; });
    plot("ch-lab", [
      { type: "scatter", mode: "markers", x: M["Vol %"], y: M["CAGR %"], marker: { size: 3, color: "rgba(120,128,140,0.16)" }, name: "Grid mixes", hoverinfo: "skip" },
      { type: "scatter", mode: "markers+text", x: c4.map(r => r["Vol %"]), y: c4.map(r => r["CAGR %"]), text: c4.map(r => /^(60\/40|Permanent)/.test(r.mix) ? r.mix.split(" (")[0] : ""),
        customdata: c4.map(r => r.mix), textposition: "middle right", textfont: { size: 11, color: "#3a414c" }, marker: { size: 9, color: "#3a414c", symbol: "diamond" }, name: "Reference mixes", hovertemplate: "%{customdata}: CAGR %{y:.1f}%, vol %{x:.1f}%<extra></extra>" },
      { type: "scatter", mode: "markers", x: saa.map(r => r["Vol %"]), y: saa.map(r => r["CAGR %"]), customdata: saa.map(r => r.profile),
        marker: { size: 9, color: COL["S0 Buy-and-hold SAA"], symbol: "square" }, name: "SAA profiles (backtest)", hovertemplate: "SAA %{customdata}: CAGR %{y:.1f}%, vol %{x:.1f}%<extra></extra>" },
      { type: "scatter", mode: "markers", x: [M["Vol %"][i]], y: [M["CAGR %"][i]], marker: { size: 15, color: ACCENT, line: { color: "#fff", width: 2 } }, name: "Your mix", hovertemplate: "Your mix: CAGR %{y:.1f}%, vol %{x:.1f}%<extra></extra>" },
    ], { height: 380, xaxis: { type: "linear", title: { text: "volatility % a year" } }, yaxis: { type: "linear", title: { text: "CAGR %" } }, legend: { y: -0.2 } });
  };
  nonCash.forEach(a => {
    document.getElementById("sl-" + a).oninput = e => {
      const k = A.indexOf(a), ci = A.indexOf("CASH");
      const others = nonCash.reduce((s, b) => s + (b === a ? 0 : wts[A.indexOf(b)]), 0);
      const v = Math.min(+e.target.value, 100 - others);
      wts[k] = v;
      if (ci >= 0) wts[ci] = 100 - others - v;
      S[key] = wts; save(); draw();
    };
  });
  draw();
};

// ================================================================== 7 FORWARD VIEW
PAGES.forward = async el => {
  const [mc, T] = await Promise.all([J("montecarlo"), J("tables_forward")]);
  const R = S.region, P = S.profile, s = S.fanStrat;
  const fan = mc.fans[`${R} | ${P} | ${s}`];
  const full = STRATS.find(x => SHORT[x] === s);
  const row = T.t42.find(r => r.region === R && r.profile === P && r.strategy === full);
  const cal = T.t42b.find(r => r.region === R && r.profile === P && r.strategy === full);
  const x = fan[0].map((_, i) => i + 1);
  const band = (lo, hi, c, name) => [{ x, y: fan[hi], mode: "lines", line: { width: 0 }, showlegend: false, hoverinfo: "skip" },
    { x, y: fan[lo], mode: "lines", line: { width: 0 }, fill: "tonexty", fillcolor: c, name }];
  head("Forward view", `Five-year scenarios for a ${P} investor in ${REGIONS[R]}, built from each strategy's own past returns.`);
  el.innerHTML = `
  <div class="callout"><b>Scenario analysis, not a forecast.</b> The fan resamples the strategy's own past monthly returns in blocks, weighted towards months whose regime looked like today's (P_turb ${n(Math.round(row["P_turb today"] * 100) + "%")}).</div>
  <div class="controls sub-controls" style="margin-top:32px"><div><span class="ctl-label">Strategy</span><span class="seg" id="seg-fan"></span></div></div>
  ${sec(`Five-year wealth fan: ${P}, ${REGION_SHORT[R]}, ${PLAIN[s]}`, "the median path of 1 unit invested (line), the middle 50% of scenarios (dark band) and 90% of scenarios (light band).",
    `<div id="ch-fan" class="chart" style="min-height:380px"></div>`,
    `the median scenario returns ${n(pc(row["median ann. %"]))} a year; the bad (5th percentile) case ${n(pc(row["bad (5th pct) ann. %"]))} and the good (95th) ${n(pc(row["good (95th pct) ann. %"]))}. ${n(pc(row["P(loss over 5y) %"]))} of scenarios lose money over five years.`)}
  ${grid(2, [
    box("Scenario statistics", "", table(["Measure", "Value"], [["Chance of a loss over 5 years", pc(row["P(loss over 5y) %"])], ["Bad case (5th pct), % a year", pc(row["bad (5th pct) ann. %"])],
        ["Median, % a year", pc(row["median ann. %"])], ["Good case (95th pct), % a year", pc(row["good (95th pct) ann. %"])], ["Median max drawdown", pc(row["median max DD %"])],
        ["Chance the drawdown exceeds the profile limit", pc(row["P(max DD worse than tolerance) %"])]])),
    box("Calibration: did past bands hold?", "from each of " + n(cal.starts) + " past start months, a band built only from earlier data, checked against what happened next.", "",
      `actual 5-year outcomes fell inside the 5–95% band ${n(pc(cal.coverage_pct))} of the time (target 90%), below it ${n(pc(cal.below_pct))} and above it ${n(pc(cal.above_pct))}.`),
  ], "Scenario detail")}`;
  seg("seg-fan", ["S0", "S1", "S2", "S3"].map(k => [k, PLAIN[k]]), s, k => { S.fanStrat = k; save(); render(); });
  const fc = COL[full], rgba = a => `rgba(${parseInt(fc.slice(1, 3), 16)},${parseInt(fc.slice(3, 5), 16)},${parseInt(fc.slice(5, 7), 16)},${a})`;
  plot("ch-fan", band(0, 4, rgba(0.13), "5–95%").concat(band(1, 3, rgba(0.3), "25–75%"))
    .concat([{ x, y: fan[2], mode: "lines", line: { color: fc, width: 2.2 }, name: "median", hovertemplate: "month %{x}: median wealth %{y:.2f}<extra></extra>" }]),
    { height: 380, xaxis: { title: { text: "months ahead" } }, yaxis: { title: { text: "wealth (start = 1)" } } });
};

// ================================================================== 8 EVIDENCE
const HYP_LABEL = { H1: "H1 AI vs human turbulence call", H2: "H2 AI or blend vs human tilts", H3: "H3 human or AI vs buy-and-hold",
  "H3 (S0 vs benchmark)": "Buy-and-hold vs 60/40 and 60/20" };
function ciLevelsCard(T) {
  if (!T.t50b) return "";
  const c = T.t50b;
  const tot = lv => c.reduce((s, x) => s + x[`excl. zero at ${lv}`], 0);
  const h1 = c.filter(x => x.hypothesis === "H1" && x["excl. zero at 90%"] > 0);
  const h1txt = h1.map(x => `${REGION_SHORT[x.region]}'s H1 verdict ${x["excl. zero at 99%"] ? "holds at 99%" : x["excl. zero at 95%"] ? "holds at 95% but not 99%" : "holds at 90% only"}`).join("; ");
  return sec("Does the verdict hold at stricter confidence?", "how many intervals exclude zero at the pre-registered 90% level and at 95% and 99%, from the same 2,000 bootstrap draws (Sharpe and CE rows for H2 and H3, the GMM-vs-human Brier row for H1). Stricter levels can only remove verdicts, never add them.",
    table(["Hypothesis", "Region", "Rows", "Excl. zero at 90%", "95%", "99%"],
      c.map(x => [HYP_LABEL[x.hypothesis] || x.hypothesis, REGION_SHORT[x.region], x.rows, x["excl. zero at 90%"], x["excl. zero at 95%"], x["excl. zero at 99%"]]), { left: [1] }),
    `${n(tot("90%"))} intervals exclude zero at 90%, ${n(tot("95%"))} at 95% and ${n(tot("99%"))} at 99%${h1txt ? "; " + h1txt : ""}. The 90% level remains the primary test.`);
}
PAGES.evidence = async el => {
  const [T, meta] = await Promise.all([J("tables_evidence"), J("meta")]);
  const regs = Object.keys(REGIONS);
  const h1 = regs.map(r => T.t34e.find(x => x.region === r && x.comparison === "Brier GMM - Brier Human"));
  const h1v = x => x["90% CI low"] > 0 ? ["bad", "AI worse"] : x["90% CI high"] < 0 ? ["good", "AI better"] : ["neutral", "AI no better"];
  const d = (r, p, c) => T.t36.find(x => x.region === r && x.profile === p && x.comparison === c);
  const cnt = (r, c) => {
    const rows = PROFILES.map(p => d(r, p, c));
    return { pos: rows.filter(x => x["Sharpe 90% CI low"] > 0).length, neg: rows.filter(x => x["Sharpe 90% CI high"] < 0).length };
  };
  const cell = x => `${sgc(x["Sharpe diff"], 3)} <span class="note">[${sg(x["Sharpe 90% CI low"], 3)}, ${sg(x["Sharpe 90% CI high"], 3)}]</span>`;
  const words = (c, a, b) => c.neg ? `${a} worse in ${n(c.neg)} of 4 profiles` + (c.pos ? `, better in ${n(c.pos)}` : "") : c.pos ? `${a} better in ${n(c.pos)} of 4 profiles` : `${a} no different from ${b} in any profile`;
  const plac = regs.map(r => ({ r, p: T.t47.find(x => x.region === r), real: d(r, "Balanced", "S2 - S0") }));
  const dsr = T.t39.filter(x => x.profile === "Balanced" && STRATS.includes(x.strategy));
  const stale = (T.t31a.find(x => x.region === "IN" && x.state === "Neutral (stale)") || {}).months;
  const alt = T.t44.find(x => x.series.startsWith("ALT sleeve"));
  head("Does the evidence agree?", "The three pre-registered hypotheses, tested per region with 90% block-bootstrap intervals. An interval that includes zero means no clear difference.");
  el.innerHTML = `
  ${sec("H1: does the AI predict next-month turbulence better than the human phase read?", "Brier score difference (AI minus human; lower Brier is better, so a positive value means the AI forecast was worse).",
    table(["Region", "Months", "AI − human Brier", "90% CI", "Verdict"], regs.map((r, i) => [REGIONS[r], h1[i].months, sg(h1[i].diff, 3), `${sg(h1[i]["90% CI low"], 3)} to ${sg(h1[i]["90% CI high"], 3)}`,
      `<span class="tag ${h1v(h1[i])[0]}">${h1v(h1[i])[1]}</span>` + (excl0(h1[i]["90% CI low"], h1[i]["90% CI high"]) ? " (interval excludes zero)" : " (interval includes zero)")])),
    regs.map((r, i) => `${REGION_SHORT[r]}: <span class="tag ${h1v(h1[i])[0]}">${h1v(h1[i])[1]}</span> (${n(sg(h1[i].diff, 3))}, ${n(ciTxt(h1[i]["90% CI low"], h1[i]["90% CI high"]))})`).join("; ") + ".")}
  ${sec("H2: do AI tilts beat human rule tilts (same bands, data and costs)?", "Sharpe difference S2 − S1 (AI minus human) and S3 − S1 (man + machine minus human) with 90% CIs, every region and profile.",
    table(["Region", "Profile", "S2 − S1 Sharpe [90% CI]", "S3 − S1 Sharpe [90% CI]", "S2 − S1 CE bp/yr [90% CI]"],
      regs.flatMap(r => PROFILES.map(p => { const a = d(r, p, "S2 - S1"), b = d(r, p, "S3 - S1");
        return [REGION_SHORT[r], p, cell(a), cell(b), `${sgc(a["CE diff (bp/yr)"], 0)} <span class="note">[${sg(a["CE 90% CI low"], 0)}, ${sg(a["CE 90% CI high"], 0)}]</span>`]; })), { left: [1] }),
    regs.map(r => `${REGION_SHORT[r]}: ${words(cnt(r, "S2 - S1"), "AI", "human rules")}`).join("; ") + ".")}
  ${sec("H3: does either beat buy-and-hold and the benchmarks?", "Sharpe differences vs buy-and-hold (S0) and of S0 vs 60/40, with 90% CIs.",
    table(["Region", "Profile", "S1 − S0", "S2 − S0", "S0 − 60/40"], regs.flatMap(r => PROFILES.map(p => [REGION_SHORT[r], p, cell(d(r, p, "S1 - S0")), cell(d(r, p, "S2 - S0")), cell(d(r, p, "S0 - 60/40"))])), { left: [1] }),
    regs.map(r => `${REGION_SHORT[r]}: human rules ${words(cnt(r, "S1 - S0"), "", "buy-and-hold").replace(/^ /, "")}; AI ${words(cnt(r, "S2 - S0"), "", "buy-and-hold").replace(/^ /, "")}`).join(". ") + ".")}
  ${ciLevelsCard(T)}
  ${grid(1, [
    box("Placebo: what does noise look like?", "20 simulated datasets per region with unpredictable returns, run through the same pipeline; the range of S2 − S0 Sharpe differences that pure noise produces.",
      table(["Region", "Gate on, noise (% yrs)", "Gate on, real LR / GBM", "S2 − S0 noise p5–p95", "S2 − S0 real (Balanced)"], plac.map(x => [REGION_SHORT[x.r], pc(x.p["any gate on % (mean)"]), `${pc(x.p["real data LR on %"])} / ${pc(x.p["real data GBM on %"])}`, `${sg(x.p["S2-S0 p5"], 3)} to ${sg(x.p["S2-S0 p95"], 3)}`, sgc(x.real["Sharpe diff"], 3)])),
      plac.map(x => `${REGION_SHORT[x.r]} real ${n(sg(x.real["Sharpe diff"], 3))} vs noise 5th–95th ${n(sg(x.p["S2-S0 p5"], 3))} to ${n(sg(x.p["S2-S0 p95"], 3))}${x.real["Sharpe diff"] < x.p["S2-S0 p5"] ? " (below the noise range)" : ""}`).join("; ") + ". The AI return gate opened on noise in " + plac.map(x => n(pc(x.p["any gate on % (mean)"], 0))).join(" / ") + " of years."),
    box("Deflated Sharpe ratio (Balanced)", `the probability that a Sharpe ratio beats the best of ${n(dsr[0]["trials N"])} unskilled trials (every variant tried, v1 and v2).`,
      table(["Region", "Strategy", "Sharpe", "Deflated Sharpe prob."], dsr.map(x => [REGION_SHORT[x.region], SHORT[x.strategy], f(x.Sharpe), f(x["Deflated Sharpe probability"])])),
      `the luck benchmark is a Sharpe of ${n(f(dsr[0]["expected max Sharpe of N unskilled trials"]))}.`),
  ], "Luck checks")}
  ${sec("Limitations", "", `<ul class="flags" style="margin:0">
      <li><b>Holiday fix (D52).</b> A bug blanked 21-day inputs around European and Indian holidays; fixed before this freeze, and the before/after is logged.</li>
      <li><b>India macro is stale from 2025:</b> the human phase reads "Neutral (stale)" in ${n(stale)} months.</li>
      <li><b>India has no medium-tenor bond:</b> no medium-tenor Indian bond index with history before 2018 was accessible (CCIL is geo-restricted from where the study ran); India uses a long bond and T-bills.</li>
      <li><b>Chronos not rerun:</b> the v1 Chronos volatility cache was verified unchanged (D54) and not rerun for v2.</li>
      <li><b>CVSIX labelling:</b> Calamos Market Neutral Income is a relative-value fund with convertible-arbitrage heritage, not pure convertible arbitrage.</li>
      <li><b>Alternatives are not very alternative:</b> the ALT sleeve's correlation with US equity is ${n(f(alt["corr US equity"]))}.</li>
    </ul>`)}
  <section class="sec"><details class="card"><summary>Appendix: v1 global design (robustness)</summary>
    ${shows("the original single-portfolio design (nine global asset classes, volatility targeting with ML forecasts), kept frozen as a robustness check.")}
    ${table(["Profile", "Strategy", "CAGR", "Vol", "Sharpe", "Max DD", "CE (γ)"], T.v1.map(x => [x.profile, x.strategy, pc(x["CAGR %"]), pc(x["Vol %"]), f(x.Sharpe), pc(x["Max DD %"]), pc(x["CE at profile gamma %"], 2)]), { left: [1] })}</details></section>`;
};

// ================================================================== 9 METHODS
PAGES.methods = async el => {
  const meta = await J("meta");
  head("Methods and AI use", "How the data become signals, signals become weights, and weights become the results on this site.");
  el.innerHTML = `
  ${sec("Pipeline", "", `
    <div class="pipe">
      <div class="box"><b>Data</b>Monthly home-currency returns; first-release macro; daily market series. Only data dated on or before each decision date.</div><span class="arrow">→</span>
      <div class="box"><b>Signals</b>Growth and inflation scores, local volatility, trend, turbulence inputs.</div><span class="arrow">→</span>
      <div class="box"><b>Human rules (S1)</b>Lumholdt's four phases, inflation overlay, stress override, trend filter.</div>
      <div class="box"><b>AI models (S2)</b>Gaussian-mixture regimes, logistic and gradient-boosting return models, ML volatility.</div><span class="arrow">→</span>
      <div class="box"><b>Gate</b>AI tilts only when the models beat a simple twin.</div><span class="arrow">→</span>
      <div class="box"><b>Weights</b>Tilts inside the profile's bands; ex-ante risk check; S3 blends S1 and S2.</div><span class="arrow">→</span>
      <div class="box"><b>Evaluation</b>Net returns, bootstrap intervals, Deflated Sharpe, placebo, Monte Carlo.</div>
    </div>`)}
  ${grid(2, [
    box("The gate in three lines", "", `<ol class="flags" style="padding-left:18px;list-style:decimal">
        <li>Each January, each AI return model is scored on past data against a simple rule-based twin.</li>
        <li>If no model beats the twin, the AI return tilt for that year is zero (the AI stays at the strategic weights).</li>
        <li>If a model passes, its probability is shrunk towards 50% and turned into a tilt inside the same bands the human uses.</li>
      </ol>`),
    box("Look-ahead protections", "", `<ul class="flags">
        <li>Walk-forward: models refit each January on an expanding window only.</li>
        <li>Macro data enter at first release, with publication lags.</li>
        <li>Weights decided at month-end trade the next day; costs on every non-cash leg.</li>
        <li>A unit test perturbs every input after a cut-off date and checks that nothing dated before it moves.</li>
        <li>Every variant tried is counted in the Deflated Sharpe trial count.</li>
      </ul>`),
  ], "How it works")}
  <section class="sec"><h2>Generative AI disclosure</h2><div class="card">
    <ul class="flags">
      <li><b>Claude (Anthropic)</b> was used for coding assistance and review. Every design choice and result was checked by the author.</li>
      <li><b>Gemini (Google)</b> writes the display-only summary on the Today page. Its input is built only from the frozen tables, every number it writes is checked against that input, and the full prompt and validator trace are shown. No generated text enters any data, signal, weight or result.</li>
    </ul>
    <p class="note">Data on this site: ${esc(meta.built_from)}. Raw index levels and raw returns of licensed series are not published here; only portfolio values and aggregated statistics.</p></div></section>`;
};
