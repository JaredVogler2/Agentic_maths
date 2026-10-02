/* Independent exhaustive check (no CP-SAT, no LP): does [1,n] have an IRDCS all of whose classes have 2 or 3
   points?  DFS on the smallest uncovered point x, which must be the first point of its class (all smaller points
   are already covered), so x <= d.  Prints FEASIBLE with one cover, or INFEASIBLE with the node count. */
#include <stdio.h>
#include <stdlib.h>
static int n, cov[512], used[512], A[512], D[512], depth; static long long nodes;
static int rec(void) {
    nodes++;
    int x = 1; while (x <= n && cov[x]) x++;
    if (x > n) return 1;
    for (int d = (x < 2 ? 2 : x); d < n; d++) {   /* moduli >= 2 */
        if (used[d]) continue;
        int h = 0, ok = 1;
        for (int p = x; p <= n; p += d) { h++; if (cov[p]) { ok = 0; break; } }
        if (!ok || h < 2 || h > 3) continue;
        for (int p = x; p <= n; p += d) cov[p] = 1;
        used[d] = 1; A[depth] = x; D[depth] = d; depth++;
        if (rec()) return 1;
        depth--; used[d] = 0;
        for (int p = x; p <= n; p += d) cov[p] = 0;
    }
    return 0;
}
int main(int argc, char **argv) {
    for (int i = 1; i < argc; i++) {
        n = atoi(argv[i]); nodes = 0; depth = 0;
        for (int j = 0; j < 512; j++) cov[j] = used[j] = 0;
        int r = rec();
        printf("%d %s nodes=%lld", n, r ? "FEASIBLE" : "INFEASIBLE", nodes);
        if (r) { printf(" cover="); for (int k = 0; k < depth; k++) printf("[%d,%d]", A[k], D[k]); }
        printf("\n"); fflush(stdout);
    }
    return 0;
}
