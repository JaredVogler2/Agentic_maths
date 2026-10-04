// Red-team certificate: exact counterexample(s) to the discovery agent's Conjecture P4 (F06).
// P4: in every optimal schedule the two largest of a_1..a_n occupy positions 1 and n.
// Three independent exact computations (BigInt rationals over a common denominator D):
//  (1) all 2^(n-1) V-shapes, window objective          -> optimum over V-shapes, best P4-compliant V-shape
//  (2) inside-out Pareto DP (count-safe)                -> optimum + number of optimal V-shapes
//  (3) subset DP over ALL (n+1)! orders (no Property 1, no Property 3 assumed): every coefficient may be first;
//      states (set used, C_j, sum) with 2-D dominance.  Gives the global optimum and the best P4-compliant order
//      over all permutations (compliant = positions 1 and n hold c_1, c_2 in some order).
// The optimal sequences are re-evaluated with the recurrence C_j = 1 + a C_{j-1} (S1 eq. (1)).
import { B, F_recurrence, F_window, isV, vShapesInsideOut, paretoDP } from './core.mjs';

function subsetDP(all, D, constraint) {
  // constraint(posIndex(1-based), value, n) -> allowed?   positions 0..n; position 0 is free.
  const N = all.length; const n = N - 1;
  let best = null;
  for (let first = 0; first < N; first++) {
    const others = all.filter((_, i) => i !== first);
    // level j: map mask -> array of {K, S} (K = D^j C_j, S = D^j * sum_{i<=j} C_i)
    let level = new Map([[0, [{ K: 1n, S: 1n }]]]);
    let Dj = 1n;
    for (let j = 1; j <= n; j++) {
      const nxt = new Map();
      const DjN = Dj * D;
      for (const [mask, states] of level) {
        for (let i = 0; i < n; i++) {
          if (mask & (1 << i)) continue;
          if (!constraint(j, others[i], n)) continue;
          const nm = mask | (1 << i);
          let arr = nxt.get(nm); if (!arr) { arr = []; nxt.set(nm, arr); }
          for (const st of states) { const K = DjN + others[i] * st.K; arr.push({ K, S: D * st.S + K }); }
        }
      }
      // 2-D Pareto filter per mask: keep states not dominated (K' <= K and S' <= S, one strict); keep one of equals
      for (const [mask, arr] of nxt) {
        arr.sort((x, y) => (x.K < y.K ? -1 : x.K > y.K ? 1 : x.S < y.S ? -1 : x.S > y.S ? 1 : 0));
        const kept = []; let minS = null;
        for (const st of arr) { if (minS === null || st.S < minS) { kept.push(st); minS = st.S; } }
        nxt.set(mask, kept);
      }
      level = nxt; Dj = DjN;
    }
    for (const states of level.values()) for (const st of states) if (best === null || st.S < best) best = st.S;
  }
  return best; // = F * D^n
}

