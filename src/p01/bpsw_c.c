/* P01 BPSW verifier -- implementation C (C99 + unsigned __int128), for n < 2^63.
 *
 * Independent of bpsw_a.py / bpsw_b.py.  Lucas sequences use the V-only
 * Montgomery ladder
 *     V_2k = V_k^2 - 2Q^k,   V_2k+1 = V_k V_k+1 - P Q^k,
 * and recover U_d = (2 V_(d+1) - P V_d) * D^(-1)  (mod n),
 * which is valid because Jacobi(D, n) = -1 forces gcd(D, n) = 1.
 *
 * Usage:
 *   bpsw_c test n1 n2 ...      print "n spsp2 slpsp bpsw" flags (0/1) per n
 *   bpsw_c scan N              scan odd 3 <= n <= N (N <= 2^32): sieve primes,
 *                              print composite strong base-2 psp ("S n"),
 *                              composite strong Lucas psp ("L n"),
 *                              composite passing both ("B n"), then counts.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

typedef uint64_t u64;
typedef unsigned __int128 u128;

static inline u64 mulm(u64 a, u64 b, u64 n) { return (u64)((u128)a * b % n); }
static inline u64 addm(u64 a, u64 b, u64 n) { u64 s = a + b; return s >= n ? s - n : s; } /* n < 2^63 */
static inline u64 subm(u64 a, u64 b, u64 n) { return a >= b ? a - b : a + (n - b); }

static u64 powm(u64 b, u64 e, u64 n) {
    u64 r = 1 % n; b %= n;
    while (e) { if (e & 1) r = mulm(r, b, n); b = mulm(b, b, n); e >>= 1; }
    return r;
}

static int spsp2(u64 n) {
    u64 d = n - 1; int s = 0;
    while (!(d & 1)) { d >>= 1; s++; }
    u64 x = powm(2, d, n);
    if (x == 1 || x == n - 1) return 1;
    for (int i = 1; i < s; i++) { x = mulm(x, x, n); if (x == n - 1) return 1; }
    return 0;
}

/* Jacobi(a, n), a signed, n odd positive */
static int jacobi(int64_t a, u64 n) {
    u64 x = (a >= 0) ? ((u64)a % n) : (n - ((u64)(-a) % n)) % n;
    u64 m = n; int t = 1;
    while (x) {
        while (!(x & 1)) { x >>= 1; u64 r = m & 7; if (r == 3 || r == 5) t = -t; }
        u64 tmp = x; x = m; m = tmp;
        if ((x & 3) == 3 && (m & 3) == 3) t = -t;
        x %= m;
    }
    return m == 1 ? t : 0;
}

static int is_square(u64 n) {
    u64 r = (u64)__builtin_sqrtl((long double)n);
    while (r * r > n) r--;
    while ((r + 1) * (r + 1) <= n) r++;
    return r * r == n;
}

static u64 inv_mod(int64_t a, u64 n) {  /* a coprime to n */
    int64_t t = 0, nt = 1;
    int64_t r = (int64_t)n, nr = (int64_t)((a % (int64_t)n + (int64_t)n) % (int64_t)n);
    /* n < 2^63 so it fits in int64 */
    while (nr) {
        int64_t q = r / nr, tmp;
        tmp = t - q * nt; t = nt; nt = tmp;
        tmp = r - q * nr; r = nr; nr = tmp;
    }
    if (r != 1) return 0;
    if (t < 0) t += (int64_t)n;
    return (u64)t;
}

static inline u64 smod(int64_t a, u64 n) {
    return a >= 0 ? (u64)a % n : (n - ((u64)(-a) % n)) % n;
}

