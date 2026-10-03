'use strict';
// Tasks (1),(2),(3),(5): OPT and GPTA* for the claimed instance, baselines, endpoint checks, GPTA variants.
const L = require('./lib.js');
const { R, ONE, sub, mul, add, cmp, eq, str, dec, parse } = L;
let fails = 0;
function check(cond, msg) { console.log((cond ? 'PASS ' : 'FAIL ') + msg); if (!cond) fails++; }

// ---------- (3) endpoint checks, exact ----------
console.log('== (3) Range endpoint checks (exact, by squaring) ==');
// lo = 1 - 1/sqrt2. p >= lo  <=>  1 - p <= 1/sqrt2  <=> (1-p) <= 0 or (1-p)^2 <= 1/2  (for 0<p<1, 1-p>0)
function geLo(p) { const a = sub(ONE, p); if (a.n <= 0n) return true; const a2 = mul(a, a); return cmp(a2, R(1, 2)) <= 0; }
function gtLo(p) { const a = sub(ONE, p); if (a.n <= 0n) return true; const a2 = mul(a, a); return cmp(a2, R(1, 2)) < 0; }
// hi = (3 - sqrt5)/2. p <= hi  <=>  sqrt5 <= 3 - 2p  <=> 3-2p >= 0 and 5 <= (3-2p)^2
function leHi(p) { const a = sub(R(3), mul(R(2), p)); if (a.n < 0n) return false; return cmp(R(5), mul(a, a)) <= 0; }
function ltHi(p) { const a = sub(R(3), mul(R(2), p)); if (a.n < 0n) return false; return cmp(R(5), mul(a, a)) < 0; }
let endpointObjs = 0;
for (const s of ['3/10', '3/8']) {
  const p = parse(s); endpointObjs++;
  check(geLo(p) && leHi(p), `${s} in [1-1/sqrt2, (3-sqrt5)/2]  (strictly interior: ${gtLo(p) && ltHi(p)})`);
}
// negative controls: values just outside must be rejected
for (const s of ['29/100', '39/100', '1/4', '2/5']) {
  const p = parse(s); endpointObjs++;
  check(!(geLo(p) && leHi(p)), `negative control ${s} rejected as outside the range`);
}
console.log(`  floats: lo=${(1 - 1 / Math.SQRT2).toFixed(12)} hi=${((3 - Math.sqrt(5)) / 2).toFixed(12)}`);
console.log(`  endpoint objects checked: ${endpointObjs}`);

// ---------- (1) claimed instance ----------
console.log('\n== (1) Claimed instance N=7, p=(3/10 x4, 3/8 x3) ==');
const ps = ['3/10', '3/10', '3/10', '3/10', '3/8', '3/8', '3/8'].map(parse);
const t0 = Date.now();
const { types, counts } = L.typeify(ps);
const M = L.makeOptMultiset(types);
const opt = M.F(counts);
console.log(`OPT (multiset DP)   = ${str(opt)} = ${dec(opt)}   [states F=${M.stats().statesF} G=${M.stats().statesG}, ${Date.now() - t0} ms]`);
const t1 = Date.now();
const optB = L.OPTbitmask(ps);
console.log(`OPT (bitmask x-chk) = ${str(optB)} = ${dec(optB)}   [${Date.now() - t1} ms]`);
check(eq(opt, optB), 'multiset DP and labelled bitmask DP agree on OPT');
const G = L.GPTAstar(ps);
console.log(`GPTA* = ${str(G.value)} = ${dec(G.value)}  (orders checked: ${G.ordersChecked}, optimal orders: ${G.bestOrders.length}, e.g. p-order ${G.bestOrders[0].map((i) => str(ps[i])).join(',')})`);
const gap = sub(G.value, opt);
console.log(`gap GPTA* - OPT = ${str(gap)} = ${dec(gap)}`);
const claimG = parse('33135893/5120000'), claimO = parse('33126821/5120000'), claimGap = parse('567/320000');
check(eq(G.value, claimG), 'GPTA* equals claimed 33135893/5120000');
check(eq(opt, claimO), 'OPT equals claimed 33126821/5120000');
check(eq(gap, claimGap), 'gap equals claimed 567/320000');
check(cmp(opt, G.value) < 0, 'OPT < GPTA* strictly (Conjecture 2 fails at this p if the model is right)');
// negative controls: perturbed claims must be rejected
check(!eq(opt, add(claimO, R(1, 5120000))), 'negative control: OPT != claimed+1/5120000');
check(!eq(G.value, sub(claimG, R(1, 5120000))), 'negative control: GPTA* != claimed-1/5120000');
check(!eq(gap, R(567, 320001)), 'negative control: gap != 567/320001');

