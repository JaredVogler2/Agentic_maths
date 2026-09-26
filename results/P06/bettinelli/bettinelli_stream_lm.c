/*
 * bettinelli_stream_lm.c -- second streaming exhaustive verifier of Bettinelli's (n,2) Gog-Magog
 * bijection (P06), built on the REFORMULATIONS of research/P06_BETTINELLI_NOTES.md sec. 4 instead of
 * the paper's three-case text.  It shares no code with bettinelli_stream.c, src/p06/bettinelli.py or
 * src/p06/gogmagog.py; only the digest definition is shared (so that the two C programs can be
 * compared), and the Bettinelli coordinates of arXiv:1512.03305v2 are used for input/output.
 *
 *   Magog M = (m1[1..n-1], m2[1..n]),  Gog G = (g1[1..n], g2[1..n-1])      (Bettinelli, Defs 1-2)
 *
 *   Phi (local-move form, notes sec. 4.2):
 *     kappa := min{ j in [1,n-1] : m1[j+1] > m2[j] + 1 }  (with the VIRTUAL cell m1[n] := m2[n] + 1),
 *              or n if there is no such j;
 *     X(M)  := crossed identity with one extra cell:  g1 = (m1[1..n-1], m2[n]+1, m2[n])  (length n+1),
 *                                                     g2 = (m2[1..n-1] + 1)               (length n-1);
 *     for j = n-1 down to kappa:  (g1[j+1], g1[j+2], g2[j]) <- (g2[j]-1, g1[j+1]-2, g1[j+2])   (rho_j);
 *     Phi(M) := (g1[1..n], g2[1..n-1])  (the cell g1[n+1] is dropped).
 *   Psi (local-move form, notes sec. 4.2):
 *     kappa' := max{ j in [2,n] : g2[j-1] <= g1[j+1] + 1 }  (with the VIRTUAL cell g1[n+1] := g1[n]-1);
 *     Y(G)   := m1 = (g1[1..n]) (length n),  m2 = (g2[1..n-1] - 1, g1[n] - 1)            (length n);
 *     for j = n-1 down to kappa':  (m2[j], m2[j+1], m1[j+1]) <- (m1[j+1], m2[j]+1, m2[j+1]+2)   (sigma_j);
 *     Psi(G) := (m1[1..n-1], m2[1..n])  (the cell m1[n] is dropped).
 *   Validity is checked in frame F1 (x = g1, y = g2 - 1; a = m2, b = m1): all rows weakly increasing,
 *     1 <= z_s <= s for z in {y, a, b} and x_s >= 1;  Magog: b_s <= a_s;  Gog: x_s <= y_s and
 *     x_{s+1} <= y_s + 1  (research/P06_TECHNIQUES.md sec. 1, F1; equivalent to Bettinelli's Defs 1-2).
 *   Enumeration is ROW BY ROW (whole long row first, then the short row), unlike bettinelli_stream.c
 *     (column by column): Magog: a = m2, then b = m1; Gog: y = g2 - 1, then x = g1.
 *
 * For every Magog M: M valid (self-check); G = Phi(M) valid; Psi(G) = M; kappa'(G) = kappa(M).
 * For every Gog G:   G valid (self-check); M = Psi(G) valid; Phi(M) = G; kappa(M) = kappa'(G).
 * Output per side: count, errors, the distribution of kappa (cases: 1 = kappa <= n-2, 2 = n-1, 3 = n),
 * and the raw digest: FNV-1a-64 of the bytes (n, g1[1..n], g2[1..n-1], m1[1..n-1], m2[1..n]),
 * accumulated as sum mod 2^64 and xor -- the same definition as bettinelli_stream.c.
 *
 * usage: bettinelli_stream_lm N [--side magog|gog|both] [--split R/S] [--split-depth D] [--no-self-check]
 * Build: gcc -O3 -march=native -o bettinelli_stream_lm bettinelli_stream_lm.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <inttypes.h>
#include <time.h>

#define MAXN 30

static int N;
static int SIDE_M = 1, SIDE_G = 1, SELF_CHECK = 1;
static long SPLIT_R = 0, SPLIT_S = 1;
static int SPLIT_D = 6;
static long sub_idx = 0;

typedef struct {
    uint64_t count, errors, rsum, rxor;
    uint64_t kappa[MAXN + 3];
} Stats;
static Stats SM, SG;

/* ---------------------------------------------------------------- frame-F1 validity */

