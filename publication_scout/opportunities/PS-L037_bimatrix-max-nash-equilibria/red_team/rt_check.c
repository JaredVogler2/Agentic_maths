/* PS-L037 red team: independent exact check of the F03 upper bound (written from the definitions, no discovery code).
 *
 * Input: lines "tag nv h_1 ... h_{5nv}" (integer homogeneous coordinates (L, L*x), L > 0), from to_homog.py.
 * Per polytope (simplicial 4-polytope, nv vertices):
 *   1. exact orientation sign of every 5-subset of points (GMP integers; Laplace expansion along columns 0,1);
 *   2. facets = 4-subsets with all other points strictly on one side (exact); any zero on a would-be supporting
 *      hyperplane is flagged as DEGENERATE; checks: every point is a vertex, every ridge (3-subset) lies in 0 or 2
 *      facets, Euler characteristic f0-f1+f2-f3 = 0, every facet has exactly 4 neighbours;
 *   3. dual graph G (facets adjacent iff they share 3 vertices) = graph of the simple dual polytope P;
 *   4. pair test PAIR(G,k): do two disjoint stable sets of size k exist?  Done by enumerating the removed set R
 *      (|R| = V-2k) and testing whether G - R is bipartite with a 2-colouring having k vertices of each colour
 *      (components' colour-class sizes + subset-sum).  This is an exact, solver-free algorithm.
 *   5. canonical form of the combinatorial type (min over all ordered start facets of the BFS relabelling through
 *      ridges), written to a file for the distinctness check.
 * Output per polytope: tag nv V(=#facets) flags pair16 pair15 [kmax for small cases] canon
 * Usage: rt_check <in> <out> <part> <nparts> <mode>   mode: 10 (k=16,15 tests), 9 (k=11,10), 8 (k=9,8)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

/* minimal GMP declarations (headers not installed; link against libgmp.so.10) */
typedef struct { int _mp_alloc; int _mp_size; void *_mp_d; } __mpz_struct;
typedef __mpz_struct mpz_t[1];
void __gmpz_init(mpz_t); void __gmpz_clear(mpz_t);
int __gmpz_set_str(mpz_t, const char *, int);
void __gmpz_mul(mpz_t, const mpz_t, const mpz_t);
void __gmpz_sub(mpz_t, const mpz_t, const mpz_t);
void __gmpz_add(mpz_t, const mpz_t, const mpz_t);
void __gmpz_set(mpz_t, const mpz_t);
void __gmpz_set_si(mpz_t, long);
void __gmpz_neg(mpz_t, const mpz_t);
#define SGN(z) ((z)->_mp_size < 0 ? -1 : (z)->_mp_size > 0)

#define MAXV 10
static mpz_t H[MAXV][5];
static mpz_t m01[MAXV][MAXV], m34[MAXV][MAXV], m234[MAXV][MAXV][MAXV];
static mpz_t t1, t2, acc;
static int chi[1 << MAXV]; /* sign of det of sorted 5-subset, indexed by bitmask */

static int popc(unsigned x) { return __builtin_popcount(x); }

static void minor2(mpz_t out, int a, int b, int c1, int c2) {
    __gmpz_mul(t1, H[a][c1], H[b][c2]); __gmpz_mul(t2, H[a][c2], H[b][c1]); __gmpz_sub(out, t1, t2);
}

static void compute_chirotope(int nv) {
    for (int a = 0; a < nv; a++) for (int b = a + 1; b < nv; b++) { minor2(m01[a][b], a, b, 0, 1); minor2(m34[a][b], a, b, 3, 4); }
    for (int a = 0; a < nv; a++) for (int b = a + 1; b < nv; b++) for (int c = b + 1; c < nv; c++) {
        /* det of rows a,b,c, cols 2,3,4: expand along col 2 */
        __gmpz_mul(acc, H[a][2], m34[b][c]);
        __gmpz_mul(t1, H[b][2], m34[a][c]); __gmpz_sub(acc, acc, t1);
        __gmpz_mul(t1, H[c][2], m34[a][b]); __gmpz_add(m234[a][b][c], acc, t1);
    }
    for (unsigned S = 0; S < (1u << nv); S++) {
        if (popc(S) != 5) continue;
        int r[5], k = 0; for (int i = 0; i < nv; i++) if (S >> i & 1) r[k++] = i;
        __gmpz_set_si(acc, 0);
        for (int p = 0; p < 5; p++) for (int q = p + 1; q < 5; q++) {
            int o[3], m = 0; for (int s = 0; s < 5; s++) if (s != p && s != q) o[m++] = r[s];
            __gmpz_mul(t1, m01[r[p]][r[q]], m234[o[0]][o[1]][o[2]]);
            if ((p + q + 1) & 1) __gmpz_sub(acc, acc, t1); else __gmpz_add(acc, acc, t1);
        }
        chi[S] = SGN(acc);
    }
}

