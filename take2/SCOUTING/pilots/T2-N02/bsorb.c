/* bsorb.c -- Bulgarian solitaire basin ("orbit") sizes by backward-preimage DFS from the recurrent cycle.
 * T2-N02 pilot (take2). Definitions:
 *   B(mu) = (mu_i - 1 for mu_i >= 2) U {l(mu)}          (l = number of parts)
 *   n = C(m,2) + r, 0 <= r <= m-1.  Recurrent partitions: lambda_i = (m-i) + eps_i, i=1..m (zero part dropped),
 *   eps in {0,1}^m with r ones; B maps eps -> (eps_m, eps_1, ..., eps_{m-1}) (cyclic shift).
 *   Necklace word = eps_1 eps_2 ... eps_m with 1 = 'B' (black), 0 = 'W' (white), eps_1 belongs to the largest part.
 *   O_N = all partitions of n whose forward trajectory ends in the cycle of necklace N.
 * Preimages of lambda (length L): one for each DISTINCT part value c >= L-1:
 *   mu = {lambda_j + 1 : j != (one copy of c)} U {1^(c-L+1)}, and l(mu) = c.
 * Counting: |O_N| = |cycle| + sum over cycle elements of the sizes of the backward trees hanging off them
 *   (the unique recurrent preimage of a cycle element is skipped).
 * Representation inside the DFS: multiset of parts as counts cnt[idx], idx = value - D + BASE, D = DFS depth,
 *   so "add 1 to every part" is free (D++).
 * Usage:
 *   bsorb neck WORD [budget] [levels]     orbit of the necklace WORD (letters B/W or 1/0)
 *   bsorb all n [budget]                  every necklace at n (canonical = least rotation, W<B), and the total
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#define BASE 300000
#define CSIZE 330000
static int32_t cnt[CSIZE];
static int D, len, hi;
static uint64_t nodes, budget = UINT64_MAX;
static int aborted;
#define MAXLEV 200000
static uint64_t levels[MAXLEV];
static int maxlevel, minlen, maxlen;

static void dfs(int level) {
    nodes++;
    if (level < MAXLEV) levels[level]++;
    if (level > maxlevel) maxlevel = level;
    if (len < minlen) minlen = len;
    if (len > maxlen) maxlen = len;
    if (nodes > budget) { aborted = 1; return; }
    int thr = (len - 1) - D + BASE;
    if (thr < 0) thr = 0;
    const int savehi = hi, savelen = len;
    for (int idx = savehi; idx >= thr; idx--) {
        if (cnt[idx] == 0) continue;
        int c = idx - BASE + D;          /* part value */
        int e = c - (savelen - 1);       /* number of new 1-parts, >= 0 */
        cnt[idx]--;
        D++;
        int oneidx = 1 - D + BASE;
        if (oneidx < 0) { fprintf(stderr, "depth overflow\n"); exit(2); }
        cnt[oneidx] += e;
        len = c;
        if (idx == savehi && cnt[idx] == 0) { int h = idx - 1; while (h >= 0 && cnt[h] == 0) h--; hi = h; }
        else hi = savehi;
        dfs(level + 1);
        cnt[oneidx] -= e;
        D--;
        cnt[idx]++;
        len = savelen; hi = savehi;
        if (aborted) return;
    }
}

static int cmpdesc(const void *a, const void *b) { return (*(const int *)b) - (*(const int *)a); }

/* is the (descending) partition p[0..L-1] recurrent for this m? */
static int is_recurrent(const int *p, int L, int m) {
    if (L > m) return 0;
    for (int i = 1; i <= m; i++) {
        int v = (i <= L) ? p[i - 1] : 0;
        int e = v - (m - i);
        if (e != 0 && e != 1) return 0;
    }
    return 1;
}

typedef struct { uint64_t size; int period, maxlevel, minlen, maxlen, aborted; double secs; } Res;

