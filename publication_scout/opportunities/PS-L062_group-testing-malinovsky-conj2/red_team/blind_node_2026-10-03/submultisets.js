'use strict';
// Diagnostic: OPT vs GPTA* (Def.1) on every sub-multiset (i copies of 3/10, j copies of 3/8), i<=4, j<=3.
const L = require('./lib.js'); const { parse, str, dec, sub, eq, cmp } = L;
let checked = 0, strict = 0, bad = 0;
for (let i = 0; i <= 4; i++) for (let j = 0; j <= 3; j++) {
  if (i + j === 0) continue;
  const ps = [...Array(i).fill(parse('3/10')), ...Array(j).fill(parse('3/8'))];
  const o = L.OPT(ps), g = L.GPTAstar(ps).value; checked++;
  if (cmp(o, g) > 0) bad++;
  const d = sub(g, o); if (!eq(o, g)) strict++;
  console.log(`(#3/10=${i}, #3/8=${j}) N=${i + j}: OPT=${str(o)} GPTA*=${str(g)} gap=${str(d)}${eq(o, g) ? '' : '  <-- OPT < GPTA*'}`);
}
console.log(`sub-multisets checked: ${checked}; with OPT<GPTA*: ${strict}; with OPT>GPTA* (impossible, must be 0): ${bad}`);
process.exit(bad ? 1 : 0);
