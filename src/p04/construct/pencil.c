/*
 * pencil.c -- exhaustive search over "k-pencil" covers (P04 construction line; restricted search).
 *
 * A pencil point is an integer c outside [1,n].  The pencil through c is the set of classes
 * x == c (mod m) (restricted to [1,n]).  A k-pencil cover is a cover of [1,n] (exact, distinct moduli,
 * every class >= Hmin hits, at most T classes with < L hits) all of whose classes pass through one of k
 * given pencil points.  For each set of k pencil points (right points in [n+1, n+W], left points in
 * [1-W, 0]) the restricted exact-cover instance has at most k rows per modulus and is solved COMPLETELY
 * by an MRV backtracker (so "no cover" is exact FOR THAT RESTRICTED INSTANCE only).
 *
 * Options: -n N  -H Hmin(3)  -L L(3)  -T T(0)  -k 2|3  -W width(n/2)  -x list (excluded moduli)
 *          -m minmod  -c (count solutions per instance instead of stopping at the first)  -v
 * Output: "SOL k=.. pts=[..] cost=.. CERT {...}" for each instance with a cover (first cover only),
 *         and a summary line "SUMMARY n=.. instances=.. with_cover=.. best_cost=.. secs=..".
 * Build: gcc -O3 -march=native -o pencil src/p04/construct/pencil.c
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define MAXN 512
#define WD 8
typedef struct { uint64_t w[WD]; } bs_t;

static int n, Hmin = 3, Lshort = 3, T = 0, K = 2, Wd = 0, minmod = 2, verbose = 0;
static unsigned char excl[MAXN + 2];

static int R;
static int ra[3 * MAXN], rm[3 * MAXN], rk[3 * MAXN], rshort[3 * MAXN];
static bs_t rbs[3 * MAXN];
static int prow[MAXN + 2][3 * MAXN / 2 + 8], nprow[MAXN + 2];
static int chosen[MAXN], nch;
static long long nodes;
static int best_cost;

static inline int bget(const bs_t *b, int x) { return (b->w[x >> 6] >> (x & 63)) & 1; }
static inline void bset(bs_t *b, int x) { b->w[x >> 6] |= 1ULL << (x & 63); }
static inline int disj(const bs_t *a, const bs_t *b) { for (int i = 0; i < WD; i++) if (a->w[i] & b->w[i]) return 0; return 1; }

static int used_mod[MAXN + 2];

static int dfs(bs_t *cov, int ncov, int cost) {
    if (ncov == n) return 1;
    nodes++;
    int bx = -1, bc = 1 << 30;
    for (int x = 1; x <= n; x++) {
        if (bget(cov, x)) continue;
        int c = 0;
        for (int j = 0; j < nprow[x] && c < bc; j++) {
            int r = prow[x][j];
            if (used_mod[rm[r]] || (rshort[r] && cost >= T) || !disj(&rbs[r], cov)) continue;
            c++;
        }
        if (c == 0) return 0;
        if (c < bc) { bc = c; bx = x; }
    }
    for (int j = 0; j < nprow[bx]; j++) {
        int r = prow[bx][j];
        if (used_mod[rm[r]] || (rshort[r] && cost >= T) || !disj(&rbs[r], cov)) continue;
        bs_t c2 = *cov;
        for (int i = 0; i < WD; i++) c2.w[i] |= rbs[r].w[i];
        used_mod[rm[r]] = 1; chosen[nch++] = r;
        if (dfs(&c2, ncov + rk[r], cost + rshort[r])) return 1;
        used_mod[rm[r]] = 0; nch--;
    }
    return 0;
}

static int instance(const int *pts, int k) {
    R = 0;
    for (int x = 1; x <= n; x++) nprow[x] = 0;
    for (int m = minmod; m <= n; m++) {
        if (excl[m]) continue;
        int as[3], na = 0;
        for (int i = 0; i < k; i++) {
            int a = ((pts[i] - 1) % m + m) % m + 1;
            int dup = 0; for (int t = 0; t < na; t++) if (as[t] == a) dup = 1;
            if (dup) continue;
            as[na++] = a;
            if (a > n) continue;
            int hk = (n - a) / m + 1;
            if (hk < Hmin) continue;
            ra[R] = a; rm[R] = m; rk[R] = hk; rshort[R] = hk < Lshort;
            memset(&rbs[R], 0, sizeof(bs_t));
            for (int x = a; x <= n; x += m) { bset(&rbs[R], x); prow[x][nprow[x]++] = R; }
            R++;
        }
    }
    for (int x = 1; x <= n; x++) if (nprow[x] == 0) return 0;
    bs_t cov; memset(&cov, 0, sizeof cov);
    memset(used_mod, 0, sizeof used_mod);
    nch = 0;
    return dfs(&cov, 0, 0);
}

#define NEXT() (i + 1 < argc ? argv[++i] : (fprintf(stderr, "missing value for %s\n", argv[i]), exit(2), (char *)0))
int main(int argc, char **argv) {
    for (int i = 1; i < argc; i++) {
        const char *a = argv[i];
        if (!strcmp(a, "-n")) n = atoi(NEXT());
        else if (!strcmp(a, "-H")) Hmin = atoi(NEXT());
        else if (!strcmp(a, "-L")) Lshort = atoi(NEXT());
        else if (!strcmp(a, "-T")) T = atoi(NEXT());
        else if (!strcmp(a, "-k")) K = atoi(NEXT());
        else if (!strcmp(a, "-W")) Wd = atoi(NEXT());
        else if (!strcmp(a, "-m")) minmod = atoi(NEXT());
        else if (!strcmp(a, "-v")) verbose = 1;
        else if (!strcmp(a, "-x")) { char *s = NEXT(); for (char *t = strtok(s, ","); t; t = strtok(NULL, ",")) { int v = atoi(t); if (v >= 0 && v <= MAXN) excl[v] = 1; } }
        else { fprintf(stderr, "unknown option %s\n", a); return 2; }
    }
    if (n < 3 || n > MAXN - 2 || K < 1 || K > 3) { fprintf(stderr, "bad args\n"); return 2; }
    if (!Wd) Wd = n / 2;
    /* candidate pencil points: right n+1..n+Wd, left 0..1-Wd.  Enumerate k-subsets (as sorted index tuples). */
    int P = 2 * Wd, pt[2 * MAXN];
    for (int i = 0; i < Wd; i++) { pt[i] = n + 1 + i; pt[Wd + i] = -i; }
    long long inst = 0, withc = 0;
    clock_t t0 = clock();
    int idx[3];
    for (idx[0] = 0; idx[0] < P; idx[0]++)
        for (idx[1] = (K >= 2 ? idx[0] + 1 : P); K < 2 ? idx[1] == P : idx[1] < P; idx[1]++)
            for (idx[2] = (K >= 3 ? idx[1] + 1 : P); K < 3 ? idx[2] == P : idx[2] < P; idx[2]++) {
                int pts[3];
                for (int t = 0; t < K; t++) pts[t] = pt[idx[t]];
                inst++;
                if (instance(pts, K)) {
                    withc++;
                    int cost = 0; for (int t = 0; t < nch; t++) cost += rshort[chosen[t]];
                    printf("SOL n=%d k=%d pts=[", n, K);
                    for (int t = 0; t < K; t++) printf("%s%d", t ? "," : "", pts[t]);
                    printf("] cost=%d CERT {\"n\": %d, \"classes\": [", cost, n);
                    for (int t = 0; t < nch; t++) printf("%s[%d, %d]", t ? ", " : "", ra[chosen[t]], rm[chosen[t]]);
                    printf("]}\n");
                    fflush(stdout);
                }
                if (K < 3) break;
            }
    printf("SUMMARY n=%d H=%d T=%d k=%d W=%d instances=%lld with_cover=%lld nodes=%lld secs=%.2f\n", n, Hmin, T, K, Wd, inst, withc, nodes, (double)(clock() - t0) / CLOCKS_PER_SEC);
    return 0;
}
