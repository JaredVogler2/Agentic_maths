'use strict';
// Task (4): build an explicit optimal nested decision tree from the multiset DP policy, then verify it
// by brute force over all 2^7 defect vectors using ONLY the tree object (no DP values).
// Also: brute-force simulation of GPTA on an optimal order over all 2^7 vectors.
const fs = require('fs');
const L = require('./lib.js');
const { R, ONE, ZERO, add, mul, sub, cmp, eq, str, dec, parse } = L;
let fails = 0;
function check(cond, msg) { console.log((cond ? 'PASS ' : 'FAIL ') + msg); if (!cond) fails++; }

const ps = ['3/10', '3/10', '3/10', '3/10', '3/8', '3/8', '3/8'].map(parse);
const N = ps.length;
const { types, tid, counts } = L.typeify(ps);
const M = L.makeOptMultiset(types);
const optVal = M.F(counts);

// ---- build tree with labelled units following the DP argmin policy ----
const cvec = (ids) => { const c = new Array(types.length).fill(0); for (const i of ids) c[tid[i]]++; return c; };
const pick = (ids, s) => { // choose s_t units of each type from ids (lowest labels first)
  const need = s.slice(); const out = [];
  for (const i of [...ids].sort((a, b) => a - b)) if (need[tid[i]] > 0) { need[tid[i]]--; out.push(i); }
  return out;
};
let nodeCount = 0, leafCount = 0;
function build(B, D, cls) {
  cls = cls.slice();
  if (D.length === 1) { cls[D[0]] = 1; D = []; }
  if (D.length === 0) {
    if (B.length === 0) { leafCount++; return { leaf: cls }; }
    M.F(cvec(B)); const s = M.Fa.get(cvec(B).join(','));
    const T = pick(B, s); const rest = B.filter((i) => !T.includes(i));
    nodeCount++;
    const negCls = cls.slice(); for (const i of T) negCls[i] = 0;
    return { test: T, pos: build(rest, T, cls), neg: build(rest, [], negCls) };
  }
  const key = cvec(B).join(',') + '|' + cvec(D).join(',');
  M.G(cvec(B), cvec(D)); const s = M.Ga.get(key);
  const T = pick(D, s); const R2 = D.filter((i) => !T.includes(i));
  nodeCount++;
  const negCls = cls.slice(); for (const i of T) negCls[i] = 0;
  return { test: T, pos: build([...B, ...R2], T, cls), neg: build(B, R2, negCls) };
}
const tree = build([...Array(N).keys()], [], new Array(N).fill(null));
fs.writeFileSync(__dirname + '/opt_tree.json', JSON.stringify(tree));
console.log(`Built tree: ${nodeCount} test nodes, ${leafCount} leaves; saved opt_tree.json`);

// ---- independent verifier: uses only the tree ----
function verifyTree(tree, ps) {
  const N = ps.length; let exp = ZERO, vectors = 0, wrong = 0, maxT = 0;
  for (let m = 0; m < (1 << N); m++) {
    const x = [...Array(N).keys()].map((i) => (m >> i) & 1);
    let node = tree, t = 0;
    while (!node.leaf) { t++; node = node.test.some((i) => x[i]) ? node.pos : node.neg; }
    const ok = node.leaf.every((c, i) => c === x[i]);
    if (!ok) wrong++;
    exp = add(exp, mul(L.probVec(ps, x), R(t)));
    vectors++; if (t > maxT) maxT = t;
  }
  return { exp, vectors, wrong, maxT };
}
// nestedness checker: replays Sobel-Groll state along every root-to-leaf path
function nestedCheck(tree, N) {
  let paths = 0, bad = 0;
  (function walk(node, B, D) {
    if (D.length === 1) D = [];
    if (node.leaf) { paths++; if (B.length || D.length) bad++; return; }
    const T = node.test;
    if (D.length) {
      const okSub = T.length > 0 && T.length < D.length && T.every((i) => D.includes(i));
      if (!okSub) { bad++; paths++; return; }
      const Rr = D.filter((i) => !T.includes(i));
      walk(node.pos, [...B, ...Rr], T); walk(node.neg, B, Rr);
    } else {
      const okSub = T.length > 0 && T.every((i) => B.includes(i));
      if (!okSub) { bad++; paths++; return; }
      const rest = B.filter((i) => !T.includes(i));
      walk(node.pos, rest, T); walk(node.neg, rest, []);
    }
  })(tree, [...Array(N).keys()], []);
  return { paths, bad };
}

