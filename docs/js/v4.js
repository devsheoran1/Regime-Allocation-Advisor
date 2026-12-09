/* What the research says, and what it means for you (dashboard v4).
   Every number on screen comes from data/v4/*.json through format.js (window.F). No internal labels in the page text.
   Text is plain English; the page wording lives here, the numbers live in the data. */
"use strict";

const REG = { US: "United States", EU: "Europe", IN: "India" };
const PROFILES = ["Conservative", "Balanced", "Growth", "Aggressive"];
const PAGE_NAMES = { home: "Home", research: "Research", today: "Today", ai: "How the AI decides", plan: "Your plan", methods: "Methods" };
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
  if (f.kind === "diff") return "An investor gains no clear edge from the AI strategies over simply holding the strategic mix.";
  const stand = f.placebo.filter(x => x.pct >= 95).map(x => x.region);
  return stand.length ? `Only in ${names2(stand)} does the AI's skill stand out from shuffled data.` : "In no country does the AI's skill stand out clearly from shuffled data.";
  function names2(rs) { return listWords(rs.map(r => SHORT[r])); }
}
function findingRows(f) {
  const lab = r => `<span class="cn">${REG[r]}</span>`;
  if (f.kind === "claim") return f.rows.map(x => `<div class="frow">${lab(x.region)}${pill(x.verdict)}<span>${F.month(x.estimate)} vs usual</span><span class="muted">range ${F.range(x.lo, x.hi)}</span>${x.robust ? `<span class="tick">✓ also without the 2008 and 2020 crises</span>` : ""}</div>`).join("");
  if (f.kind === "ic") return f.ic.map(x => `<div class="frow">${lab(x.region)}${pill(Math.abs(x.t) >= 1.645 ? "clear" : "unclear")}<span>rank skill ${F.ratio(x.ic)}</span><span class="muted">over ${F.count(x.months)} months</span></div>`).join("");
  if (f.kind === "diff") return f.diffs.map(x => `<div class="frow">${lab(x.region)}${pill(x.lo > 0 || x.hi < 0 ? "clear" : "unclear")}<span>Sharpe ${F.diff(x.diff)} vs strategic mix</span><span class="muted">range ${F.diff(x.lo)} to ${F.diff(x.hi)}</span></div>`).join("");
  return f.placebo.map(x => `<div class="frow">${lab(x.region)}${pill(x.pct >= 95 ? "clear" : "unclear")}<span>beats ${F.share(x.pct)} of shuffled runs</span></div>`).join("");
}
const HOME_TAG = { clock_peak: "Investment Clock", inflation_down: "All Weather", recession_bonds: "Investment Clock",
  ai_ranking: "How the AI decides", strategies: "AI strategies", placebo: "Shuffle test" };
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
  const SERIES = [["Buy-and-hold", "Strategic mix", "#1F3A5F"], ["Benchmark Permanent", "Permanent Portfolio (Browne)", "#9a6700"],
    ["All Weather (Bridgewater-style)", "All Weather (Bridgewater-style)", "#1a7f37"], ["Clock rules", "Clock rules", "#8250df"],
    ["AI ranking, with safety gate", "AI with safety gate", "#cf222e"], ["Output-gap cycle rules (frozen v2 S1)", "Output-gap cycle rules", "#57606a"]];
  const SYM = { US: "circle", EU: "square", IN: "diamond" };
  setTimeout(() => plot("scatter-plot", SERIES.map(([key, name, col]) => {
    const pts = sc.filter(x => x.strategy === key);
    return { type: "scatter", mode: "markers", name, x: pts.map(x => x["Max DD %"]), y: pts.map(x => x["CE at profile gamma %"]),
      marker: { color: col, size: 12, symbol: pts.map(x => SYM[x.region]), line: { color: "#fff", width: 1 } },
      text: pts.map(x => REG[x.region]), hovertemplate: "%{text}: worst loss %{x:.1f}%, return %{y:.1f}%<extra>" + name + "</extra>" };
  }), { xaxis: { title: "Worst fall from the peak (%): further right is a smaller loss" }, yaxis: { title: "Risk-adjusted return (% a year)" },
    legend: { orientation: "h", y: -0.28 }, margin: { l: 56, r: 16, t: 16, b: 96 } }), 0);
  const defs = [
    ["Balanced investor", `a middle-risk investor, about ${F.share(B.eq[0])}–${F.share(B.eq[1])} in equities, aiming for about ${F.share(B.sigma)} yearly volatility, with losses beyond ${F.share(-B.maxdd)} flagged.`],
    ["Strategic mix", "the long-term mix for each profile, rebalanced back to target every month and reviewed each December."],
    ["Permanent Portfolio (Browne)", `a fixed mix of ${F.share(25)} each in equities, long government bonds, gold and cash.`],
    ["All Weather (Bridgewater-style)", "weights set so each of the four growth and inflation environments carries equal risk, with borrowing allowed."],
    ["Clock rules", "tilts the strategic mix toward the asset the Investment Clock favours in the current phase."],
    ["AI with safety gate", "tilts by the AI's ranking only in years when its recent ranking skill passed a test."],
    ["Output-gap cycle rules", "the earlier rule-based strategy that tilts by the stage of the output-gap cycle."]];
  el.innerHTML = `
    <section class="hero compact">
      <p class="eyebrow">2006–2026 · United States, Europe and India</p>
      <h1>What 20 years of data says</h1>
      <p class="lead">Most claims about the classic allocation frameworks hold only in part, and an AI model adds little so far. The strongest result is protection in falling markets, not extra return.</p>
      <div class="chips-row"><span class="stat"><b>${F.count(nClaims)}</b> claims tested</span><span class="stat"><b>${F.count(nHold)}</b> hold</span>
        <span class="stat">Perfect foresight adds at most <b>${F.pct(hi)}</b> a year</span></div>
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
      <dl class="defs">${defs.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${v}</dd>`).join("")}</dl></div></section>
    <section class="sec"><div class="card finding"><p class="tag">Upper bound</p><h3>Even knowing next month's phase in advance adds little</h3>
      <p class="line">For a Balanced investor inside the normal bands, perfect knowledge of the next month's phase would have added at most ${F.pct(hi)} a year of certainty-equivalent return across the three countries. This is the most a phase model can earn with this mapping; it is not something an investor can buy.</p></div></section>
    <section class="sec"><div class="card finding"><p class="tag">Permanent Portfolio</p><h3>The best Sharpe ratio of the strategies tested, with a gold caveat</h3>
      <p class="line">In the United States, the Permanent Portfolio (${F.share(25)} each in equity, long bonds, gold and cash) had a Sharpe ratio of ${F.ratio(bal("US", "Benchmark Permanent")["Sharpe"])} against ${F.ratio(bal("US", "Buy-and-hold")["Sharpe"])} for the strategic mix, with a worst drawdown of ${F.pct(bal("US", "Benchmark Permanent")["Max DD %"])}. Its gold holding is ${F.share(25)} of the mix, so the result may lean on gold; the Methods page lists the checks.</p></div></section>
    <section class="sec"><div class="card finding"><p class="tag">Output-gap rules</p><h3>They buy protection in falls, not extra return</h3>
      <p class="line">For a Balanced investor in the United States, the output-gap cycle rules had a worst drawdown of ${F.pct(bal("US", "Output-gap cycle rules (frozen v2 S1)")["Max DD %"])} against ${F.pct(bal("US", "Buy-and-hold")["Max DD %"])} for the strategic mix, while their yearly growth was ${F.pct(bal("US", "Output-gap cycle rules (frozen v2 S1)")["CAGR %"])} against ${F.pct(bal("US", "Buy-and-hold")["CAGR %"])}. Less pain in falls, less return in rises.</p></div></section>
    <section class="sec"><div class="card finding"><p class="tag">Limits</p><h3>What this site does not show</h3>
      <p class="line">The AI results are small and not statistically clear in every country. Several tests have too little data. The site uses the data as it was in the period covered; it does not claim the findings will hold in future.</p></div></section>`;
}
function REGIONSEQ() { return ["US", "EU", "IN"]; }

/* ============================================================================ RESEARCH */
const ROLE_CODE = { F: "F", G: "G", S: "S", T: "T", C: "C" };
let FILTER = { role: "", chapter: "", region: "", asset: "" };
async function pageResearch(el) {
  const R = await J("research");
  const H = await J("charts");
  const FWL = (await J("landing")).frameworks;
  const fwSel = FWL.find(f => f.id === S.fw);
  const cards = R.cards.filter(c => (!fwSel || fwSel.cards.includes(c.id)) && (!FILTER.role || c.use.includes(FILTER.role)) &&
    (!FILTER.chapter || c.chapter === FILTER.chapter) &&
    (!FILTER.region || (c.markets || "").toLowerCase().includes(FILTER.region.toLowerCase())) &&
    (!FILTER.asset || (c.asset_classes || "").toLowerCase().includes(FILTER.asset.toLowerCase())));
  const chapters = [...new Set(R.cards.map(c => c.chapter))].filter(Boolean);
  const chips = (key, items, labels) => `<span class="seg">${items.map(v =>
    `<button class="${FILTER[key] === v ? "on" : ""}" data-f="${key}" data-v="${esc(v)}">${esc(labels ? labels[v] || v : v)}</button>`).join("")}</span>`;
  const timeline = timelineHTML(R.cards);
  const cardsHTML = cards.map(c => cardHTML(c)).join("");
  el.innerHTML = header("Research", "Each study, what we tested, and the verdict in each country. Click a filter to narrow the list.") +
    (fwSel ? `<p class="capnote" style="background:var(--tint);color:var(--ink)">Showing the studies for ${esc(fwSel.name)}. <a href="#research">Show all studies</a></p>` : "") +
    `<div class="filters">
       <p><b>Role</b></p>${chips("role", ["F", "G", "S", "T", "C"], ROLE)}
       <p><b>Chapter</b></p>${chips("chapter", chapters, null)}
       <p><b>Country</b></p>${chips("region", ["US", "Europe", "India", "global"], { US: "United States", Europe: "Europe", India: "India", global: "Global" })}
       <p><b>Asset class</b></p>${chips("asset", ["Stocks", "Bonds", "Commodities", "gold"], null)}
     </div>
     <section class="sec"><h2>Timeline</h2><div class="card timeline">${timeline}</div></section>
     <section class="sec"><h2>Phase by asset, by country</h2><p class="sub">Next-month excess return in each phase, against that asset's own average. Green: the 90% interval is above zero. Red: below zero. Grey: not statistically clear. Hover for the number of months, the separate spells and the value without the 2008 and 2020 crises.</p>
       ${heatHTML(H.heat)}</section>
     <section class="sec"><h2>Studies (${F.count(cards.length)})</h2><div class="cards">${cardsHTML}</div></section>`;
  el.querySelectorAll("[data-f]").forEach(b => b.onclick = () => {
    const key = b.dataset.f, v = b.dataset.v;
    FILTER[key] = FILTER[key] === v ? "" : v;
    pageResearch(el);
  });
}
function timelineHTML(cards) {
  const x0 = 1920, x1 = 2030, pct = y => ((y - x0) / (x1 - x0)) * 100;
  const rows = cards.map(c => {
    const m = /(\d{4})\s*[–-]\s*(\d{4})/.exec(c.sample_period || "");
    const bar = m ? `<span class="bar-s" style="left:${pct(+m[1]).toFixed(2)}%;width:${(pct(+m[2]) - pct(+m[1])).toFixed(2)}%"></span>` : "";
    const dot = c.year ? `<span class="dot-y" style="left:${pct(c.year).toFixed(2)}%" title="${esc(c.title)}"></span>` : "";
    return `<div class="tl-row"><span class="tl-name">${esc(c.authors.split(",")[0])} ${c.year || ""}</span><div class="tl-track">${bar}${dot}</div></div>`;
  }).join("");
  const ticks = [1950, 1980, 2000, 2026].map(y => `<span style="left:${pct(y).toFixed(2)}%">${y}</span>`).join("");
  return `${rows}<div class="tl-axis">${ticks}</div><p class="note">Dot: publication year. Bar: the sample period the study used.</p>`;
}
function cardHTML(c) {
  const tests = c.tests.map(t => `<div class="test"><p class="tname">${esc(t.claim || "")}</p>
      <ul class="verdicts">${t.regions.map(r => `<li><b>${REG[r.region] || r.region}:</b> <span class="${verdictClass(r.verdict)}">${VERDICT_WORD[r.verdict] || r.verdict}</span>${r.estimate != null ? ` · ${F.diff(r.estimate)} (90%: ${F.diff(r.lo90)} to ${F.diff(r.hi90)})` : ""}${r.note ? ` <span class="note">${esc(r.note)}</span>` : ""}</li>`).join("")}</ul></div>`).join("");
  return `<article class="card study"><p class="k">${esc(ROLE[c.use[0]] || "")}${c.use.length > 1 ? ` · ${c.use.slice(1).map(u => ROLE[u]).join(" · ")}` : ""} · ${esc(c.chapter || "")}</p>
    <h3>${esc(c.authors)} ${c.year || ""}</h3><p class="sub">${esc(c.title)}</p>
    <p><b>Claim:</b> ${esc(c.claim)}</p><p><b>How we tested it:</b> ${esc(c.our_test)}</p>${tests || ""}
    <p class="note">Source status: ${esc(c.citation_status)}${c.sample_period ? ` · sample ${esc(c.sample_period)}` : ""}</p></article>`;
}
function heatHTML(cells) {
  const phases = [["Recovery", "Recovery"], ["Expansion", "Overheat"], ["Peak", "Stagflation"], ["Recession", "Reflation"]];
  const assets = [["EQ", "Home equity"], ["BOND", "Government bonds"], ["COMM", "Commodities"], ["GOLD", "Gold"], ["ALT", "Global alternatives (unhedged)"], ["CASHRISK", "Cash versus risky assets"]];
  const bondAsset = r => (r === "IN" ? "BD_L" : "BD_M");
  return Object.keys(REG).map(r => {
    const rows = phases.map(([shown, key]) => {
      const tds = assets.map(([a, label]) => {
        const asset = a === "BOND" ? bondAsset(r) : a;
        const cell = cells.find(c => c.region === r && c.phase === key && c.asset === asset);
        if (!cell) return `<td class="na">n/a</td>`;
        const col = cell.lo90 > 0 ? "h-pos" : cell.hi90 < 0 ? "h-neg" : "h-grey";
        const tip = `${shown}, ${label}: ${F.diff(cell.diff)} (90%: ${F.diff(cell.lo90)} to ${F.diff(cell.hi90)}); ${F.count(cell.n)} months, ${F.count(cell.spells)} separate spells; without 2008-09 and 2020: ${F.diff(cell.ex_crisis)}`;
        return `<td class="${col}" title="${esc(tip)}">${F.diff(cell.diff)}</td>`;
      }).join("");
      return `<tr><th class="l">${shown}</th>${tds}</tr>`;
    }).join("");
    return `<h3>${REG[r]}</h3><div class="scroll"><table class="heat"><thead><tr><th class="l">Phase</th>${assets.map(([, l]) => `<th>${l}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table></div>`;
  }).join("");
}

