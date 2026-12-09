/* What the research says, and what it means for you (dashboard v4).
   Every number on screen comes from data/v4/*.json through format.js (window.F). No internal labels in the page text.
   Text is plain English; the page wording lives here, the numbers live in the data. */
"use strict";

const REG = { US: "United States", EU: "Europe", IN: "India" };
const PROFILES = ["Conservative", "Balanced", "Growth", "Aggressive"];
const PAGE_NAMES = { home: "Home", research: "Research", today: "Economy today", ai: "Inside the AI", plan: "Your plan", methods: "Methods" };
const CLOCK_WORD = { Recovery: "Recovery", Expansion: "Expansion", Peak: "Peak", Recession: "Recession" };
const VERDICT_WORD = { holds: "holds", partly: "partly holds", "not supported": "not supported", fails: "fails", insufficient: "too little data",
  pending: "to come", "context only": "context", "not built": "not built", "not tested": "not tested", descriptive: "descriptive" };
const ASSET_LABEL = { EQ: "Home equity", BD: "Government bonds", COMM: "Commodities", GOLD: "Gold", ALT: "Global alternatives (unhedged)", CASH: "Cash" };
const ROLE = { F: "Input to the AI model", G: "Guardrail", S: "Strategy", T: "Test", C: "Context" };

const D = {};
function J(name) {
  if (!D[name]) D[name] = fetch(`data/v4/${name}.json`).then(r => { if (!r.ok) throw new Error(name); return r.json(); });
  return D[name];
}
const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const S = { r: "US", p: "Balanced" };
const FMT_FIELDS = { pct: F.pct, chg: F.chg, weight: F.weight, ratio: F.ratio, diff: F.diff, count: F.count, level: F.level, share: F.share };

function readQuery(q) {
  const out = {};
  (q || "").split("&").forEach(kv => { const [k, v] = kv.split("="); if (k && v) out[k] = decodeURIComponent(v); });
  return out;
}
function setState(query) {
  if (query.r && REG[query.r]) S.r = query.r;
  if (query.p && PROFILES.includes(query.p)) S.p = query.p;
  S.fw = query.fw || "";
}
function currentPage() {
  const [page, q] = (location.hash || "#home").slice(1).split("?");
  setState(readQuery(q));
  return PAGE_NAMES[page] ? page : "home";
}
function link(page, extra) {
  const q = extra ? `?${extra}` : "";
  return `#${page}${q}`;
}
function regionTabs(page) {
  return `<div class="pills"><span class="seg">${Object.keys(REG).map(k =>
    `<a class="chip ${S.r === k ? "on" : ""}" href="${link(page, `r=${k}&p=${S.p}`)}">${REG[k]}</a>`).join("")}</span></div>`;
}
function profileTabs(page) {
  return `<div class="pills"><span class="seg">${PROFILES.map(p =>
    `<a class="chip ${S.p === p ? "on" : ""}" href="${link(page, `r=${S.r}&p=${p}`)}">${p}</a>`).join("")}</span></div>`;
}
function header(title, lead) {
  return `<section class="page-head"><h1>${esc(title)}</h1>${lead ? `<p class="lead">${esc(lead)}</p>` : ""}</section>`;
}
function plot(id, traces, layout) {
  const run = () => {
    if (!window.Plotly) return setTimeout(run, 120);
    Plotly.newPlot(id, traces, Object.assign({ margin: { l: 56, r: 16, t: 16, b: 48 }, paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "rgba(0,0,0,0)", font: { family: "Inter, system-ui, sans-serif", size: 12, color: "#2B3340" },
      legend: { orientation: "h", y: -0.2 } }, layout || {}), { displayModeBar: false, responsive: true });
  };
  run();
}
function verdictClass(v) {
  return { holds: "v-holds", partly: "v-partly", "not supported": "v-no", fails: "v-fail", insufficient: "v-few" }[v] || "v-few";
}
function clearWord(lo, hi) {
  if (lo == null || hi == null) return "not statistically clear";
  return lo > 0 || hi < 0 ? "clear at the 90% level" : "not statistically clear";
}
function tStatWord(t) {
  if (t == null) return "not statistically clear";
  const a = Math.abs(t);
  return a >= 1.96 ? "clear at the 95% level" : a >= 1.645 ? "clear at the 90% level, not at 95%" : "not statistically clear";
}
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
function monthLabel(iso) {
  const [y, m] = iso.split("-");
  return `${MONTHS[+m - 1]} ${y}`;
}
function confidenceWord(c) {
  return c == null ? "not available" : c >= 0.6 ? "high" : "low";
}
function agreementWord(v) {
  return v == null ? "not available" : v >= 0.5 ? "high" : v >= 0.2 ? "medium" : "low";
}

/* ---------------------------------------------------------------------------- nothing moves when content changes:
   render every variant once in a hidden box of the same width, keep the tallest height of each block */
let RESERVE = null, RESERVE_TIMER = 0;
function tallest(host, variants, sel) {
  const m = document.createElement(host.tagName), out = {};
  m.className = `${host.className} measure`;
  m.style.cssText = `position:absolute;visibility:hidden;left:0;top:0;min-height:0;width:${host.getBoundingClientRect().width}px`;
  host.parentNode.appendChild(m);
  variants.forEach(v => {
    m.innerHTML = v();
    decorate(m);
    (sel ? [...m.querySelectorAll(sel)] : [m]).forEach((b, k) => {
      const key = b.dataset.block || k;
      out[key] = Math.max(out[key] || 0, Math.ceil(b.getBoundingClientRect().height));
    });
  });
  m.remove();
  return out;
}
function reserve(fn) {
  RESERVE = fn;
  fn();
  if (document.fonts) document.fonts.ready.then(() => { if (RESERVE === fn) fn(); });
}
window.addEventListener("resize", () => { clearTimeout(RESERVE_TIMER); RESERVE_TIMER = setTimeout(() => { if (RESERVE) RESERVE(); }, 200); });

/* ============================================================================ HOME */
const PILL = { holds: ["p-holds", "Holds"], partly: ["p-partly", "Partly holds"], "not supported": ["p-no", "Not supported"],
  fails: ["p-fail", "Fails"], insufficient: ["p-few", "Too little data"], clear: ["p-holds", "Clear"], unclear: ["p-no", "Not clear"] };
const pill = v => `<span class="pill ${PILL[v][0]}">${PILL[v][1]}</span>`;
const VERDICT_ORDER = ["holds", "partly", "not supported", "fails", "insufficient"];
function listWords(a) { return a.length <= 1 ? (a[0] || "") : a.slice(0, -1).join(", ") + " and " + a[a.length - 1]; }
const SHORT = { US: "the United States", EU: "Europe", IN: "India" };
function findingLine(f) {
  const where = (pred) => REGIONSEQ().filter(r => pred(f.rows.find(x => x.region === r)));
  const names = rs => listWords(rs.map(r => SHORT[r]));
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  if (f.kind === "claim") {
    const hold = where(x => x.verdict === "holds"), rest = where(x => x.verdict !== "holds");
    const what = { clock_peak: ["holding more cash in this phase paid", "it did not"],
      inflation_down: ["equities did better when inflation was falling", "they did not"],
      recession_bonds: ["bonds led in recessions", "they did not"] }[f.id];
    if (hold.length && rest.length) return `In ${names(hold)}, ${what[0]}; in ${names(rest)} ${what[1]}.`;
    if (hold.length) return `In every country, ${what[0]}.`;
    return `In no country is this clear enough to rely on: ${what[0]} only in part.`;
  }
  if (f.kind === "ic") return "Treat the AI's ranking as a weak hint about which assets may do better, not as a forecast.";
  if (f.kind === "diff") return "An investor gains no clear edge from the AI-guided tilts over simply holding the base portfolio.";
  const stand = f.placebo.filter(x => x.pct >= 95).map(x => x.region);
  return stand.length ? `Only in ${names2(stand)} does the AI's skill stand out from shuffled data.` : "In no country does the AI's skill stand out clearly from shuffled data.";
  function names2(rs) { return listWords(rs.map(r => SHORT[r])); }
}
function findingRows(f) {
  const row = (region, v, main, second, extra) => `<div class="frow"><div class="fcountry">${REG[region]}</div><div class="fpill">${pill(v)}</div>
    <div class="fdetail"><div class="fmain">${main}</div>${second ? `<div class="frange">${second}</div>` : ""}${extra ? `<div class="fcheck">${extra}</div>` : ""}</div></div>`;
  if (f.kind === "claim") return f.rows.map(x => row(x.region, x.verdict, `${F.month(x.estimate)} ${f.id === "inflation_down" ? "when inflation is rising, against falling" : "vs usual"}`,
    `range ${F.range(x.lo, x.hi)}`, x.robust ? "✓ also without the 2008 and 2020 crises" : "")).join("");
  if (f.kind === "ic") return f.ic.map(x => row(x.region, Math.abs(x.t) >= 1.645 ? "clear" : "unclear", `rank skill ${F.ratio(x.ic)}`, `over ${F.count(x.months)} months`)).join("");
  if (f.kind === "diff") return f.diffs.map(x => row(x.region, x.lo > 0 || x.hi < 0 ? "clear" : "unclear", `Sharpe ${F.diff(x.diff)} vs base portfolio`, `range ${F.diff(x.lo)} to ${F.diff(x.hi)}`)).join("");
  return f.placebo.map(x => row(x.region, x.pct >= 95 ? "clear" : "unclear", `beats ${F.share(x.pct)} of shuffled runs`)).join("");
}
const HOME_TAG = { clock_peak: "Investment Clock", inflation_down: "All Weather", recession_bonds: "Investment Clock",
  ai_ranking: "Inside the AI", strategies: "AI-guided tilts", placebo: "Shuffle test" };
