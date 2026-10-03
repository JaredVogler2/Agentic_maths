/* kstage_p4.c -- audit variant of kstage.c (2026-10-03): identical except that the
 * final-boundary rule P4 also records r_K+1 when alpha(r_K) is within the float
 * tolerance band, and the count of such events is printed as near=.
 *
 * kstage.c -- exhaustive branch-and-bound search for K-stage single-arm
 * phase II designs with futility stopping only (Simon / Chen class).
 *
 * Design: cumulative sizes N_1 < N_2 < ... < N_K, boundaries
 *   0 <= r_1 <= r_2 <= ... <= r_K  (r_k = r_{k-1} is a vacuous look; flagged later),
 * stop for futility after stage k if cumulative responses X_k <= r_k.
 * H0 rejected ("drug promising") iff X_k > r_k for all k.
 * Constraints: P_{p0}(reject) <= alpha, P_{p1}(reject) >= 1-beta.
 * Objective: EN(p0) = N_1 + sum_{k>=2} (N_k - N_{k-1}) P_{p0}(X_j > r_j, j<k).
 *
 * Floating point (double) is used ONLY to produce a candidate superset:
 * feasibility is tested with tolerance TOL (alpha <= a+TOL, power >= 1-b-TOL)
 * and all pruning uses the top-M list bound + EPS, so no design that is
 * exactly feasible with exact EN below the M-th float EN - EPS can be pruned.
 * Every reported candidate is re-checked in exact rational arithmetic by
 * verify (Python Fractions), which also decides ties.
 *
 * Pruning rules (all valid lower/upper bounds, see deep_dive.md section 3):
 *  (P1) power <= P_{p1}(still running after stage k) = cont1_k; cont1_k is
 *       non-increasing in r_k and in later r's, so if cont1_k < 1-b-TOL, all
 *       larger r_k are infeasible too -> break.
 *  (P2) EN >= en_k + cont0_k'  where en_k is the EN contribution of stages
 *       1..k and cont0_k' = P_{p0}(still running after the stage-k boundary):
 *       the next stage has >= 1 patient and is reached w.p. exactly cont0_k';
 *       later stages contribute >= 0.  en_k alone is non-decreasing in the
 *       stage-k size, so if en_k > bound we break the stage-size loop.
 *  (P3) final stage: EN = en_{K-1} + m*cont0_{K-1} increases in m -> break.
 *  (P4) for the final boundary, alpha(r) is non-increasing in r and power(r)
 *       too; the only candidate r_K worth recording is the smallest r with
 *       alpha(r) <= a+TOL (any larger r has the same EN and smaller power).
 *
 * usage: kstage K p0 p1 alpha beta Nmin Nmax M [fixedN]
 *   searches N_K in [Nmin, Nmax] (or N_K == fixedN if given), keeps top-M
 *   designs by float EN; prints them plus node counts.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#define MAXN 400
#define MAXK 6
#define TOL 1e-9
#define EPS 1e-9

static int K, Nmin, Nmax, M, fixedN = -1, INCCAP = 0, M1 = 1;
static double p0, p1, A, B;
static long long nodes = 0, leaves = 0, nnear = 0;

typedef struct { double en, al, pw; int N[MAXK], r[MAXK]; } Design;
static Design *top; static int ntop = 0;
static int curN[MAXK], curR[MAXK];


/* (P5) Neyman-Pearson bound.  Given the running sub-distributions f0,f1 over
 * the cumulative count after Nd patients and m further patients, any
 * continuation rejects H0 on a subset of the running paths.  On the running
 * set the likelihood ratio of a full response path is monotone in the final
 * total X_{Nd+m} (binomial likelihoods), so the most powerful randomised test
 * of size <= alpha+TOL among ALL tests supported on the running paths rejects
 * for large X_{Nd+m}.  Its power bounds the power of every continuation with
 * N_K <= Nd+m (a test using fewer patients is also a test on more patients).
 */
