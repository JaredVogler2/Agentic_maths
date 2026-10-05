/* PS-L074 red team (2026-10-04): independent checker + search, written from SPEC.md only (no code reused).
 *
 * Design differences from verification/check_cert.py (fmpq + arb balls):
 *  - box endpoints are exact signed 64-bit integers at fixed scale 2^-56 (dyadic); squared-distance ranges are exact
 *    unsigned 128-bit integers at scale 2^-112; every gauge/diameter test is an exact integer comparison;
 *  - W(s) = s^-6 - 2 s^-3 is lower-bounded with IEEE directed rounding (fesetround) after an exact-direction
 *    conversion of the endpoint s to double (truncate / truncate+1ulp done by hand on the 128-bit integer);
 *  - the "pairs touching i or j" sum is accumulated directly (no subtraction of m_ij);
 *  - tree replay is an explicit array stack; any byte other than split/254/255 fails.
 * The search mode (for node-count experiments and for generating test certificates) is plain double + margin and is
 * NOT trusted; certificates it writes must pass `check`.
 *
 * usage:
 *   rt check  N D T L1 L2 certfile [tightfile K]       T,L1,L2 decimals (exact); writes K tightest bound leaves
 *   rt search N D T L1 L2 maxnodes certfile|- rule flags
 *      rule: 0 widest abs width (first max), 1 widest relative width, 2 smear, 3 loosest-pair atom
 *      flags bit0: F5 gauge (atom 1 = endpoint of closest pair nearer the rest: r13 <= r2k, k>=3)
 *            bit1: clip r_1k (and r_2k with F5) below by r_13 lower end
 *            bit2: interval gradient (monotonicity) test, all 3N partials of E must be able to vanish (leaf byte 253)
 *            bit3: virial test sum_{i<j} 2 s W'(s) must be able to vanish (leaf byte 253)
 *      (253 leaves are NOT accepted by `check`; bits 2-3 are for cost experiments only)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <fenv.h>
#include <stdint.h>
#include <time.h>
#pragma STDC FENV_ACCESS ON

typedef __int128 i128;
typedef unsigned __int128 u128;
#define SC 56
#define MAXN 9
#define MAXV (3*MAXN)
static int N, NV;
static long long Dint;

/* ---------- exact decimal parsing ---------- */
static void parse_dec(const char *s, long long *num, long long *den) {
  int neg = 0; if (*s == '-') { neg = 1; s++; } else if (*s == '+') s++;
  long long n = 0, d = 1; int frac = 0;
  for (; *s; s++) {
    if (*s == '.') { frac = 1; continue; }
    if (*s < '0' || *s > '9') { fprintf(stderr, "bad number\n"); exit(2); }
    n = n * 10 + (*s - '0'); if (frac) d *= 10;
    if (n > (1LL << 52) || d > (1LL << 52)) { fprintf(stderr, "number too long\n"); exit(2); }
  }
  *num = neg ? -n : n; *den = d;
}
static double q_up(long long n, long long d) { fesetround(FE_UPWARD); volatile double r = (double)n / (double)d; fesetround(FE_TONEAREST); return r; }
static double q_dn(long long n, long long d) { fesetround(FE_DOWNWARD); volatile double r = (double)n / (double)d; fesetround(FE_TONEAREST); return r; }

