/*
 * dlx.c -- Knuth's Algorithm X with dancing links for P04.
 *
 * Problem (research/P04_SOURCE_DOSSIER.md): a cover of [1,n] with >= H hits is
 * a set of classes (a,m), m >= 2, pairwise distinct moduli, such that every
 * x in [1,n] lies in exactly one class S(a,m) = {x in [1,n] : x == a (mod m)}
 * and |S(a,m)| >= H for every chosen class.
 *
 * Exact-cover model (independent of every other solver in this repository):
 *   primary columns   : the points 1..n          (covered exactly once)
 *   secondary columns : the admissible moduli    (covered at most once)
 *   rows              : classes (a,m), 1 <= a <= m, a + (H-1) m <= n
 *                       (a is the least element of the class in [1,n]; the
 *                        row contains the points of S(a,m) and the column m)
 * Every congruence meeting [1,n] has a unique normal form 1 <= a <= m, and a
 * congruence with >= H hits is exactly a row, so exact covers of this matrix
 * are in bijection with covers (as unordered sets of congruences).
 *
 * Search: Algorithm X, MRV column choice (fewest remaining rows; ties broken by
 * the order of the column list, see --order), optional sound reflection
 * symmetry breaking (--sym, see DLX_README.md for the proof and the exact
 * counting formula), optional deterministic work splitting (--part k/K).
 *
 * Build: gcc -O3 -march=native -o src/p04/dlx src/p04/dlx.c
 * Usage: see usage() below or src/p04/DLX_README.md.
 */
#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

/* ------------------------------------------------------------------ */
/* parameters                                                           */
/* ------------------------------------------------------------------ */
static int n = 0;             /* interval length                        */
static int H = 3;             /* minimum hits per class                 */
static int minmod = 2;        /* smallest admissible modulus            */
static int maxmod = -1;       /* largest admissible modulus (-1: auto)  */
static unsigned char *excl;   /* excl[m] = 1: modulus m excluded        */
static int opt_first = 0;     /* stop at the first solution             */
static int opt_sym = 0;       /* reflection symmetry breaking           */
static int opt_order = 0;     /* column-list order (MRV tie break)      */
static int opt_modbranch = 0; /* allow branching on modulus columns     */
static int opt_quiet = 0;
static int opt_all_certs = 0; /* print every solution found            */
static double time_limit = 0; /* seconds, 0 = none                      */
static int part_k = 0, part_K = 1, split_depth = 4;

/* ------------------------------------------------------------------ */
/* dancing-links storage                                               */
/* ------------------------------------------------------------------ */
/* Node 0 is the root.  Nodes 1..n are point columns (primary), nodes
 * n+1..n+nm are modulus columns (secondary).  Row nodes follow.        */
static int *L, *R, *U, *D, *C, *ROW;
static int *LEN;
static int ncol;              /* number of column headers (excl. root) */
static int nnodes;
static int nrows;
static int *row_a, *row_m, *row_size, *row_first; /* per row          */
static int *col_mod;          /* for secondary column c: its modulus    */
static int *mod_col;          /* modulus m -> column index or 0         */
static int nmods;
/* list of active secondary columns (only used with --mod-branch)     */
static int *ML, *MR;          /* doubly linked, head = ncol+1 sentinel  */
static int mhead;

/* ------------------------------------------------------------------ */
/* search state                                                         */
/* ------------------------------------------------------------------ */
static uint64_t nodes = 0;     /* rows tried (= search-tree edges)       */
static uint64_t count = 0;     /* weighted solution count                */
static uint64_t raw_solutions = 0; /* leaves reached (unweighted)       */
static uint64_t split_counter = 0;
static int *path;              /* chosen row per depth                   */
static int found = 0, aborted = 0;
static int *first_cert_rows = NULL; static int first_cert_len = 0;
static struct timespec t0;
static uint64_t next_check = 1u << 16;
static int p1_has_n = 0;       /* class through point 1 also contains n */
static int point1_row = -1;    /* row chosen for point 1 (-1: none yet) */
static int pointn_row = -1;    /* row chosen for point n (-1: none yet) */
/* stack of hidden row ids for symmetry breaking                        */
static int *hide_stack; static int hide_top = 0;
/* node statistics per depth                                           */
static uint64_t *depth_nodes; static int max_depth_seen = 0;

