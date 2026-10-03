/* PS-L062 red team (redteam_minN_2026-10-03): exact integer scanner, written from the definitions
   (Sobel-Groll nested class as quoted in deep_dive.md s.1; GPTA = Malinovsky 2020 Def. 1, returned unit to the FRONT).
   Shares no code with work/nested_dp.py.

   Input lines: M N k_1 ... k_N   meaning p_i = k_i / M (rational).
   Output line: M N k_1..k_N OPT GPTA ADAPT GAP   where every value is an exact integer X meaning X / M^N.
     OPT   = optimum over all nested procedures,
     GPTA  = min over all distinct value-orders of E[GPTA] (front reading),
     ADAPT = optimum over adaptive pairwise procedures (Result-2 rule inside a positive pair; returned unit must be
             paired next, partner chosen adaptively; lone last unit tested alone),
     GAP   = GPTA - OPT (>0 means violation of Conjecture 2 under the fixed-order reading).

   Exactness: every quantity is an "unnormalised" multilinear polynomial in the p_i with integer coefficients, so
   W * M^(#units involved) is an integer. Let V(B,D) = conditional expected remaining tests (D contaminated), and
   W(B,D) = (1-Q(D)) V(B,D) for D nonempty, W(B,{}) = V(B,{}). Stored at scale M^(|B|+|D|):
     W(B,{}) = 1 + min_{B' sub B, nonempty} [ Q(B') W(B-B',{}) + ( |B'|>=2 ? W(B-B',B') : p_i W(B-B',{}) ) ]
     W(B,D)  = (1-Q(D)) + min_{D' proper nonempty sub D} [ (|D'|>=2 ? W(B u (D-D'), D') : p_i W(B u (D-D'), {}))
                                                          + Q(D') (|D-D'|>=2 ? W(B, D-D') : p_r W(B,{})) ]
   (derivation: (1-Q(D))P(D' pos | D cont) = 1-Q(D'); (1-Q(D))P(D' neg | D cont) = Q(D')(1-Q(D-D'));
    positive D' sends D-D' back to the binomial set; singletons are classified.)
   int128 is used; we assert N*M^N < 2^126. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
typedef __int128 i128;
#define MAXN 11
static int N; static long long M; static long long pk[MAXN], qk[MAXN];
static i128 pw[MAXN+2];
static i128 *Qm; static int *pc;
static i128 *memo; static unsigned char *done;

static i128 W(unsigned B, unsigned D) {
  unsigned idx = (B << N) | D;
  if (done[idx]) return memo[idx];
  i128 best = 0; int have = 0;
  if (D == 0) {
    if (B == 0) { done[idx]=1; memo[idx]=0; return 0; }
    for (unsigned s = B; s; s = (s - 1) & B) {
      unsigned r = B ^ s; i128 v;
      if (pc[s] >= 2) v = Qm[s] * W(r, 0) + W(r, s);
      else { int i = __builtin_ctz(s); v = (i128)qk[i] * W(r,0) + (i128)pk[i] * W(r, 0); }
      if (!have || v < best) { best = v; have = 1; }
    }
    best += pw[pc[B]];
  } else {
    for (unsigned s = (D - 1) & D; s; s = (s - 1) & D) {
      unsigned r = D ^ s; i128 vp, vn;
      if (pc[s] >= 2) vp = W(B | r, s); else vp = (i128)pk[__builtin_ctz(s)] * W(B | r, 0);
      if (pc[r] >= 2) vn = Qm[s] * W(B, r); else vn = Qm[s] * (i128)pk[__builtin_ctz(r)] * W(B, 0);
      i128 v = vp + vn;
      if (!have || v < best) { best = v; have = 1; }
    }
    best += (pw[pc[D]] - Qm[D]) * pw[pc[B]];
  }
  done[idx] = 1; memo[idx] = best; return best;
}

/* GPTA for a fixed sequence of unit indices seq[0..n-1] (front reading). value at scale M^n.
   E(seq) = 2 - qa qb + qa E(rest) + pa E(b + rest), a = unit with larger q (ties: first of pair). */
