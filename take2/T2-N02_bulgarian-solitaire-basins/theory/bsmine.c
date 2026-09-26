/* bsmine.c -- T2-N02 theory: instrumented backward DFS (derived from ../../SCOUTING/pilots/T2-N02/bsorb.c).
 * For the orbit of necklace WORD it reports, per cycle element and per non-cycle first move:
 *   - subtree size, and
 *   - how many moves in that subtree play a "new" part (a part created as a 1-part during the path,
 *     i.e. not a part of the cycle element itself).  The claim tested is NEWPLAY = 0 everywhere.
 * Shifted coordinates: every stored value is (actual value - depth); parts of the cycle element have
 * shifted value >= 1 at depth 0; a part created at depth d has shifted value 1 - d <= 0.
 * usage: bsmine WORD [budget]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define BASE 300000
#define CSIZE 330000
static int32_t cnt[CSIZE];
static int D, len, hi;
static uint64_t nodes, newplays, budget = UINT64_MAX;
static int aborted;
static void dfs(void) {
    nodes++;
    if (nodes > budget) { aborted = 1; return; }
    int thr = (len - 1) - D + BASE; if (thr < 0) thr = 0;
    const int savehi = hi, savelen = len;
    for (int idx = savehi; idx >= thr; idx--) {
        if (cnt[idx] == 0) continue;
        int c = idx - BASE + D, e = c - (savelen - 1);
        if (idx - BASE <= 0) newplays++;
        cnt[idx]--; D++;
        int oneidx = 1 - D + BASE; cnt[oneidx] += e; len = c;
        if (idx == savehi && cnt[idx] == 0) { int h = idx - 1; while (h >= 0 && cnt[h] == 0) h--; hi = h; } else hi = savehi;
        dfs();
        cnt[oneidx] -= e; D--; cnt[idx]++; len = savelen; hi = savehi;
        if (aborted) return;
    }
}
int main(int argc, char **argv) {
    static int eps[4096]; int m = 0;
    for (const char *w = argv[1]; *w; w++) eps[m++] = (*w == 'B' || *w == '1');
    if (argc > 2) budget = strtoull(argv[2], 0, 10);
    int per = m;
    for (int d = 1; d <= m; d++) if (m % d == 0) { int ok = 1; for (int i = 0; i < m; i++) if (eps[i] != eps[(i + d) % m]) { ok = 0; break; } if (ok) { per = d; break; } }
    uint64_t total = per, totnew = 0;
    int e[4096]; memcpy(e, eps, sizeof(int) * m);
    for (int s = 0; s < per; s++) {
        int lam[4096], L = 0;
        for (int i = 1; i <= m; i++) { int v = (m - i) + e[i - 1]; if (v > 0) lam[L++] = v; }
        /* predecessor on the cycle: rotate eps back: eps' = (e_2..e_m, e_1); its partition */
        int pe[4096]; for (int i = 0; i < m; i++) pe[i] = e[(i + 1) % m];
        int pl[4096], PL = 0; for (int i = 1; i <= m; i++) { int v = (m - i) + pe[i - 1]; if (v > 0) pl[PL++] = v; }
        /* load lambda at depth 0 */
        memset(cnt, 0, sizeof cnt); D = 0; len = L; hi = -1;
        for (int t = 0; t < L; t++) { cnt[lam[t] + BASE]++; if (lam[t] + BASE > hi) hi = lam[t] + BASE; }
        printf("cycle element %d: eps=", s); for (int i = 0; i < m; i++) putchar(e[i] ? 'B' : 'W');
        printf(" L=%d parts:", L); for (int t = 0; t < L; t++) printf(" %d", lam[t]); printf("\n");
        uint64_t Tl = 1;
        int savehi = hi;
        for (int idx = savehi; idx >= (L - 1) + BASE; idx--) {
            if (cnt[idx] == 0) continue;
            int c = idx - BASE, ee = c - (L - 1);
            /* child partition: parts+1 except one copy of c, plus ee ones; is it the predecessor? */
            int ch[8192], CL = 0; int skipped = 0;
            for (int t = 0; t < L; t++) { if (!skipped && lam[t] == c) { skipped = 1; continue; } ch[CL++] = lam[t] + 1; }
            for (int t = 0; t < ee; t++) ch[CL++] = 1;
            int iscyc = (CL == PL); for (int t = 0; iscyc && t < CL; t++) if (ch[t] != pl[t]) iscyc = 0;
            if (iscyc) { printf("   play %d -> cycle predecessor\n", c); continue; }
            nodes = 0; newplays = 0; aborted = 0;
            cnt[idx]--; D = 1; int oneidx = 1 - D + BASE; cnt[oneidx] += ee; len = c;
            if (idx == savehi && cnt[idx] == 0) { int h = idx - 1; while (h >= 0 && cnt[h] == 0) h--; hi = h; } else hi = savehi;
            dfs();
            cnt[oneidx] -= ee; D = 0; cnt[idx]++; len = L; hi = savehi;
            printf("   play %d -> subtree size %llu newplays %llu%s\n", c, (unsigned long long)nodes, (unsigned long long)newplays, aborted ? " ABORTED" : "");
            Tl += nodes; totnew += newplays;
        }
        printf("   T(element) = %llu\n", (unsigned long long)Tl);
        total += Tl - 1;
        int last = e[m - 1]; memmove(e + 1, e, sizeof(int) * (m - 1)); e[0] = last;
    }
    printf("TOTAL size=%llu newplays=%llu\n", (unsigned long long)total, (unsigned long long)totnew);
    return 0;
}
