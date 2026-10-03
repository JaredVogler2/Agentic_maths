/*
 * A3 independent search for K-stage single-arm futility designs (class C).
 * Written blind to work/A1_exact_bnb (only the problem statement was read).
 *
 * Design: cumulative N_1<...<N_K, cumulative R_1<=...<=R_K with 0<=R_1<=n_1,
 * 0<=R_k-R_{k-1}<=n_k. Stop after stage k if X_k<=R_k. Reject H0 iff never stopped.
 *
 * This program is a CANDIDATE GENERATOR in double precision with explicit
 * slack; it never declares optimality itself. It prints every design that is
 * "weakly feasible" (alpha<=a+EPSW, power>=1-b-EPSW) and whose float EN is
 * <= (best robustly-feasible float EN) + DELTA. The Python driver decides
 * exactly (integer path counts / Fractions).
 *
 * Bounds used (derivation in README.md):
 *  (L1) power bound by the Neyman-Pearson lemma on the running set, extended to
 *       Ntop observations (LR monotone in total successes).
 *  (L2) q_min: every later continuation set C_j (j>=current stage) has
 *       P1(C_j)>=1-b, hence P0(C_j) >= q_min := min{P0(A): A subset of running
 *       set, P1(A)>=1-b} (fractional NP, extension to Ntop). Future EN >=
 *       Q0*n_next + q_min*(N_K - N_next).
 *  (L3) N_req: smallest Ntot with NP power bound >= 1-b (power bound is
 *       non-decreasing in Ntot), so N_K >= N_req.
 *
 * usage: a3search K p0 p1 alpha beta mode Ntop UBseed timelimit_s
 *   mode = opt : all designs with N_K <= Ntop
 *   mode = mm  : all designs with N_K == Ntop
 *   UBseed     : float EN of an exactly feasible class-C design, or "inf"
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>

#define MAXN 220
#define MAXK 7

static int K, MODE_MM, Ntop;
static double P0, P1, A, B, TGT;
static double T0[MAXN + 2][MAXN + 3], T1[MAXN + 2][MAXN + 3]; /* tails P(Bin(M,p)>=t) */
static double M0[MAXN + 2][MAXN + 2], M1[MAXN + 2][MAXN + 2]; /* pmf */
static double c0[MAXK + 1][MAXN + 3], c1[MAXK + 1][MAXN + 3];
static double S0[MAXK + 1][MAXN + 4], S1[MAXK + 1][MAXN + 4];

static const double EPS = 1e-9, EPSW = 1e-9, EPSR = 1e-9, DELTA = 1e-9;
static double best = INFINITY; /* best robustly feasible float EN */
static long long nodes = 0, leaves = 0;
static clock_t t_start; static double tlimit; static int timed_out = 0;

static int curN[MAXK + 1], curR[MAXK + 1];

typedef struct { int N[MAXK + 1], R[MAXK + 1]; double en, al, pw; } Cand;
static Cand *cands = NULL; static long ncand = 0, capc = 0;

static inline double UB(void) { return best + DELTA; }

static inline double tailp(double T[][MAXN + 3], int M, int t) {
    if (t <= 0) return 1.0;
    if (t > M) return 0.0;
    return T[M][t];
}
static inline double pmfp(double Mt[][MAXN + 2], int M, int j) {
    if (j < 0 || j > M) return 0.0;
    return Mt[M][j];
}

static void tables(void) {
    for (int p = 0; p < 2; p++) {
        double pr = p ? P1 : P0;
        double (*Mt)[MAXN + 2] = p ? M1 : M0;
        double (*T)[MAXN + 3] = p ? T1 : T0;
        for (int M = 0; M <= MAXN; M++) {
            /* pmf via log-gamma would lose accuracy; use recursion row by row */
            if (M == 0) { Mt[0][0] = 1.0; }
            else {
                for (int j = 0; j <= M; j++) {
                    double v = 0;
                    if (j <= M - 1) v += Mt[M - 1][j] * (1 - pr);
                    if (j >= 1) v += Mt[M - 1][j - 1] * pr;
                    Mt[M][j] = v;
                }
            }
            double s = 0;
            T[M][M + 1] = 0;
            for (int t = M; t >= 0; t--) { s += Mt[M][t]; T[M][t] = s; }
        }
    }
}

