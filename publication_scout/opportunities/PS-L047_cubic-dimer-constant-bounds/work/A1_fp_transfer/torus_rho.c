/*
 * torus_rho.c -- certified bounds on the spectral radius beta~(a,b) of the Friedland-Peled dimer transfer matrix
 * B~(a,b) (FP 2005, Section 6): rows/columns indexed by subsets S of the a x b torus cross-section T(a,b),
 *     B~[S,T] = [S cap T = empty] * #(perfect matchings of U = T(a,b) \ (S u T) in the torus graph T(a,b)),
 * where T(m) is the m-cycle (for m = 2 a 2-cycle = two parallel edges, as in tr B~^2 counting; m = 1 not allowed).
 *
 * Matrix-free product:  (B~ x)_S = sum over matchings D of T(a,b) with V(D) cap S = empty of x_{V \ S \ V(D)}
 *     = [ prod_{edges e} (I + E_e) ] x'   with x'_W = x_{V \ W},  (E_e v)_S = [e cap S = empty] v_{S u e}.
 * Each factor is applied in place (entries with e cap S = empty are updated from entries containing e).
 *
 * Certification: x is any nonnegative double vector.  y = B~x is recomputed in FE_DOWNWARD and FE_UPWARD rounding;
 * all operations are additions of nonnegative numbers, so y_down <= B~x <= y_up entrywise.  Then
 *     lower:  B~x >= c x with c = min_{x_S>0} y_down_S / x_S (division rounded down)  =>  rho >= c   (subinvariance)
 *     upper:  rho(block) <= max_S y_up_S / x_S over a block with x > 0 on it (Collatz-Wielandt; division rounded up).
 * Invariant classes (a,b even: |black(S)-white(S)|; else parity of |S| or one class) are power-iterated together
 * with per-class normalisation and a positive shift; rho(B~) = max over classes, so LO = max class lower, HI = max class upper.
 *
 * Usage: torus_rho a b [iters] [tol]     Output: one line per block with hex-exact bounds.
 */
#include <fenv.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#pragma STDC FENV_ACCESS ON

static int n, nedges;
static int eu[256], ev[256];

