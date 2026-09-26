/*
 * bettinelli_stream.c -- independent streaming exhaustive verifier of Bettinelli's (n,2)
 * Gog-Magog bijection (P06).
 *
 * Source: J. Bettinelli, "A simple explicit bijection between (n,2)-Gog and Magog trapezoids",
 * Sem. Lothar. Combin. 75 (2016) B75e = arXiv:1512.03305v2.  Written from the paper's
 * Definitions 1-2 (Sec. 2), Phi_n (Sec. 3) and Psi_n (Sec. 4), in the paper's own coordinates,
 * with the erratum reading of Psi's third case (g_{1,n} = g_{2,n-1}).  It shares no code with
 * src/p06/bettinelli.py or src/p06/gogmagog.py.
 *
 *   Magog M: m1[1..n-1], m2[1..n];  Def. 1: rows weakly increasing, m1_j <= m2_j <= j, m2_n <= n.
 *   Gog   G: g1[1..n],   g2[1..n-1]; Def. 2: rows weakly increasing, g1_j < g2_j < j+2,
 *                                           g1_{j+1} <= g2_j.   All entries positive.
 *
 * For every Magog M (DFS enumeration, column by column, from Def. 1):
 *     check Def. 1 for M itself (self-check of the enumerator, unless --no-self-check);
 *     G = Phi(M); check Def. 2 for G; M' = Psi(G); check M' = M and that the cases agree.
 * For every Gog G (DFS enumeration from Def. 2): M = Psi(G); check Def. 1; check Phi(M) = G.
 * Counts are printed so that the driver can compare them with the DP counts and OEIS A006947.
 * With Psi o Phi = id on all of Magog(n,2), Phi is injective; Phi(Magog) is inside Gog(n,2); and
 * |Magog(n,2)| = |Gog(n,2)| (DP), so Phi is a bijection and Psi is its inverse.  The Gog side is an
 * independent second check of the same statement.
 *
 * Digests (order independent, for comparison with the Python implementation):
 *   text: FNV-1a-64 of the canonical line  {"n":N,"k":2,"gog":[[g1],[g2]],"magog":[[m1],[m2]]}\n
 *         (the verifiers/p06 map-digest line), accumulated as a sum mod 2^64 and an xor;
 *   raw:  FNV-1a-64 of the bytes (n, g1.., g2.., m1.., m2..), sum and xor.
 * --lines prints the canonical lines instead (for the sorted SHA-256 map digest of p06_verify).
 *
 * usage: bettinelli_stream N [--side magog|gog|both] [--split R/S] [--prefix a1,..,ap/b1,..,bp]
 *                          [--text-digest] [--no-digest] [--no-self-check] [--lines]
 *                          [--split-depth D]
 *   --split R/S : process only the depth-D subtrees whose running index is = R mod S
 *   --prefix    : Magog side only, restricted to m1[1..p] = a, m2[1..p] = b
 * Build: gcc -O3 -march=native -o bettinelli_stream bettinelli_stream.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <inttypes.h>
#include <time.h>

#define MAXN 30

static int N;
static int SIDE_M = 1, SIDE_G = 1, TEXT_DIGEST = 0, SELF_CHECK = 1, LINES = 0, RAW_DIGEST = 1;
static long SPLIT_R = 0, SPLIT_S = 1;
static int SPLIT_D = 5;
static long subtree_index = 0;

typedef struct {
    uint64_t count, tsum, txor, rsum, rxor, errors;
    uint64_t cases[4];
    uint64_t kappa[MAXN + 2];
} Stats;

static Stats SM, SG;

/* ------------------------------------------------------------------ definitions */

static int magog_ok(const int *m1, const int *m2) {
    for (int j = 1; j <= N - 1; j++) if (m1[j] < 1) return 0;
    for (int j = 1; j <= N; j++) if (m2[j] < 1) return 0;
    for (int j = 1; j <= N - 2; j++) if (m1[j] > m1[j + 1]) return 0;      /* (i)  */
    for (int j = 1; j <= N - 1; j++) if (m2[j] > m2[j + 1]) return 0;      /* (i)  */
    for (int j = 1; j <= N - 1; j++) {                                      /* (ii) */
        if (m1[j] > m2[j]) return 0;
        if (m2[j] > j) return 0;
    }
    if (m2[N] > N) return 0;                                               /* (ii) */
    return 1;
}