static int seq[MAXN];
static i128 Eg(int left, int k) {  /* remaining = [left] (if left>=0) + seq[k..N-1] */
  int n = (N - k) + (left >= 0);
  if (n == 0) return 0;
  if (n == 1) return pw[1];
  int a, b, nk;
  if (left >= 0) { a = left; b = seq[k]; nk = k + 1; } else { a = seq[k]; b = seq[k+1]; nk = k + 2; }
  if (qk[b] > qk[a]) { int t = a; a = b; b = t; }
  i128 er = Eg(-1, nk), eb = Eg(b, nk);
  return 2 * pw[n] - (i128)qk[a] * qk[b] * pw[n-2] + (i128)qk[a] * er * pw[1] + (i128)pk[a] * eb;
}

/* adaptive pairwise */
static i128 *amemo; static unsigned char *adone;
static i128 A(int left, unsigned R) {
  unsigned idx = (unsigned)(left + 1) * (1u << N) + R;
  if (adone[idx]) return amemo[idx];
  int nr = pc[R]; int n = nr + (left >= 0); i128 best = 0; int have = 0;
  if (n == 0) best = 0;
  else if (n == 1) best = pw[1];
  else {
    for (int a0 = 0; a0 < N; a0++) {
      if (left >= 0 && a0 != left) continue;
      if (left < 0 && !((R >> a0) & 1)) continue;
      for (int b0 = 0; b0 < N; b0++) {
        if (!((R >> b0) & 1) || b0 == a0) continue;
        if (left < 0 && b0 < a0) continue;
        unsigned R2 = R & ~(1u << a0) & ~(1u << b0);
        int a = a0, b = b0; if (qk[b] > qk[a]) { a = b0; b = a0; }
        i128 v = 2 * pw[n] - (i128)qk[a] * qk[b] * pw[n-2] + (i128)qk[a] * A(-1, R2) * pw[1] + (i128)pk[a] * A(b, R2);
        if (!have || v < best) { best = v; have = 1; }
      }
    }
  }
  adone[idx] = 1; amemo[idx] = best; return best;
}

