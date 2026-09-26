/* hypo_check.c -- exact Hamiltonicity / hypohamiltonicity checker (T2-N03 pilot, 2026-09-26)
 *
 * Input : graph6 lines on stdin (n <= 62).
 * Modes :
 *   -f   filter mode: writes to stdout the graph6 of every hypohamiltonian input graph;
 *        statistics to stderr (graphs read, Hamiltonian, non-Hamiltonian, hypohamiltonian, DFS nodes).
 *   -c   certificate mode: for every input graph prints whether G is Hamiltonian (with an explicit cycle if so)
 *        and, for every vertex v, an explicit Hamiltonian cycle of G - v (or "NONE").
 * Method: depth-first search for a Hamiltonian cycle from a fixed start vertex of minimum degree, with the
 *   pruning rule of Jooyandeh et al. (JGT 2017, Sec. 3): an unvisited vertex needs >= 2 neighbours that are
 *   unvisited or path end-points. The search is exhaustive, so "no cycle" is a proof of non-Hamiltonicity
 *   (modulo program correctness; cross-checked independently by verify_certificates.py using OR-tools CP-SAT).
 * Build : gcc -O2 -o hypo_check hypo_check.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 62
typedef uint64_t set;
#define BIT(i) (((set)1) << (i))

static int n;
static set adj[MAXN];
static set alive, onpath;
static int path[MAXN], plen, nalive, start;
static long long nodes;

static int dfs(int end) {
    nodes++;
    if (plen == nalive) return (int)((adj[end] >> start) & 1);
    set unv = alive & ~onpath;
    set t = unv;
    while (t) {
        int u = __builtin_ctzll(t); t &= t - 1;
        int c = __builtin_popcountll(adj[u] & unv);
        if ((adj[u] >> start) & 1) c++;
        if (end != start && ((adj[u] >> end) & 1)) c++;
        if (c < 2) return 0;
    }
    set cand = adj[end] & unv;
    while (cand) {
        int w = __builtin_ctzll(cand); cand &= cand - 1;
        path[plen++] = w; onpath |= BIT(w);
        if (dfs(w)) return 1;
        plen--; onpath &= ~BIT(w);
    }
    return 0;
}

/* Hamiltonian cycle in the subgraph induced by 'live'; returns 1 and leaves the cycle in path[0..plen-1]. */
static int ham(set live) {
    alive = live; nalive = __builtin_popcountll(live);
    if (nalive < 3) return 0;
    int best = -1, bd = 1000;
    for (int i = 0; i < n; i++) if ((live >> i) & 1) {
        int d = __builtin_popcountll(adj[i] & live);
        if (d < 2) return 0;
        if (d < bd) { bd = d; best = i; }
    }
    start = best; plen = 1; path[0] = start; onpath = BIT(start);
    return dfs(start);
}

static int readg6(const char *s) {
    int len = (int)strlen(s);
    while (len > 0 && (s[len - 1] == '\n' || s[len - 1] == '\r')) len--;
    if (len == 0) return 0;
    if (s[0] == '>') return -1;
    n = s[0] - 63;
    if (n < 1 || n > MAXN) return -1;
    for (int i = 0; i < n; i++) adj[i] = 0;
    int k = 0, p = 1;
    for (int j = 1; j < n; j++)
        for (int i = 0; i < j; i++) {
            int byte = p + k / 6, bit = 5 - (k % 6);
            if (byte >= len) return -1;
            if (((s[byte] - 63) >> bit) & 1) { adj[i] |= BIT(j); adj[j] |= BIT(i); }
            k++;
        }
    return 1;
}

int main(int argc, char **argv) {
    int mode = (argc > 1 && strcmp(argv[1], "-c") == 0) ? 'c' : 'f';
    static char line[8192];
    long long nread = 0, nham = 0, nnon = 0, nhypo = 0;
    set all;
    while (fgets(line, sizeof line, stdin)) {
        int r = readg6(line);
        if (r <= 0) continue;
        nread++;
        all = (n == 64) ? ~(set)0 : (BIT(n) - 1);
        long long nd0 = nodes;
        int h = ham(all);
        if (mode == 'c') {
            int m = 0; for (int i = 0; i < n; i++) m += __builtin_popcountll(adj[i]);
            printf("graph %lld n=%d m=%d hamiltonian=%d dfs_nodes=%lld", nread, n, m / 2, h, nodes - nd0);
            if (h) { printf(" cycle:"); for (int i = 0; i < plen; i++) printf(" %d", path[i]); }
            printf("\n");
            int ok = 1;
            for (int v = 0; v < n; v++) {
                int hv = ham(all & ~BIT(v));
                printf("  G-%d:", v);
                if (hv) for (int i = 0; i < plen; i++) printf(" %d", path[i]); else { printf(" NONE"); ok = 0; }
                printf("\n");
            }
            printf("  verdict: %s\n", (!h && ok) ? "HYPOHAMILTONIAN" : "not hypohamiltonian");
            continue;
        }
        if (h) { nham++; continue; }
        nnon++;
        int ok = 1;
        for (int v = 0; v < n && ok; v++) if (!ham(all & ~BIT(v))) ok = 0;
        if (ok) { nhypo++; fputs(line, stdout); }
    }
    fprintf(stderr, "read=%lld hamiltonian=%lld nonhamiltonian=%lld hypohamiltonian=%lld dfs_nodes=%lld\n",
            nread, nham, nnon, nhypo, nodes);
    return 0;
}