static int gog_ok(const int *g1, const int *g2) {
    for (int j = 1; j <= N; j++) if (g1[j] < 1) return 0;
    for (int j = 1; j <= N - 1; j++) if (g2[j] < 1) return 0;
    for (int j = 1; j <= N - 1; j++) if (g1[j] > g1[j + 1]) return 0;      /* (i)  */
    for (int j = 1; j <= N - 2; j++) if (g2[j] > g2[j + 1]) return 0;      /* (i)  */
    for (int j = 1; j <= N - 1; j++) {
        if (!(g1[j] < g2[j])) return 0;                                    /* (ii) */
        if (!(g2[j] < j + 2)) return 0;                                    /* (ii) */
        if (!(g1[j + 1] <= g2[j])) return 0;                               /* (iii) */
    }
    return 1;
}

/* ------------------------------------------------------------------ the maps */

/* Phi_n (Sec. 3).  Returns the case (1, 2, 3), or 0 if the input is not a Magog trapezoid. */
static int phi(const int *m1, const int *m2, int *g1, int *g2, int *kout) {
    int k = 0;
    for (int j = 1; j <= N - 2; j++)
        if (m1[j + 1] > m2[j] + 1) { k = j; break; }          /* smallest bug */
    if (k) {
        for (int j = 1; j <= k - 1; j++) g2[j] = m2[j] + 1;
        for (int j = k; j <= N - 1; j++) g2[j] = m2[j + 1];
        for (int j = 1; j <= k; j++) g1[j] = m1[j];
        g1[k + 1] = m2[k];
        for (int j = k + 2; j <= N; j++) g1[j] = m1[j - 1] - 2;
        *kout = k;
        return 1;
    }
    if (m2[N - 1] < m2[N]) {
        for (int j = 1; j <= N - 2; j++) g2[j] = m2[j] + 1;
        for (int j = 1; j <= N - 1; j++) g1[j] = m1[j];
        g2[N - 1] = m2[N];
        g1[N] = m2[N - 1];
        *kout = N - 1;
        return 2;
    }
    if (m2[N - 1] == m2[N]) {
        for (int j = 1; j <= N - 1; j++) g2[j] = m2[j] + 1;
        for (int j = 1; j <= N - 1; j++) g1[j] = m1[j];
        g1[N] = m2[N] + 1;
        *kout = N - 1;
        return 3;
    }
    return 0;
}

/* Psi_n (Sec. 4, erratum reading of the third case).  Returns the case, or 0. */
static int psi(const int *g1, const int *g2, int *m1, int *m2, int *kout) {
    int k = 0;
    for (int j = N - 1; j >= 2; j--)
        if (g2[j - 1] <= g1[j + 1] + 1) { k = j; break; }     /* k := max{...}, (1) */
    if (!k) return 0;
    if (k <= N - 2) {
        for (int j = 1; j <= k - 1; j++) m2[j] = g2[j] - 1;
        m2[k] = g1[k + 1];
        for (int j = k + 1; j <= N; j++) m2[j] = g2[j - 1];
        for (int j = 1; j <= k; j++) m1[j] = g1[j];
        for (int j = k + 1; j <= N - 1; j++) m1[j] = g1[j + 1] + 2;
        *kout = k;
        return 1;
    }
    if (g1[N] < g2[N - 1]) {
        for (int j = 1; j <= N - 2; j++) m2[j] = g2[j] - 1;
        m2[N - 1] = g1[N];
        m2[N] = g2[N - 1];
        for (int j = 1; j <= N - 1; j++) m1[j] = g1[j];
        *kout = N - 1;
        return 2;
    }
    if (g1[N] == g2[N - 1]) {
        for (int j = 1; j <= N - 1; j++) m2[j] = g2[j] - 1;
        m2[N] = g1[N] - 1;
        for (int j = 1; j <= N - 1; j++) m1[j] = g1[j];
        *kout = N - 1;
        return 3;
    }
    return 0;
}