/* Magog in F1: a = m2 (len n), b = m1 (len n-1) */
static int magog_valid(const int *m1, const int *m2) {
    for (int s = 1; s <= N; s++) {
        if (m2[s] < 1 || m2[s] > s) return 0;
        if (s > 1 && m2[s - 1] > m2[s]) return 0;
    }
    for (int s = 1; s <= N - 1; s++) {
        if (m1[s] < 1 || m1[s] > s) return 0;
        if (s > 1 && m1[s - 1] > m1[s]) return 0;
        if (m1[s] > m2[s]) return 0;                 /* b below a */
    }
    return 1;
}

/* Gog in F1: x = g1 (len n), y = g2 - 1 (len n-1) */
static int gog_valid(const int *g1, const int *g2) {
    for (int s = 1; s <= N; s++) {
        if (g1[s] < 1) return 0;
        if (s > 1 && g1[s - 1] > g1[s]) return 0;
    }
    for (int s = 1; s <= N - 1; s++) {
        int y = g2[s] - 1;
        if (y < 1 || y > s) return 0;
        if (s > 1 && g2[s - 1] > g2[s]) return 0;
        if (g1[s] > y) return 0;                     /* x_s <= y_s */
        if (g1[s + 1] > y + 1) return 0;             /* x_{s+1} <= y_s + 1 (no jump) */
    }
    return 1;
}

/* ---------------------------------------------------------------- the maps (local-move form) */

static int kappa_M(const int *m1, const int *m2) {
    for (int j = 1; j <= N - 1; j++) {
        int next = (j + 1 <= N - 1) ? m1[j + 1] : m2[N] + 1;   /* virtual m1[n] = m2[n] + 1 */
        if (next > m2[j] + 1) return j;
    }
    return N;
}

static int kappa_G(const int *g1, const int *g2) {
    for (int j = N; j >= 2; j--) {
        int next = (j + 1 <= N) ? g1[j + 1] : g1[N] - 1;       /* virtual g1[n+1] = g1[n] - 1 */
        if (g2[j - 1] <= next + 1) return j;
    }
    return 0;                                                   /* impossible for l = 0 */
}

static int phi_lm(const int *m1, const int *m2, int *g1, int *g2) {
    int kap = kappa_M(m1, m2);
    int x[MAXN + 3];
    for (int j = 1; j <= N - 1; j++) x[j] = m1[j];
    x[N] = m2[N] + 1;
    x[N + 1] = m2[N];
    for (int j = 1; j <= N - 1; j++) g2[j] = m2[j] + 1;
    for (int j = N - 1; j >= kap; j--) {                        /* rho_j */
        int p = x[j + 1], q = x[j + 2], r = g2[j];
        x[j + 1] = r - 1;
        x[j + 2] = p - 2;
        g2[j] = q;
    }
    for (int j = 1; j <= N; j++) g1[j] = x[j];
    return kap;
}

static int psi_lm(const int *g1, const int *g2, int *m1, int *m2) {
    int kap = kappa_G(g1, g2);
    if (!kap) return 0;
    int b[MAXN + 3];
    for (int j = 1; j <= N; j++) b[j] = g1[j];
    for (int j = 1; j <= N - 1; j++) m2[j] = g2[j] - 1;
    m2[N] = g1[N] - 1;
    for (int j = N - 1; j >= kap; j--) {                        /* sigma_j */
        int p = m2[j], q = m2[j + 1], r = b[j + 1];
        m2[j] = r;
        m2[j + 1] = p + 1;
        b[j + 1] = q + 2;
    }
    for (int j = 1; j <= N - 1; j++) m1[j] = b[j];
    return kap;
}

/* ---------------------------------------------------------------- digest */

#define FNV_OFF 0xcbf29ce484222325ULL
#define FNV_PR 0x100000001b3ULL

