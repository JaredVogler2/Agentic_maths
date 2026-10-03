// PS-L041 A5: rotation-poset counter and annealer for stable marriage instances.
// Counter "poset": Gale-Shapley man-optimal matching M0, one maximal chain of rotation eliminations
// M0 -> Mz (this finds every rotation, Gusfield-Irving 1989 Thm 2.5.x), explicit precedence relation
// (type 1: consecutive rotations of the same man; type 2: rotation that moves woman w'' from below m to
// above m precedes the rotation that moves m past w''), then count the closed sets (ideals) of the
// poset by recursion over the chain order (a linear extension).
// Counter "mdfs": enumerate stable matchings directly: from the matching of ideal I, eliminate only
// exposed rotations whose chain index exceeds max(I) (unique generation of ideals along a linear
// extension), exposure recomputed from the matching itself (no precedence relation used).
// Usage:
//   rp count file...                      print n, R, poset count, mdfs count
//   rp poset file                         print rotations and covering relations
//   rp anneal n seed iters restarts T0 T1 outprefix [init]   (score = poset count)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

#define MAXN 20
#define MAXR (MAXN * (MAXN - 1) / 2 + 2)
typedef struct { uint64_t w[3]; } bs;  // up to 192 rotations
static inline void bs_set(bs *b, int i) { b->w[i >> 6] |= 1ULL << (i & 63); }
static inline int bs_sub(const bs *a, const bs *b) {  // a subset of b
  return !((a->w[0] & ~b->w[0]) | (a->w[1] & ~b->w[1]) | (a->w[2] & ~b->w[2]));
}

static int n;
static int mp[MAXN][MAXN], wp[MAXN][MAXN], mr[MAXN][MAXN], wr[MAXN][MAXN];
static int R;
static int rlen[MAXR], rmen[MAXR][MAXN], rfrom[MAXR][MAXN], rto[MAXR][MAXN];
static int leave[MAXN][MAXN];  // leave[m][w] = rotation in which m leaves w, else -1
static bs pred[MAXR];

static void ranks(void) {
  for (int a = 0; a < n; a++) for (int k = 0; k < n; k++) { mr[a][mp[a][k]] = k; wr[a][wp[a][k]] = k; }
}

static void gale_shapley(int *match) {
  int nxt[MAXN], hus[MAXN], stk[MAXN], top = 0;
  for (int i = 0; i < n; i++) { nxt[i] = 0; hus[i] = -1; stk[top++] = i; }
  while (top) {
    int m = stk[--top];
    int w = mp[m][nxt[m]++];
    int h = hus[w];
    if (h < 0) hus[w] = m;
    else if (wr[w][m] < wr[w][h]) { hus[w] = m; stk[top++] = h; }
    else stk[top++] = m;
  }
  for (int w = 0; w < n; w++) match[hus[w]] = w;
}

// exposed rotations of a stable matching: next[m] = husband of s(m); returns number of rotations,
// cyc[k][...] lists men of rotation k
static int exposed(const int *match, int cyc[][MAXN], int *clen, int *nextm) {
  int hus[MAXN];
  for (int m = 0; m < n; m++) hus[match[m]] = m;
  for (int m = 0; m < n; m++) {
    nextm[m] = -1;
    for (int k = mr[m][match[m]] + 1; k < n; k++) {
      int w = mp[m][k];
      if (wr[w][m] < wr[w][hus[w]]) { nextm[m] = hus[w]; break; }
    }
  }
  int state[MAXN], pos[MAXN], path[MAXN], nc = 0;
  for (int m = 0; m < n; m++) state[m] = 0;
  for (int s = 0; s < n; s++) {
    if (state[s] || nextm[s] < 0) continue;
    int len = 0, m = s;
    while (m >= 0 && state[m] == 0) { state[m] = 1; pos[m] = len; path[len++] = m; m = nextm[m]; }
    if (m >= 0 && state[m] == 1) {  // cycle found within this path
      clen[nc] = 0;
      for (int i = pos[m]; i < len; i++) cyc[nc][clen[nc]++] = path[i];
      nc++;
    }
    for (int i = 0; i < len; i++) state[path[i]] = 2;
  }
  return nc;
}

static int M0[MAXN];