static double elapsed(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (double)(t.tv_sec - t0.tv_sec) + 1e-9 * (double)(t.tv_nsec - t0.tv_nsec);
}

static void die(const char *msg) {
    fprintf(stderr, "dlx: %s\n", msg);
    exit(2);
}

static void *xcalloc(size_t k, size_t s) {
    void *p = calloc(k ? k : 1, s ? s : 1);
    if (!p) die("out of memory");
    return p;
}

/* ------------------------------------------------------------------ */
/* matrix construction                                                  */
/* ------------------------------------------------------------------ */
static void build(void) {
    int m, a, x;
    if (maxmod < 0) maxmod = (n - 1) / (H - 1);
    if (maxmod > n) maxmod = n;          /* a + (H-1)m <= n forces m < n */
    /* moduli */
    mod_col = xcalloc((size_t)n + 2, sizeof(int));
    nmods = 0;
    for (m = minmod; m <= maxmod; m++) if (!excl[m]) nmods++;
    ncol = n + nmods;
    col_mod = xcalloc((size_t)ncol + 2, sizeof(int));
    {
        int c = n;
        for (m = minmod; m <= maxmod; m++) if (!excl[m]) { c++; mod_col[m] = c; col_mod[c] = m; }
    }
    /* count rows and nodes */
    nrows = 0; nnodes = ncol + 1;
    for (m = minmod; m <= maxmod; m++) {
        if (excl[m]) continue;
        for (a = 1; a <= m && a + (H - 1) * m <= n; a++) {
            nrows++;
            nnodes += (n - a) / m + 1 + 1;
        }
    }
    L = xcalloc((size_t)nnodes, sizeof(int)); R = xcalloc((size_t)nnodes, sizeof(int));
    U = xcalloc((size_t)nnodes, sizeof(int)); D = xcalloc((size_t)nnodes, sizeof(int));
    C = xcalloc((size_t)nnodes, sizeof(int)); ROW = xcalloc((size_t)nnodes, sizeof(int));
    LEN = xcalloc((size_t)ncol + 1, sizeof(int));
    row_a = xcalloc((size_t)nrows, sizeof(int)); row_m = xcalloc((size_t)nrows, sizeof(int));
    row_size = xcalloc((size_t)nrows, sizeof(int)); row_first = xcalloc((size_t)nrows, sizeof(int));
    /* headers: vertical self loops */
    for (int c = 0; c <= ncol; c++) { U[c] = D[c] = c; C[c] = c; ROW[c] = -1; LEN[c] = 0; }
    /* horizontal list of primary columns in the requested order */
    {
        int *ord = xcalloc((size_t)n, sizeof(int)), k = 0;
        if (opt_order == 0) {            /* 1,2,...,n */
            for (x = 1; x <= n; x++) ord[k++] = x;
        } else if (opt_order == 1) {     /* ends inward: 1,n,2,n-1,... */
            int lo = 1, hi = n;
            while (lo <= hi) { ord[k++] = lo++; if (lo <= hi) ord[k++] = hi--; }
        } else if (opt_order == 2) {     /* middle outward */
            int mid = (n + 1) / 2, lo = mid, hi = mid + 1;
            while (k < n) { if (lo >= 1) ord[k++] = lo--; if (hi <= n && k < n) ord[k++] = hi++; }
        } else if (opt_order == 3) {     /* n,n-1,...,1 */
            for (x = n; x >= 1; x--) ord[k++] = x;
        } else die("bad --order");
        int prev = 0;
        for (k = 0; k < n; k++) { R[prev] = ord[k]; L[ord[k]] = prev; prev = ord[k]; }
        R[prev] = 0; L[0] = prev;
        free(ord);
    }
    /* secondary columns: horizontally self-linked (not in root list) */
    for (int c = n + 1; c <= ncol; c++) { L[c] = R[c] = c; }
    /* rows, by modulus ascending then start ascending */
    int node = ncol + 1, r = 0;
    for (m = minmod; m <= maxmod; m++) {
        if (excl[m]) continue;
        for (a = 1; a <= m && a + (H - 1) * m <= n; a++) {
            int first = node, sz = 0;
            row_a[r] = a; row_m[r] = m; row_first[r] = first;
            for (x = a; x <= n; x += m) {
                int c = x;
                C[node] = c; ROW[node] = r;
                U[node] = U[c]; D[node] = c; D[U[c]] = node; U[c] = node; LEN[c]++;
                node++; sz++;
            }
            {   /* modulus column */
                int c = mod_col[m];
                C[node] = c; ROW[node] = r;
                U[node] = U[c]; D[node] = c; D[U[c]] = node; U[c] = node; LEN[c]++;
                node++;
            }
            row_size[r] = sz;
            /* horizontal circular links */
            for (int j = first; j < node; j++) {
                L[j] = (j == first) ? node - 1 : j - 1;
                R[j] = (j == node - 1) ? first : j + 1;
            }
            r++;
        }
    }
    if (node != nnodes || r != nrows) die("internal: node/row count mismatch");
    /* active modulus list (for --mod-branch) */
    ML = xcalloc((size_t)ncol + 2, sizeof(int)); MR = xcalloc((size_t)ncol + 2, sizeof(int));
    mhead = ncol + 1;
    {
        int prev = mhead;
        for (int c = n + 1; c <= ncol; c++) { MR[prev] = c; ML[c] = prev; prev = c; }
        MR[prev] = mhead; ML[mhead] = prev;
    }
    hide_stack = xcalloc((size_t)nrows + 1, sizeof(int));
    path = xcalloc((size_t)n + 2, sizeof(int));
    depth_nodes = xcalloc((size_t)n + 2, sizeof(uint64_t));
}

