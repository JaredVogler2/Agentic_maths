// Red-team check of claims 1, 2, 4: S1 Examples 1-5 (values, optimal sequences, |V_I|, |V_II|), Theorem 3(i).
import { B, F_recurrence, F_window, isV, vShapesInsideOut, inVII_literal, inVII_swaps, paretoDP, bruteForceFull, rng } from './core.mjs';

const EX = [
  { name: 'Ex1', a: [10, 9, 8, 7, 6, 5, 4, 3, 2], opt: '473945', vii: 20, vi: 128,
    seqs: [[10, 9, 6, 5, 2, 3, 4, 7, 8], [10, 8, 7, 4, 3, 2, 5, 6, 9]] },
  { name: 'Ex2', a: [16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2], opt: '1511666077882', vii: 1066, vi: 8192,
    seqs: [[16, 15, 12, 11, 8, 7, 4, 3, 2, 5, 6, 9, 10, 13, 14], [16, 14, 13, 10, 9, 6, 5, 2, 3, 4, 7, 8, 11, 12, 15]] },
  { name: 'Ex3', a: [17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2], opt: '23947081624255', vii: 2060, vi: 16384,
    seqs: [[17, 16, 13, 12, 9, 8, 5, 4, 2, 3, 6, 7, 10, 11, 14, 15], [17, 15, 14, 11, 10, 7, 6, 3, 2, 4, 5, 8, 9, 12, 13, 16]] },
  { name: 'Ex4', a: [97, 92, 87, 82, 65, 45, 37, 32, 28, 27, 26, 22, 19, 14, 3], opt: '8.022563e20', vii: 1214, vi: 8192,
    seqs: [[97, 92, 65, 45, 28, 27, 19, 14, 3, 22, 26, 32, 37, 82, 87], [97, 87, 82, 37, 32, 26, 22, 3, 14, 19, 27, 28, 45, 65, 92]] },
  { name: 'Ex5', a: [95, 90, 82, 77, 75, 72, 70, 68, 62, 60, 56, 41, 29, 26, 20, 12], opt: '2.311223e25', vii: 3380, vi: 16384,
    seqs: [[95, 90, 75, 70, 62, 60, 29, 26, 12, 20, 41, 56, 68, 72, 77, 82], [95, 82, 77, 72, 68, 56, 41, 20, 12, 26, 29, 60, 62, 70, 75, 90]] },
];
const D = 1n;
const sci = (x) => { const s = x.toString(); return s[0] + '.' + s.slice(1, 7) + 'e' + (s.length - 1); }; // truncation
const sciR = (x) => { const s = x.toString(); const e = s.length - 1; const head = BigInt(s.slice(0, 8)); const r = (head + 5n) / 10n; const t = r.toString(); return t[0] + '.' + t.slice(1) + 'e' + e; };
let objs = 0;
for (const ex of EX) {
  const all = ex.a.map(B);
  const mx = all.reduce((x, y) => (x > y ? x : y));
  const rest = all.filter((x) => x !== mx);
  // enumerate all V-shapes
  let best = null, opts = [], nVI = 0, nVIIlit = 0, nVIIsw = 0, disagree = 0, idmis = 0, thm3viol_all = 0, thm3viol_VII = 0;
  const n = rest.length;
  const u = rest.reduce((x, y) => (x < y ? x : y)), v = rest.reduce((x, y) => (x > y ? x : y));
  for (const s of vShapesInsideOut(rest)) {
    nVI++;
    if (!isV(s)) throw new Error('generator produced non-V');
    const f = F_window(s, D);
    if (nVI <= 300 && f !== F_recurrence([mx, ...s], D)) idmis++;
    if (best === null || f < best) { best = f; opts = [s]; } else if (f === best) opts.push(s);
    const l = inVII_literal(s, D), w = inVII_swaps(s, D);
    if (l) nVIIlit++; if (w) nVIIsw++; if (l !== w) disagree++;
    let m = 1; for (let i = 0; i < n; i++) if (s[i] === u) m = i + 1;
    // Thm 3(i): d_n < m < g_n  <=>  u^(n-m) < v^m  and  u^(m-1) < v^(n-m+1)   (u,v integers here)
    const ok = (m < n ? u ** B(n - m) < v ** B(m) : true) && (m >= 1 ? u ** B(m - 1) < v ** B(n - m + 1) : true);
    const okStrictLower = u ** B(n - m) < v ** B(m);
    if (!(okStrictLower && u ** B(m - 1) < v ** B(n - m + 1))) { thm3viol_all++; if (l) thm3viol_VII++; }
  }
  objs += nVI;
  const pd = paretoDP(rest, D);
  const printedSeqsOK = ex.seqs.every((q) => opts.some((o) => o.join() === q.slice(1).join()) && q[0] === Number(mx));
  const optStr = best.toString();
  console.log(`${ex.name}: n(positions)=${n} |V_I|=${nVI} (print ${ex.vi}) opt=${optStr} sci=${sci(best)}/${sciR(best)} (print ${ex.opt}) ` +
    `#opt V-shapes=${opts.length} printed pair matches=${printedSeqsOK} |V_II| literal(17/18)=${nVIIlit} swaps=${nVIIsw} (print ${ex.vii}) ` +
    `literal-vs-swap disagreements=${disagree} recurrence-vs-window mismatches(first 300)=${idmis} ` +
    `ParetoDP opt=${pd.opt === best} count=${pd.count} maxFront=${pd.maxFront} | Thm3(i) violators: all V=${thm3viol_all}, in V_II=${thm3viol_VII}`);
}
console.log(`V-shapes evaluated: ${objs}`);

