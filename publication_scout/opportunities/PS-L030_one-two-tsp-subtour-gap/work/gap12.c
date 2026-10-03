/* gap12.c -- integrality gap of the subtour LP for the 1,2-TSP, per vertex of the subtour polytope.
 *
 * For a vertex x of S^n and a set E1 of cost-1 edges (all other edges cost 2):
 *     ratio(x,E1) = OPT(E1) / c.x = (2n - F(E1)) / (2n - x(E1)),
 * where F(E1) = n if E1 contains a Hamiltonian cycle, else the maximum number of edges of a linear forest in E1.
 * gap_n = max over vertices x and E1 of ratio(x,E1); only E1 within supp(x) matter (edges with x_e = 0 can only lower
 * OPT when made cost 1).
 *
 * Mode Z (exact, small support): enumerate all 2^m subsets E1 of supp(x); F by a subset-max (zeta) transform over
 *   linear forests and Hamiltonian cycles of supp(x).  Prints the exact max ratio per vertex class and overall.
 * Mode B (threshold p/q): depth-first branch and bound over the support edges (include/exclude), using a greedy
 *   linear forest as a lower bound on F; every surviving leaf is resolved with an exact DP for F.  Reports every vertex
 *   with some E1 of ratio >= p/q, the exact ratio found, and the maximum.  Pruning is sound: final F >= greedy LB of
 *   the included edges, and x(E1) <= x(included) + x(undecided).
 *
 * Input: Boyd format (CHP 2026 bonndata files vertices<n>.txt, n <= 15): comment lines start with 'c'; each other
 * line lists x_e as fractions a/b in edge order 1-2,1-3,...,(n-1)-n.
 * Usage: gap12 Z n file [start step]     |   gap12 B n p q file [start step]
 *   (start step: process only vertices with index % step == start, for sharding)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 16
#define MAXM 40
typedef long long ll;

static int n, m;
static int eu[MAXM], ev[MAXM];
static ll xD[MAXM], D;           /* scaled x values, common denominator */
static char mode;
static ll P, Q;                  /* threshold p/q */

static ll gcdll(ll a, ll b) { while (b) { ll t = a % b; a = b; b = t; } return a < 0 ? -a : a; }

/* exact F(E1) for an edge mask over the support: min number of paths covering V (pc), F = n - pc, or n if Ham cycle */
static int adjm[MAXN];
static unsigned char *dpbuf; /* dp[S*n+v] = min #paths covering S, current path ending at v (255 = inf) */
static int exactF(uint64_t mask) {
    int i, v, u;
    for (i = 0; i < n; i++) adjm[i] = 0;
    for (i = 0; i < m; i++) if (mask >> i & 1) { adjm[eu[i]] |= 1 << ev[i]; adjm[ev[i]] |= 1 << eu[i]; }
    int full = (1 << n) - 1;
    /* Hamiltonian cycle test: paths from vertex 0 */
    {
        static uint32_t *hp = NULL; /* hp[S] = bitset of v such that a path 0..v covers S (0 in S) */
        if (!hp) hp = malloc(sizeof(uint32_t) << MAXN);
        for (int S = 0; S <= full; S++) hp[S] = 0;
        hp[1] = 1;
        for (int S = 1; S <= full; S += 2) {
            uint32_t ends = hp[S];
            if (!ends) continue;
            for (v = 0; v < n; v++) if (ends >> v & 1) {
                int nb = adjm[v] & ~S;
                while (nb) { u = __builtin_ctz(nb); nb &= nb - 1; hp[S | 1 << u] |= 1u << u; }
            }
        }
        if (n >= 3 && (hp[full] & adjm[0])) return n;
    }
    unsigned char *dp = dpbuf;
    memset(dp, 255, (size_t)(full + 1) * n);
    for (v = 0; v < n; v++) dp[(1 << v) * n + v] = 1;
    for (int S = 1; S <= full; S++) {
        for (v = 0; v < n; v++) {
            unsigned char c = dp[S * n + v];
            if (c == 255) continue;
            int nb = adjm[v] & ~S;
            while (nb) { u = __builtin_ctz(nb); nb &= nb - 1; int T = S | 1 << u; if (dp[T * n + u] > c) dp[T * n + u] = c; }
            int fr = full & ~S;
            while (fr) { u = __builtin_ctz(fr); fr &= fr - 1; int T = S | 1 << u; if (dp[T * n + u] > c + 1) dp[T * n + u] = c + 1; }
        }
    }
    int best = 255;
    for (v = 0; v < n; v++) if (dp[full * n + v] < best) best = dp[full * n + v];
    return n - best;
}

