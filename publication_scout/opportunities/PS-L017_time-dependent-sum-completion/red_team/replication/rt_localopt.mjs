// Red-team check of claim 6 (F04): non-optimal local optima of the V-preserving cyclic-shift neighbourhood (S1 Sec. 7),
// and whether they are also local for all insertions (positions 1..n, and the full sequence incl. position 0) and for
// all transpositions.  Exact BigInt, objective from the recurrence on the FULL sequence (F_recurrence).
import { B, F_recurrence, isV, vShapesInsideOut } from './core.mjs';

const EX = {
  Ex1: [10, 9, 8, 7, 6, 5, 4, 3, 2], Ex2: [16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2],
  Ex4: [97, 92, 87, 82, 65, 45, 37, 32, 28, 27, 26, 22, 19, 14, 3],
  Ex5: [95, 90, 82, 77, 75, 72, 70, 68, 62, 60, 56, 41, 29, 26, 20, 12],
};
const key = (s) => s.join(',');
const F = (full) => F_recurrence(full, 1n);
function insertionNeighbours(full, from) { // move element at index i to index j (indices in [from, len))
  const out = [];
  for (let i = from; i < full.length; i++) for (let j = from; j < full.length; j++) {
    if (i === j) continue; const t = [...full]; const [x] = t.splice(i, 1); t.splice(j, 0, x); out.push(t);
  }
  return out;
}
let total = 0;
for (const [name, a] of Object.entries(EX)) {
  const all = a.map(B); const mx = all.reduce((x, y) => (x > y ? x : y)); const rest = all.filter((x) => x !== mx);
  const shapes = [...vShapesInsideOut(rest)].map((s) => [mx, ...s]);
  const val = new Map(); let opt = null;
  for (const s of shapes) { const v = F(s); val.set(key(s), v); if (opt === null || v < opt) opt = v; }
  total += shapes.length;
  let flipLocal = 0, flipBad = 0, insLocal = 0, insFullLocal = 0, swapLocal = 0, worst = null, worstSeq = null;
  for (const s of shapes) {
    const v = val.get(key(s));
    // V-preserving single-element moves (= S1 conjugated cyclic shifts) among positions 1..n
    let local = true;
    for (const t of insertionNeighbours(s, 1)) { if (isV(t.slice(1)) && F(t) < v) { local = false; break; } }
    if (!local) continue;
    flipLocal++;
    if (v === opt) continue;
    flipBad++;
    if (worst === null || v > worst) { worst = v; worstSeq = s; }
    if (insertionNeighbours(s, 1).every((t) => F(t) >= v)) insLocal++;
    if (insertionNeighbours(s, 0).every((t) => F(t) >= v)) insFullLocal++;
    let sw = true; for (let i = 0; i < s.length && sw; i++) for (let j = i + 1; j < s.length; j++) { const t = [...s]; [t[i], t[j]] = [t[j], t[i]]; if (F(t) < v) { sw = false; break; } }
    if (sw) swapLocal++;
  }
  console.log(`${name}: V-shapes=${shapes.length} opt=${opt} V-move-local=${flipLocal} (non-optimal ${flipBad}); of the non-optimal: ` +
    `INS-local(pos 1..n)=${insLocal} INS-local(full seq)=${insFullLocal} SWAP-local=${swapLocal}; worst=${worst} (${worstSeq}) ` +
    `gap=${worst === null ? '-' : (Number(worst - opt) / Number(opt)).toExponential(4)}`);
}
// Specific claim: (10,9,8,4,2,3,5,6,7)
{
  const s = [10, 9, 8, 4, 2, 3, 5, 6, 7].map(B); const v = F(s);
  const better = insertionNeighbours(s, 0).filter((t) => F(t) < v).length;
  console.log(`Claim F04 sequence (10,9,8,4,2,3,5,6,7): value=${v}; improving insertion moves (full sequence, ${insertionNeighbours(s, 0).length} moves)=${better}`);
  // negative control: monotone order is not local (some insertion improves); optimum is local
  const mono = [10, 2, 3, 4, 5, 6, 7, 8, 9].map(B); const vm = F(mono);
  console.log(`NegControl: monotone (10,2..9) value=${vm}, improving insertion moves=${insertionNeighbours(mono, 0).filter((t) => F(t) < vm).length} (must be >0)`);
}
console.log(`V-shapes evaluated: ${total}`);