static void pr128(i128 x, char *buf) {
  char t[64]; int n = 0, neg = x < 0; if (neg) x = -x;
  do { t[n++] = '0' + (int)(x % 10); x /= 10; } while (x);
  int j = 0; if (neg) buf[j++] = '-'; while (n) buf[j++] = t[--n]; buf[j] = 0;
}
static int cmpll(const void *x, const void *y) { long long a=*(long long*)x, b=*(long long*)y; return (a>b)-(a<b); }
static int next_perm(int *v, int n, long long *key) { /* next permutation of seq by key values (multiset) */
  int i = n - 2; while (i >= 0 && key[v[i]] >= key[v[i+1]]) i--;
  if (i < 0) return 0;
  int j = n - 1; while (key[v[j]] <= key[v[i]]) j--;
  int t = v[i]; v[i] = v[j]; v[j] = t;
  for (int l = i + 1, r = n - 1; l < r; l++, r--) { t = v[l]; v[l] = v[r]; v[r] = t; }
  return 1;
}
static int curN = -1;
static void setup(long long *kk, int n, long long m) {  /* kk sorted ascending */
  N = n; M = m;
  for (int i = 0; i < N; i++) { assert(kk[i] > 0 && kk[i] < M); pk[i] = kk[i]; qk[i] = M - kk[i]; }
  pw[0] = 1; for (int i = 1; i <= N + 1; i++) pw[i] = pw[i-1] * M;
  assert(pw[N] < ((i128)1 << 120) / (4 * N + 8));
  if (N != curN) {
    free(Qm); free(pc); free(memo); free(done); free(amemo); free(adone);
    Qm = malloc(sizeof(i128) << N); pc = malloc(sizeof(int) << N);
    memo = malloc(sizeof(i128) << (2 * N)); done = malloc((size_t)1 << (2 * N));
    amemo = malloc(sizeof(i128) * (N + 1) << N); adone = malloc((size_t)(N + 1) << N);
    curN = N;
  }
  Qm[0] = 1; pc[0] = 0;
  for (unsigned mm = 1; mm < (1u << N); mm++) { int i = __builtin_ctz(mm); Qm[mm] = Qm[mm & (mm-1)] * qk[i]; pc[mm] = pc[mm & (mm-1)] + 1; }
}
static long long norders;
static void evaluate(int doadapt, i128 *opt, i128 *g, i128 *ad) {
  memset(done, 0, (size_t)1 << (2 * N));
  *opt = W((1u << N) - 1, 0);
  for (int i = 0; i < N; i++) seq[i] = i;
  *g = -1; norders = 0;
  do { i128 e = Eg(-1, 0); norders++; if (*g < 0 || e < *g) *g = e; } while (next_perm(seq, N, pk));
  *ad = 0;
  if (doadapt) { memset(adone, 0, (size_t)(N + 1) << N); *ad = A(-1, (1u << N) - 1); }
  if (*g < *opt) { fprintf(stderr, "ERROR: GPTA below OPT (impossible)\n"); exit(3); }
}
static void printline(long long *kk, i128 opt, i128 g, i128 ad) {
  char b1[64], b2[64], b3[64], b4[64];
  pr128(opt, b1); pr128(g, b2); pr128(ad, b3); pr128(g - opt, b4);
  printf("%lld %d", M, N); for (int i = 0; i < N; i++) printf(" %lld", kk[i]);
  printf(" %s %s %s %s %lld\n", b1, b2, b3, b4, norders);
}
/* grid mode: all multisets of size n from the value list vals[] (sorted) */
static long long gcount, gviol, gadneq; static long long *gvals; static int gnv; static int gadapt;
static long long cur[MAXN];
static void rec(int pos, int from) {
  if (pos == N) {
    i128 o, g, a; setup(cur, N, M); evaluate(gadapt, &o, &g, &a); gcount++;
    if (gadapt && a != o) gadneq++;
    if (g > o) { gviol++; printline(cur, o, g, a); fflush(stdout); }
    return;
  }
  for (int i = from; i < gnv; i++) { cur[pos] = gvals[i]; rec(pos + 1, i); }
}
int main(int argc, char **argv) {
  int doadapt = argc > 1 ? atoi(argv[1]) : 1;
  if (argc > 2 && !strcmp(argv[2], "grid")) {
    /* gscan ADAPT grid M N k1 k2 ... (value list, all strictly inside the range, checked by caller) */
    gadapt = doadapt; long long m = atoll(argv[3]); int n = atoi(argv[4]);
    gnv = argc - 5; gvals = malloc(sizeof(long long) * gnv);
    for (int i = 0; i < gnv; i++) gvals[i] = atoll(argv[5 + i]);
    qsort(gvals, gnv, sizeof(long long), cmpll);
    M = m; N = n; rec(0, 0);
    printf("# grid summary: M=%lld N=%d values=%d instances=%lld violations=%lld adapt_ne_opt=%lld (adapt %s)\n",
           m, n, gnv, gcount, gviol, gadneq, gadapt ? "computed" : "not computed");
    return 0;
  }
  long long kk[MAXN];
  while (scanf("%lld %d", &M, &N) == 2) {
    for (int i = 0; i < N; i++) if (scanf("%lld", &kk[i]) != 1) return 2;
    assert(N >= 1 && N <= MAXN);
    qsort(kk, N, sizeof(long long), cmpll);  /* units sorted by p; harmless (exchangeable labels) */
    i128 o, g, a; setup(kk, N, M); evaluate(doadapt, &o, &g, &a); printline(kk, o, g, a);
  }
  return 0;
}