/* ---------- exact u128 (scale 2^-112) -> double, rounded down / up ---------- */
static int bitlen(u128 x) { int b = 0; while (x) { b++; x >>= 1; } return b; }
static void u_to_d(u128 S, double *lo, double *hi) {
  int b = bitlen(S);
  if (b <= 53) { *lo = *hi = ldexp((double)(uint64_t)S, -2 * SC); return; }
  int sh = b - 53; u128 q = S >> sh; u128 rem = S - (q << sh);
  *lo = ldexp((double)(uint64_t)q, sh - 2 * SC);
  *hi = rem ? ldexp((double)(uint64_t)(q + 1), sh - 2 * SC) : *lo;
}
/* rigorous lower bound of W(x) = x^-6 - 2 x^-3 at a double x > 0 */
static double Wlow(double x) {
  volatile double x3u, x3d, ulo, uhi, w;
  fesetround(FE_UPWARD); x3u = x * x; x3u = x3u * x;
  fesetround(FE_DOWNWARD); x3d = x * x; x3d = x3d * x;
  ulo = 1.0 / x3u;
  fesetround(FE_UPWARD); uhi = 1.0 / x3d;
  /* w(u) = u^2 - 2u = u (u - 2): increasing in u for u >= 1, decreasing for u <= 1; u in [ulo, uhi] */
  fesetround(FE_DOWNWARD);
  if (ulo >= 1.0) { w = ulo - 2.0; w = ulo * w; if (ulo - 2.0 < 0) { fesetround(FE_UPWARD); volatile double t = 2.0 - ulo; fesetround(FE_DOWNWARD); w = -(ulo * t); fesetround(FE_UPWARD); w = ulo * t; fesetround(FE_DOWNWARD); w = -w; } }
  else if (uhi <= 1.0) { fesetround(FE_UPWARD); volatile double t = 2.0 - uhi; t = uhi * t; fesetround(FE_DOWNWARD); w = -t; }
  else w = -1.0;
  return w; /* rounding mode left DOWNWARD on purpose; caller sums downward */
}

/* ---------- box geometry (exact) ---------- */
typedef struct { long long lo[MAXV], hi[MAXV]; } Box;
static inline void crd(const Box *b, int a, int c, long long *l, long long *h) {
  if (a == 0) { *l = *h = 0; return; }
  if (a == 1) { if (c == 0) { *l = b->lo[0]; *h = b->hi[0]; } else *l = *h = 0; return; }
  if (a == 2) { if (c == 2) *l = *h = 0; else { *l = b->lo[1 + c]; *h = b->hi[1 + c]; } return; }
  int v = 3 * (a - 2) + c; *l = b->lo[v]; *h = b->hi[v];
}
static void sqr_range(const Box *b, int i, int j, u128 *lo, u128 *hi) {
  u128 L = 0, H = 0;
  for (int c = 0; c < 3; c++) {
    long long al, ah, bl, bh; crd(b, i, c, &al, &ah); crd(b, j, c, &bl, &bh);
    i128 g = 0; if (al > bh) g = (i128)al - bh; else if (bl > ah) g = (i128)bl - ah;
    i128 m1 = (i128)ah - bl; if (m1 < 0) m1 = -m1; i128 m2 = (i128)bh - al; if (m2 < 0) m2 = -m2;
    i128 m = m1 > m2 ? m1 : m2;
    L += (u128)(g * g); H += (u128)(m * m);
  }
  *lo = L; *hi = H;
}

/* ---------- exact checker ---------- */
static u128 ONE;
typedef struct { double margin; long pos; Box b; } Tight;
static int check_leaf(const Box *b, int kind, double Tup, double L1d, double L2d, double *marg) {
  u128 slo[MAXN][MAXN], shi[MAXN][MAXN];
  for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) {
    if (i == 0 && j == 1) { slo[0][1] = (u128)((i128)b->lo[0] * b->lo[0]); shi[0][1] = (u128)((i128)b->hi[0] * b->hi[0]); }
    else sqr_range(b, i, j, &slo[i][j], &shi[i][j]);
  }
  u128 a2 = (u128)((i128)b->lo[0] * b->lo[0]);
  if (kind == 254) {
    u128 D2 = (u128)((i128)(Dint << SC) * (Dint << SC));
    for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) {
      if (!(i == 0 && j == 1) && shi[i][j] < a2) return 1;   /* every point: r_ij < r_12 */
      if (slo[i][j] > D2) return 1;                         /* every point: r_ij > D */
    }
    for (int k = 3; k < N; k++) if (slo[0][2] > shi[0][k]) return 1; /* r_13 > r_1k */
    for (int k = 3; k + 1 < N; k++) { long long l1, h1, l2, h2; crd(b, k, 0, &l1, &h1); crd(b, k + 1, 0, &l2, &h2); if (l1 > h2) return 1; }
    return 0;
  }
  double m[MAXN][MAXN];
  for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) {
    u128 l = slo[i][j], h = shi[i][j];
    if (!(i == 0 && j == 1) && a2 > l) l = a2;
    double v;
    if (l <= ONE && ONE <= h) v = -1.0;
    else if (h < ONE) { if (h == 0) return 0; double dl, du; u_to_d(h, &dl, &du); if (du > 1.0) du = 1.0; v = Wlow(du); }
    else { double dl, du; u_to_d(l, &dl, &du); if (dl < 1.0) dl = 1.0; v = Wlow(dl); }
    m[i][j] = m[j][i] = v;
  }
  fesetround(FE_DOWNWARD);
  double best, tot = 0;
  for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) tot += m[i][j];
  best = tot;
  for (int i = 0; i < N; i++) { double s = L1d; for (int j = 0; j < N; j++) if (j != i) s += m[i][j]; if (s > best) best = s; }
  for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) {
    double s = L2d;
    for (int k = 0; k < N; k++) if (k != i) s += m[i][k];
    for (int k = 0; k < N; k++) if (k != i && k != j) s += m[j][k];
    if (s > best) best = s;
  }
  fesetround(FE_TONEAREST);
  *marg = best - Tup;
  return best >= Tup;
}