/* ------------------------------------------------------------------ */
/* dancing-links primitives                                             */
/* ------------------------------------------------------------------ */
static inline void cover(int c) {
    L[R[c]] = L[c]; R[L[c]] = R[c];          /* no-op for secondary      */
    if (c > n) { MR[ML[c]] = MR[c]; ML[MR[c]] = ML[c]; }
    for (int i = D[c]; i != c; i = D[i]) {
        for (int j = R[i]; j != i; j = R[j]) {
            U[D[j]] = U[j]; D[U[j]] = D[j]; LEN[C[j]]--;
        }
    }
}

static inline void uncover(int c) {
    for (int i = U[c]; i != c; i = U[i]) {
        for (int j = L[i]; j != i; j = L[j]) {
            LEN[C[j]]++; U[D[j]] = j; D[U[j]] = j;
        }
    }
    if (c > n) { MR[ML[c]] = c; ML[MR[c]] = c; }
    L[R[c]] = c; R[L[c]] = c;
}

/* remove a whole row (all its nodes) from the vertical lists */
static inline void hide_row(int r) {
    int f = row_first[r], j = f;
    do { U[D[j]] = U[j]; D[U[j]] = D[j]; LEN[C[j]]--; j = R[j]; } while (j != f);
}
static inline void unhide_row(int r) {
    int f = row_first[r], j = L[f];
    for (;;) { LEN[C[j]]++; U[D[j]] = j; D[U[j]] = j; if (j == f) break; j = L[j]; }
}

static inline int row_has_point(int r, int x) {
    int a = row_a[r], m = row_m[r];
    return x >= a && (x - a) % m == 0;
}