/* G_p(s) = P_p(running & S_Ntot >= s), running mass f on [lo,hi] at Nd */
static inline double Gp(const double *f, int lo, int hi, int M, int s, double T[][MAXN + 3]) {
    double g = 0;
    for (int x = lo; x <= hi; x++) g += f[x] * tailp(T, M, s - x);
    return g;
}
static inline double gp(const double *f, int lo, int hi, int M, int s, double Mt[][MAXN + 2]) {
    double g = 0;
    for (int x = lo; x <= hi; x++) g += f[x] * pmfp(Mt, M, s - x);
    return g;
}

/* NP fractional upper bound on power at total Ntot */
static double powerbound(const double *f0, const double *f1, int lo, int hi, int Nd, int Ntot) {
    int M = Ntot - Nd;
    if (lo > hi) return 0.0;
    /* smallest s in [lo, hi+M+1] with G0(s) <= A */
    int L = lo, H = hi + M + 1;
    if (Gp(f0, lo, hi, M, lo, T0) <= A) return Gp(f1, lo, hi, M, lo, T1);
    while (H - L > 1) { /* invariant: G0(L) > A, G0(H) <= A */
        int mid = (L + H) / 2;
        if (Gp(f0, lo, hi, M, mid, T0) <= A) H = mid; else L = mid;
    }
    int s = H;
    double G0s = Gp(f0, lo, hi, M, s, T0), G1s = Gp(f1, lo, hi, M, s, T1);
    double g0 = gp(f0, lo, hi, M, s - 1, M0), g1 = gp(f1, lo, hi, M, s - 1, M1);
    double extra = (g0 > 0) ? (A - G0s) * g1 / g0 : 0.0;
    if (extra > g1) extra = g1;
    if (extra < 0) extra = 0;
    return G1s + extra;
}

/* min P0(A) over (fractional) subsets of running set with P1(A) >= TGT */
static double qmin(const double *f0, const double *f1, int lo, int hi, int Nd, int Ntot) {
    int M = Ntot - Nd;
    if (lo > hi) return 0.0;
    if (Gp(f1, lo, hi, M, lo, T1) < TGT) return 0.0; /* infeasible-ish: trivial bound */
    int L = lo, H = hi + M + 1; /* G1(L) >= TGT, G1(H)=0 < TGT */
    while (H - L > 1) {
        int mid = (L + H) / 2;
        if (Gp(f1, lo, hi, M, mid, T1) >= TGT) L = mid; else H = mid;
    }
    int s = L; /* largest s with G1(s) >= TGT */
    double G0n = Gp(f0, lo, hi, M, s + 1, T0), G1n = Gp(f1, lo, hi, M, s + 1, T1);
    double g0 = gp(f0, lo, hi, M, s, M0), g1 = gp(f1, lo, hi, M, s, M1);
    double frac = (g1 > 0) ? (TGT - G1n) / g1 : 0.0;
    if (frac < 0) frac = 0;
    if (frac > 1) frac = 1;
    double q = G0n + frac * g0;
    return q * (1 - 1e-12) - 1e-15;
}

static void record(int Nf, int Rf, double en, double al, double pw) {
    if (ncand == capc) { capc = capc ? 2 * capc : 1024; cands = realloc(cands, capc * sizeof(Cand)); }
    Cand *c = &cands[ncand++];
    for (int k = 1; k < K; k++) { c->N[k] = curN[k]; c->R[k] = curR[k]; }
    c->N[K] = Nf; c->R[K] = Rf; c->en = en; c->al = al; c->pw = pw;
}

