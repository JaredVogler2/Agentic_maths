/*
 * rsearch.c -- randomized DFS with restarts, and large-neighbourhood search (LNS),
 * for "capped-cost" covers of [1,n]  (P04 construction line; heuristic, NOT a proof tool
 * except where it reports a certificate, which must then be checked by both verifiers).
 *
 * Rows (candidate "classes"):
 *   - real classes (a,m), 1 <= a <= m, minmod <= m <= maxmod, m not excluded, with at least Hmin hits in [1,n];
 *     a real class costs 1 if it has fewer than L hits ("short"), else 0;
 *   - with -holes: one "hole" row {x} per point x, no modulus, cost 1 (an uncovered point).
 * A solution is a set of rows with pairwise distinct moduli partitioning [1,n].
 * Its cost is (#short classes + #holes).  Cost 0 with L = 3 is an H = 3 cover.
 *
 * Modes
 *   -mode dfs : randomized MRV depth-first search with Luby restarts for a solution of cost <= T (-T).
 *   -mode lns : start from any solution (or -init FILE), then destroy/repair with the randomized DFS,
 *               minimising the cost down to the target -T.
 *
 * Options: -n N  -H Hmin (2)  -L L (3)  -T target (0)  -holes  -m minmod (2)  -M maxmod  -x 2,3,4
 *          -seed S  -time SECS (CPU seconds)  -u unit (Luby unit, nodes)  -rn repair node limit
 *          -init FILE (JSON {"n":..,"classes":[[a,m],..]})  -q (quiet)
 * Output: lines "BEST t=<cpu s> cost=<c> short=<s> holes=<h> CERT {json}" on every improvement of
 *         the best solution, and a final "FINAL ..." line.  Holes are listed separately ("holes":[..]).
 *
 * Build: gcc -O3 -march=native -o rsearch src/p04/construct/rsearch.c
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define MAXN 1024

static int n, Hmin = 2, Lshort = 3, target = 0, use_holes = 0, minmod = 2, maxmod = 1 << 30, quiet = 0;
static unsigned char excl[MAXN + 2];
static double time_limit = 10.0;
static long long luby_unit = 2000, repair_nodes = 20000;
static const char *init_file = NULL;
static int mode_lns = 0;

/* rows */
static int R;
static int *r_off, *r_pts, *r_mod, *r_cost, *r_a;
static int *p_off, *p_rows; /* rows through point x */
static int *m_off, *m_rows; /* rows with modulus m */

/* state */
static int *dead;
static int cnt[2][MAXN + 2];
static unsigned char covered[MAXN + 2];
static int ncov, costused, cap;
static int sol[MAXN + 2], nsol;
static int found[MAXN + 2], nfound;
static long long nodes, node_limit;

/* rng: xorshift64* */
static uint64_t rng_s = 88172645463325252ULL;
static inline uint64_t rng(void) {
    rng_s ^= rng_s >> 12; rng_s ^= rng_s << 25; rng_s ^= rng_s >> 27;
    return rng_s * 2685821657736338717ULL;
}
static inline int rnd(int k) { return (int)(rng() % (uint64_t)k); }
static inline double rndu(void) { return (rng() >> 11) * (1.0 / 9007199254740992.0); }

static double cpu(void) { return (double)clock() / CLOCKS_PER_SEC; }

static inline void kill_row(int r) {
    if (dead[r]++ == 0) { int c = r_cost[r]; for (int i = r_off[r]; i < r_off[r + 1]; i++) cnt[c][r_pts[i]]--; }
}
static inline void unkill_row(int r) {
    if (--dead[r] == 0) { int c = r_cost[r]; for (int i = r_off[r]; i < r_off[r + 1]; i++) cnt[c][r_pts[i]]++; }
}
static void apply(int r) {
    for (int i = r_off[r]; i < r_off[r + 1]; i++) {
        int x = r_pts[i];
        covered[x] = 1;
        for (int j = p_off[x]; j < p_off[x + 1]; j++) kill_row(p_rows[j]);
    }
    int m = r_mod[r];
    if (m) for (int j = m_off[m]; j < m_off[m + 1]; j++) kill_row(m_rows[j]);
    ncov += r_off[r + 1] - r_off[r];
    costused += r_cost[r];
    sol[nsol++] = r;
}
static void unapply(int r) {
    nsol--;
    costused -= r_cost[r];
    ncov -= r_off[r + 1] - r_off[r];
    int m = r_mod[r];
    if (m) for (int j = m_off[m]; j < m_off[m + 1]; j++) unkill_row(m_rows[j]);
    for (int i = r_off[r]; i < r_off[r + 1]; i++) {
        int x = r_pts[i];
        covered[x] = 0;
        for (int j = p_off[x]; j < p_off[x + 1]; j++) unkill_row(p_rows[j]);
    }
}

