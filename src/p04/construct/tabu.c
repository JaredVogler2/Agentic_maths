/*
 * tabu.c -- weighted tabu / breakout local search for P04-type covers (construction line; heuristic).
 *
 * Rows: real classes (a,m), 1 <= a <= m, minmod <= m <= maxmod, m not excluded, with >= Hmin hits in [1,n].
 * A row is "short" if it has < L hits.  A state is a PACKING: chosen rows are pairwise point-disjoint
 * with pairwise distinct moduli; some points may be uncovered.
 * Objective (unweighted):  U = #uncovered points,  S = #short rows.  (U,S) = (0,0) with L = 3 is an H=3 cover;
 * U = 0 is an ordinary cover (IRDCS if Hmin = 2) with S short classes.
 * Search: pick a random uncovered point x; among rows r through x evaluate the move "add r, drop every chosen row
 * that meets r or has r's modulus" with the WEIGHTED objective  F = sum_{x uncovered} w_x + sum_{short chosen} ws_r;
 * take the best non-tabu move (aspiration: allowed if it gives a new best unweighted value); dropped rows are tabu
 * for tenure iterations.  Breakout: when the best move does not decrease F, weights of uncovered points and of
 * chosen short rows are increased by 1 (with probability pbump).  Periodically weights are decayed.
 *
 * -hard: treat -T as a hard budget on the number of short rows (moves exceeding it are not allowed); the
 *        objective is then the weighted number of uncovered points only (short weights unused).
 * Options: -n N -H Hmin(2) -L L(3) -m minmod -M maxmod -x list -seed S -time SECS -tt tenure(10) -pb pbump(0.3)
 *          -ws initial short weight (2) -init FILE
 * Output: "BEST n= t= U= S= CERT {...}" whenever the best (U,S) (lexicographic on U+S*?; see code) improves,
 *         "FINAL ..." at the end.
 * Build: gcc -O3 -march=native -o tabu src/p04/construct/tabu.c
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define MAXN 1024

static int n, Hmin = 2, Lshort = 3, minmod = 2, maxmod = 1 << 30;
static unsigned char excl[MAXN + 2];
static double time_limit = 10.0, pbump = 0.3;
static int tenure = 10, ws0 = 2, target_S = 0, hard = 0;
static const char *init_file = NULL;

static int R;
static int *r_off, *r_pts, *r_mod, *r_a, *r_short;
static int *p_off, *p_rows;
static int *m_off, *m_rows;

static int owner[MAXN + 2];       /* row covering x, -1 if uncovered */
static int modrow[MAXN + 2];      /* row using modulus m, -1 if none */
static long long *wsum;           /* for chosen rows: sum of point weights */
static long long w[MAXN + 2];     /* point weights */
static long long *wsr;            /* short-row weights */
static long long *tabu_until;
static unsigned char *insol;
static int unc[MAXN + 2], unc_pos[MAXN + 2], nunc;
static int nshort;
static long long *stamp; static long long curstamp = 1;

static uint64_t rng_s = 88172645463325252ULL;
static inline uint64_t rng(void) { rng_s ^= rng_s >> 12; rng_s ^= rng_s << 25; rng_s ^= rng_s >> 27; return rng_s * 2685821657736338717ULL; }
static inline int rnd(int k) { return (int)(rng() % (uint64_t)k); }
static inline double rndu(void) { return (rng() >> 11) * (1.0 / 9007199254740992.0); }
static double cpu(void) { return (double)clock() / CLOCKS_PER_SEC; }

static void unc_add(int x) { unc_pos[x] = nunc; unc[nunc++] = x; }
static void unc_del(int x) { int p = unc_pos[x]; int y = unc[--nunc]; unc[p] = y; unc_pos[y] = p; }

