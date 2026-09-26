/* T2-N01: dancing-links (Knuth Algorithm X) search for IRDCS with restricted moduli.
 *
 * Exact cover: primary columns = points 1..n (each covered exactly once);
 *              secondary columns = moduli (each used at most once).
 * Rows       = classes (a, m), 1 <= a <= min(m, n - m), m allowed  (so every class has >= 2 points of [1, n]).
 * Column choice: primary column of minimum size (MRV); ties broken by a seeded random key.
 * Row order inside a column: seeded random shuffle at build time.
 * Restarts: node budget per restart grows geometrically (Luby-like doubling); new seed each restart.
 *
 * Usage: t2n01_dlx n fam seed max_seconds [minmod] [maxmod] [force_m force_a ...]
 *   fam: "odd", "div4", "div8", "any", "v2eq1"(m = 2 mod 4), "div:K", "oddndiv3", "odddiv3"
 * Output (stdout): one line JSON {"n":..,"classes":[[a,m],...]} on success, else "NONE".
 * The caller must re-verify every certificate independently (t2n01_check.py); this program is untrusted.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int N, MINMOD = 2, MAXMOD = 1 << 30;
static char FAM[64];
static int FAMK = 0;

static int allowed(int m) {
    if (m < MINMOD || m > MAXMOD) return 0;
    if (!strcmp(FAM, "odd")) return m & 1;
    if (!strcmp(FAM, "div4")) return m % 4 == 0;
    if (!strcmp(FAM, "div8")) return m % 8 == 0;
    if (!strcmp(FAM, "any")) return 1;
    if (!strcmp(FAM, "v2eq1")) return m % 4 == 2;
    if (!strcmp(FAM, "oddndiv3")) return (m & 1) && (m % 3);
    if (!strcmp(FAM, "odddiv3")) return (m & 1) && (m % 3 == 0);
    if (!strncmp(FAM, "div:", 4)) return m % FAMK == 0;
    return 0;
}

/* dancing links structures */
typedef struct { int L, R, U, D, C, row; } Node;
static Node *nd;
static int *colsize, ncols, nprimary, nnodes, cap;
static int *rowA, *rowM, nrows;
static unsigned long long rng_state;
static unsigned long long rnd(void) { rng_state ^= rng_state << 13; rng_state ^= rng_state >> 7; rng_state ^= rng_state << 17; return rng_state; }
static int *colkey;

static int newnode(void) {
    if (nnodes >= cap) { cap *= 2; nd = realloc(nd, sizeof(Node) * cap); }
    return nnodes++;
}

static void cover(int c) {
    nd[nd[c].R].L = nd[c].L; nd[nd[c].L].R = nd[c].R;
    for (int i = nd[c].D; i != c; i = nd[i].D)
        for (int j = nd[i].R; j != i; j = nd[j].R) {
            nd[nd[j].D].U = nd[j].U; nd[nd[j].U].D = nd[j].D; colsize[nd[j].C]--;
        }
}
static void uncover(int c) {
    for (int i = nd[c].U; i != c; i = nd[i].U)
        for (int j = nd[i].L; j != i; j = nd[j].L) {
            colsize[nd[j].C]++; nd[nd[j].D].U = j; nd[nd[j].U].D = j;
        }
    nd[nd[c].R].L = c; nd[nd[c].L].R = c;
}

static int *sol, depth;
static long long nodes, budget;
static int found;
static clock_t t_end;
static int timed_out;

static int search(void) {
    if (nd[0].R == 0) { found = 1; return 1; }
    if (++nodes > budget) return 0;
    if ((nodes & 0xFFFF) == 0 && clock() > t_end) { timed_out = 1; return 0; }
    /* choose primary column with min size */
    int best = -1, bs = 1 << 30, bk = 0;
    for (int c = nd[0].R; c != 0; c = nd[c].R) {
        int s = colsize[c];
        if (s < bs || (s == bs && colkey[c] < bk)) { bs = s; best = c; bk = colkey[c]; }
        if (bs == 0) break;
    }
    if (bs == 0) return 0;
    cover(best);
    for (int r = nd[best].D; r != best; r = nd[r].D) {
        sol[depth++] = nd[r].row;
        for (int j = nd[r].R; j != r; j = nd[j].R) cover(nd[j].C);
        if (search()) return 1;
        for (int j = nd[r].L; j != r; j = nd[j].L) uncover(nd[j].C);
        depth--;
        if (nodes > budget || timed_out) break;
    }
    uncover(best);
    return 0;
}

static int *modcol; /* modulus -> secondary column id */

