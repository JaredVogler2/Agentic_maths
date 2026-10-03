'use strict';
// F02 slice: gamma1=gamma2=1, w2=1, grid M13 x M13 x W15 plus boundary points; reduced domain
// D' = [0..NB]^2 U {min<=2, max<=NE} (a subset of F02's D=[0..80]^2 U {min<=2,max<=800}).
// Claims checked on a deterministic subsample: (C)-true => Delta>=0 on D'; ties only at (1,1) and iff C2 tight;
// C2-false => first violation (1,1).
const { solve, P, Q } = require('./q.js');
const fs = require('fs');
const M13 = ['1/8', '1/4', '1/3', '1/2', '2/3', '3/4', '1', '4/3', '3/2', '2', '3', '4', '8'];
const W15 = ['1/4', '1/3', '1/2', '2/3', '3/4', '4/5', '9/10', '1', '10/9', '5/4', '4/3', '3/2', '2', '3', '4'];
const NB = +(process.argv[2] || 20), NE = +(process.argv[3] || 200), STRIDE = +(process.argv[4] || 23), OFF = +(process.argv[5] || 0);
const pts = new Map(); const one = Q.of(1);
for (const m1 of M13) for (const m2 of M13) for (const w of W15) { if (m1 === m2 && w === '1') continue; const k = [Q.of(m1), Q.of(m2), Q.of(w)]; pts.set(k.map(String).join(','), k); }
for (const m1 of M13) for (const m2 of M13) { if (m1 === m2) continue; const a = Q.of(m1), b = Q.of(m2);
  const x = b.div(a), y = b.add(one).div(a.add(one)); const ws = x.cmp(y) >= 0 ? x : y;
  for (const s of ['0', '1/1000', '1/100', '-1/100']) { const w = ws.mul(one.add(Q.of(s))); const k = [a, b, w]; pts.set(k.map(String).join(','), k); } }
const all = [...pts.values()];
console.log('distinct grid points generated:', all.length);
const inDom = (x, y) => (x <= NB && y <= NB) || (Math.min(x, y) <= 2);
const res = { NB, NE, STRIDE, OFF, total: all.length, sampled: 0, deltas: 0, Ctrue: 0, CtrueViol: 0, ties: 0, tiesNot11: 0, tieIffC2tight_bad: 0,
  Cfalse: 0, CfalseViolInD: 0, C2false: 0, C2false_first11: 0, CfalseFirstEdge: 0, CfalseFirstInterior: 0, minPosCtrue: null, bad: [] };
const t0 = Date.now();
for (let i = OFF; i < all.length; i += STRIDE) {
  const [a, b, w] = all[i]; const p = { mu1: a, mu2: b, g1: one, g2: one, w1: w, w2: one };
  const c1 = w.mul(a).cmp(b) >= 0, c2s = w.mul(a.add(one)).cmp(b.add(one)); const Ct = c1 && c2s >= 0;
  const s = solve(p, NE, NE, inDom); res.sampled++;
  let minD = null, minAt = null, zeros = [], first = null;
  for (const [x, y] of s.states) { if (x < 1 || y < 1) continue; res.deltas++; const d = s.D.get(s.key(x, y));
    if (d.sign() === 0) zeros.push([x, y]);
    if (minD === null || d.cmp(minD) < 0) { minD = d; minAt = [x, y]; }
    if (d.sign() < 0 && first === null) first = [x, y]; } // states sorted by n1+n2
  if (Ct) { res.Ctrue++; if (minD.sign() < 0) { res.CtrueViol++; res.bad.push(['CtrueViol', all[i].map(String), minAt]); }
    if (zeros.length) { res.ties++; if (zeros.some(z => z[0] !== 1 || z[1] !== 1)) res.tiesNot11++; }
    if ((zeros.length > 0) !== (c2s === 0)) { res.tieIffC2tight_bad++; res.bad.push(['tie/C2tight mismatch', all[i].map(String)]); }
    if (minD.sign() > 0) { const v = minD.toNumber(); if (res.minPosCtrue === null || v < res.minPosCtrue) res.minPosCtrue = v; } }
  else { res.Cfalse++; if (first) { res.CfalseViolInD++; if (Math.min(...first) <= 2) res.CfalseFirstEdge++; else res.CfalseFirstInterior++; }
    if (c2s < 0) { res.C2false++; if (first && first[0] === 1 && first[1] === 1) res.C2false_first11++; else res.bad.push(['C2false not first at (1,1)', all[i].map(String), first]); } }
  if (res.sampled % 10 === 0) { fs.writeFileSync(`f02_slice_NB${NB}_NE${NE}_s${STRIDE}_o${OFF}.json`, JSON.stringify(res, null, 1)); console.log('progress', res.sampled, ((Date.now() - t0) / 1000).toFixed(0) + 's'); }
}
fs.writeFileSync(`f02_slice_NB${NB}_NE${NE}_s${STRIDE}_o${OFF}.json`, JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