/* ------------------------------------------------------------------ */
/* symmetry breaking bookkeeping (see DLX_README.md, "Reflection")      */
/* After choosing row r: if r covers point 1 but not n, hide the rows    */
/* through n with modulus < m(r); if r covers n but not 1, hide the rows */
/* through 1 with modulus > m(r).  Returns the number of rows hidden.   */
/* ------------------------------------------------------------------ */
static int sym_apply(int r) {
    int has1 = row_has_point(r, 1), hasn = row_has_point(r, n);
    int cnt = 0;
    if (has1) { point1_row = r; p1_has_n = hasn; }
    if (hasn) pointn_row = r;
    if (has1 == hasn) return 0;              /* neither, or both          */
    /* If the other end is already covered, the condition was enforced
       when its row was chosen (the rows through this end that would
       violate it were hidden then), so there is nothing to do.  The
       column of a covered point must not be walked: its rows are still
       linked to it but already removed from all other columns.         */
    if (has1 && pointn_row >= 0) return 0;
    if (hasn && point1_row >= 0) return 0;
    int m = row_m[r];
    int c = has1 ? n : 1;                    /* the other (active) end    */
    for (int i = D[c]; i != c; ) {
        int nxt = D[i];
        int mm = row_m[ROW[i]];
        if ((has1 && mm < m) || (!has1 && mm > m)) {
            hide_row(ROW[i]);
            hide_stack[hide_top++] = ROW[i];
            cnt++;
        }
        i = nxt;
    }
    return cnt;
}
static void sym_undo(int r, int cnt) {
    while (cnt-- > 0) unhide_row(hide_stack[--hide_top]);
    if (row_has_point(r, 1)) { point1_row = -1; p1_has_n = 0; }
    if (row_has_point(r, n)) pointn_row = -1;
}

/* ------------------------------------------------------------------ */
/* solutions                                                            */
/* ------------------------------------------------------------------ */
static int cmp_int(const void *a, const void *b) {
    int x = *(const int *)a, y = *(const int *)b;
    return (row_m[x] > row_m[y]) - (row_m[x] < row_m[y]);
}

static void print_cert(FILE *f, const int *rows, int len) {
    int *tmp = xcalloc((size_t)len, sizeof(int));
    memcpy(tmp, rows, sizeof(int) * (size_t)len);
    qsort(tmp, (size_t)len, sizeof(int), cmp_int);
    fprintf(f, "{\"n\": %d, \"min_hits\": %d, \"classes\": [", n, H);
    for (int i = 0; i < len; i++)
        fprintf(f, "%s[%d, %d]", i ? ", " : "", row_a[tmp[i]], row_m[tmp[i]]);
    fprintf(f, "]}\n");
    free(tmp);
}

static void record_solution(int depth) {
    uint64_t w = 1;
    if (opt_sym) w = p1_has_n ? 1 : 2;
    count += w;
    raw_solutions++;
    if (!first_cert_rows) {
        first_cert_rows = xcalloc((size_t)depth + 1, sizeof(int));
        memcpy(first_cert_rows, path, sizeof(int) * (size_t)depth);
        first_cert_len = depth;
    }
    if (opt_all_certs) { fputs("CERT ", stdout); print_cert(stdout, path, depth); }
    found = 1;
}