// distinct p-patterns of orders and their GPTA costs
const E = L.makeGPTA(ps);
const pat = new Map();
for (const perm of L.permutations(7)) { const k = perm.map((i) => (eq(ps[i], R(3, 10)) ? 'a' : 'b')).join(''); if (!pat.has(k)) pat.set(k, E(perm)); }
const sorted = [...pat.entries()].sort((x, y) => cmp(x[1], y[1]));
console.log(`distinct order patterns (a=3/10, b=3/8): ${pat.size}; best 5:`);
for (const [k, v] of sorted.slice(0, 5)) console.log(`   ${k}  ${str(v)} = ${dec(v)}`);
console.log(`   worst: ${sorted[sorted.length - 1][0]}  ${str(sorted[sorted.length - 1][1])}`);

// ---------- (5) GPTA variants ----------
console.log('\n== (5) GPTA variants (min over all 5040 orders each) ==');
const variants = [
  { name: 'FRONT + test smaller p (Def.1)', v: { front: true, smaller: true } },
  { name: 'END   + test smaller p', v: { front: false, smaller: true } },
  { name: 'FRONT + test larger  p', v: { front: true, smaller: false } },
  { name: 'END   + test larger  p', v: { front: false, smaller: false } },
];
for (const { name, v } of variants) {
  const r = L.GPTAstar(ps, v);
  const d = sub(r.value, opt);
  console.log(`${name}: ${str(r.value)} = ${dec(r.value)}  minus OPT = ${str(d)}  equalsOPT=${eq(r.value, opt)}  (orders ${r.ordersChecked}, optimal orders ${r.bestOrders.length})`);
  check(cmp(r.value, opt) >= 0, `variant ${name.trim()} >= OPT (it is a nested procedure)`);
}

// ---------- (2) baselines ----------
console.log('\n== (2) Baselines ==');
check(eq(L.OPT([R(1, 3)]), ONE), 'N=1: OPT = 1');
check(eq(L.GPTAstar([R(1, 3)]).value, ONE), 'N=1: GPTA* = 1');
// N=2 hand check: OPT = min(2, 2 - q1 q2 + min(p1,p2))
let n2 = 0;
for (const [a, b] of [['1/3', '1/3'], ['3/10', '3/8'], ['1/10', '1/2'], ['1/2', '1/2'], ['7/10', '1/5'], ['3/10', '3/10']]) {
  const p1 = parse(a), p2 = parse(b);
  const q12 = mul(sub(ONE, p1), sub(ONE, p2));
  const mn = cmp(p1, p2) <= 0 ? p1 : p2;
  let hand = add(sub(R(2), q12), mn); if (cmp(R(2), hand) < 0) hand = R(2);
  const o = L.OPT([p1, p2]), ob = L.OPTbitmask([p1, p2]);
  check(eq(o, hand) && eq(ob, hand), `N=2 p=(${a},${b}): OPT=${str(o)} hand=${str(hand)}`); n2++;
}
console.log(`  N=2 hand-check instances: ${n2}`);
// homogeneous
let hom = 0;
for (const ptxt of ['1/3', '3/10', '3/8', '7/20', '8/25']) {
  const p = parse(ptxt);
  for (let N = 2; N <= 8; N++) {
    const arr = Array(N).fill(p);
    const o = L.OPT(arr);
    const g = L.makeGPTA(arr)([...Array(N).keys()]); // only one order up to symmetry
    let ob = null; if (N <= 7) ob = L.OPTbitmask(arr);
    check(eq(o, g) && (ob === null || eq(ob, o)), `homogeneous p=${ptxt} N=${N}: OPT=${str(o)} GPTA=${str(g)}${ob ? ' (bitmask agrees)' : ''}`); hom++;
  }
}
console.log(`  homogeneous instances checked: ${hom}`);
// negative control for homogeneous outside the range: p=1/2 should NOT have OPT = GPTA (individual testing optimal, OPT=N)
{
  const arr = Array(4).fill(R(1, 2));
  const o = L.OPT(arr), g = L.makeGPTA(arr)([0, 1, 2, 3]);
  console.log(`  outside-range control p=1/2 N=4: OPT=${str(o)} GPTA=${str(g)}`);
  check(!eq(o, g), 'negative control: homogeneous p=1/2 (outside range) gives OPT != GPTA');
}

// random heterogeneous instances in range: OPT <= GPTA*, and multiset DP == bitmask DP
let rnd = 0, eqCount = 0; let seed = 12345;
const rand = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const grid = ['3/10', '31/100', '8/25', '33/100', '17/50', '7/20', '9/25', '37/100', '19/50', '3/8'].map(parse);
for (let it = 0; it < 60; it++) {
  const N = 2 + (it % 4); // N=2..5
  const arr = []; for (let i = 0; i < N; i++) arr.push(grid[Math.floor(rand() * grid.length)]);
  const o = L.OPT(arr), ob = L.OPTbitmask(arr), g = L.GPTAstar(arr).value;
  if (!(eq(o, ob) && cmp(o, g) <= 0)) { check(false, `random ${arr.map(str)}`); }
  if (eq(o, g)) eqCount++;
  rnd++;
}
check(true, `random in-range instances N=2..5 checked: ${rnd} (OPT==bitmask and OPT<=GPTA* in all); OPT==GPTA* in ${eqCount}/${rnd}`);

console.log(`\nTOTAL FAILS: ${fails}`);
process.exit(fails ? 1 : 0);