/* ------------------------------------------------------------------ digests */

#define FNV_OFF 0xcbf29ce484222325ULL
#define FNV_PR 0x100000001b3ULL

static char *put_int(char *p, int v) {
    char tmp[12];
    int t = 0;
    if (v < 0) { *p++ = '-'; v = -v; }
    do { tmp[t++] = (char)('0' + v % 10); v /= 10; } while (v);
    while (t) *p++ = tmp[--t];
    return p;
}

static char *put_row(char *p, const int *r, int len) {
    *p++ = '[';
    for (int j = 1; j <= len; j++) {
        if (j > 1) *p++ = ',';
        p = put_int(p, r[j]);
    }
    *p++ = ']';
    return p;
}

static int canonical_line(char *buf, const int *g1, const int *g2, const int *m1, const int *m2) {
    char *p = buf;
    p += sprintf(p, "{\"n\":%d,\"k\":2,\"gog\":[", N);
    p = put_row(p, g1, N); *p++ = ','; p = put_row(p, g2, N - 1);
    memcpy(p, "],\"magog\":[", 11); p += 11;
    p = put_row(p, m1, N - 1); *p++ = ','; p = put_row(p, m2, N);
    *p++ = ']'; *p++ = '}'; *p++ = '\n';
    return (int)(p - buf);
}

static void digest(Stats *S, const int *g1, const int *g2, const int *m1, const int *m2) {
    if (!RAW_DIGEST && !TEXT_DIGEST && !LINES) return;
    uint64_t h = FNV_OFF;
    h ^= (uint64_t)(unsigned char)N; h *= FNV_PR;
    for (int j = 1; j <= N; j++) { h ^= (uint64_t)(unsigned char)g1[j]; h *= FNV_PR; }
    for (int j = 1; j <= N - 1; j++) { h ^= (uint64_t)(unsigned char)g2[j]; h *= FNV_PR; }
    for (int j = 1; j <= N - 1; j++) { h ^= (uint64_t)(unsigned char)m1[j]; h *= FNV_PR; }
    for (int j = 1; j <= N; j++) { h ^= (uint64_t)(unsigned char)m2[j]; h *= FNV_PR; }
    S->rsum += h;
    S->rxor ^= h;
    if (TEXT_DIGEST || LINES) {
        char buf[512];
        int len = canonical_line(buf, g1, g2, m1, m2);
        if (LINES) fwrite(buf, 1, (size_t)len, stdout);
        if (TEXT_DIGEST) {
            uint64_t t = FNV_OFF;
            for (int i = 0; i < len; i++) { t ^= (uint64_t)(unsigned char)buf[i]; t *= FNV_PR; }
            S->tsum += t;
            S->txor ^= t;
        }
    }
}

static void report_error(const char *what, const int *a, int la, const int *b, int lb) {
    if (SM.errors + SG.errors > 20) return;
    fprintf(stderr, "ERROR %s: [", what);
    for (int j = 1; j <= la; j++) fprintf(stderr, "%s%d", j > 1 ? "," : "", a[j]);
    fprintf(stderr, "] [");
    for (int j = 1; j <= lb; j++) fprintf(stderr, "%s%d", j > 1 ? "," : "", b[j]);
    fprintf(stderr, "]\n");
}

/* ------------------------------------------------------------------ Magog side */

static int m1[MAXN + 2], m2[MAXN + 2];
static int PFX = 0, PA[MAXN + 2], PB[MAXN + 2];

