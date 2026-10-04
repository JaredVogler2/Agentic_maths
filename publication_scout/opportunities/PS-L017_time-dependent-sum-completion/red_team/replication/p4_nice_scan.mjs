import { B, F_window, vShapesInsideOut } from './core.mjs';
const D = 1000n;
function test(ones, bigs) { const rest = [...ones, ...bigs].map(B); const n = rest.length; const srt = [...rest].sort((x, y) => (x > y ? -1 : 1)); const c1 = srt[0], c2 = srt[1]; let bc = null, bv = null;
  for (const s of vShapesInsideOut(rest)) { const f = F_window(s, D); const comp = (s[0] === c1 && s[n - 1] === c2) || (s[0] === c2 && s[n - 1] === c1); if (comp) { if (bc === null || f < bc) bc = f; } else if (bv === null || f < bv) bv = f; }
  return [bv < bc, Number(bv - bc) / Number(bc)]; }
for (const r of [8, 9, 10]) for (const step of [1, 2, 5, 10]) for (const Bv of [3, 4, 5, 6, 8]) for (const k of [4, 5, 6]) for (const bstep of [10, 100]) {
  if (r + k > 15) continue;
  const ones = Array.from({ length: r }, (_, j) => 1000 + (j + 1) * step); const bigs = Array.from({ length: k }, (_, j) => Bv * 1000 + (j + 1) * bstep);
  const [v, g] = test(ones, bigs); if (v) console.log(`n=${r + k} r=${r} ones=1+j*${step / 1000} k=${k} bigs=${Bv}+j*${bstep / 1000} gap=${g.toExponential(3)}`);
}
