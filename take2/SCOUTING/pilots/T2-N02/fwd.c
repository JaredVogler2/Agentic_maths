/* fwd.c -- independent forward check for T2-N02: enumerate ALL partitions of n, iterate Bulgarian solitaire
 * forward with Floyd cycle detection (no use of Brandt's characterisation to find cycles), take the
 * lexicographically largest partition of the limit cycle as its representative, and only then derive the
 * necklace label: pad the representative to m parts, eps_i = lambda_i - (m-i) must lie in {0,1}
 * (this CHECKS Brandt), label = least rotation of eps_1..eps_m (W=0 < B=1).  Also checks that the cycle
 * length equals the primitive period of eps.
 * Output: one line per necklace label with the number of partitions whose trajectory ends in that cycle.
 * Usage: fwd n
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXP 512
typedef struct { int L; int a[MAXP]; } Part;

static void Bstep(const Part *x, Part *y) {       /* y = B(x); x descending */
    int L = x->L, k = 0, placed = 0;
    for (int i = 0; i < L; i++) {
        int v = x->a[i] - 1;
        if (!placed && L >= v) { y->a[k++] = L; placed = 1; }
        if (v > 0) y->a[k++] = v;
    }
    if (!placed) y->a[k++] = L;
    y->L = k;
}
static int eq(const Part *x, const Part *y) {
    if (x->L != y->L) return 0;
    return memcmp(x->a, y->a, sizeof(int) * x->L) == 0;
}
static int lexgt(const Part *x, const Part *y) {   /* x > y lexicographically (descending arrays) */
    int L = x->L < y->L ? x->L : y->L;
    for (int i = 0; i < L; i++) if (x->a[i] != y->a[i]) return x->a[i] > y->a[i];
    return x->L > y->L;
}

int main(int argc, char **argv) {
    int n = atoi(argv[1]);
    int m = 1; while ((m + 1) * m / 2 <= n) m++;
    int r = n - m * (m - 1) / 2;
    if (m > 24) { fprintf(stderr, "m too large\n"); return 1; }
    uint64_t *count = calloc(1ULL << m, sizeof(uint64_t));
    int *cyclen = calloc(1ULL << m, sizeof(int));
    Part lam, t, h, tmp, rep, cur;
    /* enumerate partitions of n in reverse-lex order */
    int a[MAXP]; int k = 1; a[0] = n;
    uint64_t total = 0;
    for (;;) {
        lam.L = k; memcpy(lam.a, a, sizeof(int) * k);
        /* Floyd */
        Bstep(&lam, &t); Bstep(&lam, &tmp); Bstep(&tmp, &h);
        while (!eq(&t, &h)) { Bstep(&t, &tmp); t = tmp; Bstep(&h, &tmp); Bstep(&tmp, &h); }
        /* walk the cycle, find lexicographically largest element and the cycle length */
        rep = t; cur = t; int clen = 0;
        do { Bstep(&cur, &tmp); cur = tmp; clen++; if (lexgt(&cur, &rep)) rep = cur; } while (!eq(&cur, &t));
        /* derive eps from rep */
        if (rep.L > m) { fprintf(stderr, "Brandt check failed (too many parts) n=%d\n", n); return 3; }
        uint64_t w = 0;
        for (int i = 1; i <= m; i++) {
            int v = (i <= rep.L) ? rep.a[i - 1] : 0;
            int e = v - (m - i);
            if (e != 0 && e != 1) { fprintf(stderr, "Brandt check failed n=%d\n", n); return 3; }
            w = (w << 1) | (uint64_t)e;
        }
        /* least rotation, primitive period */
        uint64_t best = w; int per = m;
        for (int s = 1; s < m; s++) {
            uint64_t rot = ((w << s) | (w >> (m - s))) & ((1ULL << m) - 1);
            if (rot < best) best = rot;
            if (rot == w && s < per) per = s;
        }
        if (per != clen) { fprintf(stderr, "cycle length %d != period %d (n=%d)\n", clen, per, n); return 4; }
        if (__builtin_popcountll(w) != r) { fprintf(stderr, "weight mismatch\n"); return 5; }
        count[best]++; cyclen[best] = clen; total++;
        /* next partition */
        int rem = 0;
        while (k > 0 && a[k - 1] == 1) { rem++; k--; }
        if (k == 0) break;
        a[k - 1]--; rem++;
        int x = a[k - 1];
        while (rem > x) { a[k++] = x; rem -= x; }
        a[k++] = rem;
    }
    for (uint64_t w = 0; w < (1ULL << m); w++) if (count[w]) {
        char word[65];
        for (int i = 0; i < m; i++) word[i] = ((w >> (m - 1 - i)) & 1) ? 'B' : 'W';
        word[m] = 0;
        printf("n=%d m=%d r=%d neck=%s period=%d size=%llu\n", n, m, r, word, cyclen[w], (unsigned long long)count[w]);
    }
    printf("FWDTOTAL n=%d partitions=%llu\n", n, (unsigned long long)total);
    return 0;
}