static int do_check(int argc, char **argv) {
  N = atoi(argv[2]); Dint = atoll(argv[3]); NV = 3 * N - 6;
  long long tn, td, l1n, l1d, l2n, l2d;
  parse_dec(argv[4], &tn, &td); parse_dec(argv[5], &l1n, &l1d); parse_dec(argv[6], &l2n, &l2d);
  double Tup = q_up(tn, td), L1d = q_dn(l1n, l1d), L2d = q_dn(l2n, l2d);
  FILE *f = fopen(argv[7], "rb"); if (!f) { perror("cert"); return 2; }
  fseek(f, 0, SEEK_END); long len = ftell(f); fseek(f, 0, SEEK_SET);
  unsigned char *d = malloc(len + 1); if (fread(d, 1, len, f) != (size_t)len) { fprintf(stderr, "read\n"); return 2; } fclose(f);
  int K = argc > 9 ? atoi(argv[9]) : 0; Tight *tight = K ? calloc(K, sizeof(Tight)) : NULL; int nt = 0;
  ONE = (u128)1 << (2 * SC);
  Box *st = malloc(sizeof(Box) * 4096); int sp = 0;
  for (int v = 0; v < NV; v++) { st[0].lo[v] = -(Dint << SC); st[0].hi[v] = Dint << SC; }
  st[0].lo[0] = 0; st[0].lo[2] = 0; if (N >= 4) st[0].lo[5] = 0;
  sp = 1;
  long pos = 0, splits = 0, nb = 0, ni = 0, bad = 0; double minmarg = 1e300;
  while (sp > 0) {
    if (pos >= len) { printf("FAIL: stream ended with %d open boxes\n", sp); return 1; }
    int c = d[pos++];
    Box b = st[--sp];
    if (c < NV) {
      long long s = b.lo[c] + b.hi[c];
      if (s & 1) { printf("FAIL: precision exceeded at byte %ld\n", pos - 1); return 1; }
      if (sp + 2 >= 4096) { printf("FAIL: depth\n"); return 1; }
      Box up = b, low = b; up.lo[c] = s / 2; low.hi[c] = s / 2;
      st[sp++] = up; st[sp++] = low; splits++;
    } else if (c == 254 || c == 255) {
      double mg = 0;
      int ok = check_leaf(&b, c, Tup, L1d, L2d, &mg);
      if (c == 255) { nb++; if (ok && mg < minmarg) minmarg = mg;
        if (ok && K) { /* keep K smallest margins */
          if (nt < K) { tight[nt].margin = mg; tight[nt].pos = pos - 1; tight[nt].b = b; nt++; }
          else { int w = 0; for (int q = 1; q < K; q++) if (tight[q].margin > tight[w].margin) w = q;
                 if (mg < tight[w].margin) { tight[w].margin = mg; tight[w].pos = pos - 1; tight[w].b = b; } } } }
      else ni++;
      if (!ok) { bad++; if (bad <= 5) printf("FAIL leaf kind %d at byte %ld\n", c, pos - 1); }
    } else { printf("FAIL: byte %d at %ld is not split/254/255\n", c, pos - 1); return 1; }
  }
  if (pos != len) { printf("FAIL: %ld trailing bytes\n", len - pos); return 1; }
  printf("rt check N=%d D=%lld T=%s (Tup=%.17g) L1=%s L2=%s: nodes=%ld splits=%ld bound_leaves=%ld infeasible_leaves=%ld failed=%ld min_margin(float)=%.3e\n",
         N, Dint, argv[4], Tup, argv[5], argv[6], splits + nb + ni, splits, nb, ni, bad, minmarg);
  if (K && argc > 8) { FILE *o = fopen(argv[8], "w");
    for (int q = 0; q < nt; q++) { fprintf(o, "%ld %.6e", tight[q].pos, tight[q].margin);
      for (int v = 0; v < NV; v++) fprintf(o, " %lld %lld", tight[q].b.lo[v], tight[q].b.hi[v]); fprintf(o, "\n"); }
    fclose(o); }
  if (bad || splits + nb + ni == 0) { printf("FAIL\n"); return 1; }
  printf("PASS\n"); return 0;
}