/* ---------- stable-set pair test ---------- */
static int V; static uint64_t adj[64];
static int bip_balanced(uint64_t alive, int k) {
    uint64_t reach = 1; /* subset sums of colour-0 sizes */
    uint64_t left = alive;
    while (left) {
        int s = __builtin_ctzll(left);
        uint64_t c0 = 1ULL << s, c1 = 0, fr0 = c0, fr1 = 0, seen = c0;
        while (fr0 | fr1) {
            uint64_t n1 = 0, n0 = 0;
            for (uint64_t f = fr0; f; f &= f - 1) n1 |= adj[__builtin_ctzll(f)];
            for (uint64_t f = fr1; f; f &= f - 1) n0 |= adj[__builtin_ctzll(f)];
            n1 &= alive; n0 &= alive;
            if ((n1 & c0) || (n0 & c1)) return 0; /* odd cycle */
            fr1 = n1 & ~seen; fr0 = n0 & ~seen; c1 |= fr1; c0 |= fr0; seen |= fr0 | fr1;
            if (c0 & c1) return 0;
        }
        int a = popc((unsigned)(c0)) + popc((unsigned)(c0 >> 32)), b = popc((unsigned)c1) + popc((unsigned)(c1 >> 32));
        reach = (reach << a) | (reach << b);
        left &= ~seen;
    }
    return (int)((reach >> k) & 1);
}
static long long nchecks, ndep;
static int rec_remove(uint64_t alive, int start, int r, int k) {
    if (r == 0) { nchecks++; return bip_balanced(alive, k); }
    for (int v = start; v <= V - r; v++)
        if (rec_remove(alive & ~(1ULL << v), v + 1, r - 1, k)) return 1;
    return 0;
}
static int pair_test(int k) { if (2 * k > V) return 0; return rec_remove(V == 64 ? ~0ULL : ((1ULL << V) - 1), 0, V - 2 * k, k); }

/* ---------- canonical form ---------- */
static unsigned facets[64]; static int nf;
static unsigned best[64], cur[64];
static int cmpu(const void *a, const void *b) { unsigned x = *(const unsigned *)a, y = *(const unsigned *)b; return x < y ? -1 : x > y; }
static int nbr_across(int f, int v) { /* facet sharing facets[f] minus v */
    unsigned R = facets[f] & ~(1u << v);
    for (int g = 0; g < nf; g++) if (g != f && (facets[g] & R) == R) return g;
    return -1;
}
static void canon(int nv) {
    int have = 0;
    for (int f0 = 0; f0 < nf; f0++) {
        int vs[4], m = 0; for (int i = 0; i < nv; i++) if (facets[f0] >> i & 1) vs[m++] = i;
        int perm[24][4], np = 0;
        for (int a = 0; a < 4; a++) for (int b = 0; b < 4; b++) for (int c = 0; c < 4; c++) for (int d = 0; d < 4; d++)
            if (a != b && a != c && a != d && b != c && b != d && c != d) { perm[np][0] = a; perm[np][1] = b; perm[np][2] = c; perm[np][3] = d; np++; }
        for (int p = 0; p < 24; p++) {
            int lab[MAXV]; for (int i = 0; i < nv; i++) lab[i] = -1;
            int inv[MAXV]; int next = 0;
            for (int t = 0; t < 4; t++) { lab[vs[perm[p][t]]] = next; inv[next] = vs[perm[p][t]]; next++; }
            int queue[64], qh = 0, qt = 0, vis[64] = {0};
            queue[qt++] = f0; vis[f0] = 1;
            while (qh < qt) {
                int f = queue[qh++];
                /* ridges in order of the label of the omitted vertex */
                int ord[4], o = 0;
                for (int L = 0; L < next && o < 4; L++) if (facets[f] >> inv[L] & 1) ord[o++] = inv[L];
                for (int t = 0; t < 4; t++) {
                    int g = nbr_across(f, ord[t]);
                    if (g < 0) continue;
                    unsigned nw = facets[g] & ~facets[f];
                    int w = __builtin_ctz(nw);
                    if (lab[w] < 0) { lab[w] = next; inv[next] = w; next++; }
                    if (!vis[g]) { vis[g] = 1; queue[qt++] = g; }
                }
            }
            for (int g = 0; g < nf; g++) { unsigned x = 0; for (int i = 0; i < nv; i++) if (facets[g] >> i & 1) x |= 1u << lab[i]; cur[g] = x; }
            qsort(cur, nf, sizeof(unsigned), cmpu);
            if (!have || memcmp(cur, best, nf * sizeof(unsigned)) < 0) { memcpy(best, cur, nf * sizeof(unsigned)); have = 1; }
        }
    }
}

