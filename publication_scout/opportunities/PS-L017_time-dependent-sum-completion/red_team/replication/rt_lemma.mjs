// Red-team check of Lemma L1 (F06) and of a strengthened form, exact BigInt rationals.
// Setting (L1 proof): V-shaped positions a_1..a_n with c_1 at n and c_2 at n-1 (P4-violating); y = a_1; M = a_2..a_{n-2}.
// Swap identity: F(x') - F(x) = (c_2 - y)(A - (1+c_1)B), A = sum_{t=0}^{m} prefix products of M, B = same for suffixes.
// L1: n-3 <= c_1  => A < (1+c_1)B (swap strictly improves).
// Strengthened (red team): c_1 >= sum_{t=1}^{m} u^{-t}, u = min(M)  => A < (1+c_1)B.
//   Proof: A = P sum_t 1/s_t, B = P sum_t 1/p_t;  sum_t 1/s_t <= 1 + sum_{t>=1} u^{-t} <= 1 + c_1 < (1+c_1) sum_t 1/p_t
//   (the last because sum_t 1/p_t > 1 when m >= 1).  Covers L1 since sum_{t=1}^{m} u^{-t} < m.
import { B, F_window, rng } from './core.mjs';
const R = rng(Number(process.argv[2] || 77));
const ri = (lo, hi) => lo + Math.floor(R() * (hi - lo + 1));
let st = { configs: 0, identityFail: 0, L1hyp: 0, L1fail: 0, strongHyp: 0, strongFail: 0, outsideStrongImproving: 0, outsideStrongNotImproving: 0 };
for (let it = 0; it < 6000; it++) {
  const D = [10n, 100n, 1000n][ri(0, 2)];
  const n = ri(4, 16); const m = n - 3;
  // distinct numerators > D
  const pool = new Set(); const hi = Math.max(Number(D) + 3 * n, [Number(D) * 2, Number(D) * 5, Number(D) * 40][ri(0, 2)]);
  while (pool.size < n) pool.add(ri(Number(D) + 1, hi));
  const vals = [...pool].map(B).sort((x, y) => (x > y ? -1 : 1));
  const c1 = vals[0], c2 = vals[1];
  const rest = vals.slice(2); // y and M: random V-shaped arrangement of rest on positions 1..n-2, then c2, c1
  const asc = [...rest].sort((x, y) => (x < y ? -1 : 1));
  let left = [], right = [];
  for (let i = 1; i < asc.length; i++) (R() < 0.5 ? left : right).push(asc[i]);
  const pre = [...left.reverse(), asc[0], ...right]; // V-shaped prefix; right branch then continues with c2, c1
  const x = [...pre, c2, c1];
  // ensure V shape overall (right part increasing to c2 < c1): right branch elements are < c2 automatically
  const y = x[0]; const M = x.slice(1, n - 2);
  const xs = [...x]; xs[0] = c2; xs[n - 2] = y;
  const dF = F_window(xs, D) - F_window(x, D); // scaled by D^n
  // A, B scaled by D^m
  let A = 0n, Bs = 0n, p = 1n, s = 1n;
  for (let t = 0; t <= m; t++) { A += p * D ** B(m - t); if (t < m) p *= M[t]; }
  for (let t = 0; t <= m; t++) { Bs += s * D ** B(m - t); if (t < m) s *= M[m - 1 - t]; }
  // identity: dF * D^? : (c2 - y)/D * (A - (1+c1/D) Bs) / D^m  ==  dF / D^n   => dF * D^(m+2) == (c2-y) * (A*D - (D+c1)*Bs) * D^n / ... do it explicitly
  const lhs = dF * D ** B(m + 2);
  const rhs = (c2 - y) * (A * D - (D + c1) * Bs) * D ** B(n);
  st.configs++;
  if (lhs !== rhs) st.identityFail++;
  const improves = dF < 0n;
  if (B(n - 3) * D <= c1) { st.L1hyp++; if (!improves) st.L1fail++; }
  const u = M.length ? M.reduce((a, b) => (a < b ? a : b)) : null;
  let strong = true;
  if (m >= 1) { let S = 0n; for (let t = 1; t <= m; t++) S += D ** B(t) * u ** B(m - t); strong = c1 * u ** B(m) >= D * S; }
  if (strong) { st.strongHyp++; if (!improves) st.strongFail++; }
  else { if (improves) st.outsideStrongImproving++; else st.outsideStrongNotImproving++; }
}
console.log(JSON.stringify(st));
// Negative control: a wrong identity (1+c_1 replaced by c_1) must fail somewhere
{
  const D = 1n; const x = [5n, 3n, 2n, 4n, 6n, 7n].map(B); // y=5? need V-shape with c1=7 at n, c2=6 at n-1
  const n = x.length, m = n - 3, y = x[0], M = x.slice(1, n - 2), c1 = 7n, c2 = 6n;
  const xs = [...x]; xs[0] = c2; xs[n - 2] = y; const dF = F_window(xs, D) - F_window(x, D);
  let A = 0n, Bs = 0n, p = 1n, s = 1n;
  for (let t = 0; t <= m; t++) { A += p; if (t < m) p *= M[t]; }
  for (let t = 0; t <= m; t++) { Bs += s; if (t < m) s *= M[m - 1 - t]; }
  console.log(`NegControl: true identity holds=${dF === (c2 - y) * (A - (1n + c1) * Bs)}; mutated identity (c_1 instead of 1+c_1) holds=${dF === (c2 - y) * (A - c1 * Bs)} (must be false)`);
}