/* randomized MRV DFS.  returns 1 found (copied to found[]), 0 exhausted, -1 node limit */
static int dfs(void) {
    if (ncov == n) { memcpy(found, sol, sizeof(int) * nsol); nfound = nsol; return 1; }
    if (++nodes > node_limit) return -1;
    int allow1 = costused < cap;
    int best = 1 << 30, bx = -1, nb = 0;
    for (int x = 1; x <= n; x++) {
        if (covered[x]) continue;
        int c = cnt[0][x] + (allow1 ? cnt[1][x] : 0);
        if (c == 0) return 0;
        if (c < best) { best = c; bx = x; nb = 1; }
        else if (c == best) { nb++; if (rnd(nb) == 0) bx = x; }
    }
    int opts[MAXN + 8], no = 0, n0 = 0;
    for (int j = p_off[bx]; j < p_off[bx + 1]; j++) {
        int r = p_rows[j];
        if (dead[r]) continue;
        if (r_cost[r] && !allow1) continue;
        opts[no++] = r;
    }
    /* shuffle, then put cost-0 rows first */
    for (int i = no - 1; i > 0; i--) { int k = rnd(i + 1); int t = opts[i]; opts[i] = opts[k]; opts[k] = t; }
    for (int i = 0; i < no; i++) if (r_cost[opts[i]] == 0) { int t = opts[i]; opts[i] = opts[n0]; opts[n0] = t; n0++; }
    for (int i = 0; i < no; i++) {
        int r = opts[i];
        apply(r);
        int res = dfs();
        unapply(r);
        if (res) return res;
    }
    return 0;
}

static long long luby(long long i) { /* 1,1,2,1,1,2,4,... (i >= 1) */
    for (long long k = 1;; k++) {
        long long p = (1LL << k) - 1;
        if (i == p) return 1LL << (k - 1);
        if (i < p) return luby(i - (1LL << (k - 1)) + 1);
    }
}

static int solcost(const int *s, int k, int *nshort, int *nholes) {
    int c = 0, sh = 0, ho = 0;
    for (int i = 0; i < k; i++) { c += r_cost[s[i]]; if (r_mod[s[i]]) sh += r_cost[s[i]]; else ho++; }
    if (nshort) *nshort = sh;
    if (nholes) *nholes = ho;
    return c;
}

static void print_sol(const char *tag, const int *s, int k) {
    int sh, ho, c = solcost(s, k, &sh, &ho);
    printf("%s n=%d t=%.2f cost=%d short=%d holes=%d CERT {\"n\": %d, \"classes\": [", tag, n, cpu(), c, sh, ho, n);
    int first = 1;
    for (int i = 0; i < k; i++) if (r_mod[s[i]]) { printf("%s[%d, %d]", first ? "" : ", ", r_a[s[i]], r_mod[s[i]]); first = 0; }
    printf("], \"holes\": [");
    first = 1;
    for (int i = 0; i < k; i++) if (!r_mod[s[i]]) { printf("%s%d", first ? "" : ", ", r_pts[r_off[s[i]]]); first = 0; }
    printf("]}\n");
    fflush(stdout);
}

