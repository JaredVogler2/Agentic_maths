'use strict';
// F04: Delta(1,n) <= B(n) = w1 + W1(0,n) - R(0,n) = w1 - w2 L(n), n <= NMAX, random rational parameters.
const { solve, P, C1, Q } = require('./q.js');
const fs = require('fs');
let seed = +(process.argv[3] || 12345); function rnd() { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; }
function rq() { const d = 1 + Math.floor(rnd() * 12), n = 1 + Math.floor(rnd() * 4 * d); return `${n}/${d}`; }
const NPAR = +(process.argv[2] || 60), NMAX = +(process.argv[4] || 100);
let nchk = 0, nIdent = 0, nBound = 0, nBoundTight = 0, nC1fail = 0, nPred = 0, nPredOk = 0, nPredOutOfRange = 0, firstViolBeforeNstar = 0;
const log = [];
for (let t = 0; t < NPAR; t++) {
  let c = { mu1: rq(), mu2: rq(), g1: rq(), g2: rq(), w1: rq(), w2: rq() };
  if (t % 3 === 0) { // force C1 failure by a margin so n* is likely in range: w1 = (1-eps) w2 mu2/mu1
    const p0 = P(c); const eps = Q.of(['1/5', '1/10', '1/20', '1/2'][t % 4]);
    c.w1 = p0.w2.mul(p0.mu2).div(p0.mu1).mul(Q.of(1).sub(eps)).toString(); }
  const p = P(c);
  const s = solve(p, 1, NMAX);
  // L(n) by F07-style recursion (equivalent to F04's closed form): L(n) = n/(n+al) [L(n-1) + A/(A+n-1)], A=mu2/g2, al=mu1/g2
  const A = p.mu2.div(p.g2), al = p.mu1.div(p.g2);
  let L = Q.of(0); let nstar = null, firstNeg = null; const c1 = C1(p).sign();
  for (let n = 1; n <= NMAX; n++) {
    L = Q.of(n).div(Q.of(n).add(al)).mul(L.add(A.div(A.add(Q.of(n - 1)))));
    const Bf = p.w1.sub(p.w2.mul(L));
    const Bdp = p.w1.add(s.W1.get(s.key(0, n))).sub(s.R.get(s.key(0, n)));
    const d = s.D.get(s.key(1, n));
    nchk++;
    if (Bf.eq(Bdp)) nIdent++; else log.push(['IDENT_FAIL', t, n]);
    const cm = d.cmp(Bf); if (cm <= 0) nBound++; else log.push(['BOUND_FAIL', t, n, c]);
    if (cm === 0) nBoundTight++;
    if (nstar === null && Bf.sign() < 0) nstar = n;
    if (firstNeg === null && d.sign() < 0) firstNeg = n;
  }
  if (c1 < 0) { nC1fail++; if (nstar !== null) { nPred++; if (s.D.get(s.key(1, nstar)).sign() < 0) nPredOk++; else log.push(['PRED_FAIL', t, nstar, c]); if (firstNeg < nstar) firstViolBeforeNstar++; } else nPredOutOfRange++; }
  else if (nstar !== null) log.push(['B_NEG_WITH_C1_TRUE', t, nstar, c]);
  if (t < 12 || c1 < 0) process.stdout.write(`t=${t} C1sign=${c1} n*=${nstar} firstNegDelta(1,n)=${firstNeg} limit(w1mu1-w2mu2)/mu1=${C1(p).div(p.mu1).toNumber().toExponential(3)} B(NMAX)=${p.w1.sub(p.w2.mul(L)).toNumber().toExponential(3)}\n`);
}
const summ = { parameterSets: NPAR, NMAX, deltaValuesChecked: nchk, identityBdp_eq_closedForm: nIdent, boundHolds: nBound, boundTight: nBoundTight,
  C1failSets: nC1fail, predictedWitnessInRange: nPred, predictedWitnessConfirmedDeltaNeg: nPredOk, nstarBeyondNMAX: nPredOutOfRange, earlierViolationThanNstar: firstViolBeforeNstar, failures: log };
console.log(JSON.stringify(summ, null, 1));
fs.writeFileSync(`f04_seed${process.argv[3] || 12345}.json`, JSON.stringify(summ, null, 1));