static void leaf_magog(void) {
    int g1[MAXN + 2], g2[MAXN + 2], r1[MAXN + 2], r2[MAXN + 2], k, k2;
    SM.count++;
    if (SELF_CHECK && !magog_ok(m1, m2)) { SM.errors++; report_error("enumerated Magog invalid", m1, N - 1, m2, N); return; }
    int c = phi(m1, m2, g1, g2, &k);
    if (!c) { SM.errors++; report_error("Phi undefined", m1, N - 1, m2, N); return; }
    if (!gog_ok(g1, g2)) { SM.errors++; report_error("Phi image not a Gog", m1, N - 1, m2, N); return; }
    int c2 = psi(g1, g2, r1, r2, &k2);
    if (c2 != c || k2 != k) { SM.errors++; report_error("case/k mismatch", m1, N - 1, m2, N); return; }
    for (int j = 1; j <= N - 1; j++) if (r1[j] != m1[j]) { SM.errors++; report_error("Psi(Phi(M)) != M", m1, N - 1, m2, N); return; }
    for (int j = 1; j <= N; j++) if (r2[j] != m2[j]) { SM.errors++; report_error("Psi(Phi(M)) != M", m1, N - 1, m2, N); return; }
    SM.cases[c]++;
    SM.kappa[c == 1 ? k : (c == 2 ? N - 1 : N)]++;
    digest(&SM, g1, g2, m1, m2);
}

static void dfs_magog(int j) {                 /* choose m2[j], then m1[j] (j <= N-1) */
    if (j <= PFX) {                            /* fixed prefix column */
        m2[j] = PB[j];
        if (j == N) { leaf_magog(); return; }
        m1[j] = PA[j];
        dfs_magog(j + 1);
        return;
    }
    int lo2 = (j == 1) ? 1 : m2[j - 1];
    for (int v2 = lo2; v2 <= j; v2++) {
        m2[j] = v2;
        if (j == N) { leaf_magog(); continue; }
        int lo1 = (j == 1) ? 1 : m1[j - 1];
        for (int v1 = lo1; v1 <= v2; v1++) {
            m1[j] = v1;
            if (j == SPLIT_D && SPLIT_S > 1) {
                long idx = subtree_index++;
                if (idx % SPLIT_S != SPLIT_R) continue;
            }
            dfs_magog(j + 1);
        }
    }
}

/* ------------------------------------------------------------------ Gog side */

static int g1[MAXN + 2], g2[MAXN + 2];

static void leaf_gog(void) {
    int a1[MAXN + 2], a2[MAXN + 2], h1[MAXN + 2], h2[MAXN + 2], k, k2;
    SG.count++;
    if (SELF_CHECK && !gog_ok(g1, g2)) { SG.errors++; report_error("enumerated Gog invalid", g1, N, g2, N - 1); return; }
    int c = psi(g1, g2, a1, a2, &k);
    if (!c) { SG.errors++; report_error("Psi undefined", g1, N, g2, N - 1); return; }
    if (!magog_ok(a1, a2)) { SG.errors++; report_error("Psi image not a Magog", g1, N, g2, N - 1); return; }
    int c2 = phi(a1, a2, h1, h2, &k2);
    if (c2 != c || k2 != k) { SG.errors++; report_error("case/k mismatch", g1, N, g2, N - 1); return; }
    for (int j = 1; j <= N; j++) if (h1[j] != g1[j]) { SG.errors++; report_error("Phi(Psi(G)) != G", g1, N, g2, N - 1); return; }
    for (int j = 1; j <= N - 1; j++) if (h2[j] != g2[j]) { SG.errors++; report_error("Phi(Psi(G)) != G", g1, N, g2, N - 1); return; }
    SG.cases[c]++;
    SG.kappa[c == 1 ? k : (c == 2 ? N - 1 : N)]++;
    digest(&SG, g1, g2, a1, a2);
}

static void dfs_gog(int j) {                   /* choose g1[j], then g2[j] (j <= N-1) */
    int lo1 = (j == 1) ? 1 : g1[j - 1];
    int hi1 = (j == 1) ? 1 : g2[j - 1];        /* g1_1 < g2_1 < 3 forces g1_1 = 1; (iii) */
    for (int v1 = lo1; v1 <= hi1; v1++) {
        g1[j] = v1;
        if (j == N) { leaf_gog(); continue; }
        int lo2 = (j == 1) ? v1 + 1 : (g2[j - 1] > v1 + 1 ? g2[j - 1] : v1 + 1);
        for (int v2 = lo2; v2 <= j + 1; v2++) {
            g2[j] = v2;
            if (j == SPLIT_D && SPLIT_S > 1) {
                long idx = subtree_index++;
                if (idx % SPLIT_S != SPLIT_R) continue;
            }
            dfs_gog(j + 1);
        }
    }
}

