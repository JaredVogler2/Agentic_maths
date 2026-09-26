/* ls.c -- tabu swap search for (n,r)-arcs in PG(2,q), q prime.
 * usage: ./ls q r n seed time_limit_sec [outfile]
 * State: a set S of exactly n points. Objective f(S) = sum over lines L of max(0, |S cap L| - r). f = 0 <=> arc.
 * Move: swap p in S (restricted to points on an over-full line) with p' not in S. The delta is computed in O(1):
 *   delta = -A[p] + B[p'] - [c_L == r],  L = line(p,p'),
 *   A[x] = #lines through x with c > r, B[x] = #lines through x with c >= r.
 * Tabu: a removed point may not be re-added for tt iterations, an added point may not be removed for tt iterations
 * (aspiration if the move gives a new best). Random restart-by-perturbation after a stall.
 * Output: on success prints SOLVED and the time, and writes the n points (x y z per line) to outfile.
 * Exit code 0 on success, 1 on timeout. The result must be re-checked by the independent checkers. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int q, r, n, N, K; /* K = q+1 */
static int pts[400][3];
static int ltp[400][20], pol[400][20];
static short lineof[400][400];
static int inS[400], cnt[400], A[400], B[400], Sl[400], nS, posS[400];
static long tabu_add[400], tabu_rem[400];
static unsigned long long rs;
static inline unsigned long long rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

static void norm(int *v) { for (int i = 0; i < 3; i++) if (v[i] % q) { int a = v[i] % q, inv = 1;
    for (int e = q - 2, b = a; e; e >>= 1, b = b * b % q) if (e & 1) inv = inv * b % q;
    for (int j = 0; j < 3; j++) v[j] = v[j] * inv % q; return; } }
static int idx(int *v) { int w[3] = {v[0], v[1], v[2]}; norm(w);
    for (int i = 0; i < N; i++) if (pts[i][0] == w[0] && pts[i][1] == w[1] && pts[i][2] == w[2]) return i; return -1; }

static void build(void) {
    N = 0; K = q + 1;
    for (int x = 0; x < q; x++) for (int y = 0; y < q; y++) for (int z = 0; z < q; z++) {
        int v[3] = {x, y, z}; if (!x && !y && !z) continue; int w[3] = {x, y, z}; norm(w);
        if (w[0] == x && w[1] == y && w[2] == z) { pts[N][0] = x; pts[N][1] = y; pts[N][2] = z; N++; } (void)v; }
    int lc[400] = {0}, pc[400] = {0};
    for (int j = 0; j < N; j++) for (int i = 0; i < N; i++)
        if ((pts[j][0] * pts[i][0] + pts[j][1] * pts[i][1] + pts[j][2] * pts[i][2]) % q == 0) { pol[j][lc[j]++] = i; ltp[i][pc[i]++] = j; }
    for (int j = 0; j < N; j++) for (int a = 0; a < K; a++) for (int b = 0; b < K; b++) lineof[pol[j][a]][pol[j][b]] = (short)j;
}
static void addp(int p) { inS[p] = 1; posS[p] = nS; Sl[nS++] = p;
    for (int k = 0; k < K; k++) { int L = ltp[p][k], c = cnt[L]++;
        if (c == r) for (int t = 0; t < K; t++) A[pol[L][t]]++;
        if (c == r - 1) for (int t = 0; t < K; t++) B[pol[L][t]]++; } }
static void remp(int p) { inS[p] = 0; int i = posS[p]; Sl[i] = Sl[--nS]; posS[Sl[i]] = i;
    for (int k = 0; k < K; k++) { int L = ltp[p][k], c = cnt[L]--;
        if (c == r + 1) for (int t = 0; t < K; t++) A[pol[L][t]]--;
        if (c == r) for (int t = 0; t < K; t++) B[pol[L][t]]--; } }
static int f(void) { int s = 0; for (int L = 0; L < N; L++) if (cnt[L] > r) s += cnt[L] - r; return s; }

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: ls q r n seed time [out]\n"); return 2; }
    q = atoi(argv[1]); r = atoi(argv[2]); n = atoi(argv[3]); rs = 88172645463325252ULL ^ (unsigned long long)atoll(argv[4]) * 2654435761ULL;
    double tl = atof(argv[5]); const char *out = argc > 6 ? argv[6] : NULL;
    build(); (void)idx;
    double t0 = now(); long it = 0, lastimp = 0, restarts = 0; int best = 1 << 30, globbest = 1 << 30;
    memset(inS, 0, sizeof inS); memset(cnt, 0, sizeof cnt); memset(A, 0, sizeof A); memset(B, 0, sizeof B); nS = 0;
    while (nS < n) { int p = rnd() % N; if (!inS[p]) addp(p); }
    int cur = f();
    while (cur > 0) {
        it++;
        if ((it & 1023) == 0 && now() - t0 > tl) break;
        /* candidate removals: points of S on an over-full line */
        int bestd = 1 << 30, bp = -1, bq = -1, ties = 0;
        for (int a = 0; a < nS; a++) { int p = Sl[a]; if (A[p] == 0) continue;
            for (int p2 = 0; p2 < N; p2++) { if (inS[p2]) continue;
                int d = -A[p] + B[p2] - (cnt[lineof[p][p2]] == r);
                int tabu = (tabu_add[p2] > it) || (tabu_rem[p] > it);
                if (tabu && cur + d >= best) continue;
                if (d < bestd) { bestd = d; bp = p; bq = p2; ties = 1; }
                else if (d == bestd && (rnd() % (++ties)) == 0) { bp = p; bq = p2; } } }
        if (bp < 0) { int p = Sl[rnd() % nS], p2; do p2 = rnd() % N; while (inS[p2]); bp = p; bq = p2; bestd = 0; }
        remp(bp); addp(bq); cur += bestd;
        tabu_add[bp] = it + 5 + rnd() % 10; tabu_rem[bq] = it + 3 + rnd() % 5;
        if (cur < best) { best = cur; lastimp = it; if (best < globbest) globbest = best; }
        if (it - lastimp > 20000) { /* perturb */
            for (int k = 0; k < 3 + (int)(rnd() % 4); k++) { int p = Sl[rnd() % nS], p2; do p2 = rnd() % N; while (inS[p2]); remp(p); addp(p2); }
            cur = f(); best = cur; lastimp = it; restarts++; }
    }
    double dt = now() - t0;
    if (cur == 0) {
        printf("SOLVED q=%d r=%d n=%d seed=%s time=%.3fs iters=%ld perturbations=%ld\n", q, r, n, argv[4], dt, it, restarts);
        if (out) { FILE *fo = fopen(out, "w"); for (int a = 0; a < nS; a++) fprintf(fo, "%d %d %d\n", pts[Sl[a]][0], pts[Sl[a]][1], pts[Sl[a]][2]); fclose(fo); }
        return 0;
    }
    printf("TIMEOUT q=%d r=%d n=%d seed=%s time=%.3fs iters=%ld perturbations=%ld best_excess=%d\n", q, r, n, argv[4], dt, it, restarts, globbest);
    return 1;
}