static void build(void) {
    /* count rows */
    int cap_rows = 0;
    for (int m = 2; m <= n; m++) cap_rows += m;
    cap_rows += n + 1;
    r_off = malloc(sizeof(int) * (cap_rows + 2));
    r_mod = malloc(sizeof(int) * (cap_rows + 1));
    r_cost = malloc(sizeof(int) * (cap_rows + 1));
    r_a = malloc(sizeof(int) * (cap_rows + 1));
    int tot = 0;
    for (int m = 2; m <= n; m++) for (int a = 1; a <= m && a <= n; a++) tot += (n - a) / m + 1;
    tot += n + 1;
    r_pts = malloc(sizeof(int) * (tot + 1));
    R = 0; int np = 0;
    for (int m = 2; m <= n; m++) {
        if (m < minmod || m > maxmod || excl[m]) continue;
        for (int a = 1; a <= m; a++) {
            if (a > n) break;
            int k = (n - a) / m + 1;
            if (k < Hmin) continue;
            r_off[R] = np; r_mod[R] = m; r_a[R] = a; r_cost[R] = (k < Lshort);
            for (int x = a; x <= n; x += m) r_pts[np++] = x;
            R++;
        }
    }
    if (use_holes) for (int x = 1; x <= n; x++) { r_off[R] = np; r_mod[R] = 0; r_a[R] = x; r_cost[R] = 1; r_pts[np++] = x; R++; }
    r_off[R] = np;
    /* point -> rows */
    p_off = calloc(n + 2, sizeof(int)); p_rows = malloc(sizeof(int) * (np + 1));
    for (int i = 0; i < np; i++) p_off[r_pts[i] + 1]++;
    for (int x = 1; x <= n + 1; x++) p_off[x] += p_off[x - 1];
    int *fill = calloc(n + 2, sizeof(int));
    for (int r = 0; r < R; r++) for (int i = r_off[r]; i < r_off[r + 1]; i++) { int x = r_pts[i]; p_rows[p_off[x] + fill[x]++] = r; }
    /* modulus -> rows */
    m_off = calloc(n + 3, sizeof(int)); m_rows = malloc(sizeof(int) * (R + 1));
    for (int r = 0; r < R; r++) if (r_mod[r]) m_off[r_mod[r] + 1]++;
    for (int m = 1; m <= n + 2; m++) m_off[m] += m_off[m - 1];
    int *mf = calloc(n + 3, sizeof(int));
    for (int r = 0; r < R; r++) if (r_mod[r]) m_rows[m_off[r_mod[r]] + mf[r_mod[r]]++] = r;
    free(fill); free(mf);
    dead = calloc(R, sizeof(int));
    memset(cnt, 0, sizeof cnt);
    for (int r = 0; r < R; r++) for (int i = r_off[r]; i < r_off[r + 1]; i++) cnt[r_cost[r]][r_pts[i]]++;
}

static int find_row(int a, int m) {
    a = ((a - 1) % m + m) % m + 1;
    for (int j = m_off[m]; j < m_off[m + 1]; j++) if (r_a[m_rows[j]] == a) return m_rows[j];
    return -1;
}

static int read_init(const char *fn, int *s) {
    FILE *f = fopen(fn, "r");
    if (!f) { fprintf(stderr, "cannot open %s\n", fn); exit(2); }
    static char buf[1 << 20];
    size_t len = fread(buf, 1, sizeof buf - 1, f); buf[len] = 0; fclose(f);
    char *p = strstr(buf, "\"classes\"");
    if (!p) { fprintf(stderr, "no classes in %s\n", fn); exit(2); }
    p = strchr(p, '[') + 1;
    int k = 0;
    while (1) {
        char *q = strchr(p, '[');
        char *e = strchr(p, ']');
        if (!q || (e && e < q)) break;
        int a, m;
        if (sscanf(q, "[%d , %d]", &a, &m) != 2 && sscanf(q, "[%d,%d]", &a, &m) != 2) break;
        int r = find_row(a, m);
        if (r < 0) { fprintf(stderr, "init class (%d,%d) not a row\n", a, m); exit(2); }
        s[k++] = r;
        p = strchr(q, ']') + 1;
    }
    /* uncovered points become holes if allowed */
    return k;
}

/* ---------------- LNS ---------------- */
static int cur[MAXN + 2], ncur, curcost;
static int best_s[MAXN + 2], nbest, bestcost;
static unsigned char rm[MAXN + 2];

