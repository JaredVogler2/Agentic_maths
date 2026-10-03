// Simulated annealing over stable-marriage profiles, maximising the number of stable matchings.
// Counter: backtracking over men, pruning on blocking pairs between already-placed couples
// (each blocking pair (m,w) with m != h(w) is charged to exactly one pair of couples).
// Score = S0 + lambda * S1, S0 = #stable matchings, S1 = #matchings with exactly one blocking pair.
// Usage: sa n seed iters restarts lambda T0 T1 outprefix [initfile]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>

#define MAXN 16
static int n;
static int mp[MAXN][MAXN], wp[MAXN][MAXN];
static int mr[MAXN][MAXN], wr[MAXN][MAXN];
static int partner[MAXN];
static long cnt[2];
static int budget;

static uint64_t rs;
static inline uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }

static void rebuild_ranks(void) {
  for (int a = 0; a < n; a++) for (int k = 0; k < n; k++) { mr[a][mp[a][k]] = k; wr[a][wp[a][k]] = k; }
}

static void rec(int i, unsigned used, int nb) {
  if (i == n) { cnt[nb]++; return; }
  for (int w = 0; w < n; w++) {
    if (used & (1u << w)) continue;
    int b = nb;
    for (int j = 0; j < i && b <= budget; j++) {
      int wj = partner[j];
      if (mr[i][wj] < mr[i][w] && wr[wj][i] < wr[wj][j]) b++;
      if (mr[j][w] < mr[j][wj] && wr[w][j] < wr[w][i]) b++;
    }
    if (b > budget) continue;
    partner[i] = w;
    rec(i + 1, used | (1u << w), b);
  }
}

static double lambda;
static double score(long *s0) {
  cnt[0] = cnt[1] = 0;
  budget = (lambda > 0) ? 1 : 0;
  rec(0, 0, 0);
  *s0 = cnt[0];
  return cnt[0] + lambda * cnt[1];
}

static void random_perm(int *p) {
  for (int i = 0; i < n; i++) p[i] = i;
  for (int i = n - 1; i > 0; i--) { int j = rnd() % (i + 1); int t = p[i]; p[i] = p[j]; p[j] = t; }
}

static void save(const char *fn, long s0) {
  FILE *f = fopen(fn, "w");
  fprintf(f, "# found by work/A1_backtrack_sa/sa.c, stable matchings (search counter) = %ld\n%d\n", s0, n);
  for (int a = 0; a < n; a++) { for (int k = 0; k < n; k++) fprintf(f, "%d ", mp[a][k] + 1); fprintf(f, "\n"); }
  for (int a = 0; a < n; a++) { for (int k = 0; k < n; k++) fprintf(f, "%d ", wp[a][k] + 1); fprintf(f, "\n"); }
  fclose(f);
}

static int load(const char *fn) {
  FILE *f = fopen(fn, "r"); if (!f) return 0;
  char line[4096]; int vals[2 * MAXN * MAXN + 1]; int nv = 0;
  while (fgets(line, sizeof line, f)) {
    char *h = strchr(line, '#'); if (h) *h = 0;
    char *p = line; int v, off;
    while (sscanf(p, "%d%n", &v, &off) == 1) { vals[nv++] = v; p += off; }
  }
  fclose(f);
  n = vals[0];
  for (int a = 0; a < n; a++) for (int k = 0; k < n; k++) { mp[a][k] = vals[1 + a * n + k] - 1; wp[a][k] = vals[1 + n * n + a * n + k] - 1; }
  return 1;
}

int main(int argc, char **argv) {
  if (argc < 9) { fprintf(stderr, "usage\n"); return 1; }
  n = atoi(argv[1]); rs = strtoull(argv[2], 0, 10) * 0x9E3779B97F4A7C15ULL + 1;
  long iters = atol(argv[3]); int restarts = atoi(argv[4]);
  lambda = atof(argv[5]); double T0 = atof(argv[6]), T1 = atof(argv[7]);
  const char *out = argv[8]; const char *init = argc > 9 ? argv[9] : 0;
  long globalbest = -1;
  char fn[512];
  for (int r = 0; r < restarts; r++) {
    if (init) load(init); else { for (int a = 0; a < n; a++) { random_perm(mp[a]); random_perm(wp[a]); } }
    rebuild_ranks();
    long s0; double sc = score(&s0); long best = s0;
    for (long it = 0; it < iters; it++) {
      double T = T0 * pow(T1 / T0, (double)it / iters);
      int side = rnd() & 1, a = rnd() % n, i = rnd() % n, j;
      if (rnd() & 1) { j = (i + 1) % n; } else { j = rnd() % n; }
      if (i == j) continue;
      int (*P)[MAXN] = side ? wp : mp;
      int t = P[a][i]; P[a][i] = P[a][j]; P[a][j] = t;
      rebuild_ranks();
      long ns0; double nsc = score(&ns0);
      if (nsc >= sc || urand() < exp((nsc - sc) / T)) {
        sc = nsc; s0 = ns0;
        if (s0 > best) best = s0;
        if (s0 > globalbest) {
          globalbest = s0;
          snprintf(fn, sizeof fn, "%s_best.txt", out); save(fn, s0);
        }
      } else { t = P[a][i]; P[a][i] = P[a][j]; P[a][j] = t; }
    }
    rebuild_ranks();
    printf("restart %d best %ld global %ld\n", r, best, globalbest);
    fflush(stdout);
  }
  printf("FINAL n=%d global_best=%ld\n", n, globalbest);
  return 0;
}
