/* Independent cross-check of the SMS enumeration of the 12-vertex cores R (research/P03_LEAF16_ALPHA3_2026-10-02.md).
 *
 * Input (stdin): graph6 lines of Rbar = complement(R), produced by
 *     nauty-geng -k -D7 12 27:42 [res/mod]
 * i.e. all non-isomorphic K4-free graphs (alpha(R) <= 3) with max degree <= 7 (delta(R) >= 4) and 27..42 edges:
 * e(R) <= 39 gives e(Rbar) >= 27, and delta(R) >= 4 gives e(R) >= 24, i.e. e(Rbar) <= 42.
 * The kept count must equal the SMS count (500,000).
 * Keeps Rbar iff (1) alpha(Rbar) <= 7 (omega(R) <= 7) and (2) Rbar has no partition into <= 6 cliques
 * (chi(R) >= 7; cliques of the K4-free Rbar have size <= 3).
 * Output: the count of kept graphs; with -p, also prints them.
 */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

#define N 12
static unsigned adj[N];

static int parse(const char *s) {
    if (s[0] - 63 != N) return 0;
    memset(adj, 0, sizeof adj);
    int k = 0, bit = 0, val = 0;
    const char *p = s + 1;
    for (int j = 1; j < N; j++)
        for (int i = 0; i < j; i++) {
            if (bit == 0) { val = *p++ - 63; bit = 6; }
            bit--;
            if ((val >> bit) & 1) { adj[i] |= 1u << j; adj[j] |= 1u << i; }
            k++;
        }
    return 1;
}

/* can the vertex set 'rem' be covered by at most 'k' disjoint cliques? */
static int cover(unsigned rem, int k) {
    if (!rem) return 1;
    if (k == 0) return 0;
    if (__builtin_popcount(rem) > 3 * k) return 0;
    int v = __builtin_ctz(rem);
    unsigned r = rem & ~(1u << v);
    unsigned nb = adj[v] & r;
    /* v alone */
    if (cover(r, k - 1)) return 1;
    for (unsigned a = nb; a; a &= a - 1) {
        int u = __builtin_ctz(a);
        unsigned r2 = r & ~(1u << u);
        if (cover(r2, k - 1)) return 1;
        unsigned c = nb & adj[u] & r2 & ~((1u << (u + 1)) - 1);
        for (; c; c &= c - 1) {
            int w = __builtin_ctz(c);
            if (cover(r2 & ~(1u << w), k - 1)) return 1;
        }
    }
    return 0;
}

static int maxindep(unsigned cand, int size, int best) {
    if (!cand) return size > best ? size : best;
    if (size + __builtin_popcount(cand) <= best) return best;
    int v = __builtin_ctz(cand);
    best = maxindep(cand & ~adj[v] & ~(1u << v), size + 1, best);
    best = maxindep(cand & ~(1u << v), size, best);
    return best;
}

int main(int argc, char **argv) {
    int pr = argc > 1 && !strcmp(argv[1], "-p");
    char line[256];
    long long tot = 0, kept = 0;
    while (fgets(line, sizeof line, stdin)) {
        line[strcspn(line, "\r\n")] = 0;
        if (!parse(line)) continue;
        tot++;
        if (maxindep((1u << N) - 1, 0, 0) > 7) continue;
        if (cover((1u << N) - 1, 6)) continue;
        kept++;
        if (pr) puts(line);
    }
    fprintf(stderr, "read %lld kept %lld\n", tot, kept);
    printf("%lld %lld\n", tot, kept);
    return 0;
}