static int npts(int r) { return r_off[r + 1] - r_off[r]; }

static void destroy(int F) {
    memset(rm, 0, ncur);
    int freed = 0, kind = rnd(5);
    /* which class covers each point */
    static int owner[MAXN + 2];
    for (int i = 0; i < ncur; i++) for (int j = r_off[cur[i]]; j < r_off[cur[i] + 1]; j++) owner[r_pts[j]] = i;
    if (kind == 0) { /* window around a random point */
        int x0 = 1 + rnd(n);
        for (int w = 0; freed < F && w <= n; w++) {
            int xs[2] = {x0 - w, x0 + w};
            for (int t = 0; t < 2; t++) {
                int x = xs[t];
                if (x < 1 || x > n) continue;
                int i = owner[x];
                if (!rm[i]) { rm[i] = 1; freed += npts(cur[i]); }
            }
        }
    } else if (kind == 1) { /* short classes / holes first, then random */
        for (int i = 0; i < ncur; i++) if (r_cost[cur[i]] && rndu() < 0.7) { rm[i] = 1; freed += npts(cur[i]); }
        while (freed < F) { int i = rnd(ncur); if (!rm[i]) { rm[i] = 1; freed += npts(cur[i]); } }
    } else if (kind == 2) { /* modulus band */
        static int ord[MAXN + 2];
        for (int i = 0; i < ncur; i++) ord[i] = i;
        for (int i = 1; i < ncur; i++) { int t = ord[i], j = i; while (j > 0 && r_mod[cur[ord[j - 1]]] > r_mod[cur[t]]) { ord[j] = ord[j - 1]; j--; } ord[j] = t; }
        int s = rnd(ncur);
        for (int t = 0; t < ncur && freed < F; t++) { int i = ord[(s + t) % ncur]; if (!rm[i]) { rm[i] = 1; freed += npts(cur[i]); } }
    } else if (kind == 3) { /* ends: left or right window */
        int left = rnd(2);
        for (int w = 0; freed < F && w < n; w++) {
            int x = left ? 1 + w : n - w;
            int i = owner[x];
            if (!rm[i]) { rm[i] = 1; freed += npts(cur[i]); }
        }
    } else { /* random classes */
        while (freed < F) { int i = rnd(ncur); if (!rm[i]) { rm[i] = 1; freed += npts(cur[i]); } }
    }
}

static void run_lns(void) {
    double t0 = cpu();
    /* initial solution */
    if (init_file) {
        ncur = read_init(init_file, cur);
        for (int i = 0; i < ncur; i++) apply(cur[i]);
        if (ncov != n) {
            if (!use_holes) { fprintf(stderr, "init does not cover and no -holes\n"); exit(2); }
            for (int x = 1; x <= n; x++) if (!covered[x]) cur[ncur++] = R - n + (x - 1);
        }
        while (nsol) unapply(sol[nsol - 1]);
    } else {
        cap = 1 << 30;
        for (long long i = 1;; i++) {
            nodes = 0; node_limit = luby_unit * luby(i) * 10;
            if (dfs() == 1) break;
            if (cpu() - t0 > time_limit) { printf("FINAL n=%d NOINIT\n", n); return; }
        }
        memcpy(cur, found, sizeof(int) * nfound); ncur = nfound;
    }
    curcost = solcost(cur, ncur, 0, 0);
    memcpy(best_s, cur, sizeof(int) * ncur); nbest = ncur; bestcost = curcost;
    if (!quiet) print_sol("BEST", best_s, nbest);
    double F = n / 4.0 > 10 ? n / 4.0 : 10;
    long long it = 0, n_imp = 0, n_lat = 0, n_fail = 0, n_lim = 0;
    while (bestcost > target && cpu() - t0 < time_limit) {
        it++;
        destroy((int)F);
        int kc = 0;
        for (int i = 0; i < ncur; i++) if (!rm[i]) { apply(cur[i]); kc += r_cost[cur[i]]; }
        int strict = rndu() < 0.5 || curcost - kc == 0 ? 1 : 0;
        if (curcost - kc - 1 < 0) strict = 0;
        cap = curcost - kc - strict;
        nodes = 0; node_limit = repair_nodes;
        int res = dfs();
        while (nsol) unapply(sol[nsol - 1]);
        if (res == 1) {
            int nc = solcost(found, nfound, 0, 0);
            memcpy(cur, found, sizeof(int) * nfound); ncur = nfound;
            if (nc < curcost) n_imp++; else n_lat++;
            curcost = nc;
            if (curcost < bestcost) {
                bestcost = curcost; memcpy(best_s, cur, sizeof(int) * ncur); nbest = ncur;
                if (!quiet) print_sol("BEST", best_s, nbest);
            }
            F *= 1.02;
        } else if (res == 0) { n_fail++; F *= 1.03; }
        else { n_lim++; F *= 0.97; }
        if (F < 6) F = 6;
        if (F > n) F = n;
    }
    print_sol("FINAL", best_s, nbest);
    printf("STATS n=%d iters=%lld improve=%lld lateral=%lld exhausted=%lld limit=%lld F=%.1f secs=%.2f\n",
           n, it, n_imp, n_lat, n_fail, n_lim, F, cpu() - t0);
}

