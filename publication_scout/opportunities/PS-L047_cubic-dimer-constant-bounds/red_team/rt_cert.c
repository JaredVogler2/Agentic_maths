/* Red-team exact Collatz-Wielandt certification for beta~(a,b) = rho(B~(a,b)), big-integer (GMP) arithmetic.
   Input vector: per state S a pair (int64 mantissa m_S >= 0, int32 exponent e_S); x_S = m_S * 2^(e_S - emin) exactly.
   y = B~ x computed exactly (subset convolution over the torus edges, T(2) multiedges kept unless simple=1):
     z[W] = sum_{T subset W} x_T #PM(W \ T),  (B~ x)_S = z[V \ S].
   lower: x >= 0, x != 0  =>  rho >= min_{x_S>0} y_S/x_S ;  upper: x > 0  =>  rho <= max_S y_S/x_S.
   Outputs the extremal fraction exactly (decimal numerator, denominator). No floating point. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef struct { int a, s; unsigned long *d; } mpz_struct; typedef mpz_struct mpz_t[1];
void __gmpz_init(mpz_t); void __gmpz_clear(mpz_t); void __gmpz_set(mpz_t, const mpz_t); void __gmpz_set_ui(mpz_t, unsigned long);
void __gmpz_add(mpz_t, const mpz_t, const mpz_t); void __gmpz_mul(mpz_t, const mpz_t, const mpz_t);
void __gmpz_mul_2exp(mpz_t, const mpz_t, unsigned long); int __gmpz_cmp(const mpz_t, const mpz_t);
char *__gmpz_get_str(char *, int, const mpz_t);
int main(int argc, char **argv) {
  int a = atoi(argv[1]), b = atoi(argv[2]), simple = atoi(argv[5]), n = a * b; size_t N = (size_t)1 << n;
  int ne = 0, eu[256], ev[256];
  for (int i = 0; i < a; i++) for (int j = 0; j < b; j++) {
    if (a >= 2 && !(simple && a == 2 && i == 1)) { eu[ne] = i * b + j; ev[ne] = ((i + 1) % a) * b + j; ne++; }
    if (b >= 2 && !(simple && b == 2 && j == 1)) { eu[ne] = i * b + j; ev[ne] = i * b + (j + 1) % b; ne++; } }
  int64_t *m = malloc(N * 8); int32_t *e = malloc(N * 4);
  mpz_struct *x = malloc(N * sizeof(mpz_struct)), *z = malloc(N * sizeof(mpz_struct));
  for (size_t i = 0; i < N; i++) { __gmpz_init(&x[i]); __gmpz_init(&z[i]); }
  mpz_t p1, p2; __gmpz_init(p1); __gmpz_init(p2);
  for (int pass = 0; pass < 2; pass++) {
    FILE *f = fopen(argv[3 + pass], "rb");
    if (fread(m, 8, N, f) != N || fread(e, 4, N, f) != N) { fprintf(stderr, "read\n"); return 1; } fclose(f);
    int emin = 1 << 30; for (size_t i = 0; i < N; i++) if (m[i] > 0 && e[i] < emin) emin = e[i];
    for (size_t i = 0; i < N; i++) {
      if (m[i] < 0) { fprintf(stderr, "neg\n"); return 1; }
      __gmpz_set_ui(&x[i], (unsigned long)m[i]); if (m[i]) __gmpz_mul_2exp(&x[i], &x[i], (unsigned long)(e[i] - emin));
      if (pass == 0 && m[i] == 0) { fprintf(stderr, "upper vector not positive\n"); return 1; }
      __gmpz_set(&z[i], &x[i]); }
    for (int k = 0; k < ne; k++) { size_t mk = ((size_t)1 << eu[k]) | ((size_t)1 << ev[k]);
      for (size_t W = 0; W < N; W++) if (!(W & mk)) __gmpz_add(&z[W | mk], &z[W | mk], &z[W]); }
    long best = -1;
    for (size_t S = 0; S < N; S++) { if (!m[S]) continue;
      if (best < 0) { best = S; continue; }
      /* compare y_S/x_S with y_b/x_b, y_S = z[(N-1)^S] */
      __gmpz_mul(p1, &z[(N - 1) ^ S], &x[best]); __gmpz_mul(p2, &z[(N - 1) ^ best], &x[S]);
      int c = __gmpz_cmp(p1, p2); if (pass == 0 ? c > 0 : c < 0) best = S; }
    char *sn = __gmpz_get_str(NULL, 10, &z[(N - 1) ^ best]), *sd = __gmpz_get_str(NULL, 10, &x[best]);
    printf("%s %d %d %s %s state=%ld\n", pass == 0 ? "UPPER" : "LOWER", a, b, sn, sd, best); free(sn); free(sd);
  }
  return 0;
}