/* ---------- search (untrusted, plain double) ---------- */
typedef struct { double lo[MAXV], hi[MAXV]; } DBox;
static double Dd, Td, L1v, L2v; static long long nodes, nbd, nin, nst, maxnodes; static int aborted, RULE, FLAGS; static FILE *cf;
static double rootw[MAXV];
static inline void dcrd(const DBox *b, int a, int c, double *l, double *h) {
  if (a == 0) { *l = *h = 0; return; }
  if (a == 1) { if (c == 0) { *l = b->lo[0]; *h = b->hi[0]; } else *l = *h = 0; return; }
  if (a == 2) { if (c == 2) *l = *h = 0; else { *l = b->lo[1 + c]; *h = b->hi[1 + c]; } return; }
  int v = 3 * (a - 2) + c; *l = b->lo[v]; *h = b->hi[v];
}
static int var_atom(int v) { return v == 0 ? 1 : (v <= 2 ? 2 : 2 + v / 3); }
static double Wd(double s) { double u = 1.0 / (s * s * s); return u * u - 2 * u; }
static double dWmax(double l, double h) { /* max |W'(s)| over [l,h], W'(s)=6(s^-4 - s^-7) */
  double f1 = fabs(6 * (pow(l, -4) - pow(l, -7))), f2 = fabs(6 * (pow(h, -4) - pow(h, -7)));
  double s0 = cbrt(1.75), r = f1 > f2 ? f1 : f2; if (l <= s0 && s0 <= h) { double f = fabs(6 * (pow(s0, -4) - pow(s0, -7))); if (f > r) r = f; }
  return r;
}
static double SLO[MAXN][MAXN], SHI[MAXN][MAXN], M[MAXN][MAXN];
static int evalb(const DBox *b) {
  for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) {
    if (i == 0 && j == 1) { SLO[0][1] = b->lo[0] * b->lo[0]; SHI[0][1] = b->hi[0] * b->hi[0]; continue; }
    double L = 0, H = 0;
    for (int c = 0; c < 3; c++) { double al, ah, bl, bh; dcrd(b, i, c, &al, &ah); dcrd(b, j, c, &bl, &bh);
      double g = al > bh ? al - bh : (bl > ah ? bl - ah : 0), m = fmax(fabs(ah - bl), fabs(bh - al)); L += g * g; H += m * m; }
    SLO[i][j] = L; SHI[i][j] = H;
  }
  double a2 = b->lo[0] * b->lo[0], D2 = Dd * Dd;
  for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) {
    if (!(i == 0 && j == 1) && SHI[i][j] < a2) return 2;
    if (SLO[i][j] > D2) return 2;
  }
  for (int k = 3; k < N; k++) if (SLO[0][2] > SHI[0][k]) return 2;
  if (FLAGS & 1) for (int k = 2; k < N; k++) if (SLO[0][2] > SHI[1][k]) return 2;
  for (int k = 3; k + 1 < N; k++) { double l1, h1, l2, h2; dcrd(b, k, 0, &l1, &h1); dcrd(b, k + 1, 0, &l2, &h2); if (l1 > h2) return 2; }
  double tot = 0;
  for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) {
    double l = SLO[i][j], h = SHI[i][j];
    if (!(i == 0 && j == 1) && l < a2) l = a2;
    if (FLAGS & 2) { if (i == 0 && j >= 3 && l < SLO[0][2]) l = SLO[0][2]; if ((FLAGS & 1) && i == 1 && j >= 2 && l < SLO[0][2]) l = SLO[0][2]; }
    SLO[i][j] = l;
    double v = (l <= 1 && 1 <= h) ? -1 : (h < 1 ? Wd(h) : Wd(l));
    M[i][j] = M[j][i] = v; tot += v;
  }
  if (FLAGS & 12) { /* stationarity cuts: a global minimiser has grad E = 0 (bit2) and virial sum 2 s W'(s) = 0 (bit3) */
    double vlo = 0, vhi = 0, Glo[MAXN][3], Ghi[MAXN][3]; memset(Glo, 0, sizeof Glo); memset(Ghi, 0, sizeof Ghi);
    for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) {
      double l = SLO[i][j], h = SHI[i][j]; if (l <= 0) { vlo = -1e300; vhi = 1e300; goto nostat; }
      /* W'(s) = 6(s^-4 - s^-7): decreasing on (0, s1], increasing on [s1, inf), s1^3 = 7/4 */
      double ul = 1 / l, uh = 1 / h, ul3 = ul * ul * ul, uh3 = uh * uh * uh;
      double w1 = 6 * ul3 * ul * (1 - ul3), w2 = 6 * uh3 * uh * (1 - uh3), wl = fmin(w1, w2), wh = fmax(w1, w2);
      const double s1 = 1.205071132087615, w3 = 1.219336946987133; /* (7/4)^(1/3), W'(s1)=6 s1^-4 (1 - 4/7) */
      if (l <= s1 && s1 <= h && w3 > wh) wh = w3;
      /* g(s) = s W'(s) = 6(s^-3 - s^-6): increasing on (0, 2^(1/3)], decreasing after */
      double g1 = 6 * ul3 * (1 - ul3), g2 = 6 * uh3 * (1 - uh3), gl = fmin(g1, g2), gh = fmax(g1, g2);
      const double s2 = 1.2599210498948732; if (l <= s2 && s2 <= h && 1.5 > gh) gh = 1.5; /* g(2^(1/3)) = 6 (1/2)(1/2) */
      vlo += 2 * gl; vhi += 2 * gh;
      for (int c = 0; c < 3; c++) { double al, ah, bl, bh; dcrd(b, i, c, &al, &ah); dcrd(b, j, c, &bl, &bh);
        double dl = al - bh, dh = ah - bl, p1 = wl * dl, p2 = wl * dh, p3 = wh * dl, p4 = wh * dh;
        double pl = fmin(fmin(p1, p2), fmin(p3, p4)), ph = fmax(fmax(p1, p2), fmax(p3, p4));
        Glo[i][c] += 2 * pl; Ghi[i][c] += 2 * ph; Glo[j][c] -= 2 * ph; Ghi[j][c] -= 2 * pl; }
    }
    if ((FLAGS & 8) && (vlo > 1e-9 || vhi < -1e-9)) return 3;
    if (FLAGS & 4) for (int i = 0; i < N; i++) for (int c = 0; c < 3; c++) if (Glo[i][c] > 1e-9 || Ghi[i][c] < -1e-9) return 3;
  }