static void run_dfs(void) {
    double t0 = cpu();
    cap = target;
    long long tot = 0;
    for (long long i = 1; cpu() - t0 < time_limit; i++) {
        nodes = 0; node_limit = luby_unit * luby(i);
        int res = dfs();
        tot += nodes;
        if (res == 1) { print_sol("FINAL", found, nfound); printf("STATS n=%d restarts=%lld nodes=%lld secs=%.2f\n", n, i, tot, cpu() - t0); return; }
        if (res == 0) { printf("FINAL n=%d EXHAUSTED (complete search, no solution with cost <= %d) restarts=%lld nodes=%lld secs=%.2f\n", n, target, i, tot, cpu() - t0); return; }
    }
    printf("FINAL n=%d NOTFOUND cost<=%d nodes=%lld secs=%.2f\n", n, target, tot, cpu() - t0);
}

#define NEXT() (i + 1 < argc ? argv[++i] : (fprintf(stderr, "missing value for %s\n", argv[i]), exit(2), (char *)0))
int main(int argc, char **argv) {
    uint64_t seed = 1;
    for (int i = 1; i < argc; i++) {
        const char *a = argv[i];
        if (!strcmp(a, "-n")) n = atoi(NEXT());
        else if (!strcmp(a, "-H")) Hmin = atoi(NEXT());
        else if (!strcmp(a, "-L")) Lshort = atoi(NEXT());
        else if (!strcmp(a, "-T")) target = atoi(NEXT());
        else if (!strcmp(a, "-holes")) use_holes = 1;
        else if (!strcmp(a, "-m")) minmod = atoi(NEXT());
        else if (!strcmp(a, "-M")) maxmod = atoi(NEXT());
        else if (!strcmp(a, "-x")) { char *s = NEXT(); char *tok = strtok(s, ","); while (tok) { int v = atoi(tok); if (v >= 0 && v <= MAXN) excl[v] = 1; tok = strtok(NULL, ","); } }
        else if (!strcmp(a, "-seed")) seed = strtoull(NEXT(), 0, 10);
        else if (!strcmp(a, "-time")) time_limit = atof(NEXT());
        else if (!strcmp(a, "-u")) luby_unit = atoll(NEXT());
        else if (!strcmp(a, "-rn")) repair_nodes = atoll(NEXT());
        else if (!strcmp(a, "-init")) init_file = NEXT();
        else if (!strcmp(a, "-mode")) { const char *m = NEXT(); mode_lns = !strcmp(m, "lns"); }
        else if (!strcmp(a, "-q")) quiet = 1;
        else { fprintf(stderr, "unknown option %s\n", a); return 2; }
    }
    if (n < 2 || n > MAXN - 2) { fprintf(stderr, "need 2 <= n <= %d\n", MAXN - 2); return 2; }
    rng_s ^= seed * 0x9E3779B97F4A7C15ULL; if (!rng_s) rng_s = 1;
    for (int k = 0; k < 10; k++) rng();
    build();
    if (mode_lns) run_lns(); else run_dfs();
    return 0;
}
