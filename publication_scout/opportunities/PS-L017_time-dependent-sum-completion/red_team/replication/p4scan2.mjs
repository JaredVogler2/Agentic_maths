// Exact scan (BigInt, all V-shapes) of structured families for P4 violations.
// ones = 1 + j*eps (j=1..r), bigs = Bv + j*eta (j=1..k).  Rationals with common denominator D.
import { B, F_window, vShapesInsideOut } from './core.mjs';
const D = BigInt(process.argv[2] || 10000); const epsN = BigInt(process.argv[3] || 1); const nmax = Number(process.argv[4] || 14);
let tested = 0; const found = [];
for (const Bv of (process.argv[5] ? process.argv[5].split(",").map(Number) : [1.5, 2, 3, 4, 6])) for (const k of [2, 3, 4, 5, 6, 7]) for (let r = 1; r <= 13; r++) {
  if (k + r > nmax) continue;
  const ones = Array.from({ length: r }, (_, j) => D + B(j + 1) * epsN);
  const bigs = Array.from({ length: k }, (_, j) => B(Math.round(Bv * Number(D))) + B(j + 1) * (D / 100n));
  const rest = [...ones, ...bigs];
  const srt = [...rest].sort((x, y) => (x > y ? -1 : 1)); const c1 = srt[0], c2 = srt[1];
  let bestComp = null, bestViol = null;
  for (const s of vShapesInsideOut(rest)) {
    const f = F_window(s, D); const n = s.length;
    const comp = (s[0] === c1 && s[n - 1] === c2) || (s[0] === c2 && s[n - 1] === c1);
    if (comp) { if (bestComp === null || f < bestComp) bestComp = f; } else { if (bestViol === null || f < bestViol) bestViol = f; }
  }
  tested++;
  if (bestViol < bestComp) found.push({ Bv, k, r, n: k + r, gap: Number(bestViol - bestComp) / Number(bestComp) });
}
console.log(`D=${D} eps=${epsN}/${D} nmax=${nmax}: families tested=${tested}; P4 violations=${found.length}`);
found.sort((x, y) => x.n - y.n || x.gap - y.gap);
for (const f of found.slice(0, 30)) console.log(JSON.stringify(f));
