// Red-team independent core for PS-L017 (problem (P) of Gawiejnowicz & Kurc 2020, J. Sched. 23:733-744).
// Written from S1's text only (Sec. 1 eq. (1), Def. 1, Thm 2 (17)/(18)); shares no code with the discovery agent.
// Language: JavaScript (node) with BigInt -> exact, arbitrary precision; no floating point in any acceptance test.
//
// Instance: numerators b[] (BigInt) over a common denominator D (BigInt); coefficient a = b/D > 1 (a = 1 + alpha).
// Schedule: full order (a_{pi_0},...,a_{pi_n}). S1 eq. (1): C_0 = 1, C_j = 1 + a_{pi_j} C_{j-1}; F = sum_j C_j.

export const B = (x) => BigInt(x);

// (R1) Objective straight from the recurrence, exact rational as [num, den] with den = D^n.
// Scaled: K_j := D^j C_j, K_0 = 1, K_j = D^j + b_j K_{j-1}.  F * D^n = sum_j K_j D^(n-j).
export function F_recurrence(seqFull, D) {
  const n = seqFull.length - 1;
  let K = 1n, Dj = 1n;
  const Ks = [1n];
  for (let j = 1; j <= n; j++) { Dj *= D; K = Dj + seqFull[j] * K; Ks.push(K); }
  let tot = 0n, Dp = 1n;
  for (let j = n; j >= 0; j--) { tot += Ks[j] * Dp; Dp *= D; }
  return tot; // = F * D^n
}

// (R2) Objective from the window (block-product) form, derived independently:
// C_j = sum_{i=0}^{j} prod_{k=i+1}^{j} a_k  =>  F = (n+1) + sum_{1<=s<=t<=n} prod_{k=s}^{t} a_k.
// Input: the n positions 1..n only (a_0 never enters).  Returns F * D^n.
export function F_window(pos, D) {
  const n = pos.length;
  const Dp = [1n]; for (let i = 1; i <= n; i++) Dp.push(Dp[i - 1] * D);
  let T = 0n;
  for (let s = 0; s < n; s++) {
    let p = 1n;
    for (let t = s; t < n; t++) { p *= pos[t]; T += p * Dp[n - (t - s + 1)]; }
  }
  return B(n + 1) * Dp[n] + T;
}

// V-shape per S1 Definition 1 (applied to the positions 1..n).
export function isV(s) {
  let m = 0; for (let i = 1; i < s.length; i++) if (s[i] < s[m]) m = i;
  for (let k = 0; k < m; k++) if (s[k] < s[k + 1]) return false;
  for (let k = m; k < s.length - 1; k++) if (s[k] > s[k + 1]) return false;
  return true;
}

// All V-shaped orders of distinct values `rest`, generated INSIDE-OUT: start with the minimum and attach each next
// larger element at the left or right end (a different generator from 'choose left set' enumeration).
export function* vShapesInsideOut(rest) {
  const asc = [...rest].sort((x, y) => (x < y ? -1 : x > y ? 1 : 0));
  const k = asc.length - 1;
  for (let mask = 0; mask < 2 ** k; mask++) {
    const left = [], right = [];
    for (let i = 1; i <= k; i++) { if ((mask >> (i - 1)) & 1) left.push(asc[i]); else right.push(asc[i]); }
    // left: elements attached on the left, in attachment order -> reversed when read left to right
    yield [...left.reverse(), asc[0], ...right];
  }
}

// S1 second necessary condition, test (a): literal transcription of Theorem 2 (17),(18), 1-based a_1..a_n.
// (17) Delta_{1,m+1} = sum_{j=1}^{m-1} prod_{k=j}^{m-1} a_k - sum_{i=m+2}^{n} prod_{k=m+2}^{i} a_k >= 0
// (18) nabla_{1,m-1} = sum_{j=1}^{m-2} prod_{k=j}^{m-2} a_k - sum_{i=m+1}^{n} prod_{k=m+1}^{i} a_k <= 0
// Rationals: every product of L factors is scaled by D^(n-L) (common scale D^n), so signs are exact.
export function cond17_18_literal(pos, D) {
  const n = pos.length; const a = (k) => pos[k - 1];
  let m = 1; for (let k = 2; k <= n; k++) if (a(k) < a(m)) m = k;
  const Dp = [1n]; for (let i = 1; i <= n; i++) Dp.push(Dp[i - 1] * D);
  const P = (lo, hi) => { let p = 1n; for (let k = lo; k <= hi; k++) p *= a(k); return p * Dp[n - Math.max(0, hi - lo + 1)]; };
  let s1 = 0n; for (let j = 1; j <= m - 1; j++) s1 += P(j, m - 1);
  let s2 = 0n; for (let i = m + 2; i <= n; i++) s2 += P(m + 2, i);
  let s3 = 0n; for (let j = 1; j <= m - 2; j++) s3 += P(j, m - 2);
  let s4 = 0n; for (let i = m + 1; i <= n; i++) s4 += P(m + 1, i);
  return { m, d17: s1 - s2, n18: s3 - s4 };
}
export function inVII_literal(pos, D) {
  if (!isV(pos)) return false;
  const { m, d17, n18 } = cond17_18_literal(pos, D);
  return 1 < m && m < pos.length && d17 >= 0n && n18 <= 0n;
}
// test (b): operational meaning - neither adjacent transposition of the minimum strictly improves F.
export function inVII_swaps(pos, D) {
  if (!isV(pos)) return false;
  const n = pos.length; let m = 0; for (let i = 1; i < n; i++) if (pos[i] < pos[m]) m = i;
  if (!(0 < m && m < n - 1)) return false; // 1 < m < n in 1-based terms
  const f = F_window(pos, D);
  const s1 = [...pos]; [s1[m], s1[m + 1]] = [s1[m + 1], s1[m]];
  const s2 = [...pos]; [s2[m - 1], s2[m]] = [s2[m], s2[m - 1]];
  return F_window(s1, D) >= f && F_window(s2, D) >= f;
}