function certify(name, rest, D, a0, allOrders = true) {
  const all = [a0, ...rest];
  const srt = [...rest].sort((x, y) => (x > y ? -1 : 1)); const c1 = srt[0], c2 = srt[1];
  const n = rest.length;
  let opt = null, opts = [], comp = null, nV = 0;
  for (const s of vShapesInsideOut(rest)) {
    nV++;
    const f = F_window(s, D);
    if (opt === null || f < opt) { opt = f; opts = [s]; } else if (f === opt) opts.push(s);
    const isComp = (s[0] === c1 && s[n - 1] === c2) || (s[0] === c2 && s[n - 1] === c1);
    if (isComp && (comp === null || f < comp)) comp = f;
  }
  const pd = paretoDP(rest, D);
  const t0 = Date.now();
  const optAllOrders = allOrders ? subsetDP(all, D, () => true) : null;
  const compAllOrders = allOrders ? subsetDP(all, D, (j, v, nn) => (j === 1 || j === nn) ? (v === c1 || v === c2) : true) : null;
  const fmt = (x) => (Number(x) / Number(D)).toString();
  const optsViolate = opts.every((s) => !((s[0] === c1 && s[n - 1] === c2) || (s[0] === c2 && s[n - 1] === c1)));
  const recOK = opts.every((s) => F_recurrence([a0, ...s], D) === opt);
  console.log(`== ${name}: D=${D} n=${n} a_0=${fmt(a0)} rates(a_1..a_n as a multiset)=${rest.map(fmt).join(', ')}`);
  console.log(`   V-shapes=${nV}; opt*D^n=${opt}; #optimal V-shapes=${opts.length}; ParetoDP agrees=${pd.opt === opt} (count ${pd.count})`);
  for (const s of opts) console.log(`   optimal: (${fmt(a0)}; ${s.map(fmt).join(', ')})  V=${isV(s)} recurrence-agrees=${recOK}`);
  console.log(`   best P4-compliant V-shape*D^n=${comp}; relative gap (opt-comp)/comp=${(Number(opt - comp) / Number(comp)).toExponential(4)}`);
  if (allOrders) console.log(`   ALL-ORDERS subset DP (no Prop.1/3): global opt == V opt: ${optAllOrders === opt}; best compliant over all orders == V compliant: ${compAllOrders === comp}; ` +
    `global opt < best compliant: ${optAllOrders < compAllOrders}  [${Date.now() - t0} ms]`);
  else console.log('   (all-orders subset DP skipped for this size; certificate relies on S1 Property 3 = Mosheiov 1991 V-shape theorem)');
  const violated = allOrders ? (optAllOrders < compAllOrders && optAllOrders === opt) : (opt < comp);
  const verdict = violated && optsViolate ? 'P4 VIOLATED (every optimal schedule has c_1, c_2 on the same branch)' : 'P4 holds on this instance';
  console.log(`   VERDICT: ${verdict}`);
  // strengthened-L1 bound: c1 >= sum_{t=1}^{n-3} u^{-t}  (u = min rate) => P4; check that the instance lies outside it
  const u = srt[n - 1]; let sum = 0n, den = 1n, num = 0n; // exact: sum_{t=1}^{m} D^t/u^t compared with c1/D
  const m = n - 3; let lhs = 0n; // c1/D >= sum (D/u)^t  <=>  c1 * u^m >= D * sum_{t=1}^m D^(t-1)... do it with common denominator u^m D
  for (let t = 1; t <= m; t++) lhs += D ** B(t) * u ** B(m - t);       // sum_t (D/u)^t * u^m
  const covered = c1 * u ** B(m) >= D * lhs;                             // c1/D >= sum_t (D/u)^t
  console.log(`   inside strengthened-L1 range (c_1 >= sum_{t=1}^{n-3} u^-t)? ${covered}; inside L1 range (n-3 <= c_1)? ${B(n - 3) * D <= c1}`);
  return verdict.startsWith('P4 VIOLATED');
}

const r = [];
// Counterexample A (smallest found, n = 13): ones 1 + j/10^4 (j=1..8), bigs 4 + j/100 (j=1..5), a_0 = 5
{
  const D = 10000n;
  const rest = [...Array.from({ length: 8 }, (_, j) => D + B(j + 1)), ...Array.from({ length: 5 }, (_, j) => 4n * D + B(j + 1) * 100n)];
  r.push(certify('A', rest, D, 5n * D));
}
// Counterexample B (float-hunt find, n = 14, rates at 6 decimals), a_0 = 4
{
  const D = 1000000n;
  const rest = [1000122, 1000167, 1000168, 1000170, 1000173, 1000176, 1000178, 1000179, 1000189, 2940481, 2941688, 2943198, 3007729, 3007772].map(B);
  r.push(certify('B', rest, D, 4n * D, false));
}
// Counterexample C (presentable, n = 14): nine rates 1 + j/1000 (j=1..9), five rates 4 + j/10 (j=1..5), a_0 = 5
{
  const D = 1000n;
  const rest = [...Array.from({ length: 9 }, (_, j) => D + B(j + 1)), ...Array.from({ length: 5 }, (_, j) => 4n * D + B(j + 1) * 100n)];
  r.push(certify('C', rest, D, 5n * D, false));
}
// Negative controls: S1 Example 1 (P4 holds); counterexample A with the eight near-1 rates replaced by 1 + j/10 (P4 holds)
{
  r.push(certify('NegControl Ex1', [9, 8, 7, 6, 5, 4, 3, 2].map(B), 1n, 10n));
  const D = 10000n;
  const rest = [...Array.from({ length: 8 }, (_, j) => D + B(j + 1) * 1000n), ...Array.from({ length: 5 }, (_, j) => 4n * D + B(j + 1) * 100n)];
  r.push(certify('NegControl A-mutated', rest, D, 5n * D, false));
}
console.log(`instances certified=${r.length}; violations=${r.filter(Boolean).length} (expected 3: A, B, C; controls must hold)`);
