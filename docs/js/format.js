/* The ONE place numbers are turned into text (D63). Every page uses these; none formats its own.
   Each string produced is logged in window.FMT_LOG so docs/check_site.py can verify that every number
   on screen came through here. */
"use strict";
window.F = (() => {
  const MINUS = "−";
  const LOG = (window.FMT_LOG = new Set());
  const ok = x => typeof x === "number" && isFinite(x);
  const NA = "–";
  const out = s => { LOG.add(s); return s; };
  const START = 1000000;                          // $1,000,000 · €1,000,000 · ₹10,00,000
  const SYM = { US: "$", EU: "€", IN: "₹" };

  // fixed decimals with the true minus sign; sign=true adds "+" to positive values
  function num(x, d, sign) {
    if (!ok(x)) return NA;
    const a = Math.abs(x).toFixed(d);
    const zero = Number(a) === 0;
    return (x < 0 && !zero ? MINUS : sign && !zero ? "+" : "") + a;
  }
  const group = (v, r) => v.toLocaleString(r === "IN" ? "en-IN" : "en-US");

  return {
    MINUS, START, NA, ok,
    // percentages already in percent units: 1 decimal. chg = signed (returns, drawdowns, changes)
    pct: x => ok(x) ? out(num(x, 1, false) + "%") : NA,
    chg: x => ok(x) ? out(num(x, 1, true) + "%") : NA,
    // portfolio weights and probabilities, given as fractions: whole percent
    weight: x => ok(x) ? out(num(x * 100, 0, false) + "%") : NA,
    // shares and limits already in percent units that are weights or probabilities: whole percent
    share: x => ok(x) ? out(num(x, 0, false) + "%") : NA,
    shareRange: (a, b) => out(a === b ? `${a}%` : `${a}–${b}%`),
    // monthly framework numbers (percent per month): "+1.02% a month", range "0.47% to 1.99%"
    month: x => ok(x) ? out(out(num(x, 2, true) + "%") + " a month") : NA,
    range: (a, b) => (ok(a) && ok(b)) ? out(out(num(a, 2, false) + "%") + " to " + out(num(b, 2, false) + "%")) : NA,
    pp: x => ok(x) ? out(out(num(x, 1, true)) + " pp") : NA,                   // percentage points
    ppc: x => ok(x) ? out(out(num(x, 2, true)) + " pp") : NA,                 // change in percentage points, 2 decimals
    ppu: x => ok(x) ? out(out(num(x, 2, false)) + " pp") : NA,                // a reading in percentage points
    rate: x => ok(x) ? out(num(x, 2, false) + "%") : NA,                      // yields and policy rates, 2 decimals
    price: x => ok(x) ? out(Math.abs(x) >= 1000 ? Math.round(x).toLocaleString("en-US") : num(x, 2, false)) : NA,
    fx: (x, d) => ok(x) ? out(num(x, d, false)) : NA,
    mo: x => ok(x) ? out(num(x, 2, false) + "%") : NA,                      // an unsigned monthly difference, 2 decimals
    ratio: x => ok(x) ? out(num(x, 2, false)) : NA,          // Sharpe, correlations, skew
    diff: x => ok(x) ? out(num(x, 2, true)) : NA,            // Sharpe differences
    brier: x => ok(x) ? out(num(x, 3, true)) : NA,           // Brier differences are small
    bps: x => ok(x) ? out(num(x, 0, false)) : NA,
    bpsDiff: x => ok(x) ? out(num(x, 0, true)) : NA,
    level: x => ok(x) ? out(num(x, 1, false)) : NA,          // survey and leading-indicator levels
    spell: x => ok(x) ? out(num(x, 1, false)) : NA,          // average months per spell
    count: x => ok(x) ? out(Math.round(x).toLocaleString("en-US")) : NA,
    // money: display arithmetic only (start × frozen NAV), nearest 5,000
    money: (r, nav) => ok(nav) ? out(SYM[r] + group(Math.round(START * nav / 5000) * 5000, r)) : NA,
    start: r => out(r === "IN" ? "₹10 lakh" : SYM[r] + group(START, r)),
    compact: (r, nav) => {                                   // chart axes only
      const v = START * nav;
      return out(r === "IN" ? `₹${+(v / 1e5).toFixed(0)}L` : `${SYM[r]}${+(v / 1e6).toFixed(1)}m`);
    },
  };
})();