static void build(void) {
    int cap_rows = 0; long long tot = 0;
    for (int m = 2; m <= n; m++) { cap_rows += m; for (int a = 1; a <= m && a <= n; a++) tot += (n - a) / m + 1; }
    r_off = malloc(sizeof(int) * (cap_rows + 2)); r_mod = malloc(sizeof(int) * (cap_rows + 1));
    r_a = malloc(sizeof(int) * (cap_rows + 1)); r_short = malloc(sizeof(int) * (cap_rows + 1));
    r_pts = malloc(sizeof(int) * (tot + 1));
    R = 0; int np = 0;
    for (int m = 2; m <= n; m++) {
        if (m < minmod || m > maxmod || excl[m]) continue;
        for (int a = 1; a <= m && a <= n; a++) {
            int k = (n - a) / m + 1;
            if (k < Hmin) continue;
            r_off[R] = np; r_mod[R] = m; r_a[R] = a; r_short[R] = k < Lshort;
            for (int x = a; x <= n; x += m) r_pts[np++] = x;
            R++;
        }
    }
    r_off[R] = np;
    p_off = calloc(n + 2, sizeof(int)); p_rows = malloc(sizeof(int) * (np + 1));
    for (int i = 0; i < np; i++) p_off[r_pts[i] + 1]++;
    for (int x = 1; x <= n + 1; x++) p_off[x] += p_off[x - 1];
    int *fill = calloc(n + 2, sizeof(int));
    for (int r = 0; r < R; r++) for (int i = r_off[r]; i < r_off[r + 1]; i++) { int x = r_pts[i]; p_rows[p_off[x] + fill[x]++] = r; }
    m_off = calloc(n + 3, sizeof(int)); m_rows = malloc(sizeof(int) * (R + 1));
    for (int r = 0; r < R; r++) m_off[r_mod[r] + 1]++;
    for (int m = 1; m <= n + 2; m++) m_off[m] += m_off[m - 1];
    int *mf = calloc(n + 3, sizeof(int));
    for (int r = 0; r < R; r++) m_rows[m_off[r_mod[r]] + mf[r_mod[r]]++] = r;
    free(fill); free(mf);
    wsum = calloc(R, sizeof(long long)); wsr = malloc(sizeof(long long) * R); tabu_until = calloc(R, sizeof(long long));
    insol = calloc(R, 1); stamp = calloc(R, sizeof(long long));
    for (int r = 0; r < R; r++) wsr[r] = ws0;
}

static void remove_row(int r) {
    insol[r] = 0; modrow[r_mod[r]] = -1; nshort -= r_short[r];
    for (int i = r_off[r]; i < r_off[r + 1]; i++) { int x = r_pts[i]; owner[x] = -1; unc_add(x); }
}
static void add_row(int r) {
    insol[r] = 1; modrow[r_mod[r]] = r; nshort += r_short[r];
    long long s = 0;
    for (int i = r_off[r]; i < r_off[r + 1]; i++) { int x = r_pts[i]; owner[x] = r; unc_del(x); s += w[x]; }
    wsum[r] = s;
}

static void print_state(const char *tag) {
    printf("%s n=%d t=%.2f U=%d S=%d CERT {\"n\": %d, \"classes\": [", tag, n, cpu(), nunc, nshort, n);
    int first = 1;
    for (int m = 2; m <= n; m++) if (modrow[m] >= 0) { printf("%s[%d, %d]", first ? "" : ", ", r_a[modrow[m]], m); first = 0; }
    printf("], \"holes\": [");
    first = 1;
    for (int x = 1; x <= n; x++) if (owner[x] < 0) { printf("%s%d", first ? "" : ", ", x); first = 0; }
    printf("]}\n");
    fflush(stdout);
}

static int find_row(int a, int m) {
    a = ((a - 1) % m + m) % m + 1;
    if (m > n) return -1;
    for (int j = m_off[m]; j < m_off[m + 1]; j++) if (r_a[m_rows[j]] == a) return m_rows[j];
    return -1;
}


/* maximal extension of the current full cover: largest [u,v] containing [1,n] on which every integer lies in
   exactly one chosen class; returns #short classes (hits < Lshort) on [u,v] and sets *pu,*pv. */