// Build rotations and precedence. Returns R.
static int build_poset(void) {
  int cur[MAXN], cyc[MAXN][MAXN], clen[MAXN], nextm[MAXN];
  // woman partner history: for crossing computation
  int whist_rot[MAXN][MAXN + 2], whist_man[MAXN][MAXN + 2], wh[MAXN];
  gale_shapley(M0);
  memcpy(cur, M0, sizeof cur);
  for (int m = 0; m < n; m++) for (int w = 0; w < n; w++) leave[m][w] = -1;
  for (int w = 0; w < n; w++) wh[w] = 0;
  for (int m = 0; m < n; m++) { int w = M0[m]; whist_man[w][0] = m; whist_rot[w][0] = -1; wh[w] = 1; }
  R = 0;
  for (;;) {
    int nc = exposed(cur, cyc, clen, nextm);
    if (!nc) break;
    int r = R++;
    rlen[r] = clen[0];
    int newm[MAXN];
    memcpy(newm, cur, sizeof newm);
    for (int i = 0; i < clen[0]; i++) {
      int m = cyc[0][i];
      rmen[r][i] = m; rfrom[r][i] = cur[m]; rto[r][i] = cur[nextm[m]];
      newm[m] = cur[nextm[m]];
      leave[m][cur[m]] = r;
    }
    for (int i = 0; i < clen[0]; i++) {
      int m = cyc[0][i], w = newm[m];
      whist_man[w][wh[w]] = m; whist_rot[w][wh[w]] = r; wh[w]++;
    }
    memcpy(cur, newm, sizeof cur);
  }
  for (int r = 0; r < R; r++) memset(&pred[r], 0, sizeof(bs));
  for (int r = 0; r < R; r++) {
    for (int i = 0; i < rlen[r]; i++) {
      int m = rmen[r][i], wf = rfrom[r][i], wt = rto[r][i];
      // type 1: rotation that moved m into wf
      if (M0[m] != wf) {
        int k = mr[m][wf] - 1;  // find previous partner: the rotation pi with rto = wf for m
        for (int q = 0; q < r; q++) for (int j = 0; j < rlen[q]; j++)
          if (rmen[q][j] == m && rto[q][j] == wf) bs_set(&pred[r], q);
        (void)k;
      }
      // type 2: women strictly between wf and wt on m's list
      for (int k = mr[m][wf] + 1; k < mr[m][wt]; k++) {
        int w2 = mp[m][k];
        // rotation where w2's partner goes from below m to above m
        for (int h = 1; h < wh[w2]; h++) {
          int a = whist_man[w2][h - 1], b = whist_man[w2][h];
          if (wr[w2][a] > wr[w2][m] && wr[w2][b] < wr[w2][m]) { bs_set(&pred[r], whist_rot[w2][h]); break; }
        }
      }
    }
  }
  return R;
}

static long ideal_rec(int i, bs I) {
  while (i < R && !bs_sub(&pred[i], &I)) i++;
  if (i >= R) return 1;
  long c = ideal_rec(i + 1, I);
  bs J = I; bs_set(&J, i);
  return c + ideal_rec(i + 1, J);
}

static long count_poset(void) {
  build_poset();
  bs I; memset(&I, 0, sizeof I);
  return ideal_rec(0, I);
}

// --- mdfs: direct enumeration over matchings, independent of pred[] ---
static long mdfs_cnt;
static int stable_check(const int *match) {
  int hus[MAXN];
  for (int m = 0; m < n; m++) hus[match[m]] = m;
  for (int m = 0; m < n; m++) for (int w = 0; w < n; w++)
    if (mr[m][w] < mr[m][match[m]] && wr[w][m] < wr[w][hus[w]]) return 0;
  return 1;
}
static int check_each;
static void mdfs(const int *match, int maxidx) {
  mdfs_cnt++;
  if (check_each && !stable_check(match)) { fprintf(stderr, "UNSTABLE reached\n"); exit(2); }
  int cyc[MAXN][MAXN], clen[MAXN], nextm[MAXN];
  int nc = exposed(match, cyc, clen, nextm);
  for (int k = 0; k < nc; k++) {
    int m0 = cyc[k][0];
    int id = leave[m0][match[m0]];
    if (id < 0) { fprintf(stderr, "unknown rotation\n"); exit(3); }
    if (id <= maxidx) continue;
    int nm[MAXN];
    memcpy(nm, match, sizeof nm);
    for (int i = 0; i < clen[k]; i++) nm[cyc[k][i]] = match[nextm[cyc[k][i]]];
    mdfs(nm, id);
  }
}
static long count_mdfs(void) {
  build_poset();  // only for rotation ids (leave[][]), not for pred[]
  mdfs_cnt = 0;
  mdfs(M0, -1);
  return mdfs_cnt;
}

static int load(const char *fn) {
  FILE *f = fopen(fn, "r"); if (!f) { fprintf(stderr, "cannot open %s\n", fn); exit(1); }
  char line[8192]; static int vals[2 * MAXN * MAXN + 1]; int nv = 0;
  while (fgets(line, sizeof line, f)) {
    char *h = strchr(line, '#'); if (h) *h = 0;
    char *p = line; int v, off;
    while (nv < 2 * MAXN * MAXN + 1 && sscanf(p, "%d%n", &v, &off) == 1) { vals[nv++] = v; p += off; }
  }
  fclose(f);
  n = vals[0];
  if (nv != 1 + 2 * n * n) { fprintf(stderr, "bad size %s\n", fn); exit(1); }
  for (int a = 0; a < n; a++) for (int k = 0; k < n; k++) { mp[a][k] = vals[1 + a * n + k] - 1; wp[a][k] = vals[1 + n * n + a * n + k] - 1; }
  for (int a = 0; a < n; a++) { int seen[MAXN] = {0}, seen2[MAXN] = {0};
    for (int k = 0; k < n; k++) { if (mp[a][k] < 0 || mp[a][k] >= n || seen[mp[a][k]]++) { fprintf(stderr, "bad list\n"); exit(1); }
      if (wp[a][k] < 0 || wp[a][k] >= n || seen2[wp[a][k]]++) { fprintf(stderr, "bad list\n"); exit(1); } } }
  ranks();
  return n;
}