static Res orbit(const int *eps, int m) {
    Res R; memset(&R, 0, sizeof R);
    int r = 0; for (int i = 0; i < m; i++) r += eps[i];
    /* period */
    int per = m;
    for (int d = 1; d <= m; d++) if (m % d == 0) {
        int ok = 1; for (int i = 0; i < m; i++) if (eps[i] != eps[(i + d) % m]) { ok = 0; break; }
        if (ok) { per = d; break; }
    }
    memset(levels, 0, sizeof levels);
    nodes = 0; aborted = 0; maxlevel = 0; minlen = 1 << 30; maxlen = 0;
    clock_t t0 = clock();
    int *e = malloc(sizeof(int) * m), *lam = malloc(sizeof(int) * (m + 2)), *mu = malloc(sizeof(int) * (4 * m * m + 64));
    memcpy(e, eps, sizeof(int) * m);
    for (int s = 0; s < per && !aborted; s++) {
        /* cycle element with eps = e */
        int L = 0;
        for (int i = 1; i <= m; i++) { int v = (m - i) + e[i - 1]; if (v > 0) lam[L++] = v; }
        levels[0]++;
        if (L < minlen) minlen = L;
        if (L > maxlen) maxlen = L;
        int skipped = 0;
        for (int j = 0; j < L && !aborted; j++) {
            if (j > 0 && lam[j] == lam[j - 1]) continue;   /* distinct values only */
            int c = lam[j];
            if (c < L - 1) continue;
            int ML = 0;
            for (int t = 0; t < L; t++) if (t != j) mu[ML++] = lam[t] + 1;
            for (int t = 0; t < c - L + 1; t++) mu[ML++] = 1;
            qsort(mu, ML, sizeof(int), cmpdesc);
            if (is_recurrent(mu, ML, m)) { skipped++; continue; }
            /* load mu into cnt with D = 0 */
            D = 0; len = ML; hi = -1;
            for (int t = 0; t < ML; t++) { int idx = mu[t] + BASE; cnt[idx]++; if (idx > hi) hi = idx; }
            dfs(1);
            for (int t = 0; t < ML; t++) cnt[mu[t] + BASE] = 0;
            /* sanity: whole cnt must be clean near used region */
        }
        if (!aborted && skipped != 1) { fprintf(stderr, "ERROR: cycle element with %d recurrent preimages\n", skipped); exit(3); }
        /* rotate: eps -> (eps_m, eps_1, ..., eps_{m-1}) */
        int last = e[m - 1];
        memmove(e + 1, e, sizeof(int) * (m - 1));
        e[0] = last;
    }
    R.size = nodes + (uint64_t)per; R.period = per; R.maxlevel = maxlevel; R.minlen = minlen; R.maxlen = maxlen;
    R.aborted = aborted; R.secs = (double)(clock() - t0) / CLOCKS_PER_SEC;
    free(e); free(lam); free(mu);
    (void)r;
    return R;
}

static int parse_word(const char *w, int *eps) {
    int m = 0;
    for (; *w; w++) {
        if (*w == 'B' || *w == 'b' || *w == '1') eps[m++] = 1;
        else if (*w == 'W' || *w == 'w' || *w == '0') eps[m++] = 0;
        else { fprintf(stderr, "bad letter %c\n", *w); exit(1); }
    }
    return m;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: bsorb neck WORD [budget] [levels] | bsorb all n [budget]\n"); return 1; }
    if (!strcmp(argv[1], "neck")) {
        static int eps[4096];
        int m = parse_word(argv[2], eps);
        if (argc > 3) budget = strtoull(argv[3], 0, 10);
        int r = 0; for (int i = 0; i < m; i++) r += eps[i];
        long n = (long)m * (m - 1) / 2 + r;
        Res R = orbit(eps, m);
        printf("word=%s m=%d r=%d n=%ld period=%d size=%llu maxlevel=%d minlen=%d maxlen=%d aborted=%d secs=%.3f\n",
               argv[2], m, r, n, R.period, (unsigned long long)R.size, R.maxlevel, R.minlen, R.maxlen, R.aborted, R.secs);
        if (argc > 4) {
            int upto = atoi(argv[4]); printf("levels:");
            for (int d = 0; d <= upto && d < MAXLEV; d++) printf(" %llu", (unsigned long long)levels[d]);
            printf("\n");
        }
        return 0;
    }
    if (!strcmp(argv[1], "all")) {
        long n = atol(argv[2]);
        if (argc > 3) budget = strtoull(argv[3], 0, 10);
        int m = 1; while ((long)(m + 1) * m / 2 <= n) m++;   /* largest m with C(m,2) <= n */
        int r = (int)(n - (long)m * (m - 1) / 2);
        if (m > 30) { fprintf(stderr, "m too large for all-mode\n"); return 1; }
        uint64_t total = 0; int nneck = 0;
        static int eps[64];
        for (uint64_t w = 0; w < (1ULL << m); w++) {
            if (__builtin_popcountll(w) != r) continue;
            /* word: eps_1..eps_m = bits m-1..0 ; canonical = least rotation as a string with W=0<B=1 */
            int isleast = 1;
            for (int s = 1; s < m; s++) {
                uint64_t rot = ((w << s) | (w >> (m - s))) & ((1ULL << m) - 1);
                if (rot < w) { isleast = 0; break; }
            }
            if (!isleast) continue;
            char word[65];
            for (int i = 0; i < m; i++) { eps[i] = (w >> (m - 1 - i)) & 1; word[i] = eps[i] ? 'B' : 'W'; }
            word[m] = 0;
            Res R = orbit(eps, m);
            printf("n=%ld m=%d r=%d neck=%s period=%d size=%llu aborted=%d\n", n, m, r, word, R.period,
                   (unsigned long long)R.size, R.aborted);
            total += R.size; nneck++;
        }
        printf("TOTAL n=%ld necklaces=%d sum=%llu\n", n, nneck, (unsigned long long)total);
        return 0;
    }
    return 1;
}
