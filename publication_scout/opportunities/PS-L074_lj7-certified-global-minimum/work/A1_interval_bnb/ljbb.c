/* PS-L074 A1: depth-first interval branch-and-bound for LJ_N, eps-certificate.
 *
 * Units: V(r) = r^-12 - 2 r^-6 (min -1 at r = 1). W(s) = s^-6 - 2 s^-3 with s = r^2.
 *
 * Gauge (valid for every configuration, applied to a global minimiser X*):
 *   (1,2) = a closest pair; 3 = an atom closest to atom 1 among the rest; 4..N sorted by x ascending;
 *   atom 1 at origin, atom 2 on +x axis (x2 = a), atom 3 in {z = 0, y >= 0}, z4 >= 0 (reflection).
 * Domain: all coordinates in [-D, D] (D = KS diameter bound, diam < D for a minimiser), a = x2 in [0, D],
 *   y3 in [0, D], z4 in [0, D].
 * Feasibility cuts (box infeasible => it contains no gauge-fixed configuration):
 *   F1  dmax(i,j) < a_lo for some pair (i,j) != (1,2)            (r_ij >= r_12)
 *   F2  dmin(1,3) > dmax(1,k) for some k >= 4                    (r_13 <= r_1k)
 *   F3  xlo_k > xhi_{k+1} for some 4 <= k < N                    (x order)
 *   F4  dmin(i,j) > D for some pair                              (diameter)
 * Lower bound: m_ij = min W over s in [max(slo_ij, a_lo^2), shi_ij]  (pair (1,2): s = a^2 in [a_lo^2, a_hi^2])
 *   LB = max( sum m, max_i (L1 + sum_{j} m_ij), max_{i<j} (L2 + sum of m over pairs touching i or j) )
 *   with L1 <= V*_{N-1}, L2 <= V*_{N-2} certified inputs.
 * Prune a box if LB - margin >= T (T = target; claim: V*_N >= T).
 * Certificate: preorder byte stream: 255 = leaf pruned by bound, 254 = leaf infeasible, k = split dimension k
 *   (bisect at the exact midpoint). Children: lower half first.
 * The C code is NOT trusted for rigour (plain double, safety margin); verification/check_cert.py replays the tree in exact
 * rational / ball arithmetic and re-derives every leaf decision.
 *
 * usage: ljbb N D T L1 L2 maxnodes certfile [minwidth]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>

#define MAXN 10
#define MAXD (3 * MAXN)
static int N, ND;
static double D, T, L1, L2, MINW = 0.0;
static FILE *cert;
static long long nodes = 0, leaves_bound = 0, leaves_inf = 0, leaves_unres = 0, maxdepth = 0;

typedef struct { double lo[MAXD], hi[MAXD]; } Box;

static double Wf(double s) { double i3 = 1.0 / (s * s * s); return i3 * i3 - 2.0 * i3; }

/* coordinate interval of atom a (0-based), axis c */
static inline void coord(const Box *b, int a, int c, double *lo, double *hi) {
    if (a == 0) { *lo = *hi = 0; return; }
    if (a == 1) { if (c == 0) { *lo = b->lo[0]; *hi = b->hi[0]; } else { *lo = *hi = 0; } return; }
    if (a == 2) { if (c == 2) { *lo = *hi = 0; } else { *lo = b->lo[1 + c]; *hi = b->hi[1 + c]; } return; }
    int v = 3 + 3 * (a - 3) + c; *lo = b->lo[v]; *hi = b->hi[v];
}

static void sqdist(const Box *b, int i, int j, double *slo, double *shi) {
    double lo = 0, hi = 0;
    for (int c = 0; c < 3; c++) {
        double al, ah, bl, bh; coord(b, i, c, &al, &ah); coord(b, j, c, &bl, &bh);
        double gap = 0; if (al > bh) gap = al - bh; else if (bl > ah) gap = bl - ah;
        double m = fmax(fabs(ah - bl), fabs(bh - al));
        lo += gap * gap; hi += m * m;
    }
    *slo = lo; *shi = hi;
}

