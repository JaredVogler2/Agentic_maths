// Exact scan of structured families for P4 violations: r near-1 rates and k large near-equal rates.
// Instance (positions a_1..a_n) with D=100: ones = (100+j*s1)/100, j=1..r ; bigs = (B*100 + j*s2)/100, j=1..k.
// P4 checked exactly over all V-shapes (BigInt); a_0 = any larger value (irrelevant to F).
import { B, F_window, vShapesInsideOut } from './core.mjs';
const D = 100n;
let tested = 0; const found = [];
for (const Bv of [2, 3, 4, 5, 6, 8]) for (const k of [3, 4, 5, 6]) for (let r = 1; r <= 9; r++) {
  if (k + r > 13) continue;
  const ones = Array.from({ length: r }, (_, j) => B(100 + (j + 1)));
  const bigs = Array.from({ length: k }, (_, j) => B(Bv * 100 + (j + 1)));
  const rest = [...ones, ...bigs];
  const srt = [...rest].sort((x, y) => (x > y ? -1 : 1)); const c1 = srt[0], c2 = srt[1];
  let best = null, bestComp = null, bestViol = null;
  for (const s of vShapesInsideOut(rest)) {
    const f = F_window(s, D); const n = s.length;
    const comp = (s[0] === c1 && s[n - 1] === c2) || (s[0] === c2 && s[n - 1] === c1);
    if (comp) { if (bestComp === null || f < bestComp) bestComp = f; } else { if (bestViol === null || f < bestViol) bestViol = f; }
  }
  tested++;
  if (bestViol < bestComp) found.push({ Bv, k, r, n: k + r, gap: Number(bestViol - bestComp) / Number(bestComp) });
}
console.log(`families tested=${tested}; P4 violations=${found.length}`);
found.sort((x, y) => x.n - y.n);
for (const f of found.slice(0, 40)) console.log(JSON.stringify(f));