static void check_time(void) {
    if ((nodes & 0xFFFF) == 0) {
        double el = (double)(clock() - t_start) / CLOCKS_PER_SEC;
        if (el > tlimit) timed_out = 1;
    }
}

/* final stage from state at depth d=K-1 */
static void final_stage(int d, int Nd, int Rd, int lo, int hi, double en, double Q0, int Nreq) {
    double *f0 = c0[d + 1], *f1 = c1[d + 1];
    int nmin = 1, nmax = Ntop - Nd;
    if (MODE_MM) nmin = nmax;
    if (Nreq - Nd > nmin) nmin = Nreq - Nd; /* (L3): N_K >= N_req */
    if (nmax < 1) return;
    /* initialise convolution buffer with current running mass */
    for (int x = 0; x <= Ntop + 1; x++) { f0[x] = 0; f1[x] = 0; }
    for (int x = lo; x <= hi; x++) { f0[x] = c0[d][x]; f1[x] = c1[d][x]; }
    int top = hi;
    for (int n = 1; n <= nmax; n++) {
        top++;
        for (int x = top; x >= lo; x--) {
            double a0 = f0[x] * (1 - P0) + (x - 1 >= lo ? f0[x - 1] * P0 : 0);
            double a1 = f1[x] * (1 - P1) + (x - 1 >= lo ? f1[x - 1] * P1 : 0);
            f0[x] = a0; f1[x] = a1;
        }
        double enn = en + n * Q0;
        if (enn > UB()) break;
        if (n < nmin) continue;
        leaves++;
        /* suffix sums */
        double *s0 = S0[d + 1], *s1 = S1[d + 1];
        s0[top + 1] = 0; s1[top + 1] = 0;
        for (int x = top; x >= lo; x--) { s0[x] = s0[x + 1] + f0[x]; s1[x] = s1[x + 1] + f1[x]; }
        int Rmax = Rd + n;
        int R = Rd;
        while (R <= Rmax && s0[R + 1] > A + EPSW) R++;
        if (R > Rmax) continue; /* cannot happen: s0[Nd+n+1]=0 */
        for (; R <= Rmax; R++) {
            double al = s0[R + 1], pw = s1[R + 1];
            if (pw < TGT - EPSW) break;
            if (al <= A - EPSR && pw >= TGT + EPSR) { if (enn < best) best = enn; }
            if (enn <= UB()) record(Nd + n, R, enn, al, pw);
        }
    }
}