function stackBar(counts) {
  const tot = VERDICT_ORDER.reduce((a, k) => a + (counts[k] || 0), 0);
  return `<span class="stack" role="img" aria-label="Claims by verdict">${VERDICT_ORDER.filter(k => counts[k]).map(k =>
    `<i class="s-${k.replace(" ", "-")}" style="width:${(100 * counts[k] / tot).toFixed(2)}%" title="${PILL[k][1]}: ${F.count(counts[k])}"></i>`).join("")}</span>`;
}
async function pageHome(el) {
  const L = await J("landing");
  const engine = await J("engine");
  const charts = await J("charts");
  const I = await J("ips");
  const hl = engine.headline;
  const bal = (r, s) => hl.find(x => x.region === r && x.profile === "Balanced" && x.strategy === s);
  const foresight = REGIONSEQ().map(r => {
    const a = bal(r, "Perfect foresight (upper bound)"), b = bal(r, "Buy-and-hold");
    return a && b ? a["CE at profile gamma %"] - b["CE at profile gamma %"] : null;
  }).filter(x => x != null);
  const hi = Math.max(...foresight);
  const nClaims = Object.values(L.counts_total).reduce((a, b) => a + b, 0);
  const nHold = L.counts_total.holds;
  const fwCards = L.frameworks.map(fw => {
    const rows = REGIONSEQ().map(r => {
      const c = fw.counts[r], n = VERDICT_ORDER.reduce((a, k) => a + (c[k] || 0), 0);
      return `<div class="fwrow"><span class="cn">${REG[r]}</span>${stackBar(c)}<span class="muted">${F.count((c.holds || 0) + (c.partly || 0))} of ${F.count(n)} claims hold or partly hold</span></div>`;
    }).join("");
    return `<article class="card fw"><h3>${esc(fw.name)} <span class="brand-note">(${esc(fw.brand)})</span></h3><p class="idea">${esc(fw.idea)}</p>${rows}
      <a class="linkbtn" href="#research?fw=${fw.id}">See the evidence →</a></article>`;
  }).join("");
  const legend = VERDICT_ORDER.map(k => `<span class="lg"><i class="s-${k.replace(" ", "-")}"></i>${PILL[k][1]}</span>`).join("");
  const findings = L.findings.map(f => `<article class="card finding"><p class="tag">${esc(HOME_TAG[f.id])}</p><h3>${esc(f.title)}</h3>
      <div class="frows">${findingRows(f)}</div><p class="line">${esc(findingLine(f))}</p></article>`).join("");
  const B = I.profiles.Balanced;
  const sc = charts.scatter;
  const SERIES = [["Buy-and-hold", "Your base portfolio", "#1F3A5F"], ["Benchmark Permanent", "Permanent Portfolio (Browne)", "#9a6700"],
    ["All Weather (Bridgewater-style)", "All Weather (Bridgewater-style)", "#1a7f37"], ["Clock rules", "Cycle-based tilt", "#8250df"],
    ["AI ranking, with safety gate", "AI-guided tilt (record-checked)", "#cf222e"], ["Output-gap cycle rules (frozen v2 S1)", "Output-gap cycle rules", "#57606a"]];
  const SYM = { US: "circle", EU: "square", IN: "diamond" };
  setTimeout(() => plot("scatter-plot", SERIES.map(([key, name, col]) => {
    const pts = sc.filter(x => x.strategy === key);
    return { type: "scatter", mode: "markers", name, x: pts.map(x => x["Max DD %"]), y: pts.map(x => x["CE at profile gamma %"]),
      marker: { color: col, size: 12, symbol: pts.map(x => SYM[x.region]), line: { color: "#fff", width: 1 } },
      text: pts.map(x => REG[x.region]), hovertemplate: "%{text}: worst loss %{x:.1f}%, return %{y:.1f}%<extra>" + name + "</extra>" };
  }), { xaxis: { title: "Worst fall from the peak (%): further right is a smaller loss" }, yaxis: { title: "Risk-adjusted return (% a year)" },
    legend: { orientation: "h", y: -0.28 }, margin: { l: 56, r: 16, t: 16, b: 96 } }), 0);
  el.innerHTML = `
    <section class="hero compact">
      <div class="hero-grid"><div>
      <p class="eyebrow">2006–2026 · United States, Europe and India</p>
      <h1>What 20 years of data says</h1>
      <p class="lead">Most claims about the classic allocation frameworks hold only in part, and an AI model adds little so far. The strongest result is protection in falling markets, not extra return.</p></div>
      <div class="chips-row"><span class="stat"><b>${F.count(nClaims)}</b> claims tested</span><span class="stat"><b>${F.count(nHold)}</b> hold</span>
        <span class="stat">Perfect foresight adds at most <b>${F.pct(hi)}</b> a year</span></div></div>
      <div class="actions"><a class="btn" href="#plan">Build your plan</a><a class="btn alt" href="#research">Explore the research</a></div>
    </section>
    <section class="sec tight"><h2>Three frameworks, and how they fared</h2><div class="g3 fwgrid">${fwCards}</div>
      <p class="legend">${legend}</p>
      <p class="note">Each bar counts the claims tested for that framework in that country. Each verdict is a 90% interval over 20 years of monthly returns, and "too little data" means fewer than ${F.count(36)} months or ${F.count(3)} separate spells.</p></section>
    <section class="sec"><h2>Six findings</h2><div class="g2 findgrid">${findings}</div>
      <div class="card howto"><p><b>How to read these numbers.</b></p>
        <p><b>Monthly difference</b>: how much more (or less) the asset earned per month in that phase than it usually does. <b>90% range</b>: if history were replayed many times, 9 times out of 10 the true difference would fall in this range. If the whole range is above zero (or below, for a "less" claim), the effect is clear; if it crosses zero, it could be luck.</p>
        <p class="note">For the three AI rows, "Clear" means the 90% range excludes zero (or, for the ranking, the test value is at least ${F.ratio(1.645)}); "Not clear" means it could be luck.</p></div></section>
    <section class="sec"><h2>Risk and return, Balanced profile</h2><div class="card"><p class="chart-fact">Each dot is one strategy in one country for a Balanced investor, January 2006 to November 2026. Up is better (more risk-adjusted return); right is better (smaller worst loss).</p>
      <div id="scatter-plot" class="plot" style="height:460px"></div>
      <p class="note">Circle: United States. Square: Europe. Diamond: India. Risk-adjusted return is the certainty-equivalent return: the steady return an investor would accept instead of the risky mix, after a penalty for variance.</p>
      </div>
      <div class="card" style="margin-top:20px"><div class="pills"><span class="seg">${REGIONSEQ().map(r => `<button class="chip ${S.r === r ? "on" : ""}" data-hr="${r}">${REG[r]}</button>`).join("")}</span></div>
        <div id="strat"></div><p class="note">Balanced investor, January 2006 to November 2026, after costs. Sharpe: return above cash per unit of risk. Worst loss: the largest fall from a peak. Certainty-equivalent: a year, after a penalty for risk.</p></div></section>
    <section class="sec"><h2>Three things every investor should know</h2><div class="g3 know">
      <article class="card"><h3>Even knowing next month's phase adds little</h3>
        <p>For a Balanced investor, perfect foresight of the phase would have added at most ${F.pct(hi)} a year of certainty-equivalent return. Nobody can buy that.</p></article>
      <article class="card"><h3>The Permanent Portfolio did best per unit of risk, helped by gold</h3>
        <p>In the United States its Sharpe ratio was ${F.ratio(bal("US", "Benchmark Permanent")["Sharpe"])} against ${F.ratio(bal("US", "Buy-and-hold")["Sharpe"])} for your base portfolio. Gold is ${F.share(25)} of it, so the result leans on gold.</p></article>
      <article class="card"><h3>Output-gap rules protect rather than earn</h3>
        <p>In the United States the worst fall was ${F.pct(bal("US", "Output-gap cycle rules (frozen v2 S1)")["Max DD %"])} against ${F.pct(bal("US", "Buy-and-hold")["Max DD %"])}, with yearly growth of ${F.pct(bal("US", "Output-gap cycle rules (frozen v2 S1)")["CAGR %"])} against ${F.pct(bal("US", "Buy-and-hold")["CAGR %"])} for the base portfolio.</p></article>
      </div><p class="limits-link"><a href="#methods">Limits →</a></p></section>`;
  const table = r => `<table class="strat"><thead><tr><th class="l">Strategy</th><th class="l">What it is</th><th>Sharpe</th><th>Worst loss</th><th>Certainty-equivalent</th></tr></thead><tbody>${SERIES.map(([key, name]) => {
    const x = bal(r, key), g = GLOSS.find(q => q.match.includes(name));
    return x ? `<tr><td class="l sname">${name}</td><td class="l what">${esc(g ? g.what : "")}</td><td data-h="Sharpe">${F.ratio(x["Sharpe"])}</td><td data-h="Worst loss">${F.pct(x["Max DD %"])}</td><td data-h="Certainty-equivalent">${F.pct(x["CE at profile gamma %"])}</td></tr>` : "";
  }).join("")}</tbody></table>`;
  const show = r => {
    el.querySelector("#strat").innerHTML = table(r);
    el.querySelectorAll("[data-hr]").forEach(b => b.classList.toggle("on", b.dataset.hr === r));
    decorate(el.querySelector("#strat"));
  };
  el.querySelectorAll("[data-hr]").forEach(b => b.onclick = () => show(b.dataset.hr));
  el.querySelector("#strat").innerHTML = table(S.r);
}
function REGIONSEQ() { return ["US", "EU", "IN"]; }

/* ============================================================================ RESEARCH */
const ROLE_LABEL = { F: "Feeds the AI model", G: "Safety rule", S: "Strategy or benchmark", T: "Tested on our data", C: "Background reading" };
const REGION_TEST = { US: /\bUS\b/i, Europe: /europe|euro/i, India: /india/i, global: /global|developed|g7/i };
const REGION_LABEL = { US: "United States", Europe: "Europe", India: "India", global: "Global" };
const ASSET_TEST = { Stocks: /stock|equit/i, Bonds: /bond|rates/i, Commodities: /commodit/i, Gold: /gold/i, "Multi-asset": /multi|all assets|asset classes|alternatives/i };
let FILTER = { role: "", region: "", asset: "", phase: "" };
const REGION_CODE = { US: "US", Europe: "EU", India: "IN" };
const NO_RESULT = ["not tested", "not built", "context only", "pending"];
// a study counts for a country if its authors studied it or we have a result of our own there
const inCountry = (c, k) => REGION_TEST[k].test(c.markets || "") || (!!REGION_CODE[k] && c.tests.some(t => t.regions.some(r => r.region === REGION_CODE[k] && !NO_RESULT.includes(r.verdict))));
const matchCard = (c, f) => (!f.phase || c.phases.includes(f.phase) || c.related.includes(f.phase)) && (!f.role || c.use.includes(f.role)) && (!f.region || inCountry(c, f.region)) &&
  (!f.asset || ASSET_TEST[f.asset].test(c.asset_classes || ""));
