/* venum.c - exhaustive V-shape enumeration for (P) = 1|p_j(t)=1+alpha_j t|sum C_j (S1 = Gawiejnowicz & Kurc 2020).
 *
 * Independent of verification/pdef.py (different language, different objective formula, different V_II test).
 * Input (stdin), one instance per line:  N D b_0 b_1 ... b_{N-1}   with a_j = b_j / D > 1, all distinct.
 * The largest a is placed first (S1 Property 1, checked separately by brute force in Python for small sizes).
 * Let n = N-1 be the number of remaining elements (S1's a = (a_1..a_n)).
 * Exact arithmetic: K_j = D^j C_j is an integer, K_0 = 1, K_j = D^j + b_j K_{j-1}; D^n * sum C_j = sum_j K_j D^(n-j).
 * Everything in unsigned __int128 after a pre-flight bound (N^2 * prod_{j>=1} b_j < 2^126), otherwise the instance
 * is refused (exit code 2) - never silently wrapped.
 * Output per instance (one line, key=value):
 *   opt (scaled by D^n), nopt (number of optimal V-shapes, both mirror images counted), masks of optima,
 *   nV (=2^(n-1)), nVII (S1 second necessary condition, tested by direct re-evaluation of the two swaps of the
 *   minimum with its neighbours), mmin/mmax of the minimum's position over V_II, mopt,
 *   nflip (V-shapes not improved by moving one non-minimal element to the other branch = S1's conjugated cyclic
 *   shifts), nflip_bad (flip-local optima that are not optimal), worst_flip_gap (max ratio-1 as num/den rounding).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

typedef unsigned __int128 u128;
#define MAXN 40

static int N, n;
static unsigned long long D, b[MAXN], c[MAXN]; /* c: remaining elements sorted descending, c[n-1] = min */
static u128 Dp[MAXN];

static u128 objective(const unsigned long long *seq, int len) { /* seq = (a_1..a_n) numerators, len = n */
  u128 K = 1, tot = Dp[len]; /* K_0 = 1 contributes D^n */
  for (int j = 1; j <= len; j++) {
    K = Dp[j] + (u128)seq[j - 1] * K;
    tot += K * Dp[len - j];
  }
  return tot;
}

static void u128str(u128 x, char *out) {
  char buf[64]; int i = 63; buf[i] = 0;
  if (x == 0) { strcpy(out, "0"); return; }
  while (x) { buf[--i] = '0' + (int)(x % 10); x /= 10; }
  strcpy(out, buf + i);
}

static int build(unsigned long mask, unsigned long long *seq) { /* returns m (1-based position of the minimum) */
  int k = 0;
  for (int i = 0; i < n - 1; i++) if (mask >> i & 1) seq[k++] = c[i];
  int m = k + 1;
  seq[k++] = c[n - 1];
  for (int i = n - 2; i >= 0; i--) if (!(mask >> i & 1)) seq[k++] = c[i];
  return m;
}

int main(int argc, char **argv) {
  int doflip = 1, allow1 = 0;
  for (int t = 1; t < argc; t++) {
    if (strcmp(argv[t], "--noflip") == 0) doflip = 0;
    if (strcmp(argv[t], "--allow1") == 0) allow1 = 1; /* permit a_j = 1 (alpha_j = 0), used only for S1 Table 1 */
  }
  char line[8192];
  while (fgets(line, sizeof line, stdin)) {
    char *p = line;
    if (sscanf(p, "%d %llu", &N, &D) != 2) continue;
    for (int t = 0; t < 2; t++) { while (*p == ' ') p++; while (*p && *p != ' ') p++; }
    for (int j = 0; j < N; j++) { b[j] = strtoull(p, &p, 10); }
    n = N - 1;
    /* sort descending */
    unsigned long long s[MAXN]; memcpy(s, b, sizeof(unsigned long long) * N);
    for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) if (s[j] > s[i]) { unsigned long long t = s[i]; s[i] = s[j]; s[j] = t; }
    int bad = 0;
    for (int i = 0; i + 1 < N; i++) if (s[i] == s[i + 1] || s[i + 1] < D || (s[i + 1] == D && !allow1)) bad = 1;
    if (bad) { printf("ERROR nondistinct_or_a<=1\n"); continue; }
    for (int i = 0; i < n; i++) c[i] = s[i + 1];
    double lg = 2 * log2((double)N);
    for (int i = 0; i < n; i++) lg += log2((double)c[i]);
    if (lg > 125.5 || D > 1000000) { printf("ERROR overflow_guard lg=%.1f\n", lg); continue; }
    Dp[0] = 1; for (int j = 1; j <= n; j++) Dp[j] = Dp[j - 1] * D;
    unsigned long nm = 1UL << (n - 1);
    u128 *val = NULL;
    if (doflip) { val = malloc(sizeof(u128) * nm); if (!val) { printf("ERROR alloc\n"); return 4; } }
    u128 best = 0; long nopt = 0; unsigned long optm[64]; int nstore = 0;
    long nVII = 0; int mmin = 1000, mmax = -1;
    unsigned long long seq[MAXN], sw[MAXN];
    for (unsigned long mask = 0; mask < nm; mask++) {
      int m = build(mask, seq);
      u128 v = objective(seq, n);
      if (doflip) val[mask] = v;
      if (mask == 0 || v < best) { best = v; nopt = 1; nstore = 0; optm[nstore++] = mask; }
      else if (v == best) { nopt++; if (nstore < 64) optm[nstore++] = mask; }
      if (m > 1 && m < n) {
        memcpy(sw, seq, sizeof(unsigned long long) * n);
        sw[m - 1] = seq[m]; sw[m] = seq[m - 1];            /* swap a_m <-> a_{m+1} */
        u128 v1 = objective(sw, n);
        memcpy(sw, seq, sizeof(unsigned long long) * n);
        sw[m - 2] = seq[m - 1]; sw[m - 1] = seq[m - 2];    /* swap a_{m-1} <-> a_m */
        u128 v2 = objective(sw, n);
        if (v1 >= v && v2 >= v) { nVII++; if (m < mmin) mmin = m; if (m > mmax) mmax = m; }
      }
    }
    long nflip = -1, nbad = -1; double worst = 0; unsigned long worstmask = 0;
    if (doflip) {
      nflip = 0; nbad = 0;
      for (unsigned long mask = 0; mask < nm; mask++) {
        int loc = 1;
        for (int i = 0; i < n - 1 && loc; i++) if (val[mask ^ (1UL << i)] < val[mask]) loc = 0;
        if (loc) {
          nflip++;
          if (val[mask] != best) {
            nbad++;
            double r = (double)(val[mask] - best) / (double)best;
            if (r > worst) { worst = r; worstmask = mask; }
          }
        }
      }
      free(val);
    }
    char bs[64]; u128str(best, bs);
    build(optm[0], seq);
    int mopt = 0; for (int i = 0; i < n; i++) if (seq[i] == c[n - 1]) mopt = i + 1;
    printf("N=%d D=%llu opt=%s nopt=%ld nV=%lu nVII=%ld mVII=[%d,%d] mopt=%d nflip=%ld nflip_bad=%ld worst_gap=%.3e worst_mask=%lu optmasks=",
           N, D, bs, nopt, nm, nVII, mmin, mmax, mopt, nflip, nbad, worst, worstmask);
    for (int t = 0; t < nstore; t++) printf("%s%lu", t ? "," : "", optm[t]);
    printf(" optseq=");
    for (int i = 0; i < n; i++) printf("%s%llu", i ? "," : "", seq[i]);
    printf("\n");
    fflush(stdout);
  }
  return 0;
}
