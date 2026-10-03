'use strict';
// Blind independent replication library (PS-L062). Exact rationals via BigInt.
// Written from the problem statement only; no project code was read.

// ---------- exact rationals ----------
function gcd(a, b) { if (a < 0n) a = -a; if (b < 0n) b = -b; while (b) { [a, b] = [b, a % b]; } return a; }
function R(n, d = 1n) {
  n = BigInt(n); d = BigInt(d);
  if (d === 0n) throw new Error('zero denominator');
  if (d < 0n) { n = -n; d = -d; }
  const g = gcd(n, d) || 1n;
  return { n: n / g, d: d / g };
}
const ZERO = R(0), ONE = R(1);
const add = (a, b) => R(a.n * b.d + b.n * a.d, a.d * b.d);
const sub = (a, b) => R(a.n * b.d - b.n * a.d, a.d * b.d);
const mul = (a, b) => R(a.n * b.n, a.d * b.d);
const div = (a, b) => R(a.n * b.d, a.d * b.n);
const cmp = (a, b) => { const x = a.n * b.d - b.n * a.d; return x < 0n ? -1 : x > 0n ? 1 : 0; };
const eq = (a, b) => a.n === b.n && a.d === b.d;
const str = (a) => a.d === 1n ? `${a.n}` : `${a.n}/${a.d}`;
const dec = (a, k = 12) => { // decimal string with k digits
  const neg = a.n < 0n; let n = neg ? -a.n : a.n; const ip = n / a.d; let r = n % a.d; let s = '';
  for (let i = 0; i < k; i++) { r *= 10n; s += (r / a.d).toString(); r %= a.d; }
  return (neg ? '-' : '') + ip + '.' + s;
};
const parse = (s) => { const [n, d] = s.split('/'); return R(BigInt(n), BigInt(d || '1')); };

// ---------- OPT via DP over multisets (count vectors over distinct p values) ----------
// types: array of distinct probabilities (rationals). State: count vectors b (binomial) and d (defective set).
function makeOptMultiset(types) {
  const k = types.length;
  const qs = types.map((p) => sub(ONE, p));
  const Qcache = new Map();
  function Q(c) { // product of q^c
    const key = c.join(',');
    let v = Qcache.get(key); if (v) return v;
    v = ONE; for (let t = 0; t < k; t++) for (let i = 0; i < c[t]; i++) v = mul(v, qs[t]);
    Qcache.set(key, v); return v;
  }
  // enumerate sub-vectors s of c (0<=s_t<=c_t)
  function subs(c) {
    const out = []; const s = new Array(k).fill(0);
    (function rec(t) { if (t === k) { out.push(s.slice()); return; } for (let x = 0; x <= c[t]; x++) { s[t] = x; rec(t + 1); } })(0);
    return out;
  }
  const tot = (c) => c.reduce((a, b) => a + b, 0);
  const vsub = (a, b) => a.map((x, i) => x - b[i]);
  const vadd = (a, b) => a.map((x, i) => x + b[i]);
  const Fm = new Map(), Gm = new Map(), Fa = new Map(), Ga = new Map();
  let statesF = 0, statesG = 0;
  function F(b) { // D empty
    if (tot(b) === 0) return ZERO;
    const key = b.join(',');
    if (Fm.has(key)) return Fm.get(key);
    let best = null, arg = null;
    for (const s of subs(b)) {
      if (tot(s) === 0) continue;
      const Qs = Q(s); const rest = vsub(b, s);
      const v = add(ONE, add(mul(sub(ONE, Qs), G(rest, s)), mul(Qs, F(rest))));
      if (best === null || cmp(v, best) < 0) { best = v; arg = s; }
    }
    Fm.set(key, best); Fa.set(key, arg); statesF++; return best;
  }
  function G(b, d) {
    const nd = tot(d);
    if (nd <= 1) return F(b); // empty D, or single unit classified defective without test
    const key = b.join(',') + '|' + d.join(',');
    if (Gm.has(key)) return Gm.get(key);
    const Qd = Q(d); const den = sub(ONE, Qd);
    let best = null, arg = null;
    for (const s of subs(d)) {
      const ns = tot(s); if (ns === 0 || ns === nd) continue;
      const r = vsub(d, s); const Qs = Q(s), Qr = Q(r);
      const pPos = div(sub(ONE, Qs), den);
      const pNeg = div(mul(Qs, sub(ONE, Qr)), den);
      const v = add(ONE, add(mul(pPos, G(vadd(b, r), s)), mul(pNeg, G(b, r))));
      if (best === null || cmp(v, best) < 0) { best = v; arg = s; }
    }
    Gm.set(key, best); Ga.set(key, arg); statesG++; return best;
  }
  return { F, G, Fa, Ga, stats: () => ({ statesF, statesG }) };
}

// group a probability vector into distinct types
function typeify(ps) {
  const types = [];
  const tid = ps.map((p) => { let i = types.findIndex((t) => eq(t, p)); if (i < 0) { types.push(p); i = types.length - 1; } return i; });
  const counts = types.map((_, t) => tid.filter((x) => x === t).length);
  return { types, tid, counts };
}

function OPT(ps) {
  const { types, counts } = typeify(ps);
  const m = makeOptMultiset(types);
  return m.F(counts);
}