/* ============================================================================ TODAY */
async function pageToday(el) {
  const T = await J("today");
  const r = T.regions[S.r];
  const probs = ["Recovery", "Expansion", "Peak", "Recession"].map((k, i) => {
    const key = ["Recovery", "Overheat", "Stagflation", "Reflation"][i];
    return `<div class="bar-row"><span class="bl">${k}</span><div class="bar"><i style="width:${(r.probs[key] * 100).toFixed(1)}%"></i></div><span class="bv">${F.weight(r.probs[key])}</span></div>`;
  }).join("");
  const ind = r.indicators;
  const ven = (x, f) => (x == null ? "not available" : f(x));
  const vixLine = `Over 2006–2026, a rule that flags turbulence when the VIX is above ${F.count(25)} had the lowest forecast error for next-month turbulence in all three markets. In the United States that gap is clear against the human phase reading; in Europe and India it is clear against the regime model. A measure of each country's own recent volatility does about as well.`;
  el.innerHTML = header("Today", "Signals as of 27 November 2026. Data cut-off 30 November 2026.") +
    regionTabs("today") +
    `<section class="sec"><div class="g2">
       <div class="card"><h3>Economic phase</h3>
         <p class="light">${esc(r.phase)}${r.phase_clock ? ` <span class="note">(${esc(r.phase_clock)} in the Investment Clock)</span>` : ""}</p>
         ${r.stale ? `<p class="capnote">The growth and inflation readings for India are more than six months old, so today's phase reading is neutral. Probabilities are shown for completeness.</p>` : ""}
         <p class="note">Confidence: ${confidenceWord(r.confidence)} (${F.weight(r.confidence)} for the most likely phase; "high" means at least ${F.share(60)}).</p>
         <div class="bars">${probs}</div>
       </div>
       <div class="card"><h3>Turbulence</h3>
         <p class="light">${F.weight(r.p_turb)} chance of a turbulent month next</p>
         <p class="note">The turbulence probability comes from a regime model fitted to each country's own data. Current VIX: ${ven(r.vix, F.level)}.</p>
         <p class="note">${esc(vixLine)}</p>
       </div>
     </div></section>
     <section class="sec"><h2>Indicators</h2><div class="card"><table class="ind">
       <tr><th class="l">Indicator</th><th>Reading</th><th class="l">What it tells you</th></tr>
       <tr><td class="l">Yield curve, 10-year minus 3-month</td><td>${ven(ind.slope_3m, F.ratio)} points</td><td class="l">Flat or inverted curves have come before slowdowns (Harvey 1989).</td></tr>
       <tr><td class="l">Yield curve, 10-year minus 2-year</td><td>${ven(ind.slope_2y, F.ratio)} points</td><td class="l">The same signal, using the two-year yield.</td></tr>
       <tr><td class="l">Output gap, measured in real time</td><td>${ven(ind.gap, F.ratio)} percent</td><td class="l">How far output runs above (positive) or below trend. ${r.note_gap ? esc(r.note_gap) : ""}</td></tr>
       <tr><td class="l">Taylor-rule gap</td><td>${ven(ind.taylor, F.ratio)} points</td><td class="l">Policy rate against what the Taylor rule suggests (Taylor 1993).</td></tr>
       <tr><td class="l">Stock-bond correlation, 36 months</td><td>${ven(ind.stock_bond_corr, F.ratio)}</td><td class="l">Low or negative correlation means bonds still hedge stocks (Ilmanen 2003).</td></tr>
     </table><p class="note">Not shown: a current CAPE valuation (its data stops in 2023 in the public series) and any output-gap series that is revised later.</p></div></section>`;
}

/* ============================================================================ AI */
let AIMONTH = null;
async function pageAI(el) {
  const E = await J("engine");
  const C = await J("charts");
  window.CHARTS_HEAT = C.heat;
  const log = E.log.filter(x => x.region === S.r);
  if (!AIMONTH || !log.some(x => x.date === AIMONTH)) AIMONTH = log[log.length - 1].date;
  const row = log.find(x => x.date === AIMONTH);
  const tilt = E.tilts_balanced[S.r].find(x => x.date === AIMONTH);
  const agree = E.agreement[S.r].find(x => x.date === AIMONTH);
  const dr = row.drivers.map(d => `<li><b>${esc(d.label)}</b> ${d.coef >= 0 ? "pushes the score up" : "pushes the score down"} (${F.diff(d.coef)})<br><span class="note">${esc(d.meaning)}</span></li>`).join("");
  const tiltRows = tilt ? ["EQ", "BD", "COMM", "GOLD", "ALT", "CASH"].map(k => `<tr><td class="l">${ASSET_LABEL[k]}</td><td>${F.weight(tilt.ai[k])}</td></tr>`).join("") : "";
  const dates = log.map(x => x.date);
  const idx = dates.indexOf(AIMONTH);
  el.innerHTML = header("How the AI decides", "For each month and country: the predicted ranking, the tilt it implies for a Balanced investor, whether the safety gate is open, and why.") +
    regionTabs("ai") +
    `<section class="sec"><div class="card"><div class="pills"><label>Month <select id="mon">${dates.map(d => `<option value="${d}" ${d === AIMONTH ? "selected" : ""}>${monthLabel(d)}</option>`).join("")}</select></label>
       <span class="note">${idx + 1} of ${F.count(dates.length)}</span></div>
       <div class="g3">
         <div><h3>Predicted ranking</h3><p>${esc(row.ranking || "no ranking that month")}</p>
           <p class="note">Phase that month: ${esc(row.phase || "not available")}.</p>
           <p><b>Safety gate:</b> ${row.gate ? "open: the tilt is applied" : "closed: the strategic mix is held"}.</p>
           <p><b>Model agreement:</b> ${agreementWord(agree && agree.agreement)} (${agree && agree.agreement != null ? F.ratio(agree.agreement) : "not available"}). Four models; this is display only and changes no result.</p></div>
         <div><h3>Tilt, Balanced profile</h3><table class="ind">${tiltRows}</table></div>
         <div><h3>Model explanation</h3>${dr ? `<ul class="plain">${dr}</ul>` : `<p class="note">No driver list for this month.</p>`}</div>
       </div>
       <div class="g2" style="margin-top:20px">
         <div><h3>What it means economically</h3><p>${row.drivers.length ? esc(row.drivers[0].meaning) : "No driver to explain this month."}</p></div>
         <div><h3>Historical evidence</h3>${historicalEvidence(row, S.r)}</div>
       </div></div></section>
     <section class="sec"><h2>Gate timeline</h2><div class="card"><div id="gate-plot" class="plot"></div></div></section>
     <section class="sec"><h2>Rank skill against shuffled data</h2><div class="card"><div id="placebo-plot" class="plot"></div>
       <p class="note">Each bar counts how many of the shuffled runs (per country) reached that average rank correlation. The vertical line is the real ranking.</p></div></section>
     <section class="sec"><h2>Decision power by model</h2><div class="scroll">${decisionTable(E.ic)}</div></section>`;
  el.querySelector("#mon").onchange = e => { AIMONTH = e.target.value; pageAI(el); };
  const g = E.gate_monthly.filter(x => x.region === S.r || true);
  const gx = g.filter(x => x.region === S.r).map(x => x.date);
  const gy = g.filter(x => x.region === S.r).map(x => (x.gate ? 1 : 0));
  plot("gate-plot", [{ x: gx, y: gy, type: "bar", marker: { color: "#2F6B9A" }, name: "Gate open" }],
    { yaxis: { range: [0, 1], tickvals: [0, 1], ticktext: ["closed", "open"] }, showlegend: false });
  const pr = E.placebo_runs.filter(x => x.region === S.r).map(x => x.ic);
  const real = E.ic.filter(x => x.region === S.r && x.model === "ensemble")[0];
  plot("placebo-plot", [{ x: pr, type: "histogram", marker: { color: "#B9C4D2" }, name: "Shuffled runs" }],
    { shapes: real ? [{ type: "line", x0: real["mean rank IC"] || real.ic, x1: real["mean rank IC"] || real.ic, y0: 0, y1: 1, yref: "paper", line: { color: "#B45309", width: 2 } }] : [],
      xaxis: { title: "Average rank correlation" }, yaxis: { title: "Runs" }, showlegend: false });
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
  return `<p>In ${esc(row.phase)} months, ${esc(ASSET_LABEL[first] || first)} did ${F.diff(cell.diff)} percentage points a month against its own average (90%: ${F.diff(cell.lo90)} to ${F.diff(cell.hi90)}), over ${F.count(cell.n)} months in ${F.count(cell.spells)} separate spells.</p>`;
}
function decisionTable(ic) {
  const rows = ic.filter(x => x.region === S.r).map(x => `<tr><td class="l">${esc(x.model === "ensemble" ? "Combined (equal weight)" : x.model)}</td><td>${F.ratio(x.ic)}</td><td>${F.ratio(x.t)}</td><td>${F.count(x.months)}</td><td>${F.share(x.hit)}</td><td>${F.share(x.top_hit)}</td></tr>`).join("");
  return `<table><thead><tr><th class="l">Model</th><th>Average rank correlation</th><th>Test value (t)</th><th>Months</th><th>Months with positive rank correlation</th><th>Top pick was the best asset</th></tr></thead><tbody>${rows}</tbody></table>`;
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
function planProfile() {
  const dc = DECLINE_CAP[PLAN.d], hc = HORIZON_CAP[PLAN.h], idx = Math.min(dc, hc);
  let cap = "";
  if (dc < hc) cap = `Your tolerated decline caps the profile at ${PROFILES[idx]}.`;
  else if (hc < dc) cap = `Your horizon caps the profile at ${PROFILES[idx]}.`;
  return { profile: PROFILES[idx], cap };
}
async function pagePlan(el) {
  const I = await J("ips");
  const T = await J("today");
  const E = await J("engine");
  const done = PLAN.r != null && PLAN.h != null && PLAN.d != null;
  const showQ = !done || PLAN.edit;
  const cur = { r: PLAN.r == null ? null : Object.keys(REG).indexOf(PLAN.r), h: PLAN.h, d: PLAN.d };
  const qHTML = QUESTIONS.map((qq, i) => `<div class="card q"><p class="tname">${esc(qq.q)}</p><div class="chips">${qq.opts.map((o, j) =>
    `<button class="${cur[qq.key] === j ? "on" : ""}" data-q="${i}" data-a="${j}">${esc(o)}</button>`).join("")}</div>${qq.note ? `<p class="note">${esc(qq.note)}</p>` : ""}</div>`).join("");
  let bar = "", result = "";
  if (done) {
    const region = PLAN.r, { profile: p, cap } = planProfile();
    const long = PLAN.h === 2;
    bar = `<div class="card profbar"><p><b>${REG[region]}</b> · ${HORIZON_WORD[PLAN.h].toLowerCase()} · ${DECLINE_WORD[PLAN.d]} → <b>${esc(p)}</b></p>
      <button class="btn alt small" id="edit-profile">Edit profile</button></div>
      <p class="note">${esc(PROFILE_LINE[p])}${cap ? " " + esc(cap) : ""}</p>`;
    const rd = I.regions[region], pdata = rd.profiles[p], today = T.regions[region], gate = rd.gate_open, pr = I.profiles[p];
    const agreeToday = E.agreement[region].slice(-1)[0].agreement, confW = today.confidence;
    const clockWord = confW >= 0.6 ? "full" : "reduced";
    const aiWord = !gate ? "none" : (agreeToday != null && agreeToday >= 0.5 ? "full" : "reduced");
    const hist = pdata.history["Buy-and-hold"] || {};
    const warn = pr.maxdd * 0.75;
    const ASSETS6 = ["EQ", "BD", "COMM", "GOLD", "ALT", "CASH"];
    const mixCard = (title, w, base) => `<div class="card mixcard"><h3>${title}</h3><table class="ind">${ASSETS6.map(a => `<tr><td class="l">${ASSET_LABEL[a]}</td><td>${F.weight(w[a])}</td>${base ? `<td class="chg">${F.pp((w[a] - base[a]) * 100)}</td>` : ""}</tr>`).join("")}</table>
      ${base ? `<p class="note">The right-hand figure is the change against the strategic mix, in percentage points (pp).</p>` : `<p class="note">The starting point for every profile.</p>`}</div>`;
    const phaseKey = { Recovery: "Recovery", Expansion: "Overheat", Peak: "Stagflation", Recession: "Reflation" }[today.phase];
    const claims = rd.claims.map(c => `<li>${esc(c.phase)} phase: ${pill(c.verdict)} ${c.phase === today.phase ? `<span class="chip-now">today's phase</span> ` : ""}${c.switched_off_today ? " (the tilt is switched off today) " : ""}<a href="#research?fw=clock">See the study</a></li>`).join("");
    result = `<section class="sec tight"><div class="card"><h3>Growth of ${F.start(region)} over 2006–2026, ${REG[region]}, ${esc(p)} profile</h3>
        <div class="chart-tools"><button class="btn alt small" id="reset-zoom">Reset zoom</button><span class="note">Drag to zoom, double-click to reset.</span></div>
        <div id="wealth-plot" class="plot" style="height:400px"></div>
        <p class="note">Monthly, net of costs, in ${region === "IN" ? "rupees" : region === "EU" ? "euros" : "dollars"}. Display arithmetic only: the start amount times the frozen growth of 1.</p></div></section>
      <section class="sec tight"><div class="g3 mixgrid">${mixCard("Strategic mix", pdata.saa)}${long ? "" : mixCard("Today: Clock rules", pdata.clock, pdata.saa) + mixCard("Today: AI with safety gate", pdata.ai, pdata.saa)}</div>
        ${long ? `<p class="capnote" style="background:var(--tint);color:var(--ink)">For horizons over 10 years, short-term tilts add little; stick to the strategic mix and rebalance.</p>` : ""}</section>
      ${long ? "" : `<section class="sec tight"><div class="card"><h3>Why the tilt</h3><p class="note" style="margin:0 0 12px"><span class="chip-now">${esc(today.phase)} now: ${F.weight(today.probs[phaseKey])} probability</span></p>
        <p>Claims behind the phase tilt, for ${REG[region]}:</p><ul class="plain">${claims}</ul></div></section>`}
      <section class="sec tight"><div class="card"><h3>Drawdown monitor</h3>
        <table class="ind"><tr><th class="l">State</th><th class="l">Meaning</th></tr>
        <tr><td class="l">Normal</td><td class="l">Losses from the peak are smaller than ${F.pct(warn)}.</td></tr>
        <tr><td class="l">Warning</td><td class="l">Losses reach ${F.pct(warn)} (${F.share(75)} of the limit).</td></tr>
        <tr><td class="l">Breach</td><td class="l">Losses reach ${F.pct(pr.maxdd)} (the limit).</td></tr></table>
        <p class="note">This is a risk-monitoring threshold, not a guarantee. Your live state needs your holdings, which this site does not see.</p>
        <p><b>History for this profile in this country:</b> the strategic mix's worst drawdown was ${F.pct(hist.maxdd)}, and it breached the limit in ${F.share(hist.breach)} of months.</p></div></section>
      ${long ? "" : `<section class="sec tight"><div class="card"><h3>Conviction</h3><p>Clock tilt: <b>${esc(clockWord)}</b> (phase confidence ${confidenceWord(confW)}). AI tilt: <b>${esc(aiWord)}</b> (safety gate ${gate ? "open" : "closed"}; model agreement ${agreementWord(agreeToday)}).</p>
        <p class="note">Conviction comes from frozen states only: whether the gate is open, how confident the phase reading is, and whether the four models agree.</p></div></section>`}`;
  }
  el.innerHTML = header("Your plan", "Answer three questions and see a strategic mix, today's tilt and the monitoring thresholds for your profile. Educational, not investment advice.") +
    (showQ ? `<div class="qgrid">${qHTML}</div>` : bar) + result;
  if (done && !showQ) {
    const C = await J("charts");
    const reg = PLAN.r, p = planProfile().profile;
    const sets = C.wealth[`${reg}|${p}`];
    const keep = PLAN.h === 2 ? ["Strategic mix", "Permanent Portfolio (Browne)", "All Weather (Bridgewater-style)"] :
      ["Strategic mix", "Clock rules", "AI with safety gate", "Permanent Portfolio (Browne)", "All Weather (Bridgewater-style)"];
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
  if (ed) ed.onclick = () => { PLAN.edit = true; pagePlan(el); };
  el.querySelectorAll("[data-q]").forEach(b => b.onclick = () => {
    const qq = QUESTIONS[+b.dataset.q], j = +b.dataset.a;
    PLAN[qq.key] = qq.key === "r" ? qq.vals[j] : j;
    if (qq.key === "r") S.r = PLAN.r;
    if (PLAN.r != null && PLAN.h != null && PLAN.d != null) PLAN.edit = false;
    pagePlan(el);
  });
}

/* ============================================================================ METHODS */
async function pageMethods(el) {
  const M = await J("methods");
  const timeline = `<svg viewBox="0 0 960 150" class="timeline-svg" role="img" aria-label="Timeline from data cut-off to holding month">
    <g font-family="Inter, sans-serif" font-size="13">
      <rect x="10" y="30" width="170" height="60" rx="10" fill="#E3EAF4"/><text x="95" y="56" text-anchor="middle">Data cut-off</text><text x="95" y="76" text-anchor="middle">each series as known that day</text>
      <rect x="205" y="30" width="170" height="60" rx="10" fill="#E3EAF4"/><text x="290" y="56" text-anchor="middle">Decision date</text><text x="290" y="76" text-anchor="middle">second-to-last trading day</text>
      <rect x="400" y="30" width="170" height="60" rx="10" fill="#E3EAF4"/><text x="485" y="56" text-anchor="middle">Trade at close</text><text x="485" y="76" text-anchor="middle">last trading day of the month</text>
      <rect x="595" y="30" width="170" height="60" rx="10" fill="#E3EAF4"/><text x="680" y="56" text-anchor="middle">Holding month</text><text x="680" y="76" text-anchor="middle">the next calendar month</text>
      <rect x="790" y="30" width="160" height="60" rx="10" fill="#E3EAF4"/><text x="870" y="56" text-anchor="middle">Next decision</text><text x="870" y="76" text-anchor="middle">the holding month is known</text>
      <line x1="180" y1="60" x2="205" y2="60" stroke="#2F6B9A" stroke-width="2"/><line x1="375" y1="60" x2="400" y2="60" stroke="#2F6B9A" stroke-width="2"/>
      <line x1="570" y1="60" x2="595" y2="60" stroke="#2F6B9A" stroke-width="2"/><line x1="765" y1="60" x2="790" y2="60" stroke="#2F6B9A" stroke-width="2"/>
      <text x="10" y="120" font-size="12">Publication lags: monthly releases one month, quarterly releases two months, surveys on their release date. A figure is used only once its release date has passed.</text>
    </g></svg>`;
  const vint = `<div class="scroll"><table class="ind"><tr><th class="l">Country</th><th class="l">Series type</th><th class="l">Examples</th></tr>
    <tr><td class="l">United States</td><td class="l">First release, from the St. Louis Fed vintage archive</td><td class="l">GDP, prices, payrolls, unemployment, industrial output, the Chicago activity index</td></tr>
    <tr><td class="l">Euro area</td><td class="l">Latest vintage, with publication lags applied</td><td class="l">Economic sentiment, industry confidence, inflation, GDP (Eurostat)</td></tr>
    <tr><td class="l">India</td><td class="l">Latest vintage, with publication lags applied</td><td class="l">Industrial production and prices (IMF), leading indicator (OECD)</td></tr></table></div>
    <p class="note">For the euro area and India, a figure revised later is used in its revised form. That is a real look-ahead risk, stated plainly.</p>`;
  const strat = `<div class="scroll"><table class="ind"><tr><th class="l">Name on this site</th><th class="l">What it is</th></tr>${M.strategies.map(x => `<tr><td class="l">${esc(x.name)}</td><td class="l">${esc(x.what)}</td></tr>`).join("")}</table></div>`;
  const phases = `<div class="scroll"><table class="ind"><tr><th class="l">Phase on this site</th><th class="l">Investment Clock term</th></tr>${M.phases.map(x => `<tr><td class="l">${esc(x.name)}</td><td class="l">${esc(x.clock)}</td></tr>`).join("")}</table></div>`;
  el.innerHTML = header("Methods and limits", "How the numbers were made, what is a proxy, and what the site cannot tell you.") +
    `<p class="note">${esc(M.footnote)}</p>` +
    `<section class="sec"><h2>Information and trading timeline</h2><div class="card">${timeline}</div></section>
     <section class="sec"><h2>Where each macro series comes from</h2><div class="card">${vint}</div></section>
     <section class="sec"><h2>Proxies</h2><div class="card"><ul class="plain">
       <li>India's output gap is the leading-indicator deviation from its 36-month average, a proxy.</li>
       <li>India's Taylor-rule gap uses that proxy and the inflation series, which is stale in recent months.</li>
       <li>India has one cash line, the 3-month interbank rate; the 10-year G-Sec index is the bond line.</li>
       <li>Euro-area output gap is measured in real time from quarterly GDP; the leading indicator covers four large economies.</li>
       <li>Government bond returns for Germany are built from yields (2y, 5y, 10y).</li>
     </ul></div></section>
     <section class="sec"><h2>Names on this site</h2><div class="g2"><div>${strat}</div><div>${phases}</div></div></section>
     <section class="sec"><div class="card"><h3>Limits</h3><ul class="plain">
       <li>All results are over one 20-year period and three countries. A null result is a valid result.</li>
       <li>The safety gate, the Clock tilts and the AI ranking are switched on by rules fixed before the results; they are not tuned.</li>
       <li>Deflated Sharpe ratios correct for the number of variants tried; none of the new strategies clears the threshold.</li>
       <li>Educational, not investment advice. Past performance does not predict future results.</li>
     </ul></div></section>`;
}

/* ============================================================================ ROUTER */
const PAGE_FN = { home: pageHome, research: pageResearch, today: pageToday, ai: pageAI, plan: pagePlan, methods: pageMethods };
async function render() {
  const page = currentPage();
  document.querySelectorAll("#nav a").forEach(a => a.classList.toggle("on", a.dataset.nav === page));
  const el = document.getElementById("page");
  el.innerHTML = `<div class="loading">Loading…</div>`;
  try {
    await PAGE_FN[page](el);
    document.getElementById("status").textContent = "Data cut-off 30 Nov 2026";
  } catch (e) {
    el.innerHTML = `<p class="capnote">Something did not load (${esc(e.message)}). Please reload.</p>`;
    document.getElementById("status").textContent = "Error";
  }
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", render);
window.addEventListener("load", render);