static void save(const char *fn, long s0, const char *note) {
  FILE *f = fopen(fn, "w");
  fprintf(f, "# found by work/A5_rotation_poset/rp.c anneal (%s); stable matchings (poset counter) = %ld\n%d\n", note, s0, n);
  for (int a = 0; a < n; a++) { for (int k = 0; k < n; k++) fprintf(f, "%d ", mp[a][k] + 1); fprintf(f, "\n"); }
  for (int a = 0; a < n; a++) { for (int k = 0; k < n; k++) fprintf(f, "%d ", wp[a][k] + 1); fprintf(f, "\n"); }
  fclose(f);
}

static uint64_t rs;
static inline uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }

int main(int argc, char **argv) {
  if (argc < 2) return 1;
  if (!strcmp(argv[1], "count")) {
    check_each = 1;
    for (int i = 2; i < argc; i++) {
      load(argv[i]);
      long a = count_poset(); int r = R;
      long b = count_mdfs();
      printf("%s n=%d rotations=%d poset=%ld mdfs=%ld %s\n", argv[i], n, r, a, b, a == b ? "AGREE" : "DISAGREE");
    }
    return 0;
  }
  if (!strcmp(argv[1], "poset")) {
    load(argv[2]);
    long c = count_poset();
    printf("n=%d R=%d ideals=%ld\n", n, R, c);
    for (int r = 0; r < R; r++) {
      printf("rot %d len %d :", r, rlen[r]);
      for (int i = 0; i < rlen[r]; i++) printf(" (m%d w%d->w%d)", rmen[r][i] + 1, rfrom[r][i] + 1, rto[r][i] + 1);
      printf(" | pred:");
      for (int q = 0; q < R; q++) if (pred[r].w[q >> 6] >> (q & 63) & 1) printf(" %d", q);
      printf("\n");
    }
    return 0;
  }
  if (!strcmp(argv[1], "anneal")) {
    n = atoi(argv[2]); rs = strtoull(argv[3], 0, 10) * 0x9E3779B97F4A7C15ULL + 1;
    long iters = atol(argv[4]); int restarts = atoi(argv[5]);
    double T0 = atof(argv[6]), T1 = atof(argv[7]);
    const char *out = argv[8]; const char *init = argc > 9 ? argv[9] : 0;
    int nn = n; long gbest = -1; char fn[600], note[300];
    for (int r = 0; r < restarts; r++) {
      if (init) load(init); else {
        n = nn;
        for (int a = 0; a < n; a++) for (int s = 0; s < 2; s++) {
          int *p = s ? wp[a] : mp[a];
          for (int i = 0; i < n; i++) p[i] = i;
          for (int i = n - 1; i > 0; i--) { int j = rnd() % (i + 1); int t = p[i]; p[i] = p[j]; p[j] = t; }
        }
        ranks();
      }
      long s = count_poset(), best = s;
      if (s > gbest) { gbest = s; snprintf(note, sizeof note, "seed %s restart %d start", argv[3], r);
        snprintf(fn, sizeof fn, "%s_best.txt", out); save(fn, s, note); }
      for (long it = 0; it < iters; it++) {
        double T = T0 * pow(T1 / T0, (double)it / iters);
        int side = rnd() & 1, a = rnd() % n, i = rnd() % n, j;
        if (rnd() & 1) j = (i + 1) % n; else j = rnd() % n;
        if (i == j) continue;
        int (*P)[MAXN] = side ? wp : mp;
        int t = P[a][i]; P[a][i] = P[a][j]; P[a][j] = t;
        ranks();
        long ns = count_poset();
        // relative acceptance: delta measured in log scale so T is scale-free across n
        double d = log((double)ns) - log((double)s);
        if (ns >= s || urand() < exp(d / T)) {
          s = ns;
          if (s > best) best = s;
          if (s > gbest) {
            gbest = s;
            snprintf(note, sizeof note, "seed %s restart %d iter %ld", argv[3], r, it);
            snprintf(fn, sizeof fn, "%s_best.txt", out); save(fn, s, note);
          }
        } else { t = P[a][i]; P[a][i] = P[a][j]; P[a][j] = t; ranks(); }
      }
      printf("restart %d best %ld global %ld\n", r, best, gbest); fflush(stdout);
    }
    printf("FINAL n=%d global_best=%ld\n", nn, gbest);
    return 0;
  }
  return 1;
}