static void build(unsigned long long seed, int nforce, int *fm, int *fa) {
    rng_state = seed * 2654435761ULL + 88172645463325252ULL;
    nnodes = 0; cap = 1 << 16; nd = malloc(sizeof(Node) * cap);
    /* header 0, primary columns 1..N, secondary columns after */
    int nsec = 0;
    modcol = calloc(N + 2, sizeof(int));
    for (int m = 2; m < N; m++) if (allowed(m)) modcol[m] = ++nsec;
    ncols = N + nsec; nprimary = N;
    colsize = calloc(ncols + 1, sizeof(int));
    colkey = calloc(ncols + 1, sizeof(int));
    for (int c = 0; c <= ncols; c++) {
        int k = newnode();
        nd[k].U = nd[k].D = k; nd[k].C = k; nd[k].row = -1;
        colkey[c] = (int)(rnd() & 0x7fffffff);
    }
    /* primary list: 0 <-> 1..N ; secondary columns self-linked horizontally */
    for (int c = 0; c <= N; c++) { nd[c].R = (c == N) ? 0 : c + 1; nd[c].L = (c == 0) ? N : c - 1; }
    for (int c = N + 1; c <= ncols; c++) { nd[c].L = nd[c].R = c; }
    /* collect rows, shuffle */
    int maxrows = 0;
    for (int m = 2; m < N; m++) if (allowed(m)) maxrows += (m < N - m ? m : N - m);
    rowA = malloc(sizeof(int) * (maxrows + 1)); rowM = malloc(sizeof(int) * (maxrows + 1));
    nrows = 0;
    for (int m = 2; m < N; m++) {
        if (!allowed(m)) continue;
        int amax = m < N - m ? m : N - m;
        for (int a = 1; a <= amax; a++) {
            int ok = 1;
            for (int f = 0; f < nforce; f++) if (fm[f] == m && fa[f] != a) ok = 0;
            if (!ok) continue;
            rowA[nrows] = a; rowM[nrows] = m; nrows++;
        }
    }
    for (int i = nrows - 1; i > 0; i--) {
        int j = (int)(rnd() % (unsigned long long)(i + 1));
        int t = rowA[i]; rowA[i] = rowA[j]; rowA[j] = t; t = rowM[i]; rowM[i] = rowM[j]; rowM[j] = t;
    }
    int *cols = malloc(sizeof(int) * (N + 8));
    for (int r = 0; r < nrows; r++) {
        int a = rowA[r], m = rowM[r], first = -1, prev = -1;
        int nc = 0;
        for (int x = a; x <= N; x += m) cols[nc++] = x;
        cols[nc++] = N + modcol[m];
        for (int t = 0; t < nc; t++) {
            int c = cols[t], k = newnode();
            nd[k].C = c; nd[k].row = r;
            nd[k].D = c; nd[k].U = nd[c].U; nd[nd[c].U].D = k; nd[c].U = k; colsize[c]++;
            if (first < 0) { first = k; nd[k].L = nd[k].R = k; }
            else { nd[k].L = prev; nd[k].R = first; nd[prev].R = k; nd[first].L = k; }
            prev = k;
        }
    }
    free(cols);
    sol = malloc(sizeof(int) * (N + 5)); depth = 0;
}

static void teardown(void) { free(nd); free(colsize); free(colkey); free(rowA); free(rowM); free(sol); free(modcol); }

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: %s n fam seed max_seconds [minmod] [maxmod] [force_m force_a ...]\n", argv[0]); return 2; }
    N = atoi(argv[1]); strncpy(FAM, argv[2], 63);
    if (!strncmp(FAM, "div:", 4)) FAMK = atoi(FAM + 4);
    unsigned long long seed = strtoull(argv[3], 0, 10);
    double maxsec = atof(argv[4]);
    if (argc > 5) MINMOD = atoi(argv[5]);
    if (argc > 6) MAXMOD = atoi(argv[6]);
    int nforce = 0, fm[64], fa[64];
    for (int i = 7; i + 1 < argc && nforce < 64; i += 2) { fm[nforce] = atoi(argv[i]); fa[nforce] = atoi(argv[i + 1]); nforce++; }
    clock_t t0 = clock();
    t_end = t0 + (clock_t)(maxsec * CLOCKS_PER_SEC);
    long long b = 20000; int restart = 0;
    while (1) {
        build(seed + 1000003ULL * restart, nforce, fm, fa);
        /* forced moduli: cover their rows first by requiring usage -> handled by filtering a only */
        nodes = 0; budget = b; found = 0; timed_out = 0;
        search();
        if (found) {
            printf("{\"n\": %d, \"classes\": [", N);
            for (int i = 0; i < depth; i++) printf("%s[%d, %d]", i ? ", " : "", rowA[sol[i]], rowM[sol[i]]);
            printf("], \"restarts\": %d, \"seed\": %llu, \"cpu\": %.2f}\n", restart, seed, (double)(clock() - t0) / CLOCKS_PER_SEC);
            teardown();
            return 0;
        }
        teardown();
        if (timed_out || clock() > t_end) break;
        restart++;
        b = (long long)(b * 1.5);
    }
    printf("NONE restarts=%d cpu=%.2f\n", restart, (double)(clock() - t0) / CLOCKS_PER_SEC);
    return 1;
}
