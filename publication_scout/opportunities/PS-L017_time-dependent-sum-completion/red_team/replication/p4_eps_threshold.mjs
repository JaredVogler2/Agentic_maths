// How close to 1 must the r small rates be?  Family: ones = 1 + j*eps (j=1..r), bigs = Bv + j/100 (j=1..k).
import { B, F_window, vShapesInsideOut } from './core.mjs';
const D = 1000000n;
function test(Bv, k, r, epsN) {
  const ones = Array.from({ length: r }, (_, j) => D + B(j + 1) * epsN);
  const bigs = Array.from({ length: k }, (_, j) => B(Bv) * D + B(j + 1) * (D / 100n));
  const rest = [...ones, ...bigs]; const n = rest.length;
  const srt = [...rest].sort((x, y) => (x > y ? -1 : 1)); const c1 = srt[0], c2 = srt[1];
  let bc = null, bv = null;
  for (const s of vShapesInsideOut(rest)) { const f = F_window(s, D); const comp = (s[0] === c1 && s[n - 1] === c2) || (s[0] === c2 && s[n - 1] === c1); if (comp) { if (bc === null || f < bc) bc = f; } else if (bv === null || f < bv) bv = f; }
  return bv < bc;
}
for (const [Bv, k, r] of [[4, 5, 8], [3, 5, 8], [4, 5, 9], [3, 5, 9], [4, 6, 9], [3, 4, 10]]) {
  const res = [];
  for (const epsN of [1n, 10n, 30n, 100n, 300n, 1000n, 3000n]) res.push(`${Number(epsN) / 1e6}:${test(Bv, k, r, epsN) ? 'V' : '-'}`);
  console.log(`Bv=${Bv} k=${k} r=${r} n=${k + r}  eps -> violation? ${res.join(' ')}`);
}
