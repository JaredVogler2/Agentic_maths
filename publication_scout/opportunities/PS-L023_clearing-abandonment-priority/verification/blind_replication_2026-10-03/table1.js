'use strict';
const { solve, P, C1, C2, Q } = require('./q.js');
const fs = require('fs');
// Parameters read from Table 1 of hal-03824928 (author version, full text via pdftotext), four decimals as exact rationals.
const cases = {
  'w1>w2': { mu1: '0.7146', mu2: '0.8717', g1: '0.4053', g2: '0.4541', w1: '0.6819', w2: '0.5551' },
  'mu1>mu2': { mu1: '0.1426', mu2: '0.1243', g1: '0.7188', g2: '0.4059', w1: '0.3377', w2: '0.3787' },
  'g1>g2': { mu1: '0.3900', mu2: '0.3413', g1: '0.7804', g2: '0.6238', w1: '0.7225', w2: '0.8112' },
};
const N = +(process.argv[2] || 40);
const out = {}; let checked = 0;
for (const [name, c] of Object.entries(cases)) {
  const p = P(c); const t0 = Date.now();
  const s = solve(p, N, N);
  const viol = [];
  for (let a = 1; a <= N; a++) for (let b = 1; b <= N; b++) { checked++; const d = s.D.get(s.key(a, b)); if (d.sign() < 0) viol.push([a, b, d]); }
  viol.sort((x, y) => (x[0] + x[1]) - (y[0] + y[1]) || x[0] - y[0]);
  const first = viol.length ? viol[0][0] + viol[0][1] : null;
  out[name] = { C1: C1(p).toString(), C1f: C1(p).toNumber(), C2f: C2(p).toNumber(), nviol: viol.length,
    firstLevel: viol.filter(v => v[0] + v[1] === first).map(v => [v[0], v[1], v[2].toNumber()]),
    first10: viol.slice(0, 10).map(v => [v[0], v[1], v[2].toNumber()]), secs: (Date.now() - t0) / 1000,
    D11: s.D.get(s.key(1, 1)).toNumber() };
  console.log(name, JSON.stringify(out[name]));
}
console.log('Delta values checked:', checked);
fs.writeFileSync(`table1_N${N}.json`, JSON.stringify(out, null, 1));
