// PS-L041 A8 (sa3): as sa.c but rotations of size 2 or 3 (3-cycle: a takes b's wife, b takes c's, c takes a's;
// c = -1 means a plain swap), n <= 20. Init/out lines: 'a b c'.
// Original header: simulated annealing over swap schedules (size-2 rotations), score = abstract ideal count
// (DP over time, state = set of stopped men). Usage: sa n seed iters T0 T1 out [init] [freeze_lo freeze_hi]
// init file: "n L" then L lines "a b" (0-based men). Moves: change / insert / delete / relocate a swap.
// Swaps with index in [freeze_lo, freeze_hi) of the INITIAL schedule are never changed or deleted (boundary mode).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define MAXL 200
static int n;
static uint64_t rs = 88172645463325252ULL;
static inline uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }
typedef struct { int L; int a[MAXL], b[MAXL], c[MAXL]; char fz[MAXL]; } sched;
static double P3 = 0.0;
static int valid(const sched *s) {
  int wife[20]; char seen[20][20]; memset(seen, 0, sizeof seen);
  for (int i = 0; i < n; i++) { wife[i] = i; seen[i][i] = 1; }
  for (int i = 0; i < s->L; i++) {
    int a = s->a[i], b = s->b[i], c = s->c[i], wa = wife[a], wb = wife[b];
    if (c < 0) {
      if (a == b || seen[a][wb] || seen[b][wa]) return 0;
      seen[a][wb] = seen[b][wa] = 1; wife[a] = wb; wife[b] = wa;
    } else {
      int wc = wife[c];
      if (a == b || b == c || a == c || seen[a][wb] || seen[b][wc] || seen[c][wa]) return 0;
      seen[a][wb] = seen[b][wc] = seen[c][wa] = 1; wife[a] = wb; wife[b] = wc; wife[c] = wa;
    }
  }
  return 1;
}
static long long cnt[1 << 20], cnt2[1 << 20]; static int act[1 << 20], act2[1 << 20]; static char in2[1 << 20];
static long long count(const sched *s) {
  int na = 1; act[0] = 0; cnt[0] = 1;
  for (int i = 0; i < s->L; i++) {
    int m = (1 << s->a[i]) | (1 << s->b[i]) | (s->c[i] >= 0 ? 1 << s->c[i] : 0); int nb = 0;
    for (int j = 0; j < na; j++) {
      int st = act[j]; long long c = cnt[st];
      if (!(st & m)) { if (!in2[st]) { in2[st] = 1; act2[nb++] = st; cnt2[st] = 0; } cnt2[st] += c; }
      int t = st | m; if (!in2[t]) { in2[t] = 1; act2[nb++] = t; cnt2[t] = 0; } cnt2[t] += c;
    }
    for (int j = 0; j < nb; j++) { int st = act2[j]; in2[st] = 0; act[j] = st; cnt[st] = cnt2[st]; }
    na = nb;
  }
  long long tot = 0; for (int j = 0; j < na; j++) tot += cnt[act[j]];
  return tot;
}
static void save(const char *fn, const sched *s, long long c) {
  FILE *f = fopen(fn, "w"); fprintf(f, "%d %d\n", n, s->L);
  for (int i = 0; i < s->L; i++) fprintf(f, "%d %d %d\n", s->a[i], s->b[i], s->c[i]);
  fprintf(f, "# ideals %lld\n", c); fclose(f);
}
int main(int argc, char **argv) {
  if (argc < 7) { fprintf(stderr, "usage\n"); return 1; }
  n = atoi(argv[1]); rs ^= strtoull(argv[2], 0, 10) * 0x9E3779B97F4A7C15ULL; for (int i = 0; i < 20; i++) rnd();
  long iters = atol(argv[3]); double T0 = atof(argv[4]), T1 = atof(argv[5]); const char *out = argv[6];
  sched cur; memset(&cur, 0, sizeof cur);
  if (argc > 7 && strcmp(argv[7], "-")) {
    FILE *f = fopen(argv[7], "r"); int nn; if (fscanf(f, "%d %d", &nn, &cur.L) != 2) return 1;
    for (int i = 0; i < cur.L; i++) if (fscanf(f, "%d %d %d", &cur.a[i], &cur.b[i], &cur.c[i]) != 3) return 1;
    fclose(f);
  }
  if (getenv("P3")) P3 = atof(getenv("P3"));
  if (argc > 9) { int lo = atoi(argv[8]), hi = atoi(argv[9]); for (int i = lo; i < hi && i < cur.L; i++) cur.fz[i] = 1; }
  if (!valid(&cur)) { fprintf(stderr, "init invalid\n"); return 1; }
  long long cc = count(&cur), best = cc; sched bs = cur; save(out, &bs, best);
  double lc = log((double)cc);
  for (long it = 0; it < iters; it++) {
    double T = T0 * pow(T1 / T0, (double)it / iters);
    sched nw = cur; int mv = rnd() % 4;
    if (mv == 0 && nw.L > 0) { int i = rnd() % nw.L; if (nw.fz[i]) continue; nw.a[i] = rnd() % n; nw.b[i] = rnd() % n; nw.c[i] = urand() < P3 ? (int)(rnd() % n) : -1; }
    else if (mv == 1 && nw.L < MAXL) { int i = rnd() % (nw.L + 1);
      memmove(nw.a + i + 1, nw.a + i, (nw.L - i) * sizeof(int)); memmove(nw.b + i + 1, nw.b + i, (nw.L - i) * sizeof(int)); memmove(nw.c + i + 1, nw.c + i, (nw.L - i) * sizeof(int));
      memmove(nw.fz + i + 1, nw.fz + i, nw.L - i); nw.a[i] = rnd() % n; nw.b[i] = rnd() % n; nw.c[i] = urand() < P3 ? (int)(rnd() % n) : -1; nw.fz[i] = 0; nw.L++; }
    else if (mv == 2 && nw.L > 0) { int i = rnd() % nw.L; if (nw.fz[i]) continue;
      memmove(nw.a + i, nw.a + i + 1, (nw.L - i - 1) * sizeof(int)); memmove(nw.b + i, nw.b + i + 1, (nw.L - i - 1) * sizeof(int)); memmove(nw.c + i, nw.c + i + 1, (nw.L - i - 1) * sizeof(int));
      memmove(nw.fz + i, nw.fz + i + 1, nw.L - i - 1); nw.L--; }
    else if (mv == 3 && nw.L > 1) { int i = rnd() % nw.L, j = rnd() % nw.L; if (i == j || nw.fz[i]) continue;
      int a = nw.a[i], b = nw.b[i], cc3 = nw.c[i];
      if (i < j) { for (int k = i; k < j; k++) { nw.a[k] = nw.a[k+1]; nw.b[k] = nw.b[k+1]; nw.c[k] = nw.c[k+1]; nw.fz[k] = nw.fz[k+1]; } }
      else { for (int k = i; k > j; k--) { nw.a[k] = nw.a[k-1]; nw.b[k] = nw.b[k-1]; nw.c[k] = nw.c[k-1]; nw.fz[k] = nw.fz[k-1]; } }
      nw.a[j] = a; nw.b[j] = b; nw.c[j] = cc3; nw.fz[j] = 0; }
    else continue;
    if (!valid(&nw)) continue;
    long long c = count(&nw); double l = log((double)c);
    if (l >= lc || urand() < exp((l - lc) / T)) {
      cur = nw; lc = l;
      if (c > best) { best = c; bs = cur; save(out, &bs, best); printf("it %ld best %lld L %d\n", it, best, bs.L); fflush(stdout); }
    }
  }
  printf("final best %lld L %d\n", best, bs.L);
  return 0;
}
