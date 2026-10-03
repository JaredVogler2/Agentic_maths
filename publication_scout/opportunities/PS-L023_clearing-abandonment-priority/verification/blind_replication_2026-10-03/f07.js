'use strict';
// F07 edge identities. Items 1,2 at gamma1=gamma2=g; item 4 with gamma1 != gamma2. Checks run up to first violation on the edge (inclusive)
// ("while SP1 is optimal below on the edge"); agreement beyond that point is recorded separately (not claimed).
const { solve, P, Q, Lclosed } = require('./q.js');
const fs = require('fs');
let seed = +(process.argv[3] || 4242); function rnd() { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; }
function rq() { const d = 1 + Math.floor(rnd() * 10), n = 1 + Math.floor(rnd() * 4 * d); return `${n}/${d}`; }
const NPAR = +(process.argv[2] || 40), N = +(process.argv[4] || 60);
const st = { B_checked: 0, B_ok: 0, B_beyond: 0, B_beyond_ok: 0, A_checked: 0, A_ok: 0, A_beyond: 0, A_beyond_ok: 0, Qbetween_checked: 0, Qbetween_ok: 0,
  Mthr_checked: 0, Mthr_ok: 0, edgeB_C_true_states: 0, edgeB_C_true_viol: 0, G_checked: 0, G_ok: 0, G_beyond: 0, G_beyond_ok: 0, fails: [] };
const one = Q.of(1);
for (let t = 0; t < NPAR; t++) {
  const g = Q.of(rq());
  const c = { mu1: rq(), mu2: rq(), g1: g.toString(), g2: g.toString(), w1: rq(), w2: rq() };
  const p = P(c); const a = p.mu1.div(g), b = p.mu2.div(g), r = p.w1.div(p.w2);
  const Ctrue = p.w1.mul(p.mu1).cmp(p.w2.mul(p.mu2)) >= 0 && r.cmp(b.add(one).div(a.add(one))) >= 0; // C2 at g1=g2: w1/(mu2+g) >= w2/(mu1+g)
  // edge B
  const sB = solve(p, N, 1);
  let Qn = a.add(one).div(b.add(one)); let viol = false;
  const lo = a.div(b).cmp(a.add(one).div(b.add(one))) <= 0 ? a.div(b) : a.add(one).div(b.add(one));
  const hi = a.div(b).cmp(a.add(one).div(b.add(one))) <= 0 ? a.add(one).div(b.add(one)) : a.div(b);
  for (let n = 1; n <= N; n++) {
    if (n > 1) Qn = a.add(Q.of(n)).mul(Q.of(n - 1).mul(Qn).add(a)).div(Q.of(n).add(b).mul(a.add(Q.of(n - 1))));
    st.Qbetween_checked++; if (Qn.cmp(lo) >= 0 && Qn.cmp(hi) <= 0) st.Qbetween_ok++; else st.fails.push(['Qbetween', t, n]);
    const pred = p.w2.mul(Q.of(n).div(a.add(Q.of(n)))).mul(r.mul(Qn).sub(one));
    const d = sB.D.get(sB.key(n, 1));
    if (Ctrue) { st.edgeB_C_true_states++; if (d.sign() < 0) st.edgeB_C_true_viol++; }
    if (!viol) { st.B_checked++; if (d.eq(pred)) st.B_ok++; else st.fails.push(['edgeB', t, n, c]); }
    else { st.B_beyond++; if (d.eq(pred)) st.B_beyond_ok++; }
    if (d.sign() < 0) viol = true;
  }
  // edge A
  const sA = solve(p, 1, N);
  let L = Q.of(0), U = Q.of(0), Lprev; viol = false;
  const thr = b.div(a).cmp(b.add(one).div(a.add(one))) >= 0 ? b.div(a) : b.add(one).div(a.add(one));
  for (let n = 1; n <= N; n++) {
    Lprev = L;
    L = Q.of(n).mul(L.add(b.div(b.add(Q.of(n - 1))))).div(Q.of(n).add(a));
    U = n === 1 ? Q.of(0) : Q.of(n - 1).mul(U).add(b.mul(Lprev)).div(Q.of(n).add(b));
    const M = L.sub(U);
    st.Mthr_checked++; if (b.add(one).mul(M).cmp(thr) <= 0) st.Mthr_ok++; else st.fails.push(['Mthr', t, n, c]);
    const pred = p.w2.mul(r.div(b.add(one)).sub(M));
    const d = sA.D.get(sA.key(1, n));
    if (!viol) { st.A_checked++; if (d.eq(pred)) st.A_ok++; else st.fails.push(['edgeA', t, n, c]); }
    else { st.A_beyond++; if (d.eq(pred)) st.A_beyond_ok++; }
    if (d.sign() < 0) viol = true;
  }
  // item 4 general edge B with independent gamma1 != gamma2
  const c2 = { mu1: rq(), mu2: rq(), g1: rq(), g2: rq(), w1: rq(), w2: rq() }; const p2 = P(c2);
  const s2 = solve(p2, N, 1); viol = false; let psi = one;
  for (let n = 1; n <= N; n++) {
    if (n > 1) { const x = p2.mu1.add(Q.of(n - 1).mul(p2.g1)); psi = psi.mul(x.div(x.add(p2.g2))); }
    // psi(n-1) = prod_{i=1}^{n-1}; also try i=0..n-1 below
    const Lg = Lclosed(n, p2.mu1.div(p2.g1), p2.mu2.div(p2.g1));
    const x0 = p2.mu1; const psi0 = psi.mul(x0.div(x0.add(p2.g2))); // product over i=0..n-1
    const predA = p2.w1.mul(Lg).sub(p2.w2.mul(one.sub(psi0)));
    const d = s2.D.get(s2.key(n, 1));
    if (!viol) { st.G_checked++; if (d.eq(predA)) st.G_ok++; else st.fails.push(['general', t, n, c2]); }
    else { st.G_beyond++; if (d.eq(predA)) st.G_beyond_ok++; }
    if (d.sign() < 0) viol = true;
  }
}
console.log(JSON.stringify({ ...st, fails: st.fails.length }, null, 1));
fs.writeFileSync(`f07_seed${process.argv[3] || 4242}.json`, JSON.stringify(st, null, 1));