static void search(int d, int Nd, int Rd, int lo, int hi, double en, double Q0, double Q1, double q, int Nreq) {
    nodes++;
    check_time();
    if (timed_out) return;
    if (d == K - 1) { final_stage(d, Nd, Rd, lo, hi, en, Q0, Nreq); return; }
    int dn = d + 1; /* choose stage dn (< K) */
    double *f0 = c0[dn], *f1 = c1[dn];
    for (int x = 0; x <= Ntop + 1; x++) { f0[x] = 0; f1[x] = 0; }
    for (int x = lo; x <= hi; x++) { f0[x] = c0[d][x]; f1[x] = c1[d][x]; }
    int top = hi;
    int nmax = Ntop - Nd - (K - dn); /* leave >=1 patient for each later stage */
    for (int n = 1; n <= nmax; n++) {
        top++;
        for (int x = top; x >= lo; x--) {
            double a0 = f0[x] * (1 - P0) + (x - 1 >= lo ? f0[x - 1] * P0 : 0);
            double a1 = f1[x] * (1 - P1) + (x - 1 >= lo ? f1[x - 1] * P1 : 0);
            f0[x] = a0; f1[x] = a1;
        }
        int Nn = Nd + n;
        int rest = K - dn; /* number of stages after dn, each >= 1 patient */
        int needN = Nreq > Nn + rest ? Nreq : Nn + rest;
        double LBn = en + n * Q0 + q * (needN - Nn);
        if (LBn > UB()) break; /* non-decreasing in n since Q0 >= q */
        double enn = en + n * Q0;
        double *s0 = S0[dn], *s1 = S1[dn];
        s0[top + 1] = 0; s1[top + 1] = 0;
        for (int x = top; x >= lo; x--) { s0[x] = s0[x + 1] + f0[x]; s1[x] = s1[x + 1] + f1[x]; }
        for (int R = Rd; R <= Rd + n && R < Nn; R++) {
            double Q0n = s0[R + 1], Q1n = s1[R + 1];
            if (Q1n < TGT - EPS) break;
            int clo = R + 1, chi = top;
            double pb = powerbound(f0, f1, clo, chi, Nn, Ntop);
            if (pb < TGT - EPS) break; /* non-increasing in R */
            double qn = qmin(f0, f1, clo, chi, Nn, Ntop);
            double LB0 = enn + Q0n + qn * (rest - 1);
            if (LB0 > UB()) continue;
            int Nr;
            if (MODE_MM) Nr = Ntop;
            else {
                int L = Nn + rest - 1, H = Ntop; /* pb(H) >= TGT-EPS; find min N with pb>=TGT-EPS */
                while (H - L > 1) {
                    int mid = (L + H) / 2;
                    if (powerbound(f0, f1, clo, chi, Nn, mid) >= TGT - EPS) H = mid; else L = mid;
                }
                Nr = H;
            }
            double LB = enn + Q0n + qn * (Nr - Nn - 1);
            if (LB > UB()) continue;
            curN[dn] = Nn; curR[dn] = R;
            search(dn, Nn, R, clo, chi, enn, Q0n, Q1n, qn, Nr);
            if (timed_out) return;
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 10) { fprintf(stderr, "usage\n"); return 2; }
    K = atoi(argv[1]); P0 = atof(argv[2]); P1 = atof(argv[3]); A = atof(argv[4]); B = atof(argv[5]);
    MODE_MM = strcmp(argv[6], "mm") == 0; Ntop = atoi(argv[7]);
    if (strcmp(argv[8], "inf") != 0) best = atof(argv[8]);
    tlimit = atof(argv[9]);
    TGT = 1 - B;
    if (Ntop > MAXN - 2 || K > MAXK || K < 2) { fprintf(stderr, "limits\n"); return 2; }
    tables();
    t_start = clock();
    c0[0][0] = 1; c1[0][0] = 1;
    double pb = powerbound(c0[0], c1[0], 0, 0, 0, Ntop);
    if (pb >= TGT - EPS) {
        double q = qmin(c0[0], c1[0], 0, 0, 0, Ntop);
        int Nr;
        if (MODE_MM) Nr = Ntop;
        else {
            int L = K - 1, H = Ntop;
            while (H - L > 1) { int mid = (L + H) / 2; if (powerbound(c0[0], c1[0], 0, 0, 0, mid) >= TGT - EPS) H = mid; else L = mid; }
            Nr = H;
        }
        printf("ROOT pb=%.12f qmin=%.12f Nreq=%d\n", pb, q, Nr);
        search(0, 0, 0, 0, 0, 0.0, 1.0, 1.0, q, Nr);
    } else printf("ROOT pb=%.12f infeasible\n", pb);
    double el = (double)(clock() - t_start) / CLOCKS_PER_SEC;
    long kept = 0;
    for (long i = 0; i < ncand; i++) {
        Cand *c = &cands[i];
        if (c->en > UB()) continue;
        kept++;
        printf("CAND %.15f ", c->en);
        for (int k = 1; k <= K; k++) printf("%d/%d%s", c->R[k], c->N[k], k < K ? "," : "");
        printf(" %.12f %.12f\n", c->al, c->pw);
    }
    printf("END status=%s best=%.15f kept=%ld recorded=%ld nodes=%lld leaves=%lld secs=%.2f\n",
           timed_out ? "TIMEOUT" : "complete", best, kept, ncand, nodes, leaves, el);
    return 0;
}
