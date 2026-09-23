/*
 * endsearch.c -- exhaustive backtracking search for P04 covers (>= H hits),
 * written independently of the CP-SAT model and of the DLX solver.
 *
 * A class is (a, m) with 1 <= a <= m and a + (H-1) m <= n; it covers
 * S(a,m) = {a, a+m, ...} ∩ [1, n].  We look for a set of classes with pairwise
 * distinct moduli partitioning [1, n].
 *
 * Search: at every node, for every uncovered point x count the classes that
 * contain x, avoid all covered points and use an unused modulus.  If some
 * count is 0 the node is dead; otherwise branch on a point with the fewest
 * options (minimum remaining values).  This is plain complete backtracking:
 * every cover is found exactly once when no symmetry option is given
 * (the classes of a cover are chosen in a canonical order: each branch fixes
 * the unique class that covers the chosen point).
 *
 * Options
 *   -H h        minimum hits (default 3)
 *   -s          reflection symmetry breaking: only covers with
 *               mod(class of 1) <= mod(class of n) are searched.  Sound for
 *               existence (reflection x -> n+1-x maps covers to covers with the
 *               same moduli and swaps the two quantities), NOT for counting.
 *   -S          lazy reflection symmetry breaking: same condition as -s, but the
 *               search keeps its MRV order and a branch is cut only when the
 *               classes of 1 and n are both fixed and mod(1) > mod(n).  Much
 *               cheaper than -s, which forces branching on 1 and n at the root.
 *   -x          exclude moduli 2 and 3 (H >= 3 only).  Sound only when every
 *               lane length floor/ceil(n/2), floor/ceil(n/3) is already known
 *               to have no cover (lane lemma, see src/p04/README.md).
 *   -c          count all covers (default: stop at the first)
 *   -N limit    node limit (0 = none); exceeding it reports UNKNOWN
 *   -p k/K      work split: among the search nodes at depth D (-d D, default 0 =
 *               the root, so use D >= 1), numbered in the deterministic DFS
 *               order, explore only those with number = k (mod K).  The runs
 *               k = 0..K-1 together explore exactly the full tree, so n is UNSAT
 *               iff every part reports UNSAT (a part's UNSAT alone proves nothing).
 *   -d D        split depth for -p
 *   -o K        tie-break order for the MRV point scan: 0 ascending (default),
 *               1 alternating ends, 2 descending, 3 middle-out (search order only;
 *               completeness is unaffected)
 *   -m M        restrict to moduli >= M (a heuristic sub-search for existence;
 *               its UNSAT says nothing about the full problem)
 *   -t T -L L   allow at most T classes with fewer than L hits (e.g. -H 2 -t 2 -L 3:
 *               ordinary IRDCS with at most two 2-hit classes; -t 0 -L 3 with -H 2
 *               is equivalent to -H 3)
 *
 * Output: one line "n=<n> H=<h> status=<SAT|UNSAT|UNKNOWN> count=<c> nodes=<k> secs=<t>"
 * followed, for SAT, by a certificate line: CERT {"n":..,"classes":[[a,m],..]}
 *
 * Build: gcc -O3 -march=native -o src/p04/endsearch src/p04/endsearch.c
 *        (add -DW=2 for n <= 127: bitsets of two words, about 1.5x faster)
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#ifndef W
#define W 4 /* words per bitset: n <= 64*W - 1 (compile with -DW=2 for n <= 127: faster) */
#endif
#define MAXN 256

typedef struct { uint64_t w[W]; } bs_t;

static int n, H = 3, opt_sym = 0, opt_x = 0, opt_count = 0;
static unsigned long long node_limit = 0, nodes = 0, found = 0;
static int aborted = 0;
static int scan_order[MAXN + 1]; static int opt_order = 0;
static int opt_lazy = 0, mod_of_1 = 0, mod_of_n = 0; /* -S: lazy reflection symmetry breaking */ /* -o 0 ascending, 1 alternate ends, 2 descending, 3 middle-out */
static int min_mod = 2; /* -m M: only moduli >= M (restricted search: UNSAT is NOT a proof for the full problem) */
static int cap_T = -1, cap_L = 0, nshort = 0; /* -t T -L L: at most T classes with fewer than L hits */
static int cls_short[MAXN * MAXN / 2];
static int split_depth = 0, split_k = 0, split_K = 1; /* -p k/K: at depth split_depth keep only subtrees with id % K == k */
static unsigned long long split_counter = 0;

static int ncls;
static int cls_a[MAXN * MAXN / 2], cls_m[MAXN * MAXN / 2];
static bs_t cls_bs[MAXN * MAXN / 2];
static int *pt_cls[MAXN + 1];
static int pt_ncls[MAXN + 1];

static int chosen[MAXN];
static int nchosen = 0;
static int best_cert[MAXN], best_n = 0;

