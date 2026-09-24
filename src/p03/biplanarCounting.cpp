#include "biplanarCounting.hpp"
#include <cstdio>
#include <cstdlib>
void BiplanarCountingChecker::checkProperty(const adjacency_matrix_t &matrix)
{
    int n = (int)matrix.size();
    if (n > 31) { fprintf(stderr, "BiplanarCountingChecker: n > 31 not supported\n"); exit(1); }
    std::vector<unsigned> adj(n, 0);
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (i != j && matrix[i][j] == truth_value_true) adj[i] |= 1u << j;
    unsigned full = (1u << n) - 1;
    int bestKind = 0; unsigned bestA = 0, bestB = 0; int bestSize = 1 << 30;
    for (unsigned A = 1; A <= full; A++) {
        int a = __builtin_popcount(A);
        if (a >= 3) {
            int e2 = 0;
            for (int v = 0; v < n; v++) if (A >> v & 1) e2 += __builtin_popcount(adj[v] & A);
            int e = e2 / 2;
            if (e > 6 * a - 12 && e < bestSize) { bestKind = 1; bestA = A; bestB = 0; bestSize = e; }
        }
        // bipartite: optimal partner B = vertices outside A with >= 5 neighbours in A
        int val = -4 * a + 8, cnt = 0, b = 0; unsigned B = 0;
        for (int v = 0; v < n; v++) if (!(A >> v & 1)) { int d = __builtin_popcount(adj[v] & A); if (d > 4) { val += d - 4; cnt += d; B |= 1u << v; b++; } }
        if (a + b >= 3 && val > 0 && cnt < bestSize) { bestKind = 2; bestA = A; bestB = B; bestSize = cnt; }
    }
    if (!bestKind) return;
    violations++;
    forbidden_graph_t fg;
    if (bestKind == 1) {
        for (int u = 0; u < n; u++) if (bestA >> u & 1) for (int v = u + 1; v < n; v++) if ((bestA >> v & 1) && (adj[u] >> v & 1))
            fg.push_back(std::make_pair(truth_value_true, std::make_pair(u, v)));
    } else {
        for (int u = 0; u < n; u++) if (bestA >> u & 1) for (int v = 0; v < n; v++) if ((bestB >> v & 1) && (adj[u] >> v & 1))
            fg.push_back(std::make_pair(truth_value_true, std::make_pair(std::min(u, v), std::max(u, v))));
    }
    throw fg;
}
