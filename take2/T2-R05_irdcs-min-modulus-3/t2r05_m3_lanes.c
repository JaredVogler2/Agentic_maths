/* T2-R05 take2 audit: SAT-free re-derivation of the non-existence side of the M3 characterisation
 * ("an IRDCS of length n with every modulus divisible by 3 exists iff n >= 98 and n != 108") for small n,
 * written from the definition (independently of research/P05_M3_THEOREM.md's irdcs_masks.c, which is not in the
 * repository as a file).
 *
 * Step 1. For every L = 2..LMAX enumerate ALL IRDCS of length L (classes = full residue classes of [1,L], pairwise
 *         distinct moduli m >= 2, every point covered exactly once, every class >= 2 points).  The search branches on
 *         the least uncovered point x; the class through x has least element x, so m >= x, and it needs a second
 *         point, so x + m <= L.  Every IRDCS is produced exactly once.  Print the count (compare with OEIS A123298).
 *         Store the distinct modulus sets as 64-bit masks (bit m).
 * Step 2. Lane decomposition (P05_PROOF.md Lemma 2.3 / P05_M3_THEOREM.md Lemma 3(c)): every class of modulus 3d meets
 *         exactly one lane mod 3, and on lane r it is the image of a class of modulus d of [1, l_r].  So an M3 cover of
 *         length n exists iff there are D_1, D_2, D_3, pairwise disjoint, with D_r in F(l_r) U {{1}} ({1} = the whole
 *         lane as the single class (r,3), allowed when l_r >= 2).  Two lanes cannot both be {1} (disjointness).
 *         Lanes: l_1 = ceil(n/3), l_2 = floor((n+1)/3), l_3 = floor(n/3).
 * Usage: t2r05_m3_lanes LMAX      (decides M3(n) for every n with 3 <= n and ceil(n/3) <= LMAX)
 * Build: gcc -O2 -Wall -Wextra -o t2r05_m3_lanes t2r05_m3_lanes.c
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXL 40
typedef unsigned long long u64;

static int L;
static u64 FULL;
static u64 cls[MAXL + 2][MAXL + 2];      /* cls[x][m] = points x, x+m, ... <= L (bit p = point p) */
static long long ncovers;
static u64 *sets; static size_t nsets, capsets;   /* modulus sets of current L (with duplicates) */

static void add_set(u64 s) {
    if (nsets == capsets) { capsets = capsets ? 2 * capsets : 1024; sets = realloc(sets, capsets * sizeof(u64));
                            if (!sets) { perror("realloc"); exit(3); } }
    sets[nsets++] = s;
}

static void dfs(u64 covered, u64 used) {
    if (covered == FULL) { ncovers++; add_set(used); return; }
    int x = __builtin_ctzll(~covered);          /* least uncovered point (bit 0 is pre-set, so x >= 1) */
    int mlo = x < 2 ? 2 : x;
    for (int m = mlo; x + m <= L; m++) {
        if (used >> m & 1ULL) continue;
        u64 c = cls[x][m];
        if (c & covered) continue;
        dfs(covered | c, used | (1ULL << m));
    }
}

static int cmpu(const void *a, const void *b) { u64 x = *(const u64 *)a, y = *(const u64 *)b; return x < y ? -1 : x > y; }

static u64 *F[MAXL + 1]; static size_t nF[MAXL + 1];

int main(int argc, char **argv) {
    int LMAX = argc > 1 ? atoi(argv[1]) : 33;
    if (LMAX < 2 || LMAX > 37) { fprintf(stderr, "LMAX must be in [2,37]\n"); return 2; }
    for (L = 1; L <= LMAX; L++) {
        FULL = (L == 63) ? ~0ULL : ((1ULL << (L + 1)) - 1);   /* bits 0..L; bit 0 is a sentinel "covered" */
        for (int x = 1; x <= L; x++)
            for (int m = 1; m <= L; m++) { u64 c = 0; for (int p = x; p <= L; p += m) c |= 1ULL << p; cls[x][m] = c; }
        ncovers = 0; nsets = 0;
        if (L >= 2) dfs(1ULL, 0ULL);
        qsort(sets, nsets, sizeof(u64), cmpu);
        size_t k = 0;
        for (size_t i = 0; i < nsets; i++) if (k == 0 || sets[i] != sets[k - 1]) sets[k++] = sets[i];
        /* F(L) = distinct modulus sets, plus {1} (single class of the lane) when L >= 2 */
        nF[L] = k + (L >= 2);
        F[L] = malloc((nF[L] + 1) * sizeof(u64));
        memcpy(F[L], sets, k * sizeof(u64));
        if (L >= 2) F[L][k] = 1ULL << 1;
        printf("L=%d IRDCS=%lld distinct_modulus_sets=%zu\n", L, ncovers, k);
        fflush(stdout);
    }
    /* Step 2 */
    printf("M3 decision by lanes:\n");
    for (int n = 3; ; n++) {
        int l1 = (n + 2) / 3, l2 = (n + 1) / 3, l3 = n / 3;
        if (l1 > LMAX) break;
        int found = 0; u64 w1 = 0, w2 = 0, w3 = 0;
        for (size_t i = 0; i < nF[l1] && !found; i++) {
            u64 a = F[l1][i];
            for (size_t j = 0; j < nF[l2] && !found; j++) {
                u64 b = F[l2][j];
                if (a & b) continue;
                for (size_t t = 0; t < nF[l3]; t++) {
                    u64 c = F[l3][t];
                    if (c & (a | b)) continue;
                    found = 1; w1 = a; w2 = b; w3 = c; break;
                }
            }
        }
        printf("n=%d lanes=(%d,%d,%d) M3=%s", n, l1, l2, l3, found ? "NONEMPTY" : "EMPTY");
        if (found) printf(" witness_masks=%llx,%llx,%llx", w1, w2, w3);
        printf("\n");
    }
    return 0;
}
