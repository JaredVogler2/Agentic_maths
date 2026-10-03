/* clarbound: for each fullerene (buckygen -d planar_code on stdin) compute c' = min(C(G), cap) exactly,
   where C(G) is the Clar number and cap is given (argument).  Search: DFS over sets of pairwise disjoint
   hexagons in increasing index order; the family of resonant hexagon sets (G - V(S) has a perfect matching)
   is closed under subsets, so a node whose set is not resonant is pruned.  Perfect matching maintained
   incrementally with Edmonds' blossom algorithm (augmentation from each newly exposed vertex).
   Output: one line per graph "idx c'" to stdout only if c' <= report (argument), plus a histogram to stderr.
   With -w FILE, writes for each graph a witness: k, then k hexagons (6 vertex numbers each), then the
   partner array (n bytes), all as raw bytes. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 256
#define MAXF 140
static int n, adj[MAXN][3], nh, hexv[MAXF][6];
static unsigned char hexmask[MAXF][MAXN/8];
static int conflict[MAXF][MAXF];
static int alive[MAXN];

/* ---------- Edmonds blossom (e-maxx style) on vertices with alive[v]=1 ---------- */
static int match[MAXN], par[MAXN], base_[MAXN], q[MAXN], usedv[MAXN], blossom[MAXN];
static int lca(int a, int b) {
    static int seen[MAXN]; memset(seen, 0, sizeof(int)*n);
    for (;;) { a = base_[a]; seen[a] = 1; if (match[a] == -1) break; a = par[match[a]]; }
    for (;;) { b = base_[b]; if (seen[b]) return b; b = par[match[b]]; }
}
static void mark_path(int v, int b, int child) {
    while (base_[v] != b) {
        blossom[base_[v]] = blossom[base_[match[v]]] = 1;
        par[v] = child; child = match[v]; v = par[match[v]];
    }
}
static int find_path(int root) {
    memset(usedv, 0, sizeof(int)*n);
    for (int i = 0; i < n; i++) { par[i] = -1; base_[i] = i; }
    usedv[root] = 1; int qh = 0, qt = 0; q[qt++] = root;
    while (qh < qt) {
        int v = q[qh++];
        for (int k = 0; k < 3; k++) {
            int to = adj[v][k];
            if (!alive[to]) continue;
            if (base_[v] == base_[to] || match[v] == to) continue;
            if (to == root || (match[to] != -1 && par[match[to]] != -1)) {
                int cb = lca(v, to);
                memset(blossom, 0, sizeof(int)*n);
                mark_path(v, cb, to); mark_path(to, cb, v);
                for (int i = 0; i < n; i++)
                    if (alive[i] && blossom[base_[i]]) {
                        base_[i] = cb;
                        if (!usedv[i]) { usedv[i] = 1; q[qt++] = i; }
                    }
            } else if (par[to] == -1) {
                par[to] = v;
                if (match[to] == -1) return to;
                to = match[to]; usedv[to] = 1; q[qt++] = to;
            }
        }
    }
    return -1;
}
static int augment_from(int root) {
    int v = find_path(root);
    if (v == -1) return 0;
    while (v != -1) { int pv = par[v], ppv = match[pv]; match[v] = pv; match[pv] = v; v = ppv; }
    return 1;
}
/* --------------------------------------------------------------------------------- */
static int cap, best, bestset[MAXF], cur[MAXF], bestmatch[MAXN];
static long long nodes;
static void dfs(int depth, int start) {
    nodes++;
    if (depth > best) { best = depth; memcpy(bestset, cur, sizeof(int)*depth); memcpy(bestmatch, match, sizeof(int)*n); }
    if (best >= cap) return;
    for (int h = start; h < nh && best < cap; h++) {
        int ok = 1;
        for (int j = 0; j < depth; j++) if (conflict[h][cur[j]]) { ok = 0; break; }
        if (!ok) continue;
        int saved[MAXN]; memcpy(saved, match, sizeof(int)*n);
        int freed[6], nf = 0;
        for (int t = 0; t < 6; t++) alive[hexv[h][t]] = 0;
        for (int t = 0; t < 6; t++) {
            int u = hexv[h][t], w = match[u];
            match[u] = -1;
            if (w != -1 && alive[w]) { match[w] = -1; freed[nf++] = w; }
        }
        int good = 1;
        for (int t = 0; t < nf && good; t++) if (match[freed[t]] == -1) good = augment_from(freed[t]);
        if (good) { cur[depth] = h; dfs(depth + 1, h + 1); }
        for (int t = 0; t < 6; t++) alive[hexv[h][t]] = 1;
        memcpy(match, saved, sizeof(int)*n);
    }
}
int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: clarbound cap report [-w witnessfile] < planar_code\n"); return 1; }
    cap = atoi(argv[1]); int report = atoi(argv[2]);
    FILE *wf = NULL; if (argc >= 5 && !strcmp(argv[3], "-w")) wf = fopen(argv[4], "wb");
    char hdr[15]; if (fread(hdr, 1, 15, stdin) != 15 || memcmp(hdr, ">>planar_code<<", 15)) { fprintf(stderr, "bad header\n"); return 1; }
    long long hist[64] = {0}, idx = 0, totnodes = 0;
    int c;
    while ((c = getchar()) != EOF) {
        n = c;
        for (int u = 0; u < n; u++) {
            int d = 0, x;
            while ((x = getchar()) != 0) { if (d >= 3) { fprintf(stderr, "not cubic\n"); return 1; } adj[u][d++] = x - 1; }
            if (d != 3) { fprintf(stderr, "not cubic\n"); return 1; }
        }
        /* faces */
        static int used[MAXN][3];
        memset(used, 0, sizeof(used)); nh = 0; int nf5 = 0, nfaces = 0;
        for (int u = 0; u < n; u++) for (int k = 0; k < 3; k++) if (!used[u][k]) {
            int fv[16], len = 0, a = u, ka = k;
            while (!used[a][ka]) {
                used[a][ka] = 1; if (len >= 16) { fprintf(stderr, "face too long\n"); return 1; }
                fv[len++] = a;
                int b = adj[a][ka], kb = 0; while (adj[b][kb] != a) kb++;
                int kn = (kb + 1) % 3; a = b; ka = kn;
            }
            nfaces++;
            if (len == 5) nf5++;
            else if (len == 6) { memcpy(hexv[nh], fv, sizeof(fv[0])*6); nh++; }
            else { fprintf(stderr, "face of length %d\n", len); return 1; }
        }
        if (nf5 != 12 || nfaces != n/2 + 2) { fprintf(stderr, "not a fullerene\n"); return 1; }
        for (int i = 0; i < nh; i++) { memset(hexmask[i], 0, sizeof(hexmask[i])); for (int t = 0; t < 6; t++) hexmask[i][hexv[i][t] >> 3] |= 1 << (hexv[i][t] & 7); }
        for (int i = 0; i < nh; i++) for (int j = 0; j < nh; j++) { int cf = 0; for (int b = 0; b < MAXN/8; b++) if (hexmask[i][b] & hexmask[j][b]) { cf = 1; break; } conflict[i][j] = cf; }
        /* initial perfect matching of G */
        for (int i = 0; i < n; i++) { alive[i] = 1; match[i] = -1; }
        for (int i = 0; i < n; i++) if (match[i] == -1) for (int k = 0; k < 3; k++) if (match[adj[i][k]] == -1) { match[i] = adj[i][k]; match[adj[i][k]] = i; break; }
        for (int i = 0; i < n; i++) if (match[i] == -1 && !augment_from(i)) { fprintf(stderr, "no perfect matching?!\n"); return 1; }
        best = -1; nodes = 0; dfs(0, 0);
        totnodes += nodes;
        hist[best]++;
        if (best <= report) printf("%lld %d\n", idx, best);
        if (wf) {
            unsigned char buf[1 + 6*MAXF + MAXN]; int p = 0; buf[p++] = best;
            for (int j = 0; j < best; j++) for (int t = 0; t < 6; t++) buf[p++] = hexv[bestset[j]][t];
            for (int i = 0; i < n; i++) buf[p++] = bestmatch[i] < 0 ? 255 : bestmatch[i];
            fwrite(buf, 1, p, wf);
        }
        idx++;
    }
    fprintf(stderr, "graphs=%lld cap=%d nodes=%lld hist:", idx, cap, totnodes);
    for (int i = 0; i < 64; i++) if (hist[i]) fprintf(stderr, " %d:%lld", i, hist[i]);
    fprintf(stderr, "\n");
    if (wf) fclose(wf);
    return 0;
}