nostat:;
  double best = tot, row[MAXN];
  for (int i = 0; i < N; i++) { double s = 0; for (int j = 0; j < N; j++) if (j != i) s += M[i][j]; row[i] = s; if (L1v + s > best) best = L1v + s; }
  for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) { double s = L2v + row[i] + row[j] - M[i][j]; if (s > best) best = s; }
  return best - 1e-9 >= Td ? 1 : 0;
}
static int choose(const DBox *b) {
  int k = 0; double w = -1;
  if (RULE == 0) { for (int v = 0; v < NV; v++) { double x = b->hi[v] - b->lo[v]; if (x > w) { w = x; k = v; } } return k; }
  if (RULE == 1) { for (int v = 0; v < NV; v++) { double x = (b->hi[v] - b->lo[v]) / rootw[v]; if (x > w) { w = x; k = v; } } return k; }
  if (RULE == 2) { /* smear: width * sum_j max|dE_pair/dx_v| */
    for (int v = 0; v < NV; v++) { int a = var_atom(v), c = v == 0 ? 0 : (v <= 2 ? v - 1 : v % 3); double sm = 0;
      for (int j = 0; j < N; j++) if (j != a) { int i1 = a < j ? a : j, j1 = a < j ? j : a; double l = SLO[i1][j1], h = SHI[i1][j1]; if (l <= 1e-12) l = 1e-12;
        double al, ah, bl, bh; dcrd(b, a, c, &al, &ah); dcrd(b, j, c, &bl, &bh); double dx = fmax(fabs(ah - bl), fabs(bh - al));
        sm += 2 * dWmax(l, h) * dx; }
      double x = sm * (b->hi[v] - b->lo[v]); if (x > w) { w = x; k = v; } }
    return k; }
  /* RULE 3: pair with largest W spread over its range -> widest var of its two atoms */
  int bi = 0, bj = 1; double bw = -1;
  for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) { double l = SLO[i][j] < 1e-12 ? 1e-12 : SLO[i][j], h = SHI[i][j];
    double wmax = fmax(Wd(l), Wd(h)); if (wmax > 10) wmax = 10; double sp = wmax - M[i][j]; if (sp > bw) { bw = sp; bi = i; bj = j; } }
  for (int v = 0; v < NV; v++) { int a = var_atom(v); if (a != bi && a != bj) continue; double x = b->hi[v] - b->lo[v]; if (x > w) { w = x; k = v; } }
  if (w <= 0) return 0;
  return k;
}
static void bb(DBox *b) {
  if (aborted) return;
  if (++nodes > maxnodes) { aborted = 1; return; }
  int r = evalb(b);
  if (r == 2) { nin++; if (cf) fputc(254, cf); return; }
  if (r == 1) { nbd++; if (cf) fputc(255, cf); return; }
  if (r == 3) { nst++; if (cf) fputc(253, cf); return; }
  int k = choose(b); if (cf) fputc(k, cf);
  double mid = 0.5 * (b->lo[k] + b->hi[k]), sv = b->hi[k];
  b->hi[k] = mid; bb(b); b->hi[k] = sv; if (aborted) return;
  sv = b->lo[k]; b->lo[k] = mid; bb(b); b->lo[k] = sv;
}
static int do_search(int argc, char **argv) {
  N = atoi(argv[2]); Dd = atof(argv[3]); Td = atof(argv[4]); L1v = atof(argv[5]); L2v = atof(argv[6]); maxnodes = atoll(argv[7]);
  cf = strcmp(argv[8], "-") ? fopen(argv[8], "wb") : NULL; RULE = atoi(argv[9]); FLAGS = atoi(argv[10]); NV = 3 * N - 6;
  DBox b; for (int v = 0; v < NV; v++) { b.lo[v] = -Dd; b.hi[v] = Dd; } b.lo[0] = 0; b.lo[2] = 0; if (N >= 4) b.lo[5] = 0;
  for (int v = 0; v < NV; v++) rootw[v] = b.hi[v] - b.lo[v];
  clock_t t0 = clock(); bb(&b); double s = (double)(clock() - t0) / CLOCKS_PER_SEC; if (cf) fclose(cf);
  printf("rt search N=%d D=%g T=%.9f L1=%.9f L2=%.9f rule=%d flags=%d nodes=%lld bound=%lld infeasible=%lld nonstationary=%lld aborted=%d cpu_s=%.2f\n",
         N, Dd, Td, L1v, L2v, RULE, FLAGS, nodes, nbd, nin, nst, aborted, s);
  return aborted ? 3 : 0;
}
int main(int argc, char **argv) {
  if (argc >= 8 && !strcmp(argv[1], "check")) return do_check(argc, argv);
  if (argc >= 11 && !strcmp(argv[1], "search")) return do_search(argc, argv);
  fprintf(stderr, "usage: see header\n"); return 2;
}