#ifdef GRAPHTEST
/* controls for pair_test: each stdin line "name V k u1 v1 u2 v2 ..." -> prints name and PAIR(G,k) */
int main(void) {
    char name[64]; int k, ne = 0;
    while (scanf("%63s %d %d %d", name, &V, &k, &ne) == 4) {
        for (int i = 0; i < V; i++) adj[i] = 0;
        for (int e = 0; e < ne; e++) { int u, v; scanf("%d %d", &u, &v); adj[u] |= 1ULL << v; adj[v] |= 1ULL << u; }
        printf("%s V=%d k=%d PAIR=%d\n", name, V, k, pair_test(k));
    }
    printf("graph controls checked\n");
    return 0;
}
#else
int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage\n"); return 2; }
    FILE *in = fopen(argv[1], "r"), *out = fopen(argv[2], "w");
    int part = atoi(argv[3]), nparts = atoi(argv[4]), mode = atoi(argv[5]);
    int kA = mode == 10 ? 16 : mode == 9 ? 11 : 9, kB = kA - 1;
    __gmpz_init(t1); __gmpz_init(t2); __gmpz_init(acc);
    for (int i = 0; i < MAXV; i++) { for (int j = 0; j < 5; j++) __gmpz_init(H[i][j]);
        for (int j = 0; j < MAXV; j++) { __gmpz_init(m01[i][j]); __gmpz_init(m34[i][j]); for (int l = 0; l < MAXV; l++) __gmpz_init(m234[i][j][l]); } }
    static char line[1 << 16], tag[64], tok[512];
    long idx = -1, done = 0, nbad = 0, nA = 0, nB = 0;
    while (fgets(line, sizeof line, in)) {
        idx++; if (idx % nparts != part) continue;
        char *p = line; int nv, used;
        sscanf(p, "%63s %d%n", tag, &nv, &used); p += used;
        if (nv > MAXV) { fprintf(stderr, "nv too big\n"); return 1; }
        for (int i = 0; i < nv; i++) for (int j = 0; j < 5; j++) { sscanf(p, "%511s%n", tok, &used); p += used; __gmpz_set_str(H[i][j], tok, 10); }
        for (int i = 0; i < nv; i++) if (SGN(H[i][0]) <= 0) { fprintf(stderr, "bad weight\n"); return 1; }
        compute_chirotope(nv);
        /* facets */
        nf = 0; int degenerate = 0;
        for (unsigned S = 0; S < (1u << nv); S++) {
            if (popc(S) != 4) continue;
            int pos = 0, neg = 0, zero = 0;
            for (int j = 0; j < nv; j++) {
                if (S >> j & 1) continue;
                int s = chi[S | (1u << j)];
                if (popc(S & ~((1u << (j + 1)) - 1)) & 1) s = -s; /* move j from last row to sorted position */
                if (s > 0) pos++; else if (s < 0) neg++; else zero++;
            }
            if (zero == nv - 4) { ndep++; continue; } /* S affinely dependent (all 5x5 dets vanish): not a facet.
                                                          (v1 of this file flagged this case: 4 false positives) */
            if (pos == 0 || neg == 0) {
                if (zero == 0) facets[nf++] = S; else degenerate = 1;
            }
            if (nf >= 64) { degenerate = 1; break; }
        }
        int flags = 0; if (degenerate) flags |= 1;
        unsigned allv = 0; for (int f = 0; f < nf; f++) allv |= facets[f];
        if (allv != (1u << nv) - 1) flags |= 2; /* some point not a vertex */
        /* ridges and Euler */
        long f1 = 0, f2 = 0;
        for (unsigned S = 0; S < (1u << nv); S++) {
            int c = popc(S); if (c != 2 && c != 3) continue;
            int cnt = 0; for (int f = 0; f < nf; f++) if ((facets[f] & S) == S) cnt++;
            if (c == 3) { if (cnt == 2) f2++; else if (cnt != 0) flags |= 4; }
            else if (cnt > 0) f1++;
        }
        if ((long)nv - f1 + f2 - nf != 0) flags |= 8;
        /* dual graph */
        V = nf; for (int f = 0; f < nf; f++) { adj[f] = 0; for (int g = 0; g < nf; g++) if (g != f && popc(facets[f] & facets[g]) == 3) adj[f] |= 1ULL << g; }
        for (int f = 0; f < nf; f++) if (popc((unsigned)adj[f]) + popc((unsigned)(adj[f] >> 32)) != 4) flags |= 16;
        int rA = -1, rB = -1;
        if (!flags) {
            rA = pair_test(kA);
            rB = (2 * kB <= V) ? pair_test(kB) : 0;
            if (rA) nA++; if (rB) nB++;
        } else nbad++;
        canon(nv);
        fprintf(out, "%s %d %d %d %d %d ", tag, nv, nf, flags, rA, rB);
        for (int g = 0; g < nf; g++) fprintf(out, "%x%c", best[g], g + 1 < nf ? ',' : '\n');
        done++;
    }
    fclose(out);
    printf("part %d: polytopes checked %ld, flagged %ld, PAIR(k=%d) true %ld, PAIR(k=%d) true %ld, bipartite tests %lld, affinely dependent 4-subsets skipped %lld\n",
           part, done, nbad, kA, nA, kB, nB, nchecks, ndep);
    return 0;
}
#endif