static double lbin0[MAXN + 1][MAXN + 1], lbin1[MAXN + 1][MAXN + 1];
static void init_bin(void) {
    for (int m = 0; m <= MAXN; m++) for (int y = 0; y <= m; y++) {
        double lc = lgamma(m + 1.0) - lgamma(y + 1.0) - lgamma(m - y + 1.0);
        lbin0[m][y] = exp(lc + y * log(p0) + (m - y) * log1p(-p0));
        lbin1[m][y] = exp(lc + y * log(p1) + (m - y) * log1p(-p1));
    }
}
static double npbound(const double *f0, const double *f1, int lo, int Nd, int m) {
    static double g0[MAXN + 2], g1[MAXN + 2];
    int N = Nd + m;
    for (int x = 0; x <= N; x++) { g0[x] = 0; g1[x] = 0; }
    for (int x = lo; x <= Nd; x++) {
        if (f0[x] == 0 && f1[x] == 0) continue;
        for (int y = 0; y <= m; y++) { g0[x + y] += f0[x] * lbin0[m][y]; g1[x + y] += f1[x] * lbin1[m][y]; }
    }
    double al = 0, pw = 0;
    for (int x = N; x >= 0; x--) {
        if (al + g0[x] <= A + TOL) { al += g0[x]; pw += g1[x]; }
        else { if (g0[x] > 0) pw += g1[x] * (A + TOL - al) / g0[x]; break; }
    }
    return pw * (1 + 1e-12) + 1e-12;   /* slack for rounding: keep the bound an over-estimate */
}

static double UB = 1e300;   /* optional externally supplied upper bound on the optimal EN (e.g. EN of a known feasible design) */
static double bound(void) { return ntop < M ? UB : top[M-1].en + EPS; }

static void record(double en, double al, double pw) {
    if (ntop == M && en > top[M-1].en) return;
    int i = (ntop < M) ? ntop++ : M - 1;
    while (i > 0 && top[i-1].en > en) { top[i] = top[i-1]; i--; }
    top[i].en = en; top[i].al = al; top[i].pw = pw;
    memcpy(top[i].N, curN, sizeof curN); memcpy(top[i].r, curR, sizeof curR);
}

/* f0,f1: sub-probability vectors over cumulative responses 0..Nd for paths
 * still running after d stages; en: EN contribution so far; prevr: r_d (or -1) */