static void apply_B(const double *x, double *y, int mode) {
    uint64_t N = 1ULL << n, mask = N - 1;
#pragma omp parallel
    {
        fesetround(mode);
#pragma omp for schedule(static)
        for (uint64_t S = 0; S < N; S++) y[S] = x[(~S) & mask];
        for (int k = 0; k < nedges; k++) {
            uint64_t bu = 1ULL << eu[k], bv = 1ULL << ev[k], b = bu | bv;
#pragma omp for schedule(static)
            for (uint64_t S = 0; S < N; S++)
                if (!(S & b)) y[S] += y[S | b];
        }
        fesetround(FE_TONEAREST);
    }
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: torus_rho a b [iters] [tol]\n"); return 1; }
    int a = atoi(argv[1]), b = atoi(argv[2]);
    int iters = argc > 3 ? atoi(argv[3]) : 3000;
    double tol = argc > 4 ? atof(argv[4]) : 1e-11;
    if (a < 2 || b < 2) { fprintf(stderr, "need a,b >= 2\n"); return 1; }
    n = a * b;
    if (n > 30) { fprintf(stderr, "n too large\n"); return 1; }
    nedges = 0;
    for (int i = 0; i < a; i++)
        for (int j = 0; j < b; j++) {
            int s = i * b + j;
            eu[nedges] = s; ev[nedges] = ((i + 1) % a) * b + j; nedges++;   /* direction 1 (multi-edge if a = 2) */
            eu[nedges] = s; ev[nedges] = i * b + (j + 1) % b; nedges++;     /* direction 2 (multi-edge if b = 2) */
        }
    uint64_t N = 1ULL << n;
    double *x = malloc(N * sizeof(double)), *y = malloc(N * sizeof(double));
    if (!x || !y) { fprintf(stderr, "oom\n"); return 1; }
    /* invariant classes of B~: a,b even -> |#black(S) - #white(S)| (conserved up to sign since U is balanced);
       otherwise n even -> parity of |S|; n odd -> one class (bipartite). */
    int bip = (a % 2 == 0 && b % 2 == 0);
    uint64_t blackmask = 0;
    for (int i = 0; i < a; i++) for (int j = 0; j < b; j++) if ((i + j) % 2 == 0) blackmask |= 1ULL << (i * b + j);
    int ncls = bip ? n / 2 + 1 : (n % 2 == 0 ? 2 : 1);
#define CLS(S) (bip ? abs(__builtin_popcountll((S) & blackmask) - __builtin_popcountll((S) & ~blackmask)) \
                    : (ncls == 2 ? (int)(__builtin_popcountll(S) & 1) : 0))
    printf("# torus_rho a=%d b=%d n=%d edges=%d states=%llu classes=%d threads=%d\n", a, b, n, nedges,
           (unsigned long long)N, ncls, omp_get_max_threads());
    double lo[64], hi[64], sig[64], mxv[64];
    for (int c = 0; c < ncls; c++) sig[c] = 0;
    for (uint64_t S = 0; S < N; S++) x[S] = 1.0;
    int it;
    for (it = 1; it <= iters; it++) {
        apply_B(x, y, FE_TONEAREST);
        for (int c = 0; c < ncls; c++) { lo[c] = INFINITY; hi[c] = 0; mxv[c] = 0; }
        for (uint64_t S = 0; S < N; S++) {
            int c = CLS(S); double r = y[S] / x[S];
            if (r < lo[c]) lo[c] = r; if (r > hi[c]) hi[c] = r;
        }
        int odd_or_bip = 1;  /* always shift: harmless for primitive blocks, needed for bipartite ones */
        for (int c = 0; c < ncls; c++) sig[c] = odd_or_bip ? 0.5 * lo[c] : 0.0;
        for (uint64_t S = 0; S < N; S++) { int c = CLS(S); y[S] += sig[c] * x[S]; if (y[S] > mxv[c]) mxv[c] = y[S]; }
        for (uint64_t S = 0; S < N; S++) { int c = CLS(S); x[S] = y[S] / mxv[c]; if (x[S] < 1e-280) x[S] = 1e-280; }
        double worst = 0;
        int cbest = 0;
        for (int c = 0; c < ncls; c++) if (lo[c] > lo[cbest]) cbest = c;
        worst = (hi[cbest] - lo[cbest]) / hi[cbest];
        int allok = 1;   /* other classes only need hi[c] < lo[cbest] */
        for (int c = 0; c < ncls; c++) if (c != cbest && hi[c] >= lo[cbest]) allok = 0;
        if (it % 50 == 0) fprintf(stderr, "it %d best class %d lo %.15g hi %.15g allok %d\n", it, cbest, lo[cbest], hi[cbest], allok);
        if (worst < tol && allok && it > 20) break;
    }
    /* certified bounds with directed rounding, for the final x (x > 0 everywhere by construction) */
    double clo[64], chi[64];
    uint64_t cnt[64];
    for (int c = 0; c < ncls; c++) { clo[c] = INFINITY; chi[c] = 0; cnt[c] = 0; }
    apply_B(x, y, FE_DOWNWARD);
    fesetround(FE_DOWNWARD);
    for (uint64_t S = 0; S < N; S++) { int c = CLS(S); double r = y[S] / x[S]; if (r < clo[c]) clo[c] = r; cnt[c]++; }
    fesetround(FE_TONEAREST);
    apply_B(x, y, FE_UPWARD);
    fesetround(FE_UPWARD);
    for (uint64_t S = 0; S < N; S++) { int c = CLS(S); double r = y[S] / x[S]; if (r > chi[c]) chi[c] = r; }
    fesetround(FE_TONEAREST);
    double LO = 0, HI = 0; uint64_t tot = 0;
    for (int c = 0; c < ncls; c++) {
        tot += cnt[c];
        printf("class %d states %llu lower %a upper %a (%.12f %.12f)\n", c, (unsigned long long)cnt[c], clo[c], chi[c], clo[c], chi[c]);
        if (clo[c] > LO) LO = clo[c];
        if (chi[c] > HI) HI = chi[c];
    }
    printf("RESULT a=%d b=%d iters=%d checked_states=%llu rho_lower %a rho_upper %a  (%.13f %.13f)\n", a, b, it,
           (unsigned long long)tot, LO, HI, LO, HI);
    return 0;
}
