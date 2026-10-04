// Red-team random cross-check (claims 2-4, 9): brute force over all orders (small) vs inside-out V enumeration vs
// Pareto-dominance DP, exact rationals (common denominator D).  Checks Property 1, Property 3 (all optima V-shaped),
// Thm 1(i) (1<m<n for optima), every optimum in V_II (necessary condition), Thm 3(i) on V_II members (exact integer
// form, with rationals u=bu/D, v=bv/D:  u^(n-m) < v^m  <=>  bu^(n-m) D^m < bv^m D^(n-m)), and P4.
import { B, F_recurrence, F_window, isV, vShapesInsideOut, inVII_literal, inVII_swaps, paretoDP, bruteForceFull, rng } from './core.mjs';

const seed = Number(process.argv[2] || 1004);
const nInst = Number(process.argv[3] || 300);
const R = rng(seed);
const ri = (lo, hi) => lo + Math.floor(R() * (hi - lo + 1));
let stats = { inst: 0, bf: 0, bfOrders: 0, mismatch: 0, p1fail: 0, p3fail: 0, t1fail: 0, notInVII: 0, litSwapDis: 0,
  thm3VIIviol: 0, viiMembers: 0, p4viol: 0, p4checked: 0, p4outsideL1: 0, uniqueUpToMirror: 0, multiOpt: 0, dpCountMis: 0 };
function sample() {
  const type = ri(0, 4);
  const N = type === 0 ? ri(4, 8) : ri(5, 14); // number of coefficients incl. a_0
  let D, b;
  const distinct = (arr) => new Set(arr.map(String)).size === arr.length;
  for (;;) {
    if (type === 0 || type === 1) { D = 1n; b = Array.from({ length: N }, () => B(ri(2, 99))); }
    else if (type === 2) { D = 10n; b = Array.from({ length: N }, () => B(ri(11, 30))); }            // a in (1,3]
    else if (type === 3) { D = 100n; b = Array.from({ length: N }, () => B(ri(101, 150))); }         // a in (1,1.5]
    else { D = 7n; b = Array.from({ length: N }, () => B(ri(8, 7 * 40))); }                         // a in (1,40]
    if (distinct(b)) break;
  }
  return { D, b, type };
}
for (let it = 0; it < nInst; it++) {
  const { D, b, type } = sample();
  stats.inst++;
  const N = b.length; const mx = b.reduce((x, y) => (x > y ? x : y)); const rest = b.filter((x) => x !== mx);
  const n = rest.length;
  // V enumeration
  let best = null, opts = [];
  const u = rest.reduce((x, y) => (x < y ? x : y)), v = rest.reduce((x, y) => (x > y ? x : y));
  for (const s of vShapesInsideOut(rest)) {
    const f = F_window(s, D);
    if (best === null || f < best) { best = f; opts = [s]; } else if (f === best) opts.push(s);
    const l = inVII_literal(s, D), w = inVII_swaps(s, D);
    if (l !== w) stats.litSwapDis++;
    if (l) {
      stats.viiMembers++;
      let m = s.indexOf(u) + 1;
      const okL = u ** B(n - m) * D ** B(m) < v ** B(m) * D ** B(n - m);
      const okU = u ** B(m - 1) * D ** B(n - m + 1) < v ** B(n - m + 1) * D ** B(m - 1);
      if (!(okL && okU)) stats.thm3VIIviol++;
    }
  }
  for (const s of opts) {
    if (!inVII_swaps(s, D)) stats.notInVII++;
    const m = s.indexOf(u) + 1; if (!(1 < m && m < n)) stats.t1fail++;
    // P4: two largest of positions at the two ends
    const srt = [...rest].sort((x, y) => (x > y ? -1 : 1));
    stats.p4checked++;
    const ends = new Set([String(s[0]), String(s[n - 1])]);
    if (!(ends.has(String(srt[0])) && ends.has(String(srt[1])))) { stats.p4viol++; console.log('P4 VIOLATION', D, b.join(','), s.join(',')); }
    // L1 range: n - 3 <= c1  <=> (n-3) D <= c1num
    if (B(n - 3) * D > srt[0]) stats.p4outsideL1++;
  }
  if (opts.length === 2) stats.uniqueUpToMirror++; else stats.multiOpt++;
  // Pareto DP (count-safe) must agree on opt and count
  const pd = paretoDP(rest, D);
  if (pd.opt !== best) stats.mismatch++;
  if (pd.count !== B(opts.length)) stats.dpCountMis++;
  // brute force over all orders for N <= 8
  if (N <= 8) {
    const bf = bruteForceFull(b, D);
    stats.bf++; stats.bfOrders += bf.cnt;
    if (bf.opt !== best) stats.mismatch++;
    if (!bf.arg.every((s) => s[0] === mx)) stats.p1fail++;
    if (!bf.arg.every((s) => isV(s.slice(1)))) stats.p3fail++;
    if (bf.arg.length !== opts.length) stats.mismatch++;
  }
}
console.log(`seed=${seed}`, JSON.stringify(stats));