static void rec(int d, int Nd, const double *f0, const double *f1, double en, int prevr) {
    nodes++;
    double c0 = 0, c1 = 0;
    for (int x = 0; x <= Nd; x++) { c0 += f0[x]; c1 += f1[x]; }
    if (c1 < 1 - B - TOL) return;
    double g0[MAXN + 2], g1[MAXN + 2];
    memcpy(g0, f0, sizeof(double) * (Nd + 1)); memcpy(g1, f1, sizeof(double) * (Nd + 1));
    int Nhi = (fixedN > 0) ? fixedN : Nmax;
    if (d == K - 1) {                       /* final stage */
        for (int m = 1; Nd + m <= Nhi; m++) {
            int N = Nd + m;
            g0[N] = 0; g1[N] = 0;            /* convolve with Bin(1,p) */
            for (int x = N; x >= 1; x--) { g0[x] = g0[x] * (1 - p0) + g0[x-1] * p0; g1[x] = g1[x] * (1 - p1) + g1[x-1] * p1; }
            g0[0] *= (1 - p0); g1[0] *= (1 - p1);
            double enf = en + m * c0;
            if (enf > bound()) break;        /* (P3) */
            if (N < Nmin || (fixedN > 0 && N != fixedN)) continue;
            /* tails: alpha(r) = sum_{x>r} g0[x] */
            double t0 = 0, t1 = 0; int r;
            /* find smallest r >= prevr with alpha(r) <= A+TOL; scan downward */
            double tail0[MAXN + 2], tail1[MAXN + 2];
            tail0[N] = 0; tail1[N] = 0;
            for (int x = N; x >= 1; x--) { t0 += g0[x]; t1 += g1[x]; tail0[x-1] = t0; tail1[x-1] = t1; }
            /* tail0[r] = P(X > r) for r in 0..N-1 */
            int rr = -1;
            int rhi = N - 1; if (INCCAP && (prevr < 0 ? 0 : prevr) + m < rhi) rhi = (prevr < 0 ? 0 : prevr) + m;
            for (r = (prevr < 0 ? 0 : prevr); r <= rhi; r++) if (tail0[r] <= A + TOL) { rr = r; break; }
            leaves++;
            if (rr < 0) continue;
            if (tail1[rr] >= 1 - B - TOL) {
                curN[d] = N; curR[d] = rr;
                record(enf, tail0[rr], tail1[rr]);
            }
            /* P4 audit fix: if the float alpha of rr is within the tolerance band
             * (A - 1e-10, A + TOL], the exact alpha may exceed A; then rr+1 (same EN,
             * possibly exactly feasible) must also be recorded. */
            for (int q = rr; q + 1 <= rhi && tail0[q] > A - 1e-10; q++) {
                nnear++;
                if (tail1[q + 1] >= 1 - B - TOL) {
                    curN[d] = N; curR[d] = q + 1;
                    record(enf, tail0[q + 1], tail1[q + 1]);
                }
            }
        }
        return;
    }
    int remaining = K - 1 - d;              /* stages after this one */
    double h0[MAXN + 2], h1[MAXN + 2];
    for (int n = 1; Nd + n + remaining <= Nhi; n++) {
        int N = Nd + n;
        g0[N] = 0; g1[N] = 0;
        for (int x = N; x >= 1; x--) { g0[x] = g0[x] * (1 - p0) + g0[x-1] * p0; g1[x] = g1[x] * (1 - p1) + g1[x-1] * p1; }
        g0[0] *= (1 - p0); g1[0] *= (1 - p1);
        double enk = en + n * c0;
        if (enk > bound()) break;           /* (P2) en_k alone is a lower bound, monotone in n */
        if (d == 0 && n < M1) continue;     /* optional minimum first-stage size */
        /* boundary r: suffix sums */
        double s0[MAXN + 2], s1[MAXN + 2]; s0[N + 1] = 0; s1[N + 1] = 0;
        for (int x = N; x >= 0; x--) { s0[x] = s0[x+1] + g0[x]; s1[x] = s1[x+1] + g1[x]; }
        int rhi = N - 1; if (INCCAP && (prevr < 0 ? 0 : prevr) + n < rhi) rhi = (prevr < 0 ? 0 : prevr) + n;
        for (int r = (prevr < 0 ? 0 : prevr); r <= rhi; r++) {
            double cc1 = s1[r + 1], cc0 = s0[r + 1];
            if (cc1 < 1 - B - TOL) break;   /* (P1) */
            if (enk + cc0 > bound()) continue; /* (P2) */
            if (npbound(g0, g1, r + 1, N, Nhi - N) < 1 - B - TOL) break; /* (P5), non-increasing in r */
            for (int x = 0; x <= N; x++) { h0[x] = x > r ? g0[x] : 0; h1[x] = x > r ? g1[x] : 0; }
            curN[d] = N; curR[d] = r;
            rec(d + 1, N, h0, h1, enk, r);
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 9) { fprintf(stderr, "usage: kstage K p0 p1 alpha beta Nmin Nmax M [fixedN]\n"); return 1; }
    K = atoi(argv[1]); p0 = atof(argv[2]); p1 = atof(argv[3]); A = atof(argv[4]); B = atof(argv[5]);
    Nmin = atoi(argv[6]); Nmax = atoi(argv[7]); M = atoi(argv[8]);
    if (argc > 9) fixedN = atoi(argv[9]);
    if (getenv("KS_INCCAP")) INCCAP = atoi(getenv("KS_INCCAP"));
    if (getenv("KS_M1")) M1 = atoi(getenv("KS_M1"));
    if (getenv("KS_UB")) UB = atof(getenv("KS_UB")) + 1e-6;
    if (Nmax >= MAXN || K > MAXK) return 2;
    top = calloc(M, sizeof(Design));
    if (p0 <= 0 || p1 >= 1 || p0 >= p1) return 3;
    init_bin();
    double f0[MAXN + 2] = {1.0}, f1[MAXN + 2] = {1.0};
    rec(0, 0, f0, f1, 0.0, -1);
    printf("# K=%d p0=%g p1=%g alpha=%g beta=%g Nmin=%d Nmax=%d M=%d fixedN=%d INCCAP=%d M1=%d UB=%.9g nodes=%lld leaves=%lld ntop=%d near=%lld\n",
           K, p0, p1, A, B, Nmin, Nmax, M, fixedN, INCCAP, M1, UB, nodes, leaves, ntop, nnear);
    for (int i = 0; i < ntop; i++) {
        printf("%.12f %.12f %.12f", top[i].en, top[i].al, top[i].pw);
        for (int k = 0; k < K; k++) printf(" %d/%d", top[i].r[k], top[i].N[k]);
        printf("\n");
    }
    return 0;
}
