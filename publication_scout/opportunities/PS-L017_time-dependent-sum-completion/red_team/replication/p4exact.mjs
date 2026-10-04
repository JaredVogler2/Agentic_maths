// exact best P4-compliant / P4-violating values by full V enumeration (BigInt); args: D b1 b2 ... (positions only)
import { B, F_window, vShapesInsideOut } from './core.mjs';
const D = B(process.argv[2]); const rest = process.argv.slice(3).map(B);
const srt = [...rest].sort((x, y) => (x > y ? -1 : 1)); const c1 = srt[0], c2 = srt[1];
let ok = null, bad = null, nOk = 0, nBad = 0, cnt = 0;
for (const s of vShapesInsideOut(rest)) {
  cnt++; const f = F_window(s, D); const n = s.length;
  const comp = (s[0] === c1 && s[n - 1] === c2) || (s[0] === c2 && s[n - 1] === c1);
  if (comp) { if (ok === null || f < ok) ok = f; } else { if (bad === null || f < bad) bad = f; }
}
console.log(`p4exact D=${D} n=${rest.length} shapes=${cnt} bestCompliant*D^n=${ok} bestViolating*D^n=${bad} P4 ${bad < ok ? 'VIOLATED' : bad === ok ? 'TIE' : 'holds'} gap=${Number(bad - ok) / Number(ok)}`);