const v = verifyTree(tree, ps);
console.log(`Brute force over ${v.vectors} defect vectors: expected tests = ${str(v.exp)} = ${dec(v.exp)}; misclassified vectors = ${v.wrong}; max tests on a path = ${v.maxT}`);
check(v.vectors === 128, 'checked all 2^7 = 128 defect vectors');
check(v.wrong === 0, 'tree classifies every unit correctly on every defect vector');
check(eq(v.exp, parse('33126821/5120000')), 'brute-force expected cost equals claimed OPT 33126821/5120000');
check(eq(v.exp, optVal), 'brute-force expected cost equals DP OPT');
const nc = nestedCheck(tree, N);
console.log(`Nestedness replay: ${nc.paths} root-to-leaf paths, ${nc.bad} violations`);
check(nc.bad === 0 && nc.paths === leafCount, 'tree is a nested (Sobel-Groll) procedure on every path');

// first few levels of the tree (human readable)
function show(node, depth, prefix) {
  if (depth > 3 || node.leaf) return;
  console.log(`${prefix}test {${node.test.map((i) => 'u' + (i + 1) + '(p=' + str(ps[i]) + ')').join(',')}}`);
  show(node.pos, depth + 1, prefix + '  +: '); show(node.neg, depth + 1, prefix + '  -: ');
}
console.log('Top of optimal tree (u1..u4 have p=3/10, u5..u7 have p=3/8):'); show(tree, 0, '');

// ---- negative controls ----
const clone = (o) => JSON.parse(JSON.stringify(o));
{ // flip one leaf classification
  const t2 = clone(tree); let n = t2; while (!n.leaf) n = n.neg; n.leaf[0] = 1 - n.leaf[0];
  const r = verifyTree(t2, ps); check(r.wrong > 0, `negative control: flipped leaf label detected (${r.wrong} misclassified vectors)`);
}
{ // skip a test: replace a deep test node by its negative child (wrong deduction)
  const t2 = clone(tree); let parent = t2; while (!parent.pos.leaf && !parent.pos.pos.leaf) parent = parent.pos;
  parent.pos = parent.pos.neg;
  const r = verifyTree(t2, ps); check(r.wrong > 0, `negative control: skipped test detected (${r.wrong} misclassified vectors)`);
}
{ // non-nested tree: test {u1,u2}; if positive test {u2,u3} (mixes D and B) -> must be rejected by nestedness check
  const t2 = clone(tree); t2.test = [0, 1]; t2.pos = { test: [1, 2], pos: t2.pos, neg: t2.neg }; // structure nonsense but nestedness must fail
  const r = nestedCheck(t2, N); check(r.bad > 0, `negative control: non-nested test detected (${r.bad} violations)`);
}
{ // perturbed claimed value rejected
  check(!eq(v.exp, add(parse('33126821/5120000'), R(1, 5120000))), 'negative control: claimed OPT + 1/5120000 rejected');
}

// ---- GPTA: brute-force simulation on an optimal order, all variants ----
console.log('\nGPTA brute-force simulation over all 128 vectors (Def.1 variant, best order):');
const variants = [
  { name: 'FRONT+smaller', v: { front: true, smaller: true } },
  { name: 'END+smaller', v: { front: false, smaller: true } },
  { name: 'FRONT+larger', v: { front: true, smaller: false } },
  { name: 'END+larger', v: { front: false, smaller: false } },
];
for (const { name, v: vv } of variants) {
  const gs = L.GPTAstar(ps, vv);
  let simChecked = 0, allOk = true;
  for (const order of gs.bestOrders.slice(0, 20)) {
    let exp = ZERO, wrong = 0;
    for (let m = 0; m < 128; m++) {
      const x = [...Array(N).keys()].map((i) => (m >> i) & 1);
      const s = L.simulateGPTA(ps, order, x, vv);
      if (!s.cls.every((c, i) => c === x[i])) wrong++;
      exp = add(exp, mul(L.probVec(ps, x), R(s.tests)));
    }
    simChecked++;
    if (wrong || !eq(exp, gs.value)) allOk = false;
  }
  check(allOk, `${name}: simulation over 128 vectors reproduces recursion value ${str(gs.value)} on ${simChecked} optimal orders, all classifications correct`);
  // full min by simulation for Def.1 variant (all 5040 orders, independent of recursion)
  if (name === 'FRONT+smaller') {
    let best = null, cnt = 0;
    for (const order of L.permutations(N)) {
      let exp = ZERO;
      for (let m = 0; m < 128; m++) { const x = [...Array(N).keys()].map((i) => (m >> i) & 1); exp = add(exp, mul(L.probVec(ps, x), R(L.simulateGPTA(ps, order, x, vv).tests))); }
      if (best === null || cmp(exp, best) < 0) best = exp; cnt++;
    }
    console.log(`  GPTA* by pure simulation over ${cnt} orders x 128 vectors = ${str(best)}`);
    check(eq(best, parse('33135893/5120000')), 'GPTA* by pure simulation equals claimed 33135893/5120000');
  }
}
// negative control for GPTA simulation: a wrong claimed GPTA* must differ
check(!eq(L.GPTAstar(ps).value, parse('33135894/5120000')), 'negative control: GPTA* != 33135894/5120000');

console.log(`\nTOTAL FAILS: ${fails}`);
process.exit(fails ? 1 : 0);