async function pageResearch(el) {
  const R = await J("research");
  const H = await J("charts");
  const FWL = (await J("landing")).frameworks;
  const fwSel = FWL.find(f => f.id === S.fw);
  const base = R.cards.filter(c => !fwSel || fwSel.cards.includes(c.id));
  const cards = base.filter(c => matchCard(c, FILTER));
  if (FILTER.phase) cards.sort((a, b) => b.phases.includes(FILTER.phase) - a.phases.includes(FILTER.phase));   // tested claims first
  const assetOff = FILTER.region && !base.some(c => matchCard(c, { role: "", region: FILTER.region, asset: "", phase: "" }) && Object.values(ASSET_TEST).some(t => t.test(c.asset_classes || "")));
  const chips = (key, items, labels) => `<span class="seg">${items.map(v => {
    const would = base.some(c => matchCard(c, Object.assign({}, FILTER, { [key]: v })));
    const off = (key === "asset" && assetOff) || (!would && FILTER[key] !== v);
    return `<button class="${FILTER[key] === v ? "on" : ""}" data-f="${key}" data-v="${esc(v)}" ${off ? `disabled title="No studies for this combination"` : ""}>${esc(labels ? labels[v] || v : v)}</button>`;
  }).join("")}</span>`;
  if (!cards.some(c => c.id === STUDY_SEL)) STUDY_SEL = cards.length ? cards[0].id : "";
  const steps = ["What it claims", "Where and when they tested it", "How we re-tested it", "Verdict in each country", "How our model uses it"];
  const rules = [["holds", "the whole 90% range is on the claimed side"], ["partly", "right direction, but the range crosses zero"], ["not supported", "wrong direction, but it could be luck"],
    ["fails", "clearly the opposite"], ["insufficient", `under ${F.count(36)} months or fewer than ${F.count(3)} separate episodes`]];
  el.innerHTML = header("Research", "Each study, what we tested, and the verdict in each country. Pick a study on the left to read it.") +
    (fwSel ? `<p class="capnote" style="background:var(--tint);color:var(--ink)">Showing the studies for ${esc(fwSel.name)}. <a href="#research">Show all studies</a></p>` : "") +
    `<div class="card howstudy"><p><b>How to read a study</b></p><ol class="steps">${steps.map(t => `<li>${t}</li>`).join("")}</ol>
       <p class="rules">${rules.map(([k, t]) => `<span>${pill(k)} ${t}</span>`).join("")}</p></div>
     <div class="panes">
       <div class="pane-l">
         <div class="filters">
           <p><b>Country</b></p>${chips("region", Object.keys(REGION_LABEL), REGION_LABEL)}
           <p><b>Asset class</b></p>${chips("asset", Object.keys(ASSET_TEST), null)}
           <p><b>How the study is used</b></p>${chips("role", ["F", "G", "S", "T", "C"], ROLE_LABEL)}
           <p><b>Phase</b></p>${phasePicker(base)}
         </div>
         <h2 class="count">Studies (${F.count(cards.length)})</h2>
         <div class="slist">${cards.map(c => `<button type="button" class="srow ${c.id === STUDY_SEL ? "on" : ""}" data-s="${esc(c.id)}"><b>${esc(c.authors.split(",")[0])} ${c.year || ""}</b><span>${esc(c.title)}</span>${phaseTag(c)}</button>`).join("")}</div>
       </div>
       <div class="pane-r" id="study"></div>
     </div>
     <section class="sec evidence"><h2>Evidence by phase</h2>
       <p class="heat-sub">How each asset did in the month after each phase was identified (return above cash, % a month, versus the asset's usual average).</p>
       ${stripHTML(H.heat, R.cards)}
       <p class="sub">Green: the 90% range is above zero. Red: below zero. Grey: not statistically clear. Hover any cell for the detail.</p>
       ${heatHTML(H.heat)}</section>
     <section class="sec"><h2>Timeline</h2><div class="card timeline">${timelineHTML(cards)}</div></section>`;
  const showStudy = () => {
    const box = el.querySelector("#study"), c = cards.find(x => x.id === STUDY_SEL);
    box.innerHTML = c ? cardHTML(c) : `<p class="note">No study matches these filters.</p>`;
    box.scrollTop = 0;
    el.querySelectorAll("[data-s]").forEach(b => b.classList.toggle("on", b.dataset.s === STUDY_SEL));
    decorate(box);
  };
  showStudy();
  el.querySelectorAll("[data-s]").forEach(b => b.onclick = () => {
    STUDY_SEL = b.dataset.s; showStudy();
    if (window.innerWidth <= 900) el.querySelector("#study").scrollIntoView({ behavior: "smooth" });
  });
  el.querySelectorAll("[data-f]").forEach(b => b.onclick = () => {
    const key = b.dataset.f, v = b.dataset.v, y = window.scrollY;
    FILTER[key] = FILTER[key] === v ? "" : v;
    pageResearch(el).then(() => { decorate(el); window.scrollTo(0, y); });
  });
}
let STUDY_SEL = "";
const PHASE_GRID = ["Recovery", "Expansion", "Recession", "Peak"];   // top-left, top-right, bottom-left, bottom-right
const PHASE_HEAT = { Recovery: "Recovery", Expansion: "Overheat", Peak: "Stagflation", Recession: "Reflation" };
const GRID_ASSETS = [["EQ", "Home equity"], ["BOND", "Government bonds"], ["COMM", "Commodities"], ["GOLD", "Gold"], ["ALT", "Global alternatives (unhedged)"], ["CASHRISK", "Cash versus risky assets"]];
const heatCell = (cells, r, phase, a) => cells.find(c => c.region === r && c.phase === PHASE_HEAT[phase] && c.asset === (a === "BOND" ? (r === "IN" ? "BD_L" : "BD_M") : a));
function phasePicker(base) {
  const quad = p => {
    const off = FILTER.phase !== p && !base.some(c => matchCard(c, Object.assign({}, FILTER, { phase: p })));
    return `<button type="button" class="quad q-${p} ${FILTER.phase === p ? "on" : ""}" data-f="phase" data-v="${p}" aria-pressed="${FILTER.phase === p}" ${off ? `disabled title="No studies for this combination"` : ""}>${p}</button>`;
  };
  const [a, b, c, d] = PHASE_GRID.map(quad);
  return `<div class="quadgrid"><span></span><span class="ax">Inflation ↓</span><span class="ax">Inflation ↑</span>
    <span class="ax">Growth ↑</span>${a}${b}<span class="ax">Growth ↓</span>${c}${d}</div>`;
}
function stripHTML(cells, cards) {
  const p = FILTER.phase;
  if (!p) return `<p class="strip-empty">Pick a phase on the left to see which asset did best there.</p>`;
  const tests = cards.flatMap(c => c.tests).filter(t => t.phase === p);
  return `<div class="g3 strip">${REGIONSEQ().map(r => {
    const best = GRID_ASSETS.map(([a, label]) => ({ a, label, c: heatCell(cells, r, p, a) })).filter(x => x.c && x.c.diff != null)
      .reduce((m, x) => (!m || x.c.diff > m.c.diff ? x : m), null);
    if (!best) return `<article class="card"><h3>${REG[r]}</h3><p class="note">No result.</p></article>`;
    const v = tests.filter(t => t.asset === best.a).flatMap(t => t.regions).find(x => x.region === r && PILL[x.verdict]);
    return `<article class="card"><h3>${REG[r]}</h3><p class="best">${best.label}</p><p class="num">${F.month(best.c.diff)} vs usual</p>
      <p class="rng">range ${F.range(best.c.lo90, best.c.hi90)}</p><p class="vd">${v ? pill(v.verdict) : `<span class="muted">No framework claim for this asset</span>`}</p></article>`;
  }).join("")}</div>`;
}
function timelineHTML(cards) {
  const x0 = 1920, x1 = 2026, pct = y => ((Math.min(Math.max(y, x0), x1) - x0) / (x1 - x0)) * 100;
  const rows = cards.map(c => {
    const years = ((c.sample_period || "").match(/\b(1[89]\d{2}|20\d{2})\b/g) || []).map(Number);
    const start = years.length ? years[0] : null, end = years.length > 1 ? years[years.length - 1] : (start ? x1 : null);
    const early = start != null && start < x0;
    const bar = start != null ? `<span class="bar-s" style="left:${pct(start).toFixed(2)}%;width:${Math.max(pct(end) - pct(start), 0.8).toFixed(2)}%"></span>${early ? `<span class="from">from ${start}</span>` : ""}` : "";
    const dot = c.year ? `<span class="dot-y" style="left:${pct(c.year).toFixed(2)}%" title="${esc(c.title)}"></span>` : "";
    return `<div class="tl-row"><span class="tl-name">${esc(c.authors.split(",")[0])} ${c.year || ""}</span><div class="tl-track">${bar}${dot}</div></div>`;
  }).join("");
  const ticks = [1920, 1950, 1980, 2000, 2026].map(y => `<span style="left:${pct(y).toFixed(2)}%">${y}</span>`).join("");
  return `${rows}<div class="tl-axis">${ticks}</div><p class="note">Dot: publication year. Bar: the sample period the study used. The axis runs from 1920; a study that starts earlier is drawn from the left edge and labelled with its start year.</p>`;
}
const USE_LINE = { F: "Its measure is one of the inputs to the AI model.", G: "It sets a safety rule that limits what the strategies may do.",
  S: "It is run as a strategy or used as a benchmark.", T: "Its claim is tested on our data.", C: "Background reading: it does not change any portfolio." };
