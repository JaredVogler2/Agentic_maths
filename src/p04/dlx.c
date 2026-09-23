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
static double opt_progress = 0; /* seconds between progress lines (0: off) */
static double last_progress = 0;
static int opt_all_certs = 0; /* print every solution found            */
static int opt_engine = 0;    /* 0 = dancing links, 1 = bitsets         */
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
static int *col_order;        /* primary columns in list order          */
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
/* reflection symmetry breaking on the pair (sym_p, sym_q = n+1-sym_p):
   only covers with mod(class through p) < mod(class through q), or with one
   class through both p and q, are enumerated (see DLX_README.md)          */
static int sym_p = 0, sym_q = 0;
static int p_has_q = 0;        /* class through p also contains q        */
static int p_row = -1;         /* row chosen for point p (-1: none yet)  */
static int q_row = -1;         /* row chosen for point q (-1: none yet)  */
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


/* root-level progress: branch index / number of branches at levels 0,1 */
static int prog_i[2] = {0, 0}, prog_k[2] = {0, 0};
static inline void prog_note(int level, int i, int k) {
    if (level < 2) { prog_i[level] = i; prog_k[level] = k; if (level == 0) { prog_i[1] = prog_k[1] = 0; } }
}
/* called every 2^16 nodes: time limit and progress; returns 1 to abort */
static int periodic_check(void) {
    next_check = nodes + (1u << 16);
    double t = (time_limit > 0 || opt_progress > 0) ? elapsed() : 0;
    if (time_limit > 0 && t > time_limit) { aborted = 1; return 1; }
    if (opt_progress > 0 && t - last_progress >= opt_progress) {
        last_progress = t;
        fprintf(stderr, "PROGRESS n=%d t=%.1f nodes=%llu root=%d/%d level1=%d/%d\n", n, t,
                (unsigned long long)nodes, prog_i[0], prog_k[0], prog_i[1], prog_k[1]);
        fflush(stderr);
    }
    return 0;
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
        col_order = ord;                 /* kept for the bitset engine  */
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
    /* tree levels: chosen rows (< n) plus, with --mod-branch, "modulus
       unused" branches (<= number of moduli <= n)                        */
    depth_nodes = xcalloc((size_t)2 * n + 4, sizeof(uint64_t));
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
/* After choosing row r: if r covers point p but not q = n+1-p (and q is */
/* still uncovered), hide the rows through q with modulus < m(r); if r  */
/* covers q but not p (p uncovered), hide the rows through p with        */
/* modulus > m(r).  Returns the number of rows hidden.                   */
/* ------------------------------------------------------------------ */
static int sym_apply(int r) {
    int hasp = row_has_point(r, sym_p), hasq = row_has_point(r, sym_q);
    int cnt = 0;
    if (hasp) { p_row = r; p_has_q = hasq; }
    if (hasq) q_row = r;
    if (hasp == hasq) return 0;              /* neither, or both          */
    /* If the other point is already covered, the condition was enforced
       when its row was chosen (the rows through this point that would
       violate it were hidden then), so there is nothing to do.  The
       column of a covered point must not be walked: its rows are still
       linked to it but already removed from all other columns.         */
    if (hasp && q_row >= 0) return 0;
    if (hasq && p_row >= 0) return 0;
    int m = row_m[r];
    int c = hasp ? sym_q : sym_p;            /* the other (active) point  */
    for (int i = D[c]; i != c; ) {
        int nxt = D[i];
        int mm = row_m[ROW[i]];
        if ((hasp && mm < m) || (!hasp && mm > m)) {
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
    if (row_has_point(r, sym_p)) { p_row = -1; p_has_q = 0; }
    if (row_has_point(r, sym_q)) q_row = -1;
}

/* ------------------------------------------------------------------ */
/* optional pruning: remove every available row r that conflicts with  */
/* all remaining rows of some uncovered column c not containing r      */
/* (choosing r would leave c uncoverable).  Sound: such an r lies in no */
/* exact cover extending the current partial one.  Iterated to a        */
/* fixpoint.  Returns -1 if some column becomes empty, else the number  */
/* of rows hidden (pushed on hide_stack).                               */
/* ------------------------------------------------------------------ */
static int opt_probe = 0;          /* probe at levels < opt_probe      */
static int opt_probe_len = 1 << 30;/* only columns with LEN <= this    */
static int W = 0;                  /* words per row bitset             */
static uint64_t *KB = NULL;        /* KB[r*W..]: rows conflicting with r */
static uint64_t *pbuf = NULL;      /* scratch: A (W) + X (W)            */
static uint64_t probe_removed = 0, probe_fail = 0;

static void build_conflicts(void) {
    W = (nrows + 63) / 64;
    KB = xcalloc((size_t)nrows * (size_t)W, sizeof(uint64_t));
    pbuf = xcalloc((size_t)(2 * W + 2), sizeof(uint64_t));
    /* rows sharing a point: walk each point column; rows sharing modulus:
       walk each modulus column.  Done on the initial (full) matrix.     */
    for (int c = 1; c <= ncol; c++) {
        for (int i = D[c]; i != c; i = D[i])
            for (int j = D[c]; j != c; j = D[j]) {
                int a = ROW[i], b = ROW[j];
                KB[(size_t)a * W + (b >> 6)] |= 1ull << (b & 63);
            }
    }
}

static int probe(void) {
    uint64_t *A = pbuf, *X = pbuf + W;
    int hidden = 0, changed = 1;
    while (changed) {
        changed = 0;
        memset(A, 0, sizeof(uint64_t) * (size_t)W);
        for (int c = R[0]; c != 0; c = R[c]) {
            if (LEN[c] == 0) return -1 - hidden;
            for (int i = D[c]; i != c; i = D[i]) { int r = ROW[i]; A[r >> 6] |= 1ull << (r & 63); }
        }
        for (int c = R[0]; c != 0; c = R[c]) {
            if (LEN[c] > opt_probe_len) continue;
            if (LEN[c] == 0) return -1 - hidden;
            int nz = 0;
            memcpy(X, A, sizeof(uint64_t) * (size_t)W);
            for (int i = D[c]; i != c; i = D[i]) {
                const uint64_t *k = KB + (size_t)ROW[i] * W;
                nz = 0;
                for (int w = 0; w < W; w++) { X[w] &= k[w]; nz |= (X[w] != 0); }
                if (!nz) break;
            }
            if (!nz) continue;
            for (int i = D[c]; i != c; i = D[i]) { int r = ROW[i]; X[r >> 6] &= ~(1ull << (r & 63)); }
            for (int w = 0; w < W; w++) {
                uint64_t b = X[w];
                while (b) {
                    int r = (w << 6) + __builtin_ctzll(b); b &= b - 1;
                    hide_row(r); hide_stack[hide_top++] = r; hidden++;
                    A[r >> 6] &= ~(1ull << (r & 63));
                    changed = 1; probe_removed++;
                }
            }
        }
    }
    return hidden;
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
    if (opt_sym) w = p_has_q ? 1 : 2;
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
    if (nodes >= next_check && periodic_check()) return;
    int phid = 0;
    if (level < opt_probe) {
        phid = probe();
        if (phid < 0) {
            probe_fail++;
            for (int k = -1 - phid; k > 0; k--) unhide_row(hide_stack[--hide_top]);
            return;
        }
    }
    /* MRV over primary columns */
    int best = 1 << 30, bc = 0;
    for (int c = R[0]; c != 0; c = R[c]) {
        int l = LEN[c];
        if (l < best) { best = l; bc = c; if (l == 0) break; }
    }
    if (best == 0) { while (phid-- > 0) unhide_row(hide_stack[--hide_top]); return; }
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
    int bi = 0, bk = LEN[c] + (modcol ? 1 : 0);
    cover(c);
    for (int r = D[c]; r != c; r = D[r]) {
        prog_note(level, ++bi, bk);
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
    while (phid-- > 0) unhide_row(hide_stack[--hide_top]);
}


/* ================================================================== */
/* Bitset engine (--engine bits).                                       */
/* Same model and the same MRV rule as the DLX engine (fewest remaining */
/* rows, ties -> first in --order), but the state is a bitset A of the  */
/* available rows plus a bitset of uncovered points.  Choosing row r is */
/* A &= ~K[r] (K[r] = rows sharing a point or the modulus with r) and   */
/* U &= ~P[r].  Without --probe it visits exactly the same search tree  */
/* as the DLX engine (identical node counts; used as a cross-check).    */
/* The --probe rule is the same as for DLX, but much cheaper here.      */
/* ================================================================== */
static int WP = 0;                 /* words per point bitset             */
static uint64_t *BK = NULL;        /* BK[r*W]: conflict rows of r (incl r) */
static uint64_t *BCOL = NULL;      /* BCOL[x*W]: rows containing point x  */
static uint64_t *BP = NULL;        /* BP[r*WP]: points of row r           */
static uint64_t *BLT = NULL;       /* BLT[m*W]: rows with modulus < m     */
static uint64_t *BGT = NULL;       /* BGT[m*W]: rows with modulus > m     */
static uint64_t *AS = NULL, *US = NULL; /* per-level state stacks        */
static uint64_t *XS = NULL;        /* scratch for bs_probe                */

static inline int bit_get(const uint64_t *b, int i) { return (int)((b[i >> 6] >> (i & 63)) & 1); }
static inline void bit_set(uint64_t *b, int i) { b[i >> 6] |= 1ull << (i & 63); }

static void bs_build(void) {
    W = (nrows + 63) / 64;
    WP = (n + 1 + 63) / 64;
    BK = xcalloc((size_t)nrows * W, sizeof(uint64_t));
    BCOL = xcalloc((size_t)(n + 1) * W, sizeof(uint64_t));
    BP = xcalloc((size_t)nrows * WP, sizeof(uint64_t));
    BLT = xcalloc((size_t)(n + 2) * W, sizeof(uint64_t));
    BGT = xcalloc((size_t)(n + 2) * W, sizeof(uint64_t));
    for (int r = 0; r < nrows; r++) {
        for (int x = row_a[r]; x <= n; x += row_m[r]) { bit_set(BP + (size_t)r * WP, x); bit_set(BCOL + (size_t)x * W, r); }
    }
    for (int r = 0; r < nrows; r++) {
        uint64_t *k = BK + (size_t)r * W;
        for (int s2 = 0; s2 < nrows; s2++) {
            int conf = (row_m[s2] == row_m[r]);
            if (!conf) for (int w = 0; w < WP; w++) if (BP[(size_t)r * WP + w] & BP[(size_t)s2 * WP + w]) { conf = 1; break; }
            if (conf) bit_set(k, s2);
        }
    }
    for (int m = 0; m <= n + 1; m++)
        for (int r = 0; r < nrows; r++) {
            if (row_m[r] < m) bit_set(BLT + (size_t)m * W, r);
            if (row_m[r] > m) bit_set(BGT + (size_t)m * W, r);
        }
    int maxlev = n + 2;
    AS = xcalloc((size_t)(maxlev + 1) * W, sizeof(uint64_t));
    US = xcalloc((size_t)(maxlev + 1) * WP, sizeof(uint64_t));
    XS = xcalloc((size_t)(W + 1), sizeof(uint64_t));
    /* initial state: all rows available, all points uncovered */
    for (int r = 0; r < nrows; r++) bit_set(AS, r);
    for (int x = 1; x <= n; x++) bit_set(US, x);
}

static inline int popc_and(const uint64_t *a, const uint64_t *b, int limit) {
    int c = 0;
    for (int w = 0; w < W; w++) { c += __builtin_popcountll(a[w] & b[w]); if (c >= limit) return c; }
    return c;
}

/* probe on state A (in place); returns 0 if a point became uncoverable */
static int bs_probe(uint64_t *A, const uint64_t *Up) {
    uint64_t *X = XS;
    for (;;) {
        int changed = 0;
        for (int k = 0; k < n; k++) {
            int x = col_order[k];
            if (!bit_get(Up, x)) continue;
            const uint64_t *col = BCOL + (size_t)x * W;
            int cnt = popc_and(col, A, opt_probe_len + 1);
            if (cnt == 0) { probe_fail++; return 0; }
            if (cnt > opt_probe_len) continue;
            /* X = A & (intersection of K[s] over available s through x) & ~col */
            int nz = 1, first = 1;
            for (int w = 0; w < W && nz; w++) {
                uint64_t b = col[w] & A[w];
                while (b) {
                    int sidx = (w << 6) + __builtin_ctzll(b); b &= b - 1;
                    const uint64_t *kk = BK + (size_t)sidx * W;
                    nz = 0;
                    if (first) { for (int v = 0; v < W; v++) { X[v] = A[v] & kk[v] & ~col[v]; nz |= (X[v] != 0); } first = 0; }
                    else { for (int v = 0; v < W; v++) { X[v] &= kk[v]; nz |= (X[v] != 0); } }
                    if (!nz) break;
                }
            }
            if (!nz) continue;
            for (int v = 0; v < W; v++) {
                if (X[v]) { probe_removed += (uint64_t)__builtin_popcountll(X[v]); A[v] &= ~X[v]; changed = 1; }
            }
        }
        if (!changed) return 1;
    }
}

static int bs_p_has_q = 0, bs_p_row = -1, bs_q_row = -1;

static void bs_search(int depth, int level) {
    if (part_K > 1 && level == split_depth) {
        uint64_t idx = split_counter++;
        if ((int)(idx % (uint64_t)part_K) != part_k) return;
    }
    uint64_t *A = AS + (size_t)level * W, *Up = US + (size_t)level * WP;
    int empty = 1;
    for (int w = 0; w < WP; w++) if (Up[w]) { empty = 0; break; }
    if (empty) {
        if (part_K > 1 && level < split_depth && part_k != 0) return;
        uint64_t wgt = opt_sym ? (bs_p_has_q ? 1 : 2) : 1;
        count += wgt; raw_solutions++;
        if (!first_cert_rows) {
            first_cert_rows = xcalloc((size_t)depth + 1, sizeof(int));
            memcpy(first_cert_rows, path, sizeof(int) * (size_t)depth);
            first_cert_len = depth;
        }
        if (opt_all_certs) { fputs("CERT ", stdout); print_cert(stdout, path, depth); }
        found = 1;
        return;
    }
    if (nodes >= next_check && periodic_check()) return;
    if (level < opt_probe && !bs_probe(A, Up)) return;
    /* MRV */
    int best = 1 << 30, bx = -1;
    for (int k = 0; k < n; k++) {
        int x = col_order[k];
        if (!bit_get(Up, x)) continue;
        int cnt = popc_and(BCOL + (size_t)x * W, A, best);
        if (cnt < best) { best = cnt; bx = x; if (cnt == 0) break; }
    }
    if (best == 0) return;
    if (level > max_depth_seen) max_depth_seen = level;
    const uint64_t *col = BCOL + (size_t)bx * W;
    uint64_t *A2 = A + W, *U2 = Up + WP;
    int bi = 0;
    for (int w = 0; w < W; w++) {
        uint64_t b = col[w] & A[w];
        while (b) {
            int r = (w << 6) + __builtin_ctzll(b); b &= b - 1;
            prog_note(level, ++bi, best);
            nodes++; depth_nodes[level]++;
            path[depth] = r;
            const uint64_t *kk = BK + (size_t)r * W;
            for (int v = 0; v < W; v++) A2[v] = A[v] & ~kk[v];
            const uint64_t *pp = BP + (size_t)r * WP;
            for (int v = 0; v < WP; v++) U2[v] = Up[v] & ~pp[v];
            int save_phq = bs_p_has_q, save_pr = bs_p_row, save_qr = bs_q_row;
            if (opt_sym) {
                int hasp = bit_get(pp, sym_p), hasq = bit_get(pp, sym_q);
                if (hasp) { bs_p_row = r; bs_p_has_q = hasq; }
                if (hasq) bs_q_row = r;
                if (hasp && !hasq && save_qr < 0) {
                    /* q still uncovered: forbid rows through q with modulus < m */
                    const uint64_t *cq = BCOL + (size_t)sym_q * W, *lt = BLT + (size_t)row_m[r] * W;
                    for (int v = 0; v < W; v++) A2[v] &= ~(cq[v] & lt[v]);
                } else if (hasq && !hasp && save_pr < 0) {
                    const uint64_t *cp = BCOL + (size_t)sym_p * W, *gt = BGT + (size_t)row_m[r] * W;
                    for (int v = 0; v < W; v++) A2[v] &= ~(cp[v] & gt[v]);
                }
            }
            bs_search(depth + 1, level + 1);
            bs_p_has_q = save_phq; bs_p_row = save_pr; bs_q_row = save_qr;
            if (aborted || (opt_first && found)) return;
        }
    }
}


/* ================================================================== */
/* Incremental bitset engine (--engine inc).                           */
/* As --engine bits, but the number of available rows through every   */
/* point is maintained incrementally (removing a row decrements the    */
/* counters of its points), so MRV and --probe scan an int array       */
/* instead of recounting bitsets.  Same tree as --engine bits.         */
/* ================================================================== */
static int *row_pts = NULL, *row_pts_off = NULL; /* points of each row  */
static int *CS = NULL;             /* per-level counters, (n+1) each     */
static uint64_t *XS2 = NULL;
static int *probe_seen = NULL;     /* count of x when its X was last computed */

static void inc_build(void) {
    bs_build();
    row_pts_off = xcalloc((size_t)nrows + 1, sizeof(int));
    int tot = 0;
    for (int r = 0; r < nrows; r++) { row_pts_off[r] = tot; tot += (n - row_a[r]) / row_m[r] + 1; }
    row_pts_off[nrows] = tot;
    row_pts = xcalloc((size_t)tot + 1, sizeof(int));
    for (int r = 0; r < nrows; r++) {
        int k = row_pts_off[r];
        for (int x = row_a[r]; x <= n; x += row_m[r]) row_pts[k++] = x;
    }
    CS = xcalloc((size_t)(n + 3) * (size_t)(n + 1), sizeof(int));
    for (int r = 0; r < nrows; r++)
        for (int k = row_pts_off[r]; k < row_pts_off[r + 1]; k++) CS[row_pts[k]]++;
    XS2 = xcalloc((size_t)W + 1, sizeof(uint64_t));
    probe_seen = xcalloc((size_t)n + 2, sizeof(int));
}

/* remove the rows of D (a subset of A) from A, updating the counters */
static inline void inc_remove(uint64_t *A, int *cnt, const uint64_t *Dl) {
    for (int w = 0; w < W; w++) {
        uint64_t b = Dl[w];
        if (!b) continue;
        A[w] &= ~b;
        while (b) {
            int r = (w << 6) + __builtin_ctzll(b); b &= b - 1;
            for (int k = row_pts_off[r]; k < row_pts_off[r + 1]; k++) cnt[row_pts[k]]--;
        }
    }
}

static int inc_probe(uint64_t *A, int *cnt, const uint64_t *Up) {
    uint64_t *X = XS2;
    /* X(x) = A & (intersection of K[s], s through x) & ~col(x) only depends
       on A through the final "& A", so once the rows of X(x) are removed it
       stays empty until the option set of x itself shrinks (cnt[x] drops). */
    for (int x = 0; x <= n; x++) probe_seen[x] = -1;
    for (;;) {
        int changed = 0;
        for (int k = 0; k < n; k++) {
            int x = col_order[k];
            if (!bit_get(Up, x)) continue;
            int c = cnt[x];
            if (c == 0) { probe_fail++; return 0; }
            if (c > opt_probe_len || probe_seen[x] == c) continue;
            probe_seen[x] = c;
            const uint64_t *col = BCOL + (size_t)x * W;
            int nz = 1, first = 1;
            for (int w = 0; w < W && nz; w++) {
                uint64_t b = col[w] & A[w];
                while (b) {
                    int sidx = (w << 6) + __builtin_ctzll(b); b &= b - 1;
                    const uint64_t *kk = BK + (size_t)sidx * W;
                    nz = 0;
                    if (first) { for (int v = 0; v < W; v++) { X[v] = A[v] & kk[v] & ~col[v]; nz |= (X[v] != 0); } first = 0; }
                    else { for (int v = 0; v < W; v++) { X[v] &= kk[v]; nz |= (X[v] != 0); } }
                    if (!nz) break;
                }
            }
            if (!nz) continue;
            for (int v = 0; v < W; v++) probe_removed += (uint64_t)__builtin_popcountll(X[v]);
            inc_remove(A, cnt, X);
            changed = 1;
        }
        if (!changed) return 1;
    }
}

static void inc_search(int depth, int level) {
    if (part_K > 1 && level == split_depth) {
        uint64_t idx = split_counter++;
        if ((int)(idx % (uint64_t)part_K) != part_k) return;
    }
    uint64_t *A = AS + (size_t)level * W, *Up = US + (size_t)level * WP;
    int *cnt = CS + (size_t)level * (n + 1);
    int empty = 1;
    for (int w = 0; w < WP; w++) if (Up[w]) { empty = 0; break; }
    if (empty) {
        if (part_K > 1 && level < split_depth && part_k != 0) return;
        uint64_t wgt = opt_sym ? (bs_p_has_q ? 1 : 2) : 1;
        count += wgt; raw_solutions++;
        if (!first_cert_rows) {
            first_cert_rows = xcalloc((size_t)depth + 1, sizeof(int));
            memcpy(first_cert_rows, path, sizeof(int) * (size_t)depth);
            first_cert_len = depth;
        }
        if (opt_all_certs) { fputs("CERT ", stdout); print_cert(stdout, path, depth); }
        found = 1;
        return;
    }
    if (nodes >= next_check && periodic_check()) return;
    if (level < opt_probe && !inc_probe(A, cnt, Up)) return;
    int best = 1 << 30, bx = -1;
    for (int k = 0; k < n; k++) {
        int x = col_order[k];
        if (!bit_get(Up, x)) continue;
        int c = cnt[x];
        if (c < best) { best = c; bx = x; if (c == 0) break; }
    }
    if (best == 0) return;
    if (level > max_depth_seen) max_depth_seen = level;
    const uint64_t *col = BCOL + (size_t)bx * W;
    uint64_t *A2 = A + W, *U2 = Up + WP, *Dl = XS2;
    int *cnt2 = cnt + (n + 1);
    int bi = 0;
    for (int w = 0; w < W; w++) {
        uint64_t b = col[w] & A[w];
        while (b) {
            int r = (w << 6) + __builtin_ctzll(b); b &= b - 1;
            prog_note(level, ++bi, best);
            nodes++; depth_nodes[level]++;
            path[depth] = r;
            const uint64_t *kk = BK + (size_t)r * W;
            memcpy(A2, A, sizeof(uint64_t) * (size_t)W);
            memcpy(cnt2, cnt, sizeof(int) * (size_t)(n + 1));
            for (int v = 0; v < W; v++) Dl[v] = A[v] & kk[v];
            inc_remove(A2, cnt2, Dl);
            const uint64_t *pp = BP + (size_t)r * WP;
            for (int v = 0; v < WP; v++) U2[v] = Up[v] & ~pp[v];
            int save_phq = bs_p_has_q, save_pr = bs_p_row, save_qr = bs_q_row;
            if (opt_sym) {
                int hasp = bit_get(pp, sym_p), hasq = bit_get(pp, sym_q);
                if (hasp) { bs_p_row = r; bs_p_has_q = hasq; }
                if (hasq) bs_q_row = r;
                if (hasp && !hasq && save_qr < 0) {
                    const uint64_t *cq = BCOL + (size_t)sym_q * W, *lt = BLT + (size_t)row_m[r] * W;
                    for (int v = 0; v < W; v++) Dl[v] = A2[v] & cq[v] & lt[v];
                    inc_remove(A2, cnt2, Dl);
                } else if (hasq && !hasp && save_pr < 0) {
                    const uint64_t *cp = BCOL + (size_t)sym_p * W, *gt = BGT + (size_t)row_m[r] * W;
                    for (int v = 0; v < W; v++) Dl[v] = A2[v] & cp[v] & gt[v];
                    inc_remove(A2, cnt2, Dl);
                }
            }
            inc_search(depth + 1, level + 1);
            bs_p_has_q = save_phq; bs_p_row = save_pr; bs_q_row = save_qr;
            if (aborted || (opt_first && found)) return;
        }
    }
}

/* ------------------------------------------------------------------ */
/* command line                                                         */
/* ------------------------------------------------------------------ */
static void usage(void) {
    fprintf(stderr,
"usage: dlx -n N [options]\n"
"  -n N                 interval length (required)\n"
"  --min-hits H, -H H   minimum hits per class (default 3; H >= 2)\n"
"  --min-modulus M      smallest admissible modulus (default 2)\n"
"  --max-modulus M      largest admissible modulus (default (n-1)/(H-1))\n"
"  --exclude-moduli L   comma separated moduli to exclude, e.g. 2,3\n"
"                       (changes the problem: see DLX_README.md)\n"
"  --first              stop at the first cover (default: count all)\n"
"  --engine E           dlx (default: dancing links), bits (row bitsets),\n"
"                       inc (row bitsets + incremental counters); same tree\n"
"  --sym                reflection symmetry breaking (sound; counts stay exact)\n"
"  --sym-point P        the point p of the mirror pair (p, n+1-p) used by --sym\n"
"                       (default: the column MRV picks at the root)\n"
"  --probe D            at tree levels < D, delete every row that conflicts\n"
"                       with all remaining rows of some uncovered point\n"
"                       (sound; iterated to a fixpoint)\n"
"  --probe-len K        --probe only looks at points with <= K rows left\n"
"  --order K            column order for MRV ties: 0=1..n (default),\n"
"                       1=ends inward, 2=middle outward, 3=n..1\n"
"  --mod-branch         dlx engine only: also branch on modulus columns\n"
"                       (k rows -> k+1 branches; experimental, slower)\n"
"  --time-limit S       give up after S seconds (status UNKNOWN)\n"
"  --part k/K           explore only part k (0-based) of K: the nodes at tree\n"
"                       level --split-depth are dealt round-robin (deterministic)\n"
"  --split-depth D      split level for --part (default 4)\n"
"  --all-certs          print every cover found as a CERT line\n"
"  --depth-stats        print nodes per tree level\n"
"  --progress S         progress line on stderr every S seconds\n"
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
        else if (!strcmp(a, "--probe")) opt_probe = (int)parse_long(NEXT());
        else if (!strcmp(a, "--engine")) {
            const char *e = NEXT();
            if (!strcmp(e, "dlx")) opt_engine = 0; else if (!strcmp(e, "bits")) opt_engine = 1;
            else if (!strcmp(e, "inc")) opt_engine = 2;
            else die("bad --engine (dlx|bits|inc)");
        }
        else if (!strcmp(a, "--probe-len")) opt_probe_len = (int)parse_long(NEXT());
        else if (!strcmp(a, "--sym-point")) sym_p = (int)parse_long(NEXT());
        else if (!strcmp(a, "--time-limit")) time_limit = strtod(NEXT(), NULL);
        else if (!strcmp(a, "--part")) {
            const char *s = NEXT();
            if (sscanf(s, "%d/%d", &part_k, &part_K) != 2 || part_K < 1 || part_k < 0 || part_k >= part_K)
                die("bad --part (want k/K with 0 <= k < K)");
        }
        else if (!strcmp(a, "--split-depth")) split_depth = (int)parse_long(NEXT());
        else if (!strcmp(a, "--all-certs")) opt_all_certs = 1;
        else if (!strcmp(a, "--depth-stats")) depth_stats = 1;
        else if (!strcmp(a, "--progress")) opt_progress = strtod(NEXT(), NULL);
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
    if (opt_engine == 0 && opt_probe > 0) build_conflicts();
    if (opt_engine != 0 && opt_modbranch) die("--mod-branch is only implemented for --engine dlx");
    if (opt_engine == 1) bs_build();
    if (opt_engine == 2) inc_build();
    if (opt_sym && n < 2 && sym_p == 0) opt_sym = 0;   /* n = 1: no mirror pair */
    if (opt_sym) {
        if (sym_p == 0) {
            /* default: the column MRV picks at the root (fewest rows,
               first in list order), unless it is its own mirror image  */
            int best = 1 << 30;
            for (int c = R[0]; c != 0; c = R[c])
                if (LEN[c] < best && 2 * c != n + 1) { best = LEN[c]; sym_p = c; }
            if (sym_p == 0) sym_p = 1;
        }
        if (sym_p < 1 || sym_p > n || 2 * sym_p == n + 1) die("bad --sym-point (need 1 <= p <= n, p != n+1-p)");
        sym_q = n + 1 - sym_p;
    }
    if (opt_engine == 1) bs_search(0, 0);
    else if (opt_engine == 2) inc_search(0, 0);
    else search(0, 0);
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
           "\"max_depth\": %d, \"sym_point\": %d, \"probe\": %d, \"probe_len\": %d, "
           "\"probe_removed\": %llu, \"probe_fail\": %llu, \"engine\": \"%s\", \"solver\": \"dlx.c\"}\n",
           opt_sym ? "true" : "false", opt_order, opt_modbranch ? "true" : "false",
           opt_first ? "true" : "false", part_k, part_K, split_depth,
           (unsigned long long)split_counter, time_limit, max_depth_seen,
           sym_p, opt_probe, opt_probe_len == (1 << 30) ? -1 : opt_probe_len,
           (unsigned long long)probe_removed, (unsigned long long)probe_fail,
           opt_engine == 2 ? "inc" : opt_engine == 1 ? "bits" : "dlx");
    if (first_cert_rows && !opt_all_certs) { fputs("CERT ", stdout); print_cert(stdout, first_cert_rows, first_cert_len); }
    if (depth_stats) {
        for (int d = 0; d <= max_depth_seen; d++)
            printf("DEPTH %d %llu\n", d, (unsigned long long)depth_nodes[d]);
    }
    return 0;
}