/* ------------------------------------------------------------------ */
/* Algorithm X                                                          */
/* ------------------------------------------------------------------ */
static void search(int depth, int level) {
    if (part_K > 1 && level == split_depth) {
        uint64_t idx = split_counter++;
        if ((int)(idx % (uint64_t)part_K) != part_k) return;
    }
    if (R[0] == 0) {
        /* complete cover.  With work splitting, covers found above the
           split depth are counted by part 0 only.                        */
        if (part_K > 1 && level < split_depth && part_k != 0) return;
        record_solution(depth);
        return;
    }
    if (nodes >= next_check) {
        next_check = nodes + (1u << 16);
        if (time_limit > 0 && elapsed() > time_limit) { aborted = 1; return; }
    }
    /* MRV over primary columns */
    int best = 1 << 30, bc = 0;
    for (int c = R[0]; c != 0; c = R[c]) {
        int l = LEN[c];
        if (l < best) { best = l; bc = c; if (l == 0) break; }
    }
    if (best == 0) return;
    int modcol = 0;
    if (opt_modbranch && best > 2) {
        /* a modulus column with k rows has k+1 branches (k rows, or unused) */
        for (int c = MR[mhead]; c != mhead; c = MR[c]) {
            int l = LEN[c] + 1;
            if (LEN[c] > 0 && l < best) { best = l; modcol = c; }
        }
    }
    if (level > max_depth_seen) max_depth_seen = level;
    int c = modcol ? modcol : bc;
    cover(c);
    for (int r = D[c]; r != c; r = D[r]) {
        nodes++; depth_nodes[level]++;
        path[depth] = ROW[r];
        for (int j = R[r]; j != r; j = R[j]) cover(C[j]);
        int hid = opt_sym ? sym_apply(ROW[r]) : 0;
        search(depth + 1, level + 1);
        if (opt_sym) sym_undo(ROW[r], hid);
        for (int j = L[r]; j != r; j = L[j]) uncover(C[j]);
        if (aborted || (opt_first && found)) break;
    }
    if (modcol && !aborted && !(opt_first && found)) {
        /* branch "modulus unused": the column is covered (all its rows
           removed) and nothing is added to the partial solution          */
        nodes++; depth_nodes[level]++;
        search(depth, level + 1);
    }
    uncover(c);
}

/* ------------------------------------------------------------------ */
/* command line                                                         */
/* ------------------------------------------------------------------ */
static void usage(void) {
    fprintf(stderr,
"usage: dlx -n N [options]\n"
"  -n N                 interval length (required)\n"
"  --min-hits H         minimum hits per class (default 3; H >= 2)\n"
"  --min-modulus M      smallest admissible modulus (default 2)\n"
"  --max-modulus M      largest admissible modulus (default (n-1)/(H-1))\n"
"  --exclude-moduli L   comma separated moduli to exclude, e.g. 2,3\n"
"  --first              stop at the first cover (default: count all)\n"
"  --sym                reflection symmetry breaking (sound; counts stay exact)\n"
"  --order K            column list order for MRV ties: 0=1..n (default),\n"
"                       1=ends inward, 2=middle outward, 3=n..1\n"
"  --mod-branch         also branch on modulus columns (k rows -> k+1 branches)\n"
"  --time-limit S       give up after S seconds (status UNKNOWN)\n"
"  --part k/K           explore only part k (0-based) of K of the subtrees at\n"
"                       the split depth (deterministic)\n"
"  --split-depth D      split depth for --part (default 4)\n"
"  --all-certs          print every cover found as a CERT line\n"
"  --depth-stats        print nodes per depth\n"
"  --quiet              only the RESULT line (and CERT line)\n"
"output: 'RESULT {json}' and, if a cover was found, 'CERT {json}' (first cover)\n");
    exit(2);
}

static long parse_long(const char *s) {
    char *e; long v = strtol(s, &e, 10);
    if (!*s || *e) { fprintf(stderr, "dlx: bad integer '%s'\n", s); exit(2); }
    return v;
}