// ---------- OPT cross-check via labelled-subset (bitmask) DP ----------
function OPTbitmask(ps) {
  const N = ps.length; const qs = ps.map((p) => sub(ONE, p));
  const Qm = new Array(1 << N); Qm[0] = ONE;
  for (let m = 1; m < (1 << N); m++) { const i = 31 - Math.clz32(m & -m); Qm[m] = mul(Qm[m & (m - 1)], qs[i]); }
  const pc = (m) => { let c = 0; while (m) { m &= m - 1; c++; } return c; };
  const Fm = new Map(), Gm = new Map();
  function F(b) {
    if (b === 0) return ZERO; if (Fm.has(b)) return Fm.get(b);
    let best = null;
    for (let s = b; s; s = (s - 1) & b) {
      const v = add(ONE, add(mul(sub(ONE, Qm[s]), G(b & ~s, s)), mul(Qm[s], F(b & ~s))));
      if (best === null || cmp(v, best) < 0) best = v;
    }
    Fm.set(b, best); return best;
  }
  function G(b, d) {
    if (pc(d) <= 1) return F(b);
    const key = b * 1024 + d; if (Gm.has(key)) return Gm.get(key);
    const den = sub(ONE, Qm[d]); let best = null;
    for (let s = (d - 1) & d; s; s = (s - 1) & d) {
      const r = d & ~s;
      const v = add(ONE, add(mul(div(sub(ONE, Qm[s]), den), G(b | r, s)), mul(div(mul(Qm[s], sub(ONE, Qm[r])), den), G(b, r))));
      if (best === null || cmp(v, best) < 0) best = v;
    }
    Gm.set(key, best); return best;
  }
  return F((1 << N) - 1);
}

// ---------- GPTA (recursive expectation over the order sequence) ----------
// variant: { front: true|false (returned unit to FRONT or END), smaller: true|false (individually test smaller-p unit or larger-p) }
function makeGPTA(ps, variant = { front: true, smaller: true }) {
  const qs = ps.map((p) => sub(ONE, p));
  const memo = new Map();
  // L: array of unit indices (current remaining order). Memo key uses p values (cost depends only on p sequence).
  function E(L) {
    if (L.length === 0) return ZERO;
    if (L.length === 1) return ONE;
    const key = L.map((i) => str(ps[i])).join(';');
    if (memo.has(key)) return memo.get(key);
    const a = L[0], b = L[1], rest = L.slice(2);
    const c = cmp(ps[a], ps[b]);
    let x, y; // x individually tested
    if (variant.smaller) { if (c <= 0) { x = a; y = b; } else { x = b; y = a; } }
    else { if (c >= 0) { x = a; y = b; } else { x = b; y = a; } }
    const qaqb = mul(qs[a], qs[b]);
    const back = variant.front ? [y, ...rest] : [...rest, y];
    // E = 1 + (1-qaqb)*1 + (qaqb + q_x p_y) E(rest) + p_x E(back)
    const v = add(add(ONE, sub(ONE, qaqb)), add(mul(add(qaqb, mul(qs[x], ps[y])), E(rest)), mul(ps[x], E(back))));
    memo.set(key, v); return v;
  }
  return E;
}

function permutations(n) {
  const out = []; const a = [...Array(n).keys()];
  (function rec(k) { if (k === n) { out.push(a.slice()); return; } for (let i = k; i < n; i++) { [a[k], a[i]] = [a[i], a[k]]; rec(k + 1); [a[k], a[i]] = [a[i], a[k]]; } })(0);
  return out;
}

function GPTAstar(ps, variant = { front: true, smaller: true }) {
  const E = makeGPTA(ps, variant);
  let best = null, bestOrders = [], count = 0;
  for (const perm of permutations(ps.length)) {
    count++;
    const v = E(perm);
    const c = best === null ? -1 : cmp(v, best);
    if (c < 0) { best = v; bestOrders = [perm]; } else if (c === 0) bestOrders.push(perm);
  }
  return { value: best, bestOrders, ordersChecked: count };
}

// GPTA by direct simulation on a concrete defect vector (independent of the recursion formula)
function simulateGPTA(ps, order, x, variant = { front: true, smaller: true }) {
  let L = order.slice(); let tests = 0; const cls = new Array(ps.length).fill(null);
  while (L.length) {
    if (L.length === 1) { tests++; cls[L[0]] = x[L[0]]; L = []; break; }
    const a = L[0], b = L[1], rest = L.slice(2);
    tests++;
    if (!x[a] && !x[b]) { cls[a] = 0; cls[b] = 0; L = rest; continue; }
    const c = cmp(ps[a], ps[b]);
    let xi, yi;
    if (variant.smaller) { if (c <= 0) { xi = a; yi = b; } else { xi = b; yi = a; } }
    else { if (c >= 0) { xi = a; yi = b; } else { xi = b; yi = a; } }
    tests++;
    if (!x[xi]) { cls[xi] = 0; cls[yi] = 1; L = rest; }
    else { cls[xi] = 1; L = variant.front ? [yi, ...rest] : [...rest, yi]; }
  }
  return { tests, cls };
}

function probVec(ps, x) { let v = ONE; for (let i = 0; i < ps.length; i++) v = mul(v, x[i] ? ps[i] : sub(ONE, ps[i])); return v; }

module.exports = { R, ZERO, ONE, add, sub, mul, div, cmp, eq, str, dec, parse, makeOptMultiset, typeify, OPT, OPTbitmask, makeGPTA, GPTAstar, permutations, simulateGPTA, probVec };