static int hcount(long long x) {
    int c = 0;
    for (int m = 2; m <= n; m++) if (modrow[m] >= 0) { long long a = r_a[modrow[m]]; if (((x - a) % m + m) % m == 0) c++; }
    return c;
}
static int ext_short(int *pu, int *pv) {
    int u = 1, v = n;
    while (u > 1 - n && hcount(u - 1) == 1) u--;
    while (v < 2 * n && hcount(v + 1) == 1) v++;
    int s = 0;
    for (int m = 2; m <= n; m++) if (modrow[m] >= 0) {
        long long a = r_a[modrow[m]];
        long long first = u + (((a - u) % m) + m) % m;       /* least element >= u */
        int k = first > v ? 0 : (int)((v - first) / m + 1);
        if (k < Lshort) s++;
    }
    *pu = u; *pv = v;
    return s;
}
static void print_ext(int u, int v, int s) {
    int N = v - u + 1;
    printf("XCOVER n=%d t=%.2f base_n=%d shift=%d S=%d CERT {\"n\": %d, \"classes\": [", N, cpu(), n, 1 - u, s, N);
    int first = 1;
    for (int m = 2; m <= n; m++) if (modrow[m] >= 0) {
        int a = r_a[modrow[m]];
        int a2 = (((a - u) % m) + m) % m + 1;
        printf("%s[%d, %d]", first ? "" : ", ", a2, m); first = 0;
    }
    printf("], \"holes\": []}\n");
    fflush(stdout);
}