function phaseTag(c) {
  const p = FILTER.phase;
  if (!p) return "";
  const tested = c.phases.includes(p);
  return `<em class="ptag ${tested ? "tested" : ""}">${tested ? "Claim tested for this phase" : "Related to this phase"}</em>`;
}
function cardHTML(c) {
  const verdict = v => (PILL[v] ? pill(v) : `<span class="${verdictClass(v)}">${VERDICT_WORD[v] || v}</span>`);
  const tests = c.tests.map(t => `<div class="test">${t.claim ? `<p class="tname">${esc(t.claim)}</p>` : ""}
      <ul class="verdicts">${t.regions.map(r => `<li><b>${REG[r.region] || r.region}</b> ${verdict(r.verdict)}${r.estimate != null ? ` <span>${F.diff(r.estimate)} (90% range ${F.diff(r.lo90)} to ${F.diff(r.hi90)})</span>` : ""}${r.note ? ` <span class="note">${esc(r.note)}</span>` : ""}</li>`).join("")}</ul></div>`).join("");
  const step = (n, title, body) => `<h4><i>${n}</i>${title}</h4>${body}`;
  return `<article class="card study"><h3>${esc(c.authors)} ${c.year || ""}</h3><p class="sub">${esc(c.title)}</p>${phaseTag(c)}
    ${step("①", "What it claims", `<p>${esc(c.claim)}</p>`)}
    ${step("②", "Where and when they tested it", `<p>${esc(c.markets || "Not stated")}${c.asset_classes ? `; ${esc(c.asset_classes.toLowerCase())}` : ""}. ${c.sample_period ? `Data: ${esc(c.sample_period)}.` : "Sample period not stated."}</p>`)}
    ${step("③", "How we re-tested it", `<p>${esc(c.our_test)}</p>`)}
    ${step("④", "Verdict in each country", tests || `<p class="note">No separate test of our own.</p>`)}
    ${step("⑤", "How our model uses it", `<ul class="plain">${c.use.map(u => `<li><b>${ROLE_LABEL[u]}.</b> ${USE_LINE[u]}</li>`).join("")}</ul>`)}
    <p class="note">Source status: ${esc(c.citation_status)}</p></article>`;
}
function heatHTML(cells) {
  const mark = p => (!FILTER.phase ? "" : FILTER.phase === p ? "ph-on" : "ph-off");
  const phases = ["Recovery", "Expansion", "Peak", "Recession"];
  return Object.keys(REG).map(r => {
    const rows = GRID_ASSETS.map(([a, label]) => {
      const tds = phases.map(shown => {
        const cell = heatCell(cells, r, shown, a);
        if (!cell) return `<td class="na ${mark(shown)}">n/a</td>`;
        const col = cell.lo90 > 0 ? "h-pos" : cell.hi90 < 0 ? "h-neg" : "h-grey";
        const dir = cell.diff >= 0 ? "more" : "less", ab = F.mo(Math.abs(cell.diff));
        const tip = `In ${shown} months in ${REG[r]}, ${label.toLowerCase()} earned ${ab} a month ${dir} than usual (90% range ${F.range(cell.lo90, cell.hi90)}; ${F.count(cell.n)} months in ${F.count(cell.spells)} separate spells). Colour: green means the range is above zero, red below zero, grey not clear.`;
        return `<td class="${col} ${mark(shown)}" title="${esc(tip)}">${F.diff(cell.diff)}</td>`;
      }).join("");
      return `<tr><th class="l">${label}</th>${tds}</tr>`;
    }).join("");
    return `<h3 class="heat-h">${REG[r]}</h3><div class="scroll"><table class="heat"><thead><tr><th class="l">Asset</th>${phases.map(p => `<th class="${mark(p)}">${p}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table></div>`;
  }).join("");
}

/* ============================================================================ TODAY */
const PH = [["Recovery", "pR", "#2f6b9a"], ["Expansion", "pE", "#1a7f37"], ["Peak", "pP", "#d4a017"], ["Recession", "pC", "#cf222e"]];
const LABEL_PUBLIC = { Recovery: "Recovery", Overheat: "Expansion", Stagflation: "Peak", Reflation: "Recession", Neutral: "Neutral (stale data)" };
const LABEL_CLOCK = { Recovery: "Recovery", Overheat: "Overheat", Stagflation: "Stagflation", Reflation: "Reflation" };
let TODAY_IDX = null;
function longDate(iso, grain) {
  const [y, m, d] = iso.split("-");
  return grain === "month" ? `${MONTHS[+m - 1]} ${y}` : `${+d} ${MONTHS[+m - 1]} ${y}`;
}
function sparkSVG(vals) {
  if (!vals || vals.length < 3) return "";
  const lo = Math.min(...vals), hi = Math.max(...vals), w = 100, h = 28, rng = hi - lo || 1;
  const pts = vals.map((v, i) => `${(i * w / (vals.length - 1)).toFixed(1)},${(h - 3 - (v - lo) / rng * (h - 6)).toFixed(1)}`).join(" ");
  return `<svg class="spark" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" aria-hidden="true"><polyline points="${pts}" fill="none" stroke="#2F6B9A" stroke-width="1.6" vector-effect="non-scaling-stroke"/></svg>`;
}
const arrow = x => (x == null ? "" : x > 0 ? "▲" : x < 0 ? "▼" : "▬");
function chgHTML(label, x, fmt) {
  return x == null ? "" : `<span class="chg"><span class="muted">${label}</span> ${arrow(x)} ${fmt(x)}</span>`;
}
function infoHTML(text, src) {
  return `<button class="info" type="button" aria-label="About this reading" aria-expanded="false">ⓘ</button><div class="pop" hidden><p>${esc(text)}</p>${src ? `<p class="note">Source: ${esc(src)}</p>` : ""}</div>`;
}
function wireInfo(root) {
  root.querySelectorAll(".info").forEach(b => b.onclick = () => {
    const pop = b.nextElementSibling, open = pop.hidden;
    root.querySelectorAll(".pop").forEach(x => { x.hidden = true; });
    root.querySelectorAll(".info").forEach(x => x.setAttribute("aria-expanded", "false"));
    pop.hidden = !open; b.setAttribute("aria-expanded", String(open));
  });
}
// key, name, how a reading is shown, how a change is shown, explanation, source study. The page shows the first eight with data.
const IND_TILES = [
  ["policy", "Policy rate", x => F.rate(x), d => F.ppc(d), "The rate the central bank sets for overnight borrowing. Rising rates tighten conditions for shares and bonds; falling rates ease them.", "Taylor (1993)"],
  ["cpi", "Inflation, year on year", x => F.pct(x), d => F.ppc(d), "How much consumer prices are up on a year earlier. Rising inflation is one half of what the Investment Clock uses to name the phase.", "Greetham and Hartnell (2004)"],
  ["core", "Core inflation", x => F.pct(x), d => F.ppc(d), "Inflation without the most volatile items, so it is the steadier guide to the underlying trend. Central banks watch it closely.", "Greetham and Hartnell (2004)"],
  ["gap", "Output gap", x => F.pct(x), d => F.ppc(d), "How far the economy runs above (positive) or below (negative) its normal capacity, measured with data known at the time. A positive gap tends to come with rising price pressure.", "Hamilton (2018)"],
  ["cli", "Leading indicator", x => F.level(x), d => F.diff(d), "An index built from surveys and financial data that tends to turn before growth does. Above 100 means growth above trend; below 100 means below.", "OECD composite leading indicator"],
  ["taylor", "Taylor-rule gap", x => F.ppu(x), d => F.ppc(d), "The policy rate minus the rate a simple rule based on inflation and the output gap would suggest. A negative number means policy is looser than the rule says.", "Taylor (1993)"],
  ["stock_bond_corr", "Stock-bond link", x => F.ratio(x), d => F.diff(d), "How closely shares and government bonds have moved together over three years (a correlation). A low or negative value means bonds still cushion falls in shares.", "Ilmanen (2003)"],
  ["p_turb", "Turbulence chance", x => F.weight(x), d => F.ppc(d * 100), "The chance that next month is turbulent, from a model fitted to each country's own market data. It is a probability, not a forecast of what will happen.", "the turbulence model on this site"],
  ["slope_3m", "Curve, 10y minus 3m", x => F.ppu(x), d => F.ppc(d), "The gap between the ten-year yield and the three-month rate. It is the version of the yield curve most often linked to later recessions.", "Harvey (1989)"],
  ["slope_2y", "Curve, 10y minus 2y", x => F.ppu(x), d => F.ppc(d), "The gap between the ten-year and two-year yields. A flat or inverted curve has often come before slowdowns.", "Harvey (1989)"],
  ["y10", "10-year yield", x => F.rate(x), d => F.ppc(d), "What the government pays to borrow for ten years. It reflects expected growth, inflation and the extra return investors want for holding long bonds.", "Harvey (1989)"],
  ["vix", "VIX (fear gauge)", x => F.level(x), d => F.diff(d), "The market's expected swing in US shares over the next month, from option prices. Readings above about 25 usually mean stressed markets.", "the VIX test on this site"],
];
const TILES_PER_ROW = 8;
function refDate(x) {
  if (!x) return "";
  const p = x.split("-");
  if (p.length === 3) return longDate(x, "day");
  return p[1][0] === "Q" ? `${p[1]} ${p[0]}` : monthLabel(x);
}
function tileHTML(name, info, src, value, changes, spark, asOf, note) {
  return `<div class="itile"><div class="ihead"><span class="iname nogl">${esc(name)}</span>${infoHTML(info, src)}</div>
    <div class="ival">${value}</div>${note ? `<span class="chg muted">${esc(note)}</span>` : ""}<div class="chgs">${changes}</div>${sparkSVG(spark)}
    <p class="asof">As of ${asOf}</p></div>`;
}
function indTiles(H, idx) {
  const ser = H.series;
  return IND_TILES.filter(t => ser[t[0]] && ser[t[0]][idx] != null).slice(0, TILES_PER_ROW).map(([k, name, fmt, cfmt, info, src]) => {
    const v = ser[k][idx], prev = idx > 0 ? ser[k][idx - 1] : null;
    const spark = ser[k].slice(Math.max(0, idx - 11), idx + 1).filter(x => x != null);
    return tileHTML(name, info, src, fmt(v), chgHTML("1 month", prev == null ? null : v - prev, cfmt), spark, refDate(H.ref[k] && H.ref[k][idx]));
  }).join("");
}
function mktValue(t, x) {
  return t.kind === "rate" ? (t.unit === "pp" ? F.ppu(x) : F.rate(x)) : t.kind === "ratio" || t.kind === "level" && t.change_kind === "pp" ? F.level(x)
    : t.kind === "fx" ? F.fx(x, x > 20 ? 2 : 4) : F.price(x);
}
function marketTiles(tiles, idx, last) {
  const cf = t => (t.change_kind === "pct" ? F.chg : F.ppc);
  return tiles.map(t => {
    const now = idx === last ? t.now : null;
    const changes = (a, b) => chgHTML("1 month", a, cf(t)) + chgHTML("12 months", b, cf(t));
    if (now) return tileHTML(t.name, t.info, t.source, mktValue(t, now.value), changes(now.c1, now.c12), t.index ? t.v.slice(idx - 11, idx + 1).filter(x => x != null) : [], refDate(now.as_of));
    const v = t.v[idx];
    if (v == null) return "";
    const spark = t.v.slice(Math.max(0, idx - 11), idx + 1).filter(x => x != null);
    if (t.index) return tileHTML(t.name, t.info, t.source, F.chg(v), "", spark, refDate(t.d[idx]), "change over 12 months");
    return tileHTML(t.name, t.info, t.source, mktValue(t, v), changes(t.c1[idx], t.c12[idx]), spark, refDate(t.d[idx]));
  }).filter(Boolean).slice(0, TILES_PER_ROW).join("");
}
/* month slider and drop-down, kept in step; shared by Economy today and Inside the AI */
function monthPicker(months, idx) {
  return `<div class="card slider"><div class="mrow"><label>Month <select id="msel">${months.map((m, i) => `<option value="${i}" ${i === idx ? "selected" : ""}>${monthLabel(m)}</option>`).join("")}</select></label>
    <span class="muted" id="mdate"></span></div><input id="mslider" type="range" min="0" max="${months.length - 1}" step="1" value="${idx}" aria-label="Month"></div>`;
}
function wirePicker(el, onChange) {
  const slider = el.querySelector("#mslider"), sel = el.querySelector("#msel");
  slider.oninput = () => { sel.value = slider.value; onChange(+slider.value); };
  sel.onchange = () => { slider.value = sel.value; onChange(+sel.value); };
}
let BRIEF = null;
function loadBrief() {
  if (!BRIEF) BRIEF = J("brief").catch(() => ({ status: "missing" }));
  return BRIEF;
}
function briefHTML(B, region, extra) {
  const R = B && B.status === "ok" && B.regions && B.regions[region];
  if (!R || !R.show) return "";
  const cite = ids => (ids || []).map(i => `<a href="${esc(R.sources[i].url)}" target="_blank" rel="noopener">${esc(R.sources[i].title)}</a>`).join(", ");
  const items = (title, rows) => rows.length ? `<p class="bh">${title}</p><ul class="plain">${rows.map(x => `<li>${esc(x.text)} <span class="src">${cite(x.sources)}</span></li>`).join("")}</ul>` : "";
  return `<section class="sec tight brief nogl"><div class="card"><h3>AI market brief: ${REG[region]}</h3>
    <p class="capnote">AI-generated market brief (Gemini with web search), ${longDate(B.date, "day")}. Not part of the tested results.</p>
    <p>${R.show.summary.map(x => esc(x.text)).join(" ")}</p>
    ${items("What our model may be missing", R.show.missing)}${items("Where professional outlooks differ from our tilts", R.show.differ)}
    ${extra ? `<p><b>${esc(extra)}</b></p>` : ""}
    <details class="trace"><summary>Show trace</summary><p>Model: ${esc(B.model)}. Search queries: ${esc((R.queries || []).join("; "))}.</p>
      <p>Checks: ${esc(R.check_summary)}</p><p><b>Prompt sent</b></p><pre>${esc(R.prompt)}</pre><p><b>Model answer, before the checks</b></p><pre>${esc(R.response)}</pre></details></div></section>`;
}
async function pageToday(el) {
  const H = await J("today_history");
  const MK = await J("market");
  const BR = await loadBrief();
  const n = H.months.length;
  if (TODAY_IDX == null || TODAY_IDX >= n) TODAY_IDX = n - 1;
  const mk = MK.tiles.filter(t => t.region === S.r);
  const R = H.regions[S.r], ser = R.series;
  el.innerHTML = header("Economy today", "Pick any month from January 2006 to November 2026. Each reading uses only data known at that month's decision date.") +
    regionTabs("today") + monthPicker(H.months, TODAY_IDX) +
    `<section class="sec tight"><h2>Indicators</h2><div class="itiles row8" id="ind"></div></section>
     <section class="sec tight"><h2>Market snapshot</h2><p class="sub">Market prices at the chosen month's decision date. Price-to-earnings figures exist only as a current reading, so they appear in the latest month alone. Display only: nothing here feeds a model or a result.</p><div class="itiles row8" id="mkt"></div></section>
     <section class="sec tight econ"><div class="card" id="phase"></div>
       <div class="card"><h3>How the economy is moving</h3><p class="note">The big dot is the chosen month; the faded ones are the months before. Right means growth is picking up, up means inflation is picking up.</p><div id="quad-plot" class="plot"></div></div></section>
     <section class="sec tight"><div class="card"><h3>Turbulence: chance of a turbulent month next</h3><div id="turb-plot" class="plot" style="height:260px"></div><p class="note" id="turb-note"></p></div></section>
     <section class="sec tight"><div class="card"><h3>Phase probabilities over time</h3><div id="area-plot" class="plot" style="height:300px"></div></div></section>
     ${briefHTML(BR, S.r)}`;
  const xm = H.months.map(m => m + "-01");
  const dateLine = i => `Signals as of ${longDate(H.dates[i], "day")}`;
  const phaseHTML = i => {
    const label = R.label[i], conf = ser.conf[i];
    const probs = PH.map(([name, key]) => `<div class="bar-row"><span class="bl">${name}</span><div class="bar"><i style="width:${(ser[key][i] * 100).toFixed(1)}%"></i></div><span class="bv">${F.weight(ser[key][i])}</span></div>`).join("");
    return `<h3>Economic phase</h3><p class="light">${esc(LABEL_PUBLIC[label] || label)}</p>
      <p class="note">Confidence: ${confidenceWord(conf)} (${F.weight(conf)} for the most likely phase; "high" means at least ${F.share(60)}).</p>
      <div class="bars">${probs}</div>
      ${R.stale[i] ? `<p class="capnote">The growth or inflation reading for ${REG[S.r]} was more than six months old this month, so the phase is neutral.</p>` : ""}`;
  };
  const turbLine = i => `In ${monthLabel(H.months[i])} the chance was ${F.weight(ser.p_turb[i])}. VIX, the US fear gauge, was ${ser.vix[i] == null ? "not available" : F.level(ser.vix[i])}.`;
  const box = id => el.querySelector(id);
  reserve(() => {
    const all = H.months.map((_, i) => i), mrow = el.querySelector(".mrow"), mdate = box("#mdate");
    const keep = (node, variants) => { node.style.minHeight = ""; node.style.minHeight = `${tallest(node, variants)[0]}px`; };
    keep(box("#ind"), all.map(i => () => indTiles(R, i)));
    keep(box("#mkt"), all.map(i => () => marketTiles(mk, i, n - 1)));
    keep(box("#phase"), all.map(i => () => phaseHTML(i)));
    keep(box("#turb-note"), all.map(i => () => turbLine(i)));
    const shown = mdate.textContent;
    let top = 0;
    mrow.style.minHeight = "";
    all.forEach(i => { mdate.textContent = dateLine(i); top = Math.max(top, mrow.getBoundingClientRect().height); });
    mrow.style.minHeight = `${Math.ceil(top)}px`;
    mdate.textContent = shown;
  });
  const draw = () => {
    const i = TODAY_IDX;
    box("#mdate").textContent = dateLine(i);
    box("#ind").innerHTML = indTiles(R, i);
    box("#mkt").innerHTML = marketTiles(mk, i, n - 1);
    box("#phase").innerHTML = phaseHTML(i);
    box("#turb-note").textContent = turbLine(i);
    wireInfo(el.querySelector("#page-tiles") || el);
    const from = Math.max(0, i - 11), xs = ser.growth.slice(from, i + 1), ys = ser.inflation.slice(from, i + 1), m = xs.length;
    const ext = Math.max(0.6, ...xs.map(Math.abs), ...ys.map(Math.abs)) * 1.5;
    const mark = { type: "line", x0: xm[i], x1: xm[i], y0: 0, y1: 1, yref: "paper", line: { color: "#14171C", width: 2 } };
    setTimeout(() => {
      plot("quad-plot", [
        { type: "scatter", mode: "lines", x: xs, y: ys, line: { color: "#B9C4D2", width: 1.5 }, hoverinfo: "skip", showlegend: false },
        { type: "scatter", mode: "markers", x: xs, y: ys, showlegend: false, text: H.months.slice(from, i + 1).map(monthLabel),
          marker: { color: "#1F3A5F", size: xs.map((_, k) => (k === m - 1 ? 18 : 8)), opacity: xs.map((_, k) => 0.15 + 0.85 * (k + 1) / m) },
          hovertemplate: "%{text}<extra></extra>" }],
        { xaxis: { title: "Growth score", range: [-ext, ext], zeroline: true }, yaxis: { title: "Inflation score", range: [-ext, ext], zeroline: true },
          margin: { l: 48, r: 8, t: 8, b: 40 },
          annotations: [["Recession", -0.7, -0.9], ["Peak", -0.7, 0.9], ["Recovery", 0.7, -0.9], ["Expansion", 0.7, 0.9]].map(([t, x, y]) => ({ text: `<b>${t}</b>`, x: x * ext, y: y * ext, showarrow: false, font: { size: 13, color: "#5B6270" } })) });
      plot("turb-plot", [{ type: "scatter", mode: "lines", x: xm, y: ser.p_turb, line: { color: "#2f6b9a", width: 1.5 }, hovertemplate: "%{x|%B %Y}: %{y:.0%}<extra></extra>" },
        { type: "scatter", mode: "markers", x: [xm[i]], y: [ser.p_turb[i]], marker: { color: "#14171C", size: 10 }, hoverinfo: "skip" }],
        { shapes: [mark], yaxis: { range: [0, 1.02], tickformat: ".0%" }, showlegend: false, margin: { l: 48, r: 8, t: 8, b: 32 } });
      plot("area-plot", PH.map(([name, key, col]) => ({ type: "scatter", mode: "lines", stackgroup: "one", name, x: xm, y: ser[key], line: { width: 0.5, color: col }, fillcolor: col + "cc" })),
        { shapes: [mark], yaxis: { range: [0, 1], tickformat: ".0%" }, margin: { l: 48, r: 8, t: 8, b: 56 } });
    }, 0);
  };
  wirePicker(el, i => { TODAY_IDX = i; draw(); });
  draw();
}

/* ============================================================================ AI */
let AI_IDX = null;
const ASSETS_ALL = ["EQ", "BD", "COMM", "GOLD", "ALT", "CASH"];
const holdMonth = d => { const [y, m] = d.split("-").map(Number); return `${m === 12 ? y + 1 : y}-${String(m === 12 ? 1 : m + 1).padStart(2, "0")}`; };
function changeTable(tilt) {
  if (!tilt) return `<p class="note">No weights for this month.</p>`;
  const top = Math.max(...ASSETS_ALL.map(k => Math.max(tilt.base[k], tilt.ai[k])));
  const bar = (v, cls) => `<i class="${cls}" style="width:${(100 * v / top).toFixed(1)}%"></i>`;
  const rows = ASSETS_ALL.map(k => {
    const d = (tilt.ai[k] - tilt.base[k]) * 100, cls = Math.abs(d) < 0.05 ? "same" : d > 0 ? "up" : "down";
    return `<tr><td class="l">${ASSET_LABEL[k]}</td><td>${F.weight(tilt.base[k])}</td><td>${F.weight(tilt.ai[k])}</td><td class="d-${cls}">${F.pp(d)}</td>
      <td class="barcell"><span class="pairbar">${bar(tilt.base[k], "b0")}${bar(tilt.ai[k], "b1")}</span></td></tr>`;
  }).join("");
  return `<table class="change"><colgroup><col class="ca"><col><col><col><col class="barcell"></colgroup><thead><tr><th class="l">Asset</th><th>Your base portfolio</th><th>AI-guided</th><th>Change, pp</th><th class="barcell">Side by side</th></tr></thead><tbody>${rows}</tbody></table>
    <p class="legend"><span class="lg"><i class="k0"></i>base</span><span class="lg"><i class="k1"></i>AI-guided</span><span class="muted">pp means percentage points.</span></p>`;
}
async function pageAI(el) {
  const E = await J("engine");
  const C = await J("charts");
  window.CHARTS_HEAT = C.heat;
  const log = E.log.filter(x => x.region === S.r);
  const months = log.map(x => holdMonth(x.date));
  if (AI_IDX == null || AI_IDX >= log.length) AI_IDX = log.length - 1;
  el.innerHTML = header("Inside the AI", "Each month and country: the AI's ranking, what it would change for a Balanced investor, and whether its safety check allowed it.") +
    regionTabs("ai") + monthPicker(months, AI_IDX) +
    `<div id="ai-month"></div>
     <section class="sec"><h2>Decision power by model</h2><div class="scroll">${decisionTable(E)}</div><p class="means">${interpretation(E)}</p>${(E.baseline_mean.find(x => x.region === S.r) || {}).months !== (E.ic.find(x => x.region === S.r) || {}).months ? `<p class="note">The historical average is measured over more months than the models here, so compare the two loosely.</p>` : ""}</section>
     <section class="sec"><h2>Is the AI better than luck?</h2>
       <p class="sub">Rank skill measures how well the AI's order of assets matched the real order three months later (${F.count(0)} = chance, ${F.count(1)} = perfect). To test for luck we scrambled the outcomes ${F.count(100)} times and refitted; real skill should beat most scrambled runs.</p>
       <div class="g3 luck">${REGIONSEQ().map(r => `<div class="card"><h3>${REG[r]}</h3><div id="luck-${r}" class="plot" style="height:230px"></div>
         <p class="luckline">The AI beat ${F.count((E.placebo.find(x => x.region === r) || {})["real IC percentile in placebo"])} of ${F.count(100)} scrambled runs.</p></div>`).join("")}</div>
       <p class="note">Grey bars: rank skill in the scrambled runs. Dark line: the AI's real rank skill, for the two models tested this way (ridge regression and gradient boosting together).</p></section>
     <section class="sec"><h2>When the AI-guided tilt was allowed</h2><div class="card"><p>Each month the AI is tested on its previous ${F.count(36)} months. If its rank skill was positive and its t-statistic was above ${F.count(1)} then the AI-guided tilt (record-checked) applies that month; otherwise the portfolio stays at your base portfolio. Each block below is one year.</p>
       ${gateRows(E.gate)}</div></section>`;
  const dateLine = i => `Decision made on ${longDate(log[i].date, "day")}, for ${monthLabel(months[i])}`;
  const monthHTML = i => {
    const row = log[i];
    const tilt = E.tilts_balanced[S.r].find(x => x.date === row.date);
    const agree = E.agreement[S.r].find(x => x.date === row.date);
    const rank = (row.ranking || "").split(" > ").filter(Boolean).map(k => `<li>${esc(ASSET_LABEL[k] || k)}</li>`).join("");
    const dr = row.drivers.map(d => `<li><b>${esc(d.label)}</b> ${Math.abs(d.coef) < 0.005 ? "has almost no effect on the score" : d.coef > 0 ? "pushes the score up" : "pushes the score down"} (${F.diff(d.coef)})<br><span class="note">${esc(d.meaning)}</span></li>`).join("");
    return `<section class="sec tight"><div class="g2">
        <div class="card"><h3>The AI's ranking, best first</h3>${rank ? `<ol class="rank">${rank}</ol>` : `<p>No ranking that month.</p>`}<p class="note">Phase that month: ${esc(row.phase || "not available")}.</p></div>
        <div class="card"><h3>Safety check</h3><p><span class="gstate ${row.gate ? "open" : "closed"}">${row.gate ? "Open" : "Closed"}</span></p>
          <p class="greason">${row.gate ? `Its last ${F.count(36)} months of ranking skill passed the test, so the AI-guided tilt (record-checked) moves the portfolio as shown below.` : `Its last ${F.count(36)} months of ranking skill did not pass the test, so the AI-guided tilt (record-checked) keeps your base portfolio. The table shows what the AI would have changed.`}</p>
          <p class="note">Model agreement: ${agreementWord(agree && agree.agreement)} (${agree && agree.agreement != null ? F.ratio(agree.agreement) : "not available"}). Do the four models rank the assets alike? Shown for information; it changes no result.</p></div></div></section>
      <section class="sec tight"><div class="card"><h3>What the AI would change for a Balanced investor</h3>${changeTable(tilt)}</div></section>
      <section class="sec tight"><div class="g2">
        <div class="card"><h3>Why: the main drivers of the top-ranked asset</h3>${dr ? `<ul class="plain">${dr}</ul>` : `<p class="note">No driver list for this month.</p>`}</div>
        <div class="card"><h3>Historical evidence</h3>${historicalEvidence(row, S.r)}</div></div></section>`;
  };
  const body = el.querySelector("#ai-month"), mdate = el.querySelector("#mdate"), mrow = el.querySelector(".mrow");
  let heights = {};
  const hold = () => body.querySelectorAll(".card").forEach((c, k) => { c.style.minHeight = heights[k] ? `${heights[k]}px` : ""; });
  const draw = () => {
    mdate.textContent = dateLine(AI_IDX);
    body.innerHTML = monthHTML(AI_IDX);
    decorate(body);
    hold();
  };
  wirePicker(el, i => { AI_IDX = i; draw(); });
  draw();
  reserve(() => {
    mrow.style.minHeight = "";
    let top = 0;
    months.forEach((_, i) => { mdate.textContent = dateLine(i); top = Math.max(top, mrow.getBoundingClientRect().height); });
    mrow.style.minHeight = `${Math.ceil(top)}px`;
    mdate.textContent = dateLine(AI_IDX);
    heights = tallest(body, months.map((_, i) => () => monthHTML(i)), ".card");
    hold();
  });
  const all = E.placebo_runs.map(x => x.ic).concat(E.placebo.map(x => x["real ridge+GBM mean rank IC"]));
  const lo = Math.min(...all), hi = Math.max(...all), nb = 24, w = (hi - lo) / nb || 1;
  REGIONSEQ().forEach(r => {
    const cnt = Array(nb).fill(0);
    E.placebo_runs.filter(x => x.region === r).forEach(x => { cnt[Math.min(nb - 1, Math.floor((x.ic - lo) / w))]++; });
    const real = E.placebo.find(x => x.region === r);
    plot(`luck-${r}`, [{ x: cnt.map((_, k) => lo + (k + 0.5) * w), y: cnt, width: w * 0.95, type: "bar", marker: { color: "#B9C4D2" }, hovertemplate: "%{y} runs<extra></extra>" }],
      { shapes: real ? [{ type: "line", x0: real["real ridge+GBM mean rank IC"], x1: real["real ridge+GBM mean rank IC"], y0: 0, y1: 1, yref: "paper", line: { color: "#14171C", width: 4 } }] : [],
        xaxis: { title: "Rank skill", range: [lo - w, hi + w] }, yaxis: { title: "Runs" }, showlegend: false, margin: { l: 40, r: 8, t: 8, b: 40 } });
  });
}
function gateRows(gate) {
  const years = []; for (let y = 2006; y <= 2026; y++) years.push(y);
  const rows = REGIONSEQ().map(r => `<div class="grow"><span class="gname">${REG[r]}</span><span class="gblocks">${years.map(y => {
    const x = gate.find(g => g.region === r && g.year === y);
    const sh = x ? x.share : 0, cls = sh >= 0.999 ? "g-on" : sh > 0 ? "g-part" : "g-off";
    const tip = `${REG[r]} ${y}: ${sh >= 0.999 ? "the AI-guided tilt was allowed all year" : sh > 0 ? `the AI was allowed to tilt in ${F.weight(sh)} of the months` : "the base portfolio was kept"}`;
    return `<i class="${cls}" title="${esc(tip)}"></i>`; }).join("")}</span></div>`).join("");
  return `<div class="gate">${rows}<div class="gaxis"><span class="gname"></span><span class="gblocks gyears">${years.map(y => `<b>${y % 5 === 0 || y === 2006 ? y : ""}</b>`).join("")}</span></div></div>
    <p class="legend"><span class="lg"><i class="g-on"></i>AI allowed to tilt this year</span><span class="lg"><i class="g-part"></i>allowed in some months</span><span class="lg"><i class="g-off"></i>base portfolio kept</span></p>`;
}

const PHASE_KEY = { Recovery: "Recovery", Expansion: "Overheat", Peak: "Stagflation", Recession: "Reflation" };
const ASSET_KEY = { EQ: "EQ", BD: null, COMM: "COMM", GOLD: "GOLD", ALT: "ALT", CASH: null };
function historicalEvidence(row, region) {
  const first = (row.ranking || "").split(" > ")[0];
  const cells = (window.CHARTS_HEAT || []);
  const key = PHASE_KEY[row.phase];
  const asset = first === "BD" ? (region === "IN" ? "BD_L" : "BD_M") : ASSET_KEY[first];
  const cell = cells.find(c => c.region === region && c.phase === key && c.asset === asset);
  if (!key || !cell) return `<p class="note">No matching phase and asset result for this month.</p>`;
  return `<p>In ${esc(row.phase)} months, ${esc((ASSET_LABEL[first] || first).toLowerCase())} did ${F.month(cell.diff)} against its own average (90% range ${F.range(cell.lo90, cell.hi90)}), over ${F.count(cell.n)} months in ${F.count(cell.spells)} separate spells.</p>`;
}
const MODEL_NAME = { ridge: "RIDGE REGRESSION", rf: "RANDOM FOREST", gbm: "GRADIENT BOOSTING", mlp: "NEURAL NETWORK", ensemble: "ENSEMBLE (AVERAGE OF THE FOUR)" };
function decisionTable(E) {
  const order = ["ridge", "rf", "gbm", "mlp", "ensemble"];
  const rows = order.map(m => E.ic.find(x => x.region === S.r && x.model === m)).filter(Boolean).map(x => `<tr><td class="l">${MODEL_NAME[x.model]}</td><td>${F.ratio(x.ic)}</td><td>${F.ratio(x.t)}</td><td>${F.count(x.months)}</td><td>${F.share(x.hit)}</td><td>${F.share(x.top_hit)}</td></tr>`).join("");
  const b = E.baseline_mean.find(x => x.region === S.r);
  const base = b ? `<tr class="basel"><td class="l">HISTORICAL AVERAGE (NO MODEL)</td><td>${F.ratio(b.ic)}</td><td>${F.ratio(b.t)}</td><td>${F.count(b.months)}</td><td>${F.NA}</td><td>${F.NA}</td></tr>` : "";
  return `<table class="power"><colgroup><col class="cm"><col><col><col><col><col></colgroup><thead><tr><th class="l">Model</th><th>Average rank skill</th><th>Test value (t)</th><th>Months</th><th>Months with positive rank skill</th><th>Top pick was the best asset</th></tr></thead><tbody>${rows}${base}</tbody></table>`;
}
function interpretation(E) {
  const nm = { ridge: "ridge regression", rf: "the random forest", gbm: "gradient boosting", mlp: "the neural network", ensemble: "the ensemble" };
  const R = REGIONSEQ();
  const best = R.map(r => E.ic.filter(x => x.region === r).reduce((m, x) => (x.ic > m.ic ? x : m)));
  const hm = R.map(r => E.baseline_mean.find(x => x.region === r).ic);
  return `The best ranking came from ${nm[best[0].model]} in the United States (${F.ratio(best[0].ic)}), ${nm[best[1].model]} in Europe (${F.ratio(best[1].ic)}) and ${nm[best[2].model]} in India (${F.ratio(best[2].ic)}). ` +
    `A simple historical average, with no model, does about as well (${F.ratio(hm[0])}, ${F.ratio(hm[1])} and ${F.ratio(hm[2])}), so most of the measured skill is that some assets usually beat others. ` +
    `For an investor, the ranking is a weak clue, not a reason on its own to move far from your base portfolio.`;
}

/* ============================================================================ PLAN */
const QUESTIONS = [
  { key: "r", q: "Where is your home market?", opts: ["United States", "Europe", "India"], vals: ["US", "EU", "IN"] },
  { key: "h", q: "What is your investment horizon?", opts: ["Less than 3 years", "3 to 10 years", "More than 10 years"], vals: [0, 1, 2],
    note: "Your horizon decides what you see: over 10 years we show only the long-term mix, not short-term tilts." },
  { key: "d", q: "What is the largest one-year decline you could tolerate?", opts: ["15%", "20%", "25%", "30%", "More than 30%"], vals: [0, 1, 2, 3, 4] },
];
const DECLINE_CAP = [0, 0, 1, 1, 3];       // Conservative, Conservative, Balanced, Balanced, Aggressive (D89)
const HORIZON_CAP = [0, 2, 3];             // Conservative, Growth, Aggressive
const HORIZON_WORD = ["Less than 3 years", "3 to 10 years", "More than 10 years"];
const DECLINE_WORD = ["up to 15% decline", "up to 20% decline", "up to 25% decline", "up to 30% decline", "more than 30% decline"];
let PLAN = { r: null, h: null, d: null, edit: false };
const PROFILE_LINE = {
  Conservative: "You put protecting capital first and accept slower growth for smaller falls.",
  Balanced: "You accept moderate falls in exchange for steadier long-run growth.",
  Growth: "You accept deeper falls in exchange for higher long-run growth.",
  Aggressive: "You accept large falls in pursuit of the highest long-run growth.",
};
function planProfile(ans = PLAN) {
  const dc = DECLINE_CAP[ans.d], hc = HORIZON_CAP[ans.h], idx = Math.min(dc, hc);
  let cap = "";
  if (dc < hc) cap = `Your tolerated decline caps the profile at ${PROFILES[idx]}.`;
  else if (hc < dc) cap = `Your horizon caps the profile at ${PROFILES[idx]}.`;
  return { profile: PROFILES[idx], cap };
}
async function pagePlan(el) {
  const I = await J("ips");
  const T = await J("today");
  const E = await J("engine");
  const BR = await loadBrief();
  const done = PLAN.r != null && PLAN.h != null && PLAN.d != null;
  const showQ = !done || PLAN.edit;
  const cur = { r: PLAN.r == null ? null : Object.keys(REG).indexOf(PLAN.r), h: PLAN.h, d: PLAN.d };
  const qHTML = QUESTIONS.map((qq, i) => `<div class="card q"><p class="tname">${esc(qq.q)}</p><div class="chips">${qq.opts.map((o, j) =>
    `<button class="${cur[qq.key] === j ? "on" : ""}" data-q="${i}" data-a="${j}">${esc(o)}</button>`).join("")}</div>${qq.note ? `<p class="note">${esc(qq.note)}</p>` : ""}</div>`).join("");
  const resultHTML = ans => {
    const region = ans.r, { profile: p, cap } = planProfile(ans);
    const long = ans.h === 2;
    const bar = `<div class="card profbar" data-block="bar"><p><b>${REG[region]}</b> · ${HORIZON_WORD[ans.h].toLowerCase()} · ${DECLINE_WORD[ans.d]} → <b>${esc(p)}</b></p>
      <button class="btn alt small" id="edit-profile">Edit profile</button></div>
      <p class="note" data-block="line">${esc(PROFILE_LINE[p])}${cap ? " " + esc(cap) : ""}</p>`;
    const rd = I.regions[region], pdata = rd.profiles[p], today = T.regions[region], gate = rd.gate_open, pr = I.profiles[p];
    const agreeToday = E.agreement[region].slice(-1)[0].agreement, confW = today.confidence;
    const clockWord = confW >= 0.6 ? "full" : "reduced";
    const aiWord = !gate ? "none" : (agreeToday != null && agreeToday >= 0.5 ? "full" : "reduced");
    const hist = pdata.history["Buy-and-hold"] || {};
    const warn = pr.maxdd * 0.75;
    const ASSETS6 = ["EQ", "BD", "COMM", "GOLD", "ALT", "CASH"];
    const tiltCell = (w, a) => `<td><b>${F.weight(w[a])}</b> <span class="chg">${F.pp((w[a] - pdata.saa[a]) * 100)}</span></td>`;
    const mixTable = `<table class="mix"><colgroup>${(long ? [1, 2] : [1, 2, 3, 4]).map(() => "<col>").join("")}</colgroup><thead><tr><th class="l">Asset</th><th>Your base portfolio</th>${long ? "" : "<th>Cycle-based tilt</th><th>AI-guided tilt (record-checked)</th>"}</tr></thead><tbody>${ASSETS6.map(a =>
      `<tr><td class="l">${ASSET_LABEL[a]}</td><td><b>${F.weight(pdata.saa[a])}</b></td>${long ? "" : tiltCell(pdata.clock, a) + tiltCell(pdata.ai, a)}</tr>`).join("")}</tbody></table>`;
    const briefLine = `For your ${p} profile: a tilt can move equities or government bonds at most ${F.count(pr.band)} percentage points away from your base portfolio, and this brief changes no weight.`;
    const phaseKey = { Recovery: "Recovery", Expansion: "Overheat", Peak: "Stagflation", Recession: "Reflation" }[today.phase];
    const claims = rd.claims.map(c => `<li>${esc(c.phase)} phase: ${pill(c.verdict)} ${c.phase === today.phase ? `<span class="chip-now">today's phase</span> ` : ""}${c.switched_off_today ? " (the tilt is switched off today) " : ""}<a href="#research?fw=clock">See the study</a></li>`).join("");
    const result = `<section class="sec tight" data-block="growth"><div class="card"><h3>Growth of ${F.start(region)} over 2006–2026, ${REG[region]}, ${esc(p)} profile</h3>
        <div class="chart-tools"><button class="btn alt small" id="reset-zoom">Reset zoom</button><span class="note">Drag to zoom, double-click to reset.</span></div>
        <div id="wealth-plot" class="plot" style="height:400px"></div>
        <p class="note chart-key">Lines: ${(long ? ["Your base portfolio", "Permanent Portfolio (Browne)", "All Weather (Bridgewater-style)"] : ["Your base portfolio", "Cycle-based tilt", "AI-guided tilt (record-checked)", "Permanent Portfolio (Browne)", "All Weather (Bridgewater-style)"]).map(n => `<span>${n}</span>`).join(" · ")}</p>
        <p class="note">Monthly, net of costs, in ${region === "IN" ? "rupees" : region === "EU" ? "euros" : "dollars"}. Display arithmetic only: the start amount times the frozen growth of 1.</p></div></section>
      <section class="sec tight" data-block="mix"><div class="card"><h3>Your portfolio</h3>
        ${long ? "" : `<p class="note" style="margin:0 0 12px">Your base portfolio is the long-term mix; the two tilts are short-term adjustments within your limits.</p>`}${mixTable}
        ${long ? `<p class="capnote">For horizons over 10 years, short-term tilts add little; stick to your base portfolio and rebalance.</p>` : `<p class="note">The small figure is the change against your base portfolio, in percentage points (pp).</p>`}</div></section>
      ${long ? "" : `<section class="sec tight" data-block="why"><div class="card"><h3>Why the tilt</h3><p class="note" style="margin:0 0 12px"><span class="chip-now">${esc(today.phase)} now: ${F.weight(today.probs[phaseKey])} probability</span></p>
        <p>Claims behind the phase tilt, for ${REG[region]}:</p><ul class="plain">${claims}</ul></div></section>`}
      <section class="sec tight" data-block="monitor"><div class="card"><h3>Drawdown monitor</h3>
        <table class="ind lefty state"><colgroup><col class="cs"><col></colgroup><tr><th class="l">State</th><th class="l">Meaning</th></tr>
        <tr><td class="l">Normal</td><td class="l">Losses from the peak are smaller than ${F.pct(warn)}.</td></tr>
        <tr><td class="l">Warning</td><td class="l">Losses reach ${F.pct(warn)} (${F.share(75)} of the limit).</td></tr>
        <tr><td class="l">Breach</td><td class="l">Losses reach ${F.pct(pr.maxdd)} (the limit).</td></tr></table>
        <p class="note">This is a risk-monitoring threshold, not a guarantee. Your live state needs your holdings, which this site does not see.</p>
        <p><b>History for this profile in this country:</b> the worst drawdown of your base portfolio was ${F.pct(hist.maxdd)}, and it breached the limit in ${F.share(hist.breach)} of months.</p></div></section>
      ${long ? "" : `<section class="sec tight" data-block="conviction"><div class="card"><h3>Conviction</h3><p>Cycle-based tilt: <b>${esc(clockWord)}</b> (phase confidence ${confidenceWord(confW)}). AI-guided tilt: <b>${esc(aiWord)}</b> (safety check ${gate ? "passed" : "not passed"}; model agreement ${agreementWord(agreeToday)}).</p>
        <p class="note">Conviction comes from frozen states only: whether the safety check passed, how confident the phase reading is, and whether the four models agree.</p></div></section>`}
      ${briefHTML(BR, region, briefLine)}`;
    return { bar, result };
  };
  const { bar, result } = done ? resultHTML(PLAN) : { bar: "", result: "" };
  el.innerHTML = header("Your plan", "Answer three questions and see your base portfolio, today's tilts and the monitoring thresholds for your profile. Educational, not investment advice.") +
    (showQ ? `<div class="qgrid">${qHTML}</div>` : bar) + `<div id="plan-out">${result}</div>`;
  if (done) {
    const answers = [];
    Object.keys(REG).forEach(r => [0, 1, 2].forEach(h => [0, 1, 2, 3, 4].forEach(d => answers.push({ r, h, d }))));
    reserve(() => {
      const host = el.querySelector("#plan-out");
      if (!host) return;
      const heights = tallest(host, answers.map(a => () => { const x = resultHTML(a); return x.bar + x.result; }), "[data-block]");
      el.querySelectorAll("[data-block]").forEach(b => { b.style.minHeight = `${heights[b.dataset.block]}px`; });
    });
  }
  if (done && !showQ) {
    const C = await J("charts");
    const reg = PLAN.r, p = planProfile().profile;
    const sets = C.wealth[`${reg}|${p}`];
    const keep = PLAN.h === 2 ? ["Your base portfolio", "Permanent Portfolio (Browne)", "All Weather (Bridgewater-style)"] :
      ["Your base portfolio", "Cycle-based tilt", "AI-guided tilt (record-checked)", "Permanent Portfolio (Browne)", "All Weather (Bridgewater-style)"];
    if (sets) {
      const traces = keep.filter(n => sets[n]).map(name => ({ type: "scatter", mode: "lines", name, x: sets[name].months, y: sets[name].wealth,
        text: sets[name].wealth.map(w => F.money(reg, w)), hovertemplate: "%{text}<extra>" + name + "</extra>" }));
      const top = Math.max(...traces.map(tr => Math.max(...tr.y))), step = top > 6 ? 2 : 1;
      const ticks = []; for (let t = step; t <= top + 0.01; t += step) ticks.push(t);
      setTimeout(() => plot("wealth-plot", traces, { yaxis: { title: "Value of the portfolio", tickvals: ticks, ticktext: ticks.map(t => F.compact(reg, t)) },
        xaxis: { type: "date" }, legend: { orientation: "h", y: -0.2 } }), 0);
      const rz = document.getElementById("reset-zoom");
      if (rz) rz.onclick = () => window.Plotly && Plotly.relayout("wealth-plot", { "xaxis.autorange": true, "yaxis.autorange": true });
    }
  }
  const ed = document.getElementById("edit-profile");
  if (ed) ed.onclick = () => { PLAN.edit = true; pagePlan(el).then(() => decorate(el)); };
  el.querySelectorAll("[data-q]").forEach(b => b.onclick = () => {
    const qq = QUESTIONS[+b.dataset.q], j = +b.dataset.a;
    PLAN[qq.key] = qq.key === "r" ? qq.vals[j] : j;
    if (qq.key === "r") S.r = PLAN.r;
    if (PLAN.r != null && PLAN.h != null && PLAN.d != null) PLAN.edit = false;
    pagePlan(el).then(() => decorate(el));
  });
}

/* ============================================================================ METHODS */
async function pageMethods(el) {
  const M = await J("methods");
  const boxes = [["Data cut-off", "each series as known that day"], ["Decision date", "second-to-last trading day"], ["Trade at close", "last trading day of the month"],
    ["Holding month", "the next calendar month"], ["Next decision", "the holding month is known"]];
  const timeline = `<div class="tline" role="img" aria-label="Timeline from data cut-off to holding month">${boxes.map(([t, d], i) =>
    `<div class="tbox"><b>${t}</b><span>${d}</span></div>${i < boxes.length - 1 ? `<i class="tarrow" aria-hidden="true"></i>` : ""}`).join("")}</div>
    <p class="note" style="font-size:14px">Publication lags: monthly releases one month, quarterly releases two months, surveys on their release date. A figure is used only once its release date has passed.</p>`;
  const vint = `<div class="scroll"><table class="ind lefty"><tr><th class="l">Country</th><th class="l">Series type</th><th class="l">Examples</th></tr>
    <tr><td class="l">United States</td><td class="l">First release, from the St. Louis Fed vintage archive</td><td class="l">GDP, prices, payrolls, unemployment, industrial output, the Chicago activity index</td></tr>
    <tr><td class="l">Europe</td><td class="l">Latest vintage, with publication lags applied</td><td class="l">Economic sentiment, industry confidence, inflation, GDP (Eurostat)</td></tr>
    <tr><td class="l">India</td><td class="l">Latest vintage, with publication lags applied</td><td class="l">Industrial production and prices (IMF), leading indicator (OECD)</td></tr></table></div>
    <p class="note">For Europe and India, a figure revised later is used in its revised form. That is a real look-ahead risk, stated plainly.</p>`;
  const names = `<table class="names"><thead><tr><th class="l">Name</th><th class="l">Meaning</th></tr></thead><tbody>${M.strategies.map(x => `<tr><td class="l">${esc(x.name)}</td><td class="l">${esc(x.what)}</td></tr>`).join("")}</tbody></table>`;
  el.innerHTML = header("Methods and limits", "How the numbers were made, what is a proxy, and what the site cannot tell you.") +
    `<section class="sec tight"><h2>Information and trading timeline</h2><div class="card">${timeline}</div></section>
     <section class="sec"><h2>Where each macro series comes from</h2><div class="card">${vint}</div></section>
     <section class="sec"><h2>Proxies</h2><div class="card"><ul class="plain">
       <li>India's output gap is the leading-indicator deviation from its 36-month average, a proxy.</li>
       <li>India's Taylor-rule gap uses that proxy and the inflation series, which is stale in recent months.</li>
       <li>India has one cash line, the 3-month interbank rate; the 10-year G-Sec index is the bond line.</li>
       <li>Europe's output gap is measured in real time from quarterly GDP; the leading indicator covers four large economies.</li>
       <li>Government bond returns for Germany are built from yields (2y, 5y, 10y).</li>
     </ul></div></section>
     <section class="sec"><h2>Names on this site</h2><div class="card">${names}</div></section>
     <section class="sec"><div class="card"><h3>Limits</h3><ul class="plain">
       <li>All results are over one 20-year period and three countries. A null result is a valid result.</li>
       <li>The safety check, the cycle-based tilt and the AI ranking are switched on by rules fixed before the results; they are not tuned.</li>
       <li>Deflated Sharpe ratios correct for the number of variants tried; none of the new strategies clears the threshold.</li>
       <li>Educational, not investment advice. Past performance does not predict future results.</li>
     </ul></div></section>
     <section class="sec"><div class="card"><h3>Notes for reviewers</h3><ul class="plain">
       <li>${esc(M.footnote)}</li>
       <li>Shuffle test, Europe: the frozen table puts the real ranking at the ${F.count(M.europe_placebo.table)}th percentile of the shuffled runs; recomputed at full precision it is the ${F.count(M.europe_placebo.full_precision)}st. One run moved by rounding. The frozen table is shown.</li>
     </ul></div></section>`;
}

/* ---------------------------------------------------------------------------- strategy names: one glossary, an (i) on every mention */
let GLOSS = null;
function glossRe() {
  const names = GLOSS.flatMap(g => g.match).sort((a, b) => b.length - a.length);
  return new RegExp("(" + names.map(n => n.replace(/[.*+?^${}()|[\]\\\/]/g, "\\$&")).join("|") + ")", "g");
}
function decorate(root) {
  if (!GLOSS || !root) return;
  const re = glossRe(), walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), nodes = [];
  while (walker.nextNode()) {
    const n = walker.currentNode;
    if (!n.parentElement.closest("button, option, select, svg, .plot, .gl, .pop, a, .nogl")) nodes.push(n);
  }
  nodes.forEach(n => {
    const parts = n.nodeValue.split(re);
    if (parts.length < 2) return;
    const frag = document.createDocumentFragment();
    parts.forEach((part, i) => {
      if (i % 2 === 0) { if (part) frag.appendChild(document.createTextNode(part)); return; }
      const k = GLOSS.findIndex(g => g.match.includes(part));
      const span = document.createElement("span");
      span.className = "gl";
      span.innerHTML = `${esc(part)}<button type="button" class="gi" data-g="${k}" aria-label="What this means">ⓘ</button>`;
      frag.appendChild(span);
    });
    n.parentNode.replaceChild(frag, n);
  });
}
function showGloss(btn) {
  let pop = document.getElementById("gpop");
  if (!pop) { pop = document.createElement("div"); pop.id = "gpop"; pop.setAttribute("role", "tooltip"); document.body.appendChild(pop); }
  const g = GLOSS[+btn.dataset.g];
  pop.innerHTML = `<b>${esc(g.name)}</b><p>${esc(g.what)}</p>`;
  pop.hidden = false;
  const r = btn.getBoundingClientRect(), w = Math.min(300, window.innerWidth - 24);
  pop.style.width = w + "px";
  pop.style.left = Math.max(12, Math.min(r.left - w / 2, window.innerWidth - w - 12)) + window.scrollX + "px";
  pop.style.top = r.bottom + 8 + window.scrollY + "px";
  pop.dataset.for = btn.dataset.g;
}
const hideGloss = () => { const p = document.getElementById("gpop"); if (p) p.hidden = true; };
document.addEventListener("click", e => {
  const b = e.target.closest && e.target.closest(".gi");
  if (b) { e.preventDefault(); showGloss(b); } else if (!(e.target.closest && e.target.closest("#gpop"))) hideGloss();
});
document.addEventListener("mouseover", e => { const b = e.target.closest && e.target.closest(".gi"); if (b) showGloss(b); });
document.addEventListener("mouseout", e => { if (e.target.closest && e.target.closest(".gi")) hideGloss(); });
window.addEventListener("hashchange", hideGloss);

/* ============================================================================ ROUTER */
const PAGE_FN = { home: pageHome, research: pageResearch, today: pageToday, ai: pageAI, plan: pagePlan, methods: pageMethods };
async function render() {
  const page = currentPage();
  document.querySelectorAll("#nav a").forEach(a => a.classList.toggle("on", a.dataset.nav === page));
  const el = document.getElementById("page");
  el.dataset.page = page;
  RESERVE = null;
  el.innerHTML = `<div class="loading">Loading…</div>`;
  try {
    GLOSS = (await J("methods")).strategies;
    await PAGE_FN[page](el);
    decorate(el);
    document.getElementById("status").textContent = "Data cut-off 30 Nov 2026";
  } catch (e) {
    el.innerHTML = `<p class="capnote">Something did not load (${esc(e.message)}). Please reload.</p>`;
    document.getElementById("status").textContent = "Error";
  }
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", render);
window.addEventListener("load", render);
