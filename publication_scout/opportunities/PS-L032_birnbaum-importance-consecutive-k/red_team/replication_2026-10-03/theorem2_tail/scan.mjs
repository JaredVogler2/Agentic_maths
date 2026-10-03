// Independent exact scan (Node BigInt). For each n in [2k+1, NMAX] decide whether (2.34) fails:
// exists t>=2, j=tk+1, i in (j, h] with I_n(i) <= I_n(j)  (i.e. NOT i >c j), h = floor(n/2) (F) or ceil(n/2) (C).
// Formulation differs from the project's suffix-minimum: left-to-right running MAX of P(j) over admissible j<i,
// failure iff P(i) <= runmax. P(i) = N(i-1)N(n-i) (count of working states with component i up, /2).
// Also a brute-force O(h^2/k) double loop for n<=BRUTE as a cross-check of the fast scan.
// Usage: node scan.mjs KMIN KMAX F|C EXTRA   (scans n up to N'+EXTRA, N' read from tail_mp log)
import fs from 'fs';
const [kmin, kmax] = [+process.argv[2], +process.argv[3]];
const conv = process.argv[4]; const extra = +process.argv[5];
const tail = {}; for (const l of fs.readFileSync('tail_mp_3-40.log','utf8').split('\n')) { if (l.startsWith('{')) { const o = JSON.parse(l); tail[o.k] = o; } }
function Nseq(k, M) { const N = []; for (let m = 0; m <= M; m++) { if (m < k) N.push(1n << BigInt(m)); else { let s = 0n; for (let d = 1; d <= k; d++) s += N[m-d]; N.push(s); } } return N; }
function failFast(N, k, n) {
  const h = conv === 'F' ? Math.floor(n/2) : Math.ceil(n/2);
  let runmax = null;
  for (let i = 1; i <= h; i++) {
    const P = N[i-1] * N[n-i];
    if (runmax !== null && P <= runmax) return true;
    if (i >= 2*k+1 && (i-1) % k === 0) { if (runmax === null || P > runmax) runmax = P; }
  }
  return false;
}
function failBrute(N, k, n) {
  const h = conv === 'F' ? Math.floor(n/2) : Math.ceil(n/2);
  // BI via counting: 2^(n-1) I(i) = 2 N(i-1)N(n-i) - N(n); compare these directly (not P)
  const I = i => 2n*N[i-1]*N[n-i] - N[n];
  for (let t = 2; t*k+1 <= h; t++) { const j = t*k+1; for (let i = j+1; i <= h; i++) if (I(i) <= I(j)) return true; }
  return false;
}
const BRUTE = 400; let counts = {n: 0, brute: 0};
for (let k = kmin; k <= kmax; k++) {
  const Np = tail[k].N_prime_A, nmax = Np + extra; const N = Nseq(k, nmax + 2);
  const fails = [];
  for (let n = 2*k+1; n <= nmax; n++) {
    const f = failFast(N, k, n); counts.n++;
    if (n <= BRUTE) { counts.brute++; if (failBrute(N, k, n) !== f) throw new Error(`fast/brute disagree k=${k} n=${n}`); }
    if (f) fails.push(n);
  }
  // compress fail set into intervals
  const iv = []; for (const n of fails) { if (iv.length && iv[iv.length-1][1] === n-1) iv[iv.length-1][1] = n; else iv.push([n, n]); }
  const allAfter = fails.length && iv[iv.length-1][1] === nmax;
  console.log(JSON.stringify({k, conv, N_prime: Np, scanned_to: nmax, fail_intervals: iv, last_interval_reaches_end: allAfter, first_fail: fails[0]}));
}
console.error(JSON.stringify(counts));