int main(int argc, char **argv) {
    const char *excl_list = NULL;
    int depth_stats = 0;
    for (int i = 1; i < argc; i++) {
        const char *a = argv[i];
#define NEXT() (i + 1 < argc ? argv[++i] : (usage(), (char *)0))
        if (!strcmp(a, "-n")) n = (int)parse_long(NEXT());
        else if (!strcmp(a, "--min-hits") || !strcmp(a, "-H")) H = (int)parse_long(NEXT());
        else if (!strcmp(a, "--min-modulus")) minmod = (int)parse_long(NEXT());
        else if (!strcmp(a, "--max-modulus")) maxmod = (int)parse_long(NEXT());
        else if (!strcmp(a, "--exclude-moduli")) excl_list = NEXT();
        else if (!strcmp(a, "--first")) opt_first = 1;
        else if (!strcmp(a, "--sym")) opt_sym = 1;
        else if (!strcmp(a, "--order")) opt_order = (int)parse_long(NEXT());
        else if (!strcmp(a, "--mod-branch")) opt_modbranch = 1;
        else if (!strcmp(a, "--time-limit")) time_limit = strtod(NEXT(), NULL);
        else if (!strcmp(a, "--part")) {
            const char *s = NEXT();
            if (sscanf(s, "%d/%d", &part_k, &part_K) != 2 || part_K < 1 || part_k < 0 || part_k >= part_K)
                die("bad --part (want k/K with 0 <= k < K)");
        }
        else if (!strcmp(a, "--split-depth")) split_depth = (int)parse_long(NEXT());
        else if (!strcmp(a, "--all-certs")) opt_all_certs = 1;
        else if (!strcmp(a, "--depth-stats")) depth_stats = 1;
        else if (!strcmp(a, "--quiet")) opt_quiet = 1;
        else if (!strcmp(a, "-h") || !strcmp(a, "--help")) usage();
        else { fprintf(stderr, "dlx: unknown option '%s'\n", a); usage(); }
#undef NEXT
    }
    if (n < 1) usage();
    if (H < 2) die("--min-hits must be >= 2 (H=1 has unboundedly many moduli)");
    if (minmod < 2) die("--min-modulus must be >= 2");
    if (split_depth < 0) die("bad --split-depth");
    excl = xcalloc((size_t)n + 2, 1);
    if (excl_list) {
        char *s = strdup(excl_list), *tok, *save = NULL;
        for (tok = strtok_r(s, ",", &save); tok; tok = strtok_r(NULL, ",", &save)) {
            long m = parse_long(tok);
            if (m >= 0 && m <= n + 1) excl[m] = 1;
        }
        free(s);
    }
    clock_gettime(CLOCK_MONOTONIC, &t0);
    build();
    if (n == 1) {
        /* no admissible modulus can hit [1,1] H >= 2 times */
    }
    search(0, 0);
    double secs = elapsed();
    const char *status;
    if (count > 0 || found) status = "SAT";
    else if (aborted) status = "UNKNOWN";
    else status = "UNSAT";
    int complete = !aborted && !(opt_first && found);
    printf("RESULT {\"n\": %d, \"min_hits\": %d, \"status\": \"%s\", \"count\": %llu, "
           "\"count_complete\": %s, \"nodes\": %llu, \"leaves\": %llu, \"seconds\": %.3f, "
           "\"rows\": %d, \"min_modulus\": %d, \"max_modulus\": %d, \"excluded\": [",
           n, H, status, (unsigned long long)count, complete ? "true" : "false",
           (unsigned long long)nodes, (unsigned long long)raw_solutions, secs,
           nrows, minmod, maxmod);
    {
        int first = 1;
        for (int m = 0; m <= n + 1; m++) if (excl[m]) { printf("%s%d", first ? "" : ", ", m); first = 0; }
    }
    printf("], \"sym\": %s, \"order\": %d, \"mod_branch\": %s, \"first\": %s, "
           "\"part\": \"%d/%d\", \"split_depth\": %d, \"split_nodes\": %llu, \"time_limit\": %g, "
           "\"max_depth\": %d, \"solver\": \"dlx.c\"}\n",
           opt_sym ? "true" : "false", opt_order, opt_modbranch ? "true" : "false",
           opt_first ? "true" : "false", part_k, part_K, split_depth,
           (unsigned long long)split_counter, time_limit, max_depth_seen);
    if (first_cert_rows) { fputs("CERT ", stdout); print_cert(stdout, first_cert_rows, first_cert_len); }
    if (depth_stats) {
        for (int d = 0; d <= max_depth_seen; d++)
            printf("DEPTH %d %llu\n", d, (unsigned long long)depth_nodes[d]);
    }
    (void)opt_quiet;
    return 0;
}
