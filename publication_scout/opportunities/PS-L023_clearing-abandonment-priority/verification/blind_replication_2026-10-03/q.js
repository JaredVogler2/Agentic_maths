'use strict';
// Exact rational arithmetic with BigInt + exact DP for the CGL two-type clearing system with abandonment.
// Written blind from deep_dive.md section 1 only (model derived from the quoted model text).
function gcd(a, b) { if (a < 0n) a = -a; if (b < 0n) b = -b; while (b) { const t = a % b; a = b; b = t; } return a; }
class Q {
  constructor(n, d = 1n) { if (d < 0n) { n = -n; d = -d; } const g = gcd(n, d); this.n = g > 1n ? n / g : n; this.d = g > 1n ? d / g : d; }
  static of(x) { if (x instanceof Q) return x; if (typeof x === 'bigint') return new Q(x); if (typeof x === 'number') return new Q(BigInt(x)); const s = String(x);
    if (s.includes('/')) { const [a, b] = s.split('/'); return new Q(BigInt(a), BigInt(b)); }
    if (s.includes('.')) { const [i, f] = s.split('.'); const neg = i.startsWith('-'); const den = 10n ** BigInt(f.length); const num = BigInt(i.replace('-', '') || '0') * den + BigInt(f); return new Q(neg ? -num : num, den); }
    return new Q(BigInt(s)); }
  add(o) { return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { return new Q(this.n * o.d - o.n * this.d, this.d * o.d); }
  mul(o) { return new Q(this.n * o.n, this.d * o.d); }
  div(o) { return new Q(this.n * o.d, this.d * o.n); }
  sign() { return this.n > 0n ? 1 : this.n < 0n ? -1 : 0; }
  cmp(o) { const l = this.n * o.d, r = o.n * this.d; return l > r ? 1 : l < r ? -1 : 0; }
  eq(o) { return this.n === o.n && this.d === o.d; }
  toNumber() { // safe float conversion of huge rationals
    const sh = (x) => x.toString(2).length; let n = this.n, d = this.d; const k = Math.max(0, Math.max(sh(n < 0n ? -n : n), sh(d)) - 1000);
    return Number(n >> BigInt(k)) / Number(d >> BigInt(k)); }
  toString() { return this.n + '/' + this.d; }
}
const ZERO = new Q(0n), ONE = new Q(1n);

// params: {mu1,mu2,g1,g2,w1,w2} as Q.
// inDom(m1,m2): downward-closed domain predicate; max1,max2 bounds.
// State m = waiting jobs at a decision epoch. Wu(k) = expected future reward when a type-u job has just entered
// service and k jobs wait: during service, completion at rate mu_u, each waiting type-i job abandons at rate g_i.
// Wu(k) = [mu_u R(k) + k1 g1 Wu(k-e1) + k2 g2 Wu(k-e2)] / (mu_u + k1 g1 + k2 g2), Wu(0)=0.
// R(m) = max_{u: m_u>=1} w_u + Wu(m-e_u), R(0)=0.  Delta(m) = [w1+W1(m-e1)] - [w2+W2(m-e2)].
function solve(p, max1, max2, inDom) {
  inDom = inDom || (() => true);
  const key = (a, b) => a * (max2 + 1) + b;
  const R = new Map(), W1 = new Map(), W2 = new Map(), D = new Map();
  const states = [];
  for (let a = 0; a <= max1; a++) for (let b = 0; b <= max2; b++) if (inDom(a, b)) states.push([a, b]);
  states.sort((x, y) => (x[0] + x[1]) - (y[0] + y[1]));
  for (const [a, b] of states) {
    const k = key(a, b);
    let r;
    if (a === 0 && b === 0) r = ZERO;
    else {
      let v1 = null, v2 = null;
      if (a >= 1) v1 = p.w1.add(W1.get(key(a - 1, b)));
      if (b >= 1) v2 = p.w2.add(W2.get(key(a, b - 1)));
      if (v1 && v2) { const d = v1.sub(v2); D.set(k, d); r = d.sign() >= 0 ? v1 : v2; }
      else r = v1 || v2;
    }
    R.set(k, r);
    for (const u of [1, 2]) {
      const W = u === 1 ? W1 : W2, mu = u === 1 ? p.mu1 : p.mu2;
      if (a === 0 && b === 0) { W.set(k, ZERO); continue; }
      const ra = p.g1.mul(Q.of(a)), rb = p.g2.mul(Q.of(b));
      let num = mu.mul(r);
      if (a) num = num.add(ra.mul(W.get(key(a - 1, b))));
      if (b) num = num.add(rb.mul(W.get(key(a, b - 1))));
      W.set(k, num.div(mu.add(ra).add(rb)));
    }
  }
  return { R, W1, W2, D, key, states };
}
function P(o) { const r = {}; for (const k of ['mu1', 'mu2', 'g1', 'g2', 'w1', 'w2']) r[k] = Q.of(o[k]); return r; }
function C1(p) { return p.w1.mul(p.mu1).sub(p.w2.mul(p.mu2)); }
function C2(p) { return p.w1.mul(p.g1).div(p.mu2.add(p.g1)).sub(p.w2.mul(p.g2).div(p.mu1.add(p.g2))); }
// F04 L(n) by its stated closed form, a = mu2/g2, alpha = mu1/g2
function Lclosed(n, A, al) { let s = ZERO; for (let j = 0; j < n; j++) { let t = A.div(A.add(Q.of(j))); for (let i = j + 1; i <= n; i++) t = t.mul(Q.of(i).div(Q.of(i).add(al))); s = s.add(t); } return s; }
module.exports = { Q, ZERO, ONE, solve, P, C1, C2, Lclosed };