/* returns 2 = infeasible, 1 = pruned by bound, 0 = undecided */
static int evaluate(const Box *b) {
    static double slo[MAXN][MAXN], shi[MAXN][MAXN], m[MAXN][MAXN];
    for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) {
        if (i == 0 && j == 1) { slo[0][1] = b->lo[0] * b->lo[0]; shi[0][1] = b->hi[0] * b->hi[0]; }
        else sqdist(b, i, j, &slo[i][j], &shi[i][j]);
    }
    double alo = b->lo[0], alo2 = alo * alo, D2 = D * D;
    for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) {
        if (!(i == 0 && j == 1) && shi[i][j] < alo2) return 2;      /* F1 */
        if (slo[i][j] > D2) return 2;                                /* F4 */
    }
    for (int k = 3; k < N; k++) if (slo[0][2] > shi[0][k]) return 2; /* F2 */
    for (int k = 3; k + 1 < N; k++) { double l1, h1, l2, h2; coord(b, k, 0, &l1, &h1); coord(b, k + 1, 0, &l2, &h2); if (l1 > h2) return 2; } /* F3 */
    double tot = 0;
    for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) {
        double lo = slo[i][j] > alo2 ? slo[i][j] : alo2, hi = shi[i][j];
        if (i == 0 && j == 1) lo = slo[0][1];
        double v;
        if (lo <= 1.0 && hi >= 1.0) v = -1.0; else if (hi < 1.0) v = Wf(hi); else v = Wf(lo);
        m[i][j] = m[j][i] = v; tot += v;
    }
    double margin = 1e-9;
    double best = tot;
    double rowsum[MAXN];
    for (int i = 0; i < N; i++) { double s = 0; for (int j = 0; j < N; j++) if (j != i) s += m[i][j]; rowsum[i] = s; }
    for (int i = 0; i < N; i++) { double v = L1 + rowsum[i]; if (v > best) best = v; }
    for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) { double v = L2 + rowsum[i] + rowsum[j] - m[i][j]; if (v > best) best = v; }
    if (best - margin >= T) return 1;
    return 0;
}

static void putbyte(int c) { if (cert) fputc(c, cert); }

static long long maxnodes;
static int aborted = 0;

static void bnb(Box *b, int depth) {
    nodes++;
    if (depth > maxdepth) maxdepth = depth;
    if (nodes > maxnodes) { aborted = 1; return; }
    int r = evaluate(b);
    if (r == 2) { leaves_inf++; putbyte(254); return; }
    if (r == 1) { leaves_bound++; putbyte(255); return; }
    int k = 0; double w = -1;
    for (int d = 0; d < ND; d++) { double ww = b->hi[d] - b->lo[d]; if (ww > w) { w = ww; k = d; } }
    if (w < MINW) { leaves_unres++; putbyte(253); return; }
    putbyte(k);
    double mid = 0.5 * (b->lo[k] + b->hi[k]);
    double save = b->hi[k];
    b->hi[k] = mid; bnb(b, depth + 1); if (aborted) return;
    b->hi[k] = save; save = b->lo[k]; b->lo[k] = mid; bnb(b, depth + 1); b->lo[k] = save;
}

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "usage: ljbb N D T L1 L2 maxnodes certfile [minwidth]\n"); return 1; }
    N = atoi(argv[1]); D = atof(argv[2]); T = atof(argv[3]); L1 = atof(argv[4]); L2 = atof(argv[5]);
    maxnodes = atoll(argv[6]); cert = strcmp(argv[7], "-") ? fopen(argv[7], "wb") : NULL;
    if (argc > 8) MINW = atof(argv[8]);
    ND = 3 * N - 6;
    Box b;
    for (int d = 0; d < ND; d++) { b.lo[d] = -D; b.hi[d] = D; }
    b.lo[0] = 0; b.lo[2] = 0; if (N >= 4) b.lo[5] = 0;   /* a >= 0, y3 >= 0, z4 >= 0 */
    clock_t t0 = clock();
    bnb(&b, 0);
    double sec = (double)(clock() - t0) / CLOCKS_PER_SEC;
    if (cert) fclose(cert);
    printf("N=%d D=%g T=%.9f L1=%.9f L2=%.9f nodes=%lld leaves_bound=%lld leaves_infeasible=%lld unresolved=%lld maxdepth=%lld aborted=%d cpu_s=%.2f\n",
           N, D, T, L1, L2, nodes, leaves_bound, leaves_inf, leaves_unres, maxdepth, aborted, sec);
    return aborted ? 3 : (leaves_unres ? 4 : 0);
}
