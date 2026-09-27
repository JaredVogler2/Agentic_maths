// Standalone verifier (Node.js, BigInt only) for the PS-A01 certificates, independent of the Python and GP code.
// N(m) = number of binary strings of length m with no k consecutive zeros, via the k-term recursion
// N(m) = N(m-1) + ... + N(m-k) (m >= k), N(m) = 2^m (m < k).
// At p = 1/2, Lemma 0 gives 2^(n-1) * I_n(x) = 2*N(x-1)*N(n-x) - N(n); so I_n(i) < I_n(j) iff
// N(i-1)N(n-i) < N(j-1)N(n-j). Both the scaled BI values and the products are compared.
// In addition, 2^(n-1) I_n(x) is recomputed WITHOUT Lemma 0, by a counting DP over the current run of zeros with
// component x forced to 1 and to 0 (#working strings with x = 1 minus #working strings with x = 0).
// First-half convention per record: 'floor' (n >= 2i, default) or 'ceil' (i <= ceil(n/2)).
// Usage: node verify/certify.mjs certificates/first_counterexamples.json
import { readFileSync } from "node:fs";

function Ntable(k, M) {
  const N = [];
  for (let m = 0; m <= M; m++) {
    if (m < k) N.push(2n ** BigInt(m));
    else { let s = 0n; for (let l = 1; l <= k; l++) s += N[m - l]; N.push(s); }
  }
  return N;
}
function countForced(k, n, x, b) {           // # strings of length n, no k consecutive zeros, position x (1-based) = b
  let dp = new Array(k).fill(0n); dp[0] = 1n;   // dp[r] = # prefixes whose trailing zero-run has length r
  for (let pos = 1; pos <= n; pos++) {
    const nd = new Array(k).fill(0n);
    for (let r = 0; r < k; r++) {
      const c = dp[r]; if (c === 0n) continue;
      if (pos !== x || b === 1) nd[0] += c;                   // place a 1
      if ((pos !== x || b === 0) && r + 1 < k) nd[r + 1] += c; // place a 0
    }
    dp = nd;
  }
  return dp.reduce((a, c) => a + c, 0n);
}
function works(bits, k) { let r = 0; for (const b of bits) { r = b ? 0 : r + 1; if (r >= k) return false; } return true; }
// self-test against brute-force enumeration
for (let k = 1; k <= 5; k++) {
  const N = Ntable(k, 14);
  for (let m = 0; m <= 14; m++) {
    let c = 0n;
    for (let x = 0; x < (1 << m); x++) {
      const bits = []; for (let s = 0; s < m; s++) bits.push((x >> s) & 1);
      if (works(bits, k)) c++;
    }
    if (c !== N[m]) throw new Error(`self-test failed k=${k} m=${m}`);
  }
}
console.log("self-test passed: N vs enumeration (k 1..5, m <= 14)");
const recs = JSON.parse(readFileSync(process.argv[2], "utf8"));
for (const { k, n, i, j, convention } of recs) {
  if ((j - 1) % k !== 0 || (j - 1) / k < 2) throw new Error(`j not tk+1 with t>=2: ${k} ${j}`);
  const firstHalf = (convention === "ceil") ? (i <= Math.floor((n + 1) / 2)) : (2 * i <= n);
  if (!(j < i && firstHalf)) throw new Error(`range violated: ${k} ${n} ${i} ${j}`);
  const N = Ntable(k, n);
  const Pi = N[i - 1] * N[n - i], Pj = N[j - 1] * N[n - j];
  const Ii = 2n * Pi - N[n], Ij = 2n * Pj - N[n];     // 2^(n-1) * BI
  if (!(Pi < Pj && Ii < Ij && Ii > 0n)) throw new Error(`no violation: ${k} ${n} ${i} ${j}`);
  const Di = countForced(k, n, i, 1) - countForced(k, n, i, 0), Dj = countForced(k, n, j, 1) - countForced(k, n, j, 0);
  if (Di !== Ii || Dj !== Ij) throw new Error(`Lemma-0-free DP disagrees: ${k} ${n} ${i} ${j}`);
  console.log(`k=${k} n=${n} i=${i} j=${j} (t=${(j - 1) / k}): I_n(i) < I_n(j) VERIFIED (gap digits: ` +
              `${(Ij - Ii).toString().length} vs ${Ij.toString().length})`);
}
console.log(`ALL ${recs.length} CERTIFICATES VERIFIED (Node BigInt; BI also recomputed by a Lemma-0-free counting DP)`);