/* returns 1 if strong Lucas prp w.r.t. Selfridge Method A, 0 otherwise */
static int slpsp(u64 n) {
    if (is_square(n)) return 0;
    int64_t D = 5;
    for (;;) {
        int j = jacobi(D, n);
        if (j == -1) break;
        if (j == 0 && (u64)(D < 0 ? -D : D) != n) return 0;
        D = D > 0 ? -D - 2 : -D + 2;
    }
    int64_t Qs = (1 - D) / 4;
    u64 P = 1, Q = smod(Qs, n), Dm = smod(D, n);
    u64 d = n + 1; int s = 0;
    while (!(d & 1)) { d >>= 1; s++; }
    /* ladder over bits of d: state (V_k, V_k+1, Q^k), start k = 0 */
    u64 Vk = 2 % n, Vk1 = P % n, Qk = 1 % n;
    int top = 63; while (!((d >> top) & 1)) top--;
    for (int b = top; b >= 0; b--) {
        u64 PQk = mulm(P, Qk, n);
        if ((d >> b) & 1) {
            u64 nVk = subm(mulm(Vk, Vk1, n), PQk, n);
            u64 Qk1 = mulm(Qk, Q, n);
            u64 nVk1 = subm(mulm(Vk1, Vk1, n), addm(Qk1, Qk1, n), n);
            Vk = nVk; Vk1 = nVk1; Qk = mulm(Qk, Qk1, n);
        } else {
            u64 nVk1 = subm(mulm(Vk, Vk1, n), PQk, n);
            u64 nVk = subm(mulm(Vk, Vk, n), addm(Qk, Qk, n), n);
            Vk = nVk; Vk1 = nVk1; Qk = mulm(Qk, Qk, n);
        }
    }
    u64 Dinv = inv_mod((int64_t)(D % (int64_t)n), n);
    (void)Dm;
    if (Dinv == 0) return 0; /* cannot happen when Jacobi(D,n) = -1 */
    u64 Ud = mulm(subm(addm(Vk1, Vk1, n), mulm(P, Vk, n), n), Dinv, n);
    if (Ud == 0 || Vk == 0) return 1;
    for (int r = 1; r < s; r++) {
        Vk = subm(mulm(Vk, Vk, n), addm(Qk, Qk, n), n);
        Qk = mulm(Qk, Qk, n);
        if (Vk == 0) return 1;
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc >= 3 && !strcmp(argv[1], "test")) {
        for (int i = 2; i < argc; i++) {
            u64 n = strtoull(argv[i], NULL, 10);
            if (n < 3 || !(n & 1) || n >= (1ULL << 63)) { printf("%llu skip\n", (unsigned long long)n); continue; }
            int a = spsp2(n), b = slpsp(n);
            printf("%llu %d %d %d\n", (unsigned long long)n, a, b, a && b);
        }
        return 0;
    }
    if (argc == 3 && !strcmp(argv[1], "scan")) {
        u64 N = strtoull(argv[2], NULL, 10);
        if (N > 4294967296ULL) { fprintf(stderr, "N too large\n"); return 1; }
        /* sieve odd numbers: bit i <-> 2i+1 */
        u64 M = N / 2 + 1;
        unsigned char *comp = calloc(M / 8 + 1, 1);
        for (u64 p = 3; p * p <= N; p += 2)
            if (!(comp[(p / 2) >> 3] & (1 << ((p / 2) & 7))))
                for (u64 q = p * p; q <= N; q += 2 * p) comp[(q / 2) >> 3] |= 1 << ((q / 2) & 7);
        u64 cS = 0, cL = 0, cB = 0;
        for (u64 n = 9; n <= N; n += 2) {
            if (!(comp[(n / 2) >> 3] & (1 << ((n / 2) & 7)))) continue; /* prime */
            int a = spsp2(n), b = slpsp(n);
            if (a) { printf("S %llu\n", (unsigned long long)n); cS++; }
            if (b) { printf("L %llu\n", (unsigned long long)n); cL++; }
            if (a && b) { printf("B %llu\n", (unsigned long long)n); cB++; }
        }
        /* sanity: every odd prime 3..N must pass both tests */
        u64 bad = 0;
        for (u64 n = 3; n <= N; n += 2)
            if (!(comp[(n / 2) >> 3] & (1 << ((n / 2) & 7))) && n > 5 && !(spsp2(n) && slpsp(n))) bad++;
        printf("COUNT N=%llu spsp2=%llu slpsp=%llu both=%llu primes_failing=%llu\n",
               (unsigned long long)N, (unsigned long long)cS, (unsigned long long)cL,
               (unsigned long long)cB, (unsigned long long)bad);
        free(comp);
        return 0;
    }
    fprintf(stderr, "usage: %s test n... | scan N\n", argv[0]);
    return 2;
}