static void digest(Stats *S, const int *g1, const int *g2, const int *m1, const int *m2) {
    uint64_t h = FNV_OFF;
#define MIX(v) do { h ^= (uint64_t)(unsigned char)(v); h *= FNV_PR; } while (0)
    MIX(N);
    for (int j = 1; j <= N; j++) MIX(g1[j]);
    for (int j = 1; j <= N - 1; j++) MIX(g2[j]);
    for (int j = 1; j <= N - 1; j++) MIX(m1[j]);
    for (int j = 1; j <= N; j++) MIX(m2[j]);
#undef MIX
    S->rsum += h;
    S->rxor ^= h;
}

static void err(Stats *S, const char *what, const int *u, int lu, const int *v, int lv) {
    S->errors++;
    if (SM.errors + SG.errors > 20) return;
    fprintf(stderr, "ERROR %s: [", what);
    for (int j = 1; j <= lu; j++) fprintf(stderr, "%s%d", j > 1 ? "," : "", u[j]);
    fprintf(stderr, "] [");
    for (int j = 1; j <= lv; j++) fprintf(stderr, "%s%d", j > 1 ? "," : "", v[j]);
    fprintf(stderr, "]\n");
}

/* ---------------------------------------------------------------- Magog side: a = m2 first, then b = m1 */

static int A[MAXN + 3], Bm[MAXN + 3];

static void leaf_magog(void) {
    int g1[MAXN + 3], g2[MAXN + 3], r1[MAXN + 3], r2[MAXN + 3];
    SM.count++;
    if (SELF_CHECK && !magog_valid(Bm, A)) { err(&SM, "enumerated Magog invalid", Bm, N - 1, A, N); return; }
    int k1 = phi_lm(Bm, A, g1, g2);
    if (!gog_valid(g1, g2)) { err(&SM, "Phi image not a Gog", Bm, N - 1, A, N); return; }
    int k2 = psi_lm(g1, g2, r1, r2);
    if (k2 != k1) { err(&SM, "kappa'(Phi(M)) != kappa(M)", Bm, N - 1, A, N); return; }
    for (int j = 1; j <= N - 1; j++) if (r1[j] != Bm[j]) { err(&SM, "Psi(Phi(M)) != M", Bm, N - 1, A, N); return; }
    for (int j = 1; j <= N; j++) if (r2[j] != A[j]) { err(&SM, "Psi(Phi(M)) != M", Bm, N - 1, A, N); return; }
    SM.kappa[k1]++;
    digest(&SM, g1, g2, Bm, A);
}

static void dfs_b(int s) {                          /* b_s in [b_{s-1}, a_s] (and b_s <= s via a_s <= s) */
    if (s == N) { leaf_magog(); return; }
    int lo = (s == 1) ? 1 : Bm[s - 1];
    for (int v = lo; v <= A[s]; v++) { Bm[s] = v; dfs_b(s + 1); }
}

static void dfs_a(int s) {                          /* a_s in [a_{s-1}, s] */
    if (s == N + 1) {
        if (SPLIT_S > 1) { long idx = sub_idx++; if (idx % SPLIT_S != SPLIT_R) return; }
        dfs_b(1);
        return;
    }
    int lo = (s == 1) ? 1 : A[s - 1];
    for (int v = lo; v <= s; v++) { A[s] = v; dfs_a(s + 1); }
}

/* ---------------------------------------------------------------- Gog side: y = g2 - 1 first, then x = g1 */

static int Y[MAXN + 3], X[MAXN + 3];

static void leaf_gog(void) {
    int g2[MAXN + 3], m1[MAXN + 3], m2[MAXN + 3], h1[MAXN + 3], h2[MAXN + 3];
    for (int j = 1; j <= N - 1; j++) g2[j] = Y[j] + 1;
    SG.count++;
    if (SELF_CHECK && !gog_valid(X, g2)) { err(&SG, "enumerated Gog invalid", X, N, g2, N - 1); return; }
    int k1 = psi_lm(X, g2, m1, m2);
    if (!k1) { err(&SG, "kappa' undefined", X, N, g2, N - 1); return; }
    if (!magog_valid(m1, m2)) { err(&SG, "Psi image not a Magog", X, N, g2, N - 1); return; }
    int k2 = phi_lm(m1, m2, h1, h2);
    if (k2 != k1) { err(&SG, "kappa(Psi(G)) != kappa'(G)", X, N, g2, N - 1); return; }
    for (int j = 1; j <= N; j++) if (h1[j] != X[j]) { err(&SG, "Phi(Psi(G)) != G", X, N, g2, N - 1); return; }
    for (int j = 1; j <= N - 1; j++) if (h2[j] != g2[j]) { err(&SG, "Phi(Psi(G)) != G", X, N, g2, N - 1); return; }
    SG.kappa[k1]++;
    digest(&SG, X, g2, m1, m2);
}