static inline int bs_disjoint(const bs_t *a, const bs_t *b) {
    for (int i = 0; i < W; i++)
        if (a->w[i] & b->w[i]) return 0;
    return 1;
}
static inline void bs_or(bs_t *a, const bs_t *b) {
    for (int i = 0; i < W; i++) a->w[i] |= b->w[i];
}
static inline int bs_get(const bs_t *a, int x) { return (a->w[x >> 6] >> (x & 63)) & 1; }
static inline void bs_set(bs_t *a, int x) { a->w[x >> 6] |= 1ULL << (x & 63); }

static int popc(const bs_t *a) { int c = 0; for (int i = 0; i < W; i++) c += __builtin_popcountll(a->w[i]); return c; }

static inline int usable(int k, const bs_t *covered, const bs_t *used) {
    if (cap_T >= 0 && cls_short[k] && nshort >= cap_T) return 0;
    return !bs_get(used, cls_m[k]) && bs_disjoint(&cls_bs[k], covered);
}

/* plain complete backtracking with minimum-remaining-values point choice */
static void search(const bs_t *covered, bs_t *used, int ncovered, int depth) {
    if (aborted) return;
    if (split_K > 1 && depth == split_depth) {
        unsigned long long id = split_counter++;
        if ((int)(id % (unsigned long long)split_K) != split_k) return;
    }
    nodes++;
    if (node_limit && nodes > node_limit) { aborted = 1; return; }
    if (ncovered == n) {
        if (split_K > 1 && depth < split_depth && split_k != 0) return; /* counted by worker 0 only */
        found++;
        if (found == 1) { memcpy(best_cert, chosen, sizeof(int) * nchosen); best_n = nchosen; }
        return;
    }
    int best_x = -1, best_c = 1 << 30;
    for (int ix = 0; ix < n; ix++) {
        int x = scan_order[ix];
        if (bs_get(covered, x)) continue;
        int c = 0;
        for (int j = 0; j < pt_ncls[x] && c < best_c; j++)
            if (usable(pt_cls[x][j], covered, used)) c++;
        if (c == 0) return;
        if (c < best_c) { best_c = c; best_x = x; }
    }
    int x = best_x;
    for (int j = 0; j < pt_ncls[x]; j++) {
        int k = pt_cls[x][j];
        if (!usable(k, covered, used)) continue;
        int save1 = mod_of_1, saven = mod_of_n;
        if (opt_lazy) {
            if (bs_get(&cls_bs[k], 1)) mod_of_1 = cls_m[k];
            if (bs_get(&cls_bs[k], n)) mod_of_n = cls_m[k];
            if (mod_of_1 && mod_of_n && mod_of_1 > mod_of_n) { mod_of_1 = save1; mod_of_n = saven; continue; }
        }
        bs_t cov2 = *covered;
        bs_or(&cov2, &cls_bs[k]);
        bs_set(used, cls_m[k]);
        chosen[nchosen++] = k;
        nshort += cls_short[k];
        search(&cov2, used, ncovered + popc(&cls_bs[k]), depth + 1);
        nshort -= cls_short[k];
        mod_of_1 = save1; mod_of_n = saven;
        nchosen--;
        used->w[cls_m[k] >> 6] &= ~(1ULL << (cls_m[k] & 63));
        if (aborted) return;
        if (found && !opt_count) return;
    }
}

/* root: with -s, branch on the class c1 through 1 and the class cn through n
   with mod(c1) <= mod(cn); every cover K or its reflection satisfies this. */
static void root(void) {
    bs_t covered, used;
    memset(&covered, 0, sizeof covered);
    memset(&used, 0, sizeof used);
    if (!opt_sym) { search(&covered, &used, 0, 0); return; }
    for (int j = 0; j < pt_ncls[1]; j++) {
        int k1 = pt_cls[1][j];
        bs_t c1 = covered; bs_or(&c1, &cls_bs[k1]);
        bs_t u1 = used; bs_set(&u1, cls_m[k1]);
        chosen[0] = k1; nchosen = 1;
        if (cap_T >= 0 && cls_short[k1] && cap_T < 1) continue;
        nshort = cls_short[k1];
        if (bs_get(&cls_bs[k1], n)) {            /* same class covers 1 and n */
            search(&c1, &u1, popc(&cls_bs[k1]), 1);
        } else {
            for (int jj = 0; jj < pt_ncls[n]; jj++) {
                int kn = pt_cls[n][jj];
                if (cls_m[kn] < cls_m[k1]) continue;
                if (!usable(kn, &c1, &u1)) continue;
                bs_t c2 = c1; bs_or(&c2, &cls_bs[kn]);
                bs_t u2 = u1; bs_set(&u2, cls_m[kn]);
                chosen[1] = kn; nchosen = 2;
                nshort += cls_short[kn];
                search(&c2, &u2, popc(&c2), 2);
                nshort -= cls_short[kn];
                if (aborted || found) return;
            }
        }
        if (aborted || found) return;
    }
}