// Brute force over all 9! orders of Example 1 (full list incl. a_0): Properties 1-3 and the optimum
{
  const all = EX[0].a.map(B);
  const t0 = Date.now();
  const bf = bruteForceFull(all, 1n);
  const p1 = bf.arg.every((s) => s[0] === 10n);
  const p3 = bf.arg.every((s) => isV(s.slice(1)));
  console.log(`Ex1 brute force: ${bf.cnt} orders, opt=${bf.opt} (#argmin ${bf.arg.length}), Property1=${p1}, V-shaped(positions 1..n)=${p3}, ` +
    `argmins=${bf.arg.map((s) => s.join(',')).join(' | ')} [${Date.now() - t0} ms]`);
}

// Theorem 3(i) literal counterexample from the discovery claim: increasing order (10,2,3,...,9)
{
  const s = [2, 3, 4, 5, 6, 7, 8, 9].map(B); const n = 8; const m = 1; const u = 2n, v = 9n;
  console.log(`Thm3 literal: (10,2..9) is V-shaped=${isV(s)}, m=1, d_n<m <=> 2^(7) < 9^1 : ${u ** 7n < v ** 1n}  -> violates d_n<m: ${!(u ** 7n < v ** 1n)}; ` +
    `d_n(float, info only)=${(8 * Math.log(2) / (Math.log(2) + Math.log(9))).toFixed(4)}`);
}

// Negative controls: (i) every transposition of each printed optimum is strictly worse; (ii) mutated (17) with
// shifted index changes some count; (iii) mutated objective (C_0 = a_{pi_0}) changes Example 1 optimum.
{
  let checked = 0, notWorse = 0;
  for (const ex of EX) for (const q of ex.seqs) {
    const pos = q.slice(1).map(B); const f = F_window(pos, 1n);
    for (let i = 0; i < pos.length; i++) for (let j = i + 1; j < pos.length; j++) {
      const t = [...pos]; [t[i], t[j]] = [t[j], t[i]]; checked++; if (F_window(t, 1n) <= f) notWorse++;
    }
  }
  console.log(`NegControl transpositions of printed optima: ${checked} checked, ${notWorse} not strictly worse (expect 0)`);
  // mutated V_II: require strict > in (17) and strict < in (18) -> must not exceed; shifted-index mutant
  const all = EX[0].a.map(B); const rest = all.filter((x) => x !== 10n);
  let mut = 0;
  for (const s of vShapesInsideOut(rest)) {
    const n = s.length; let m = 0; for (let i = 1; i < n; i++) if (s[i] < s[m]) m = i;
    if (!(0 < m && m < n - 1)) continue;
    // mutant: compare with swap of min and the element two places to the right (wrong neighbour)
    if (m + 2 < n) { const f = F_window(s, 1n); const t = [...s]; [t[m], t[m + 2]] = [t[m + 2], t[m]]; const t2 = [...s]; [t2[m - 1], t2[m]] = [t2[m], t2[m - 1]]; if (F_window(t, 1n) >= f && F_window(t2, 1n) >= f) mut++; }
  }
  console.log(`NegControl mutated V_II test (wrong neighbour) on Ex1: count=${mut} (true 20; must differ)`);
  // mutant objective: C_0 = a_first (i.e. first job takes 'a' instead of 1)
  let bestM = null;
  for (const s of vShapesInsideOut(rest)) { const full = [10n, ...s]; let C = 10n, tot = 10n; for (let j = 1; j < full.length; j++) { C = 1n + full[j] * C; tot += C; } if (bestM === null || tot < bestM) bestM = tot; }
  console.log(`NegControl mutant objective (C_0 = a_{pi_0}): Ex1 opt=${bestM} (must differ from 473945)`);
}