static void dfs_x(int s) {                          /* x_s in [x_{s-1}, min(y_s, y_{s-1}+1)], x_n <= y_{n-1}+1 */
    if (s == N + 1) { leaf_gog(); return; }
    int lo = (s == 1) ? 1 : X[s - 1];
    int hi;
    if (s == 1) hi = Y[1];
    else if (s == N) hi = Y[N - 1] + 1;
    else hi = (Y[s] < Y[s - 1] + 1) ? Y[s] : Y[s - 1] + 1;
    for (int v = lo; v <= hi; v++) { X[s] = v; dfs_x(s + 1); }
}

static void dfs_y(int s) {                          /* y_s in [y_{s-1}, s] */
    if (s == N) {
        if (SPLIT_S > 1) { long idx = sub_idx++; if (idx % SPLIT_S != SPLIT_R) return; }
        dfs_x(1);
        return;
    }
    int lo = (s == 1) ? 1 : Y[s - 1];
    for (int v = lo; v <= s; v++) { Y[s] = v; dfs_y(s + 1); }
}

/* ---------------------------------------------------------------- main */

static void print_stats(const char *side, const Stats *S) {
    uint64_t c1 = 0;
    for (int j = 1; j <= N - 2; j++) c1 += S->kappa[j];
    printf("{\"side\":\"%s\",\"n\":%d,\"count\":%" PRIu64 ",\"errors\":%" PRIu64
           ",\"cases\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64 "],\"kappa\":{",
           side, N, S->count, S->errors, c1, S->kappa[N - 1], S->kappa[N]);
    int first = 1;
    for (int j = 1; j <= N; j++) {
        if (!S->kappa[j]) continue;
        printf("%s\"%d\":%" PRIu64, first ? "" : ",", j, S->kappa[j]);
        first = 0;
    }
    printf("},\"raw_fnv_sum\":\"%016" PRIx64 "\",\"raw_fnv_xor\":\"%016" PRIx64 "\",\"split\":\"%ld/%ld\"}\n",
           S->rsum, S->rxor, SPLIT_R, SPLIT_S);
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s N [options]\n", argv[0]); return 2; }
    N = atoi(argv[1]);
    if (N < 3 || N > MAXN - 3) { fprintf(stderr, "need 3 <= N <= %d\n", MAXN - 3); return 2; }
    for (int i = 2; i < argc; i++) {
        if (!strcmp(argv[i], "--side") && i + 1 < argc) {
            const char *s = argv[++i];
            SIDE_M = !strcmp(s, "magog") || !strcmp(s, "both");
            SIDE_G = !strcmp(s, "gog") || !strcmp(s, "both");
        } else if (!strcmp(argv[i], "--split") && i + 1 < argc) {
            if (sscanf(argv[++i], "%ld/%ld", &SPLIT_R, &SPLIT_S) != 2 || SPLIT_S < 1) return 2;
        } else if (!strcmp(argv[i], "--no-self-check")) {
            SELF_CHECK = 0;
        } else if (!strcmp(argv[i], "--text-digest")) {
            fprintf(stderr, "--text-digest is not implemented here (raw digest only)\n");
            return 2;
        } else {
            fprintf(stderr, "unknown option %s\n", argv[i]);
            return 2;
        }
    }
    (void)SPLIT_D;
    clock_t t0 = clock();
    if (SIDE_M) { sub_idx = 0; dfs_a(1); }
    clock_t t1 = clock();
    if (SIDE_G) { sub_idx = 0; dfs_y(1); }
    clock_t t2 = clock();
    if (SIDE_M) print_stats("magog", &SM);
    if (SIDE_G) print_stats("gog", &SG);
    printf("{\"cpu_seconds_magog\":%.2f,\"cpu_seconds_gog\":%.2f}\n",
           (double)(t1 - t0) / CLOCKS_PER_SEC, (double)(t2 - t1) / CLOCKS_PER_SEC);
    return (SM.errors || SG.errors) ? 1 : 0;
}