// Pareto-dominance DP over V-shapes (inside-out).  State after attaching the k smallest of a_1..a_n:
// P = product, L = sum of prefix products, R = sum of suffix products, T = sum of all block products (all scaled by D^k).
// attach x=b/D on the left : P'=bP, L'=b(D^k+L), R'=D R+bP, T'=D T+b(D^k+L)
// attach x on the right    : P'=bP, R'=b(D^k+R), L'=D L+bP, T'=D T+b(D^k+R)
// Final T is affine in (L,R,T) with nonnegative coefficients and coefficient D^(n-k)>0 on T, so a state is never
// optimal if another state at the same level has T' < T, L' <= L, R' <= R  (count-safe pruning).
// Equal (L,R,T) states are merged with multiplicities.  Returns {opt (=F*D^n), count, reps (some optimal V-shapes),
// maxFront}.
export function paretoDP(rest, D, keepReps = 8) {
  const asc = [...rest].sort((x, y) => (x < y ? -1 : x > y ? 1 : 0));
  const n = asc.length;
  let Dk = D; // D^k at level k=1
  let states = [{ L: asc[0], R: asc[0], T: asc[0], cnt: 1n, reps: [[asc[0]]] }];
  let P = asc[0];
  let maxFront = 1;
  for (let k = 1; k < n; k++) {
    const b = asc[k];
    const nx = new Map();
    const push = (L, R, T, cnt, reps) => {
      const key = L + ',' + R + ',' + T;
      const e = nx.get(key);
      if (e) { e.cnt += cnt; for (const r of reps) if (e.reps.length < keepReps) e.reps.push(r); }
      else nx.set(key, { L, R, T, cnt, reps: reps.slice(0, keepReps) });
    };
    for (const s of states) {
      push(b * (Dk + s.L), D * s.R + b * P, D * s.T + b * (Dk + s.L), s.cnt, s.reps.map((r) => [b, ...r]));
      push(D * s.L + b * P, b * (Dk + s.R), D * s.T + b * (Dk + s.R), s.cnt, s.reps.map((r) => [...r, b]));
    }
    P *= b; Dk *= D;
    // prune: sort by T; staircase over (L,R) of states with strictly smaller T
    const arr = [...nx.values()].sort((x, y) => (x.T < y.T ? -1 : x.T > y.T ? 1 : 0));
    const stairL = [], stairR = []; // L ascending, R strictly descending
    const dominated = (L, R) => { // exists (L',R') in stair with L'<=L and R'<=R
      let lo = 0, hi = stairL.length - 1, idx = -1;
      while (lo <= hi) { const md = (lo + hi) >> 1; if (stairL[md] <= L) { idx = md; lo = md + 1; } else hi = md - 1; }
      return idx >= 0 && stairR[idx] <= R;
    };
    const insert = (L, R) => {
      if (dominated(L, R)) return;
      let lo = 0, hi = stairL.length; while (lo < hi) { const md = (lo + hi) >> 1; if (stairL[md] < L) lo = md + 1; else hi = md; }
      let end = lo; while (end < stairL.length && stairR[end] >= R) end++;
      stairL.splice(lo, end - lo, L); stairR.splice(lo, end - lo, R);
    };
    const kept = [];
    let i = 0;
    while (i < arr.length) {
      let j = i; while (j < arr.length && arr[j].T === arr[i].T) j++;
      for (let t = i; t < j; t++) if (!dominated(arr[t].L, arr[t].R)) kept.push(arr[t]);
      for (let t = i; t < j; t++) insert(arr[t].L, arr[t].R);
      i = j;
    }
    states = kept;
    if (states.length > maxFront) maxFront = states.length;
  }
  // final: F*D^n = (n+1) D^n + T
  let best = null, cnt = 0n, reps = [];
  for (const s of states) {
    if (best === null || s.T < best) { best = s.T; cnt = s.cnt; reps = [...s.reps]; }
    else if (s.T === best) { cnt += s.cnt; reps.push(...s.reps); }
  }
  return { opt: B(n + 1) * Dk + best, count: cnt, reps, maxFront };
}

// Heap's algorithm over all orders of the FULL coefficient list (no structural property assumed).
export function bruteForceFull(all, D) {
  const a = [...all]; const n = a.length; const c = new Array(n).fill(0);
  let best = null, arg = [], cnt = 0;
  const visit = () => {
    cnt++;
    const v = F_recurrence(a, D);
    if (best === null || v < best) { best = v; arg = [[...a]]; } else if (v === best) arg.push([...a]);
  };
  visit();
  let i = 0;
  while (i < n) {
    if (c[i] < i) { if (i % 2 === 0) [a[0], a[i]] = [a[i], a[0]]; else [a[c[i]], a[i]] = [a[i], a[c[i]]]; visit(); c[i]++; i = 0; }
    else { c[i] = 0; i++; }
  }
  return { opt: best, arg, cnt };
}

// deterministic PRNG (mulberry32)
export function rng(seed) {
  let s = seed >>> 0;
  return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