#define NEXT() (i + 1 < argc ? argv[++i] : (fprintf(stderr, "missing value for %s\n", argv[i]), exit(2), (char *)0))
int main(int argc, char **argv) {
    uint64_t seed = 1;
    for (int i = 1; i < argc; i++) {
        const char *a = argv[i];
        if (!strcmp(a, "-n")) n = atoi(NEXT());
        else if (!strcmp(a, "-H")) Hmin = atoi(NEXT());
        else if (!strcmp(a, "-L")) Lshort = atoi(NEXT());
        else if (!strcmp(a, "-m")) minmod = atoi(NEXT());
        else if (!strcmp(a, "-M")) maxmod = atoi(NEXT());
        else if (!strcmp(a, "-x")) { char *s = NEXT(); for (char *t = strtok(s, ","); t; t = strtok(NULL, ",")) { int v = atoi(t); if (v >= 0 && v <= MAXN) excl[v] = 1; } }
        else if (!strcmp(a, "-seed")) seed = strtoull(NEXT(), 0, 10);
        else if (!strcmp(a, "-time")) time_limit = atof(NEXT());
        else if (!strcmp(a, "-tt")) tenure = atoi(NEXT());
        else if (!strcmp(a, "-pb")) pbump = atof(NEXT());
        else if (!strcmp(a, "-ws")) ws0 = atoi(NEXT());
        else if (!strcmp(a, "-T")) target_S = atoi(NEXT());
        else if (!strcmp(a, "-hard")) hard = 1;
        else if (!strcmp(a, "-init")) init_file = NEXT();
        else { fprintf(stderr, "unknown option %s\n", a); return 2; }
    }
    if (n < 2 || n > MAXN - 2) return 2;
    rng_s ^= seed * 0x9E3779B97F4A7C15ULL; for (int k = 0; k < 10; k++) rng();
    build();
    for (int x = 1; x <= n; x++) { owner[x] = -1; w[x] = 1; unc_add(x); }
    for (int m = 0; m <= n + 1; m++) modrow[m] = -1;
    if (init_file) {
        FILE *f = fopen(init_file, "r"); static char buf[1 << 20];
        size_t len = fread(buf, 1, sizeof buf - 1, f); buf[len] = 0; fclose(f);
        char *p = strstr(buf, "\"classes\""); p = strchr(p, '[') + 1;
        while (1) {
            char *q = strchr(p, '['), *e = strchr(p, ']');
            if (!q || (e && e < q)) break;
            int a, m; if (sscanf(q, "[%d , %d]", &a, &m) != 2) break;
            int r = find_row(a, m);
            if (r >= 0 && modrow[m] < 0) { int ok = 1; for (int i = r_off[r]; i < r_off[r + 1]; i++) if (owner[r_pts[i]] >= 0) ok = 0; if (ok) add_row(r); }
            p = strchr(q, ']') + 1;
        }
    }
    int bestU = nunc + 1, bestS = 1 << 30;   /* best by (U, S) lexicographic */
    int bestS_U0 = 1 << 30;                  /* best S among full covers */
    int bestXS = 1 << 30;                    /* best S among proper maximal extensions */
    long long it = 0;
    double t0 = cpu();
    int conf[MAXN + 2];
    while (1) {
        if ((it & 1023) == 0 && cpu() - t0 > time_limit) break;
        it++;
        if (nunc == 0) {
            /* full cover: record, then kick: remove a random short row (or random row) */
            if (nshort < bestS_U0) { bestS_U0 = nshort; print_state("COVER"); if (nshort <= target_S) break; }
            { int u, v, xs = ext_short(&u, &v);
              if ((u < 1 || v > n) && xs < bestXS) { bestXS = xs; print_ext(u, v, xs); if (xs <= target_S) break; } }
            /* bump short weights */
            for (int m = 2; m <= n; m++) if (modrow[m] >= 0 && r_short[modrow[m]]) wsr[modrow[m]]++;
            int cand[MAXN + 2], nc = 0;
            for (int m = 2; m <= n; m++) if (modrow[m] >= 0 && r_short[modrow[m]]) cand[nc++] = modrow[m];
            if (nc == 0) break;
            int r = cand[rnd(nc)];
            remove_row(r); tabu_until[r] = it + tenure + rnd(tenure + 1);
            continue;
        }
        int x = unc[rnd(nunc)];
        long long bestd = 1LL << 60; int bestr = -1, nties = 0;
        for (int j = p_off[x]; j < p_off[x + 1]; j++) {
            int r = p_rows[j];
            curstamp++;
            int nconf = 0;
            long long d = 0; int dU = 0, dS = r_short[r];
            for (int i = r_off[r]; i < r_off[r + 1]; i++) {
                int y = r_pts[i]; d -= w[y];
                int c = owner[y];
                if (c >= 0 && stamp[c] != curstamp) { stamp[c] = curstamp; conf[nconf++] = c; }
            }
            int cm = modrow[r_mod[r]];
            if (cm >= 0 && stamp[cm] != curstamp) { stamp[cm] = curstamp; conf[nconf++] = cm; }
            dU = -(r_off[r + 1] - r_off[r]);
            for (int k = 0; k < nconf; k++) { int c = conf[k]; d += wsum[c]; dU += r_off[c + 1] - r_off[c]; if (r_short[c]) { d -= wsr[c]; dS--; } }
            if (r_short[r]) d += wsr[r];
            int U2 = nunc + dU, S2 = nshort + dS;
            if (hard && S2 > target_S) continue;
            int aspir = (U2 < bestU) || (U2 == bestU && S2 < bestS);
            if (tabu_until[r] > it && !aspir) continue;
            if (d < bestd) { bestd = d; bestr = r; nties = 1; }
            else if (d == bestd) { nties++; if (rnd(nties) == 0) bestr = r; }
        }
        if (bestr < 0) continue;
        if (bestd >= 0 && rndu() < pbump) {
            for (int k = 0; k < nunc; k++) w[unc[k]]++;
            for (int m = 2; m <= n; m++) if (modrow[m] >= 0 && r_short[modrow[m]]) wsr[modrow[m]]++;
        }
        /* apply */
        int r = bestr;
        curstamp++;
        int nconf = 0;
        for (int i = r_off[r]; i < r_off[r + 1]; i++) { int c = owner[r_pts[i]]; if (c >= 0 && stamp[c] != curstamp) { stamp[c] = curstamp; conf[nconf++] = c; } }
        int cm = modrow[r_mod[r]];
        if (cm >= 0 && stamp[cm] != curstamp) { stamp[cm] = curstamp; conf[nconf++] = cm; }
        for (int k = 0; k < nconf; k++) { remove_row(conf[k]); tabu_until[conf[k]] = it + tenure + rnd(tenure + 1); }
        add_row(r);
        if (nunc < bestU || (nunc == bestU && nshort < bestS)) {
            bestU = nunc; bestS = nshort;
            if (nunc <= 2) print_state("BEST");
        }
    }
    printf("FINAL n=%d iters=%lld secs=%.2f bestU=%d bestS=%d bestS_cover=%d bestS_ext=%d\n", n, it, cpu() - t0, bestU, bestS, bestS_U0 == (1 << 30) ? -1 : bestS_U0, bestXS == (1 << 30) ? -1 : bestXS);
    return 0;
}