/* ------------------------------------------------------------------ main */

static void print_stats(const char *side, const Stats *S) {
    printf("{\"side\":\"%s\",\"n\":%d,\"count\":%" PRIu64 ",\"errors\":%" PRIu64
           ",\"cases\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64 "],\"kappa\":{",
           side, N, S->count, S->errors, S->cases[1], S->cases[2], S->cases[3]);
    int first = 1;
    for (int j = 1; j <= N; j++) {
        if (!S->kappa[j]) continue;
        printf("%s\"%d\":%" PRIu64, first ? "" : ",", j, S->kappa[j]);
        first = 0;
    }
    printf("},\"raw_fnv_sum\":\"%016" PRIx64 "\",\"raw_fnv_xor\":\"%016" PRIx64 "\"", S->rsum, S->rxor);
    if (TEXT_DIGEST) printf(",\"fnv_sum\":\"%016" PRIx64 "\",\"fnv_xor\":\"%016" PRIx64 "\"", S->tsum, S->txor);
    printf(",\"split\":\"%ld/%ld@%d\"}\n", SPLIT_R, SPLIT_S, SPLIT_D);
}

static int parse_list(const char *s, int *out) {
    int c = 0;
    while (*s) {
        out[++c] = (int)strtol(s, (char **)&s, 10);
        if (*s == ',') s++;
        else if (*s) return -1;
    }
    return c;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s N [options]\n", argv[0]); return 2; }
    N = atoi(argv[1]);
    if (N < 3 || N > MAXN - 2) { fprintf(stderr, "need 3 <= N <= %d\n", MAXN - 2); return 2; }
    for (int i = 2; i < argc; i++) {
        if (!strcmp(argv[i], "--side") && i + 1 < argc) {
            const char *s = argv[++i];
            SIDE_M = !strcmp(s, "magog") || !strcmp(s, "both");
            SIDE_G = !strcmp(s, "gog") || !strcmp(s, "both");
        } else if (!strcmp(argv[i], "--split") && i + 1 < argc) {
            if (sscanf(argv[++i], "%ld/%ld", &SPLIT_R, &SPLIT_S) != 2 || SPLIT_S < 1) return 2;
        } else if (!strcmp(argv[i], "--split-depth") && i + 1 < argc) {
            SPLIT_D = atoi(argv[++i]);
        } else if (!strcmp(argv[i], "--prefix") && i + 1 < argc) {
            char buf[256];
            strncpy(buf, argv[++i], sizeof buf - 1);
            buf[sizeof buf - 1] = 0;
            char *slash = strchr(buf, '/');
            if (!slash) return 2;
            *slash = 0;
            int la = parse_list(buf, PA), lb = parse_list(slash + 1, PB);
            if (la != lb || la < 1 || la > N - 1) { fprintf(stderr, "bad prefix\n"); return 2; }
            PFX = la;
            SIDE_G = 0;
        } else if (!strcmp(argv[i], "--text-digest")) {
            TEXT_DIGEST = 1;
        } else if (!strcmp(argv[i], "--no-digest")) {
            RAW_DIGEST = 0;
        } else if (!strcmp(argv[i], "--no-self-check")) {
            SELF_CHECK = 0;
        } else if (!strcmp(argv[i], "--lines")) {
            LINES = 1;
        } else {
            fprintf(stderr, "unknown option %s\n", argv[i]);
            return 2;
        }
    }
    clock_t t0 = clock();
    if (SIDE_M) { subtree_index = 0; dfs_magog(1); }
    clock_t t1 = clock();
    if (SIDE_G) { subtree_index = 0; dfs_gog(1); }
    clock_t t2 = clock();
    if (LINES) return (int)(SM.errors || SG.errors);
    if (SIDE_M) print_stats("magog", &SM);
    if (SIDE_G) print_stats("gog", &SG);
    printf("{\"cpu_seconds_magog\":%.2f,\"cpu_seconds_gog\":%.2f}\n",
           (double)(t1 - t0) / CLOCKS_PER_SEC, (double)(t2 - t1) / CLOCKS_PER_SEC);
    return (SM.errors || SG.errors) ? 1 : 0;
}
