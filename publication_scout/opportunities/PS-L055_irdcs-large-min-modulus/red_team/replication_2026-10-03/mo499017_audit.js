// Independent red-team audit of the claim:
//  "MO answer 499017 (rev 2025-08-11 .. 2026-08-17) does not ask or answer whether the least modulus
//   of a cover of [1,n] can be arbitrarily large; no other answer to 462981 concerns covers."
// Inputs: StackExchange API snapshots fetched 2026-10-03 into ./mo499017_api/ (no discovery-agent code used).
// Parts: (A) text scan of every revision of 499017, all 6 answers, question, comments;
//        (B) decode every explicit cover in the answer from MPS compact notation, check the IRDCS
//            definition exactly, report least modulus and heft (BigInt rationals);
//        (C) negative controls for the decoder and the text scanner.
'use strict';
const fs = require('fs'), path = require('path');
const dir = path.join(__dirname, 'mo499017_api');
const J = f => JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'));
const unesc = s => s.replace(/&#(\d+);/g, (_, d) => String.fromCharCode(+d)).replace(/&quot;/g, '"')
  .replace(/&#39;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
const plain = h => unesc(h.replace(/<[^>]+>/g, ' '));
let checks = 0, fails = 0;
const ok = (c, msg) => { checks++; if (!c) { fails++; console.log('FAIL:', msg); } else console.log('ok  :', msg); };

// ---------- (A) text scan ----------
// Patterns that would indicate the large-least-modulus question or an answer to it.
const RED = [/arbitrar/i, /unbounded/i, /as large as/i, /large(st)?\s+(least|smallest|minimum)/i,
  /(least|smallest|minimum)\s+modul/i, /m_1\s*(\\to|\\rightarrow)\s*\\infty/i, /m_1\s*\\ge\s*[A-Za-z]/,
  /every\s+M\b/, /4M\s*-\s*3/, /IRDCS/i, /restricted disjoint/i];
const COVER = /\bcover|congruen|covering|residue class/i;
const ans = J('a.json').items, q = J('q.json').items[0];
const revs = J('rbody.json').items.filter(r => r.revision_number);
ok(ans.length === 6 && q.answer_count === 6, `question 462981 has 6 answers (api answer_count=${q.answer_count}, fetched ${ans.length})`);
ok(revs.length === 4, `answer 499017 has 4 numbered revisions (got ${revs.length})`);
const cur = ans.find(a => a.answer_id === 499017);
ok(revs.some(r => r.revision_number === 4 && plain(r.body) === plain(cur.body)), 'rev 4 body == current body');
const fmt = t => new Date(t * 1000).toISOString().slice(0, 10);
ok(fmt(cur.creation_date) === '2025-08-11' && fmt(cur.last_edit_date) === '2026-08-17',
  `499017 created ${fmt(cur.creation_date)}, last edited ${fmt(cur.last_edit_date)}`);
for (const r of revs.sort((a, b) => a.revision_number - b.revision_number)) {
  const t = plain(r.body);
  const hits = RED.filter(re => re.test(t)).map(String);
  // m_1 mentions: list them
  const m1 = (t.match(/[^.?]*m_1[^.?]*[.?]/g) || []).map(s => s.trim().replace(/\s+/g, ' '));
  const qs = (t.match(/(First|Second|Third|Fourth)\s+question:[^?]*\?/g) || []).map(s => s.replace(/\s+/g, ' '));
  console.log(`rev ${r.revision_number} (${fmt(r.creation_date)}): red-flag hits=${JSON.stringify(hits)}`);
  qs.forEach(s => console.log('     Q:', s));
  m1.forEach(s => console.log('     m_1 sentence:', s.slice(0, 200)));
  ok(hits.length === 0, `rev ${r.revision_number}: no large-least-modulus wording`);
  ok(qs.length === 4 || (qs.length === 4), `rev ${r.revision_number}: exactly four numbered questions (${qs.length})`);
}
for (const a of ans.filter(a => a.answer_id !== 499017)) {
  const t = plain(a.body);
  ok(!COVER.test(t) || /cover/i.test(t) && !/congruen/i.test(t), `answer ${a.answer_id}: no congruence-cover content`);
  const m = t.match(/\bcover\w*/gi); if (m) console.log(`     (answer ${a.answer_id} contains "${m.join(',')}" -> context: ${t.slice(Math.max(0, t.search(/cover/i) - 80), t.search(/cover/i) + 80).replace(/\s+/g, ' ')})`);
}
const comments = [...J('c.json').items, ...J('qc.json').items];
for (const c of comments) ok(!RED.some(re => re.test(plain(c.body))) && !/congruen/i.test(plain(c.body)), `comment ${c.comment_id} on ${c.post_id}: no relevant content`);
ok(!RED.some(re => re.test(plain(q.body))), 'question 462981 body: no relevant content');

// ---------- (B) decode covers (MPS compact notation) ----------
// Definition (MO 499017 / MPS): congruences x = a_i mod m_i, m_1<...<m_r distinct (sorted after decode),
// every x in [1,n] satisfies exactly one, each congruence hit by >=2 points of [1,n]. Source definitions
// (MPS/WCNT) also require m_1 > 1.
function decode(n, mods) {
  const owner = new Int32Array(n + 1).fill(-1), classes = [];
  for (let i = 0; i < mods.length; i++) {
    const m = mods[i];
    let x = 1; while (x <= n && owner[x] >= 0) x++;
    if (x > n) return { ok: false, why: `nothing left for modulus ${m}` };
    const pts = []; for (let y = ((x - 1) % m) + 1; y <= n; y += m) pts.push(y); // all of [1,n] in class x mod m
    for (const y of pts) if (owner[y] >= 0) return { ok: false, why: `overlap at ${y} (mod ${m} vs mod ${mods[owner[y]]})` };
    for (const y of pts) owner[y] = i;
    classes.push({ m, a: x % m, size: pts.length });
  }
  for (let x = 1; x <= n; x++) if (owner[x] < 0) return { ok: false, why: `uncovered ${x}` };
  if (new Set(mods).size !== mods.length) return { ok: false, why: 'repeated modulus' };
  if (mods.some(m => m < 2)) return { ok: false, why: 'modulus 1' };
  const small = classes.find(c => c.size < 2); if (small) return { ok: false, why: `class mod ${small.m} has ${small.size} point` };
  // exactness re-check from congruences alone (independent of owner array)
  for (let x = 1; x <= n; x++) { let k = 0; for (const c of classes) if (((x - c.a) % c.m + c.m) % c.m === 0) k++; if (k !== 1) return { ok: false, why: `x=${x} hit ${k} times` }; }
  const g = (a, b) => { while (b) [a, b] = [b, a % b]; return a; };
  let N = 0n, D = 1n; for (const m of mods) { N = N * BigInt(m) + D; D *= BigInt(m); const k = g(N, D); N /= k; D /= k; }
  return { ok: true, min: Math.min(...mods), r: mods.length, minClass: Math.min(...classes.map(c => c.size)), heft: [N, D] };
}
const covers = [
  { name: 'Q3 update, n=344', n: 344, mods: [4, 8, 12, 340, 16, 24, 20, 176, 84, 288, 208, 48, 200, 36, 228, 32, 120, 72, 156, 40, 240, 80, 160, 168, 132, 248, 252, 76, 164, 92, 100, 96, 108, 88, 136, 104, 112, 140, 128, 124, 116, 144, 204, 196, 148, 192, 188, 152, 180, 184] },
  { name: 'heft cover, n=47', n: 47, mods: [46, 43, 15, 11, 38, 21, 7, 33, 20, 10, 14, 12, 18, 16, 17, 19, 22, 23], heft: [1727336269n, 1610012880n] },
  { name: 'heft cover, n=123', n: 123, mods: [122, 120, 118, 116, 114, 112, 110, 58, 106, 38, 57, 16, 101, 98, 63, 54, 18, 19, 21, 26, 22, 51, 36, 25, 33, 37, 28, 48, 49, 31, 32, 34, 35, 44, 43, 46, 47, 42, 45, 50, 52, 55, 53, 56, 59], heft: [1568262870808046655281038603n, 1456206771882744500227408800n] },
];
for (const c of covers) {
  const r = decode(c.n, c.mods);
  ok(r.ok, `${c.name}: valid cover (${r.ok ? `r=${r.r}, least modulus=${r.min}, min class size=${r.minClass}, heft=${r.heft[0]}/${r.heft[1]}` : r.why})`);
  if (c.heft) ok(r.ok && r.heft[0] === c.heft[0] && r.heft[1] === c.heft[1], `${c.name}: heft equals the value printed in the answer`);
  if (c.n === 344) ok(r.ok && c.mods.every(m => m % 4 === 0) && r.r === 50, 'n=344: 50 moduli, all divisible by 4');
  ok(r.ok && r.min <= 16, `${c.name}: single finite example, least modulus ${r.min} (bounded; not a family)`);
}

// ---------- (C) negative controls ----------
for (const planted of ['Can the smallest modulus of an IRDCS be arbitrarily large?', 'Are there covers with arbitrarily large values of $m_1$?',
  'Is there, for every $M$, a cover with $m_1\\ge M$?', 'Can the least modulus of a cover be unbounded?'])
  ok(RED.some(re => re.test(planted)), `scanner control fires on planted text: "${planted}"`);
const neg = [
  ['n=47 with last modulus dropped', 47, covers[1].mods.slice(0, -1)],
  ['n=47 with 7 -> 8', 47, covers[1].mods.map(m => m === 7 ? 8 : m)],
  ['n=344 list read with n=343', 343, covers[0].mods],
  ['n=344 list read with n=348', 348, covers[0].mods],
  ['n=123 with modulus 16 duplicated at end', 123, [...covers[2].mods, 16]],
  ['n=4 with moduli [2,2] (repeat)', 4, [2, 2]],
  ['n=3 with [2,3] (class of size 1)', 3, [2, 3]],
];
for (const [nm, n, mods] of neg) { const r = decode(n, mods); ok(!r.ok, `negative control rejected: ${nm} (${r.why || 'ACCEPTED'})`); }
{ const v = []; for (let n = 336; n <= 352; n++) if (decode(n, covers[0].mods).ok) v.push(n); console.log('observation: the n=344 list (greedy decode) is a valid cover exactly for n in', JSON.stringify(v), '(first-draft control n=345 was mis-designed; boundary is 344..347)'); ok(JSON.stringify(v) === '[344,345,346,347]', 'n=344 list valid exactly for n=344..347 (cross-checked in Python one-liner)'); }
ok(decode(4, [2, 3]).ok === false && decode(6, [2, 4, 3]).ok === false, 'tiny boundary cases rejected');
// a known tiny valid IRDCS? smallest length with distinct moduli >1 and >=2 pts per class is 17 per MO Q2 context
// (m_1=2 allowed). Positive boundary: search all compact sequences for small n by brute force and report least n.
function search(n) {
  const owner = new Int32Array(n + 1).fill(0); let found = null; const used = new Set();
  (function rec(first) {
    if (found) return;
    let x = first; while (x <= n && owner[x]) x++;
    if (x > n) { found = [...used]; return; }
    for (let m = 2; m <= n - 1; m++) {
      if (used.has(m)) continue;
      if (x + m > n) break; // need >=2 points
      if (x > m) continue;  // x must be the least point of its class in [1,n]
      let clash = false; for (let y = x; y <= n; y += m) if (owner[y]) { clash = true; break; }
      if (clash) continue;
      for (let y = x; y <= n; y += m) owner[y] = 1; used.add(m);
      rec(x + 1);
      for (let y = x; y <= n; y += m) owner[y] = 0; used.delete(m);
      if (found) return;
    }
  })(1);
  return found;
}
let least = null; for (let n = 2; n <= 30 && least === null; n++) if (search(n)) least = n;
console.log('least n with a cover (brute force, n<=30):', least, search(least));
ok(least !== null && decode(least, search(least)).ok, 'brute-force positive control decodes as valid');
console.log(`\nSUMMARY: ${checks} checks, ${fails} failures`);
process.exit(fails ? 1 : 0);