/* ---------------- mode Z ---------------- */
static signed char *val; static int *xs;
static void modeZ(ll *bestNum, ll *bestDen, uint64_t *bestMask) {
    uint64_t N = 1ULL << m, S;
    /* val[S]: |S| if linear forest, n if Hamiltonian cycle, -1 otherwise.  ends tracked by walking. */
    val[0] = 0; xs[0] = 0;
    for (S = 1; S < N; S++) {
        int top = 63 - __builtin_clzll(S);
        uint64_t Sp = S & ~(1ULL << top);
        xs[S] = xs[Sp] + (int)xD[top];
        if (val[Sp] < 0 || val[Sp] == n) { val[S] = -1; continue; }
        if (val[Sp] == n && 0) {}
        int u = eu[top], v = ev[top];
        int du = 0, dv = 0, i;
        int adj[MAXN][2]; int deg[MAXN]; memset(deg, 0, sizeof deg);
        for (i = 0; i < top; i++) if (Sp >> i & 1) { adj[eu[i]][deg[eu[i]]++] = ev[i]; adj[ev[i]][deg[ev[i]]++] = eu[i]; }
        du = deg[u]; dv = deg[v];
        if (du >= 2 || dv >= 2) { val[S] = -1; continue; }
        /* walk from u along its path to the other end */
        int prev = -1, cur = u, same = 0;
        while (1) {
            if (cur == v) { same = 1; break; }
            int nx = -1;
            for (i = 0; i < deg[cur]; i++) if (adj[cur][i] != prev) { nx = adj[cur][i]; break; }
            if (nx < 0) break;
            prev = cur; cur = nx;
        }
        if (!same) val[S] = val[Sp] + 1;
        else if (val[Sp] == n - 1) val[S] = n;  /* closes a Hamiltonian path */
        else val[S] = -1;
    }
    for (int b = 0; b < m; b++) {
        uint64_t bit = 1ULL << b;
        for (S = 0; S < N; S++) if ((S & bit) && val[S ^ bit] > val[S]) val[S] = val[S ^ bit];
    }
    for (S = 0; S < N; S++) {
        ll num = (ll)(2 * n - val[S]) * D, den = 2 * n * D - xs[S];
        if (num * *bestDen > *bestNum * den) { *bestNum = num; *bestDen = den; *bestMask = S; }
    }
}