/* value of an option: refuse a missing value instead of reading argv[argc] (review F2) */
#define NEXT() (i + 1 < argc ? argv[++i] : (fprintf(stderr, "missing value for %s\n", argv[i]), exit(2), (char *)0))

int main(int argc, char **argv) {
    int lo = 0, hi = 0;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-H")) H = atoi(NEXT());
        else if (!strcmp(argv[i], "-s")) opt_sym = 1;
        else if (!strcmp(argv[i], "-x")) opt_x = 1;
        else if (!strcmp(argv[i], "-S")) opt_lazy = 1;
        else if (!strcmp(argv[i], "-c")) opt_count = 1;
        else if (!strcmp(argv[i], "-N")) node_limit = strtoull(NEXT(), 0, 10);
        else if (!strcmp(argv[i], "-p")) { if (sscanf(NEXT(), "%d/%d", &split_k, &split_K) != 2 || split_K < 1 || split_k < 0 || split_k >= split_K) { fprintf(stderr, "bad -p\n"); return 2; } }
        else if (!strcmp(argv[i], "-d")) split_depth = atoi(NEXT());
        else if (!strcmp(argv[i], "-t")) cap_T = atoi(NEXT());
        else if (!strcmp(argv[i], "-m")) min_mod = atoi(NEXT());
        else if (!strcmp(argv[i], "-o")) opt_order = atoi(NEXT());
        else if (!strcmp(argv[i], "-L")) cap_L = atoi(NEXT());
        else if (!lo) lo = atoi(argv[i]);
        else hi = atoi(argv[i]);
    }
    if (!hi) hi = lo;
    if (split_depth < 0) { fprintf(stderr, "-d must be >= 0\n"); return 2; }   /* review F1 */
    if (lo < 1 || hi >= MAXN || hi >= 64 * W || H < 2) { fprintf(stderr, "usage: endsearch [-H h] [-s] [-x] [-c] [-N lim] nlo [nhi]\n"); return 2; }
    if (opt_lazy && opt_sym) { fprintf(stderr, "use either -s or -S\n"); return 2; }
    if (opt_lazy && opt_count) { fprintf(stderr, "-S is not valid with -c\n"); return 2; }
    if (opt_sym && opt_count) { fprintf(stderr, "-s is not valid with -c\n"); return 2; }
    for (n = lo; n <= hi; n++) {
        ncls = 0;
        for (int m = 2; m <= n; m++) {
            if (opt_x && (m == 2 || m == 3)) continue;
            if (m < min_mod) continue;
            for (int a = 1; a <= m; a++) {
                if (a + (long)(H - 1) * m > n) continue;
                cls_a[ncls] = a; cls_m[ncls] = m;
                cls_short[ncls] = ((n - a) / m + 1) < cap_L;
                memset(&cls_bs[ncls], 0, sizeof(bs_t));
                for (int x = a; x <= n; x += m) bs_set(&cls_bs[ncls], x);
                ncls++;
            }
        }
        for (int x = 1; x <= n; x++) { pt_ncls[x] = 0; free(pt_cls[x]); pt_cls[x] = malloc(sizeof(int) * (ncls + 1)); }
        /* order: larger moduli first tends to fail faster at the ends */
        for (int k = ncls - 1; k >= 0; k--)
            for (int x = cls_a[k]; x <= n; x += cls_m[k]) pt_cls[x][pt_ncls[x]++] = k;
        for (int i = 0; i < n; i++) {
            if (opt_order == 1) scan_order[i] = (i % 2 == 0) ? 1 + i / 2 : n - i / 2;
            else if (opt_order == 2) scan_order[i] = n - i;
            else if (opt_order == 3) scan_order[i] = (i % 2 == 0) ? (n + 1) / 2 - i / 2 : (n + 1) / 2 + 1 + i / 2;
            else scan_order[i] = 1 + i;
        }
        nodes = found = 0; aborted = 0; nchosen = 0; split_counter = 0; nshort = 0; mod_of_1 = mod_of_n = 0;
        clock_t t0 = clock();
        root();
        double secs = (double)(clock() - t0) / CLOCKS_PER_SEC;
        const char *st = aborted ? "UNKNOWN" : (found ? "SAT" : "UNSAT");
        if (opt_count && !aborted) st = found ? "SAT" : "UNSAT";
        printf("n=%d H=%d status=%s count=%llu nodes=%llu secs=%.3f sym=%d x=%d part=%d/%d depth=%d cap=%d/%d minmod=%d\n", n, H, st, found, nodes, secs, opt_sym, opt_x, split_k, split_K, split_depth, cap_T, cap_L, min_mod);
        if (found) {
            printf("CERT {\"n\": %d, \"classes\": [", n);
            for (int i = 0; i < best_n; i++) printf("%s[%d, %d]", i ? ", " : "", cls_a[best_cert[i]], cls_m[best_cert[i]]);
            printf("]}\n");
        }
        fflush(stdout);
    }
    return 0;
}