/* ---------------- mode B ---------------- */
static int ord[MAXM];       /* edges in DFS order */
static ll suffixX[MAXM + 1];
static int degL[MAXN], other[MAXN]; /* greedy linear forest: degree, other endpoint of path (for endpoints) */
static int LBsize, LBham;
static ll foundNum, foundDen; static uint64_t foundMask; static long long nodes, leaves, exacts;
static void dfs(int i, uint64_t in, ll xin) {
    nodes++;
    /* bound: F >= LB, x(E1) <= xin + suffixX[i]; prune if (2n-LB)/(2n-(xin+suf)) < P/Q */
    int LB = LBham ? n : LBsize;
    ll num = (ll)(2 * n - LB) * D, den = 2 * n * D - (xin + suffixX[i]);
    if (num * Q < P * den) return;
    if (i == m) {
        leaves++;
        exacts++;
        int F = exactF(in);
        ll nu = (ll)(2 * n - F) * D, de = 2 * n * D - xin;
        if (nu * Q >= P * de) {
            if (foundDen == 0 || nu * foundDen > foundNum * de) { foundNum = nu; foundDen = de; foundMask = in; }
        }
        return;
    }
    int e = ord[i], u = eu[e], v = ev[e];
    /* include e */
    {
        int added = 0, hamclose = 0, ou = 0, ov = 0;
        if (!LBham && degL[u] < 2 && degL[v] < 2) {
            if (other[u] != v) {
                ou = other[u]; ov = other[v];
                other[ou] = ov; other[ov] = ou; degL[u]++; degL[v]++; LBsize++; added = 1;
            } else if (LBsize == n - 1) { LBham = 1; hamclose = 1; }
        }
        dfs(i + 1, in | (1ULL << e), xin + xD[e]);
        if (added) { degL[u]--; degL[v]--; LBsize--; other[ou] = u; other[ov] = v; other[u] = ou; other[v] = ov; }
        if (hamclose) LBham = 0;
    }
    /* exclude e */
    dfs(i + 1, in, xin);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage\n"); return 1; }
    mode = argv[1][0]; n = atoi(argv[2]);
    const char *fn; int ai;
    if (mode == 'Z') { fn = argv[3]; ai = 4; } else { P = atoll(argv[3]); Q = atoll(argv[4]); fn = argv[5]; ai = 6; }
    long start = 0, step = 1;
    if (argc > ai + 1) { start = atol(argv[ai]); step = atol(argv[ai + 1]); }
    FILE *f = fopen(fn, "r"); if (!f) { perror(fn); return 1; }
    dpbuf = malloc((size_t)n << n);
    int NE = n * (n - 1) / 2;
    char *line = malloc(1 << 16);
    ll gNum = 0, gDen = 1; long gIdx = -1; long idx = -1, processed = 0, hits = 0, maxm = 0;
    ll a[MAXN * MAXN], b[MAXN * MAXN];
    if (mode == 'Z') { val = malloc(1 << 23); xs = malloc(sizeof(int) << 23); }
    while (fgets(line, 1 << 16, f)) {
        if (line[0] == 'c' || line[0] == '\n') continue;
        idx++;
        if (idx % step != start) continue;
        char *p = line; int k;
        for (k = 0; k < NE; k++) { a[k] = strtoll(p, &p, 10); if (*p != '/') { fprintf(stderr, "parse\n"); return 1; } p++; b[k] = strtoll(p, &p, 10); }
        /* support edges, common denominator */
        D = 1; m = 0;
        for (k = 0; k < NE; k++) if (a[k]) { ll g = gcdll(a[k], b[k]); a[k] /= g; b[k] /= g; D = D / gcdll(D, b[k]) * b[k]; }
        int i, j; k = 0;
        int degchk[MAXN]; ll degx[MAXN]; memset(degx, 0, sizeof degx); memset(degchk, 0, sizeof degchk);
        for (i = 0; i < n; i++) for (j = i + 1; j < n; j++, k++) if (a[k]) {
            if (m >= MAXM) { fprintf(stderr, "too many edges\n"); return 1; }
            eu[m] = i; ev[m] = j; xD[m] = a[k] * (D / b[k]); degx[i] += xD[m]; degx[j] += xD[m]; m++;
        }
        for (i = 0; i < n; i++) if (degx[i] != 2 * D) { fprintf(stderr, "degree check failed at vertex %ld\n", idx); return 1; }
        if (m > maxm) maxm = m;
        processed++;
        ll bn = 0, bd = 1; uint64_t bm = 0;
        if (mode == 'Z') {
            if (m > 23) { fprintf(stderr, "m too large for Z\n"); return 1; }
            modeZ(&bn, &bd, &bm);
        } else {
            /* order: decreasing x (ties by index) */
            for (i = 0; i < m; i++) ord[i] = i;
            for (i = 0; i < m; i++) for (j = i + 1; j < m; j++) if (xD[ord[j]] > xD[ord[i]]) { int t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
            suffixX[m] = 0; for (i = m - 1; i >= 0; i--) suffixX[i] = suffixX[i + 1] + xD[ord[i]];
            for (i = 0; i < n; i++) { degL[i] = 0; other[i] = i; }
            LBsize = 0; LBham = 0; foundNum = 0; foundDen = 0; foundMask = 0;
            dfs(0, 0, 0);
            if (foundDen) { bn = foundNum; bd = foundDen; bm = foundMask; hits++; }
        }
        if (bd && bn) {
            ll g = gcdll(bn, bd); bn /= g; bd /= g;
            if (mode == 'Z' || 1) {
                /* print vertex index, ratio, E1 as edge list (1-based) */
                if (mode == 'B' || (bn * Q >= P * bd && Q)) {}
                if (bn * gDen > gNum * bd) { gNum = bn; gDen = bd; gIdx = idx; }
                if (mode == 'B') {
                    printf("HIT idx=%ld ratio=%lld/%lld E1=", idx, bn, bd);
                    for (i = 0; i < m; i++) if (bm >> i & 1) printf("%d-%d,", eu[i] + 1, ev[i] + 1);
                    printf("\n");
                } else {
                    printf("V idx=%ld m=%d D=%lld ratio=%lld/%lld E1=", idx, m, D, bn, bd);
                    for (i = 0; i < m; i++) if (bm >> i & 1) printf("%d-%d,", eu[i] + 1, ev[i] + 1);
                    printf("\n");
                }
            }
        }
        if (processed % 20000 == 0) { fprintf(stderr, "processed %ld idx %ld nodes %lld\n", processed, idx, nodes); fflush(stdout); }
    }
    if (mode == 'Z')
        printf("SUMMARY mode=Z n=%d vertices_checked=%ld max_support_edges=%ld max_ratio=%lld/%lld at idx=%ld\n", n, processed, maxm, gNum, gDen, gIdx);
    else
        printf("SUMMARY mode=B n=%d threshold=%lld/%lld vertices_checked=%ld max_support_edges=%ld vertices_with_ratio_ge_threshold=%ld max_ratio_found=%lld/%lld at idx=%ld bb_nodes=%lld exact_leaf_evals=%lld\n",
               n, P, Q, processed, maxm, hits, gNum, gDen, gIdx, nodes, exacts);
    return 0;
}
