/* Canonical (lexicographically smallest) general face spiral for each fullerene (buckygen -d planar code, stdin).
   Same algorithm as verification/spiral.py (used only for isomer labels n:p).  Prints the 12 pentagon positions. */
#include <stdio.h>
#include <string.h>
#define MAXN 256
#define MAXF 130
int n, adj[MAXN][3], F, fsize[MAXF], drot[MAXF][6];
int main(void) {
    char hdr[15]; if (fread(hdr, 1, 15, stdin) != 15) return 1;
    int c;
    while ((c = getchar()) != EOF) {
        n = c;
        for (int u = 0; u < n; u++) { int d = 0, x; while ((x = getchar()) != 0) adj[u][d++] = x - 1; }
        static int facof[MAXN][3]; static int fv[MAXF][6];
        memset(facof, -1, sizeof(facof)); F = 0;
        for (int u = 0; u < n; u++) for (int k = 0; k < 3; k++) if (facof[u][k] < 0) {
            int a = u, ka = k, len = 0;
            while (facof[a][ka] < 0) {
                facof[a][ka] = F; fv[F][len++] = a;
                int b = adj[a][ka], kb = 0; while (adj[b][kb] != a) kb++;
                a = b; ka = (kb + 1) % 3;
            }
            fsize[F++] = len;
        }
        /* dual rotation: for face f with vertices fv[f][j] (half-edge fv[j]->fv[j+1] belongs to f),
           neighbour across that edge = face of half-edge fv[j+1]->fv[j] */
        for (int f = 0; f < F; f++) for (int j = 0; j < fsize[f]; j++) {
            int a = fv[f][j], b = fv[f][(j + 1) % fsize[f]], kb = 0;
            while (adj[b][kb] != a) kb++;
            drot[f][j] = facof[b][kb];
        }
        int best[12]; int have = 0;
        for (int f1 = 0; f1 < F; f1++) for (int j = 0; j < fsize[f1]; j++) for (int d = -1; d <= 1; d += 2) {
            int s[MAXF], vis[MAXF] = {0}, len = 2, aidx = 0, ok = 1;
            s[0] = f1; s[1] = drot[f1][j]; vis[s[0]] = vis[s[1]] = 1;
            int pent[12], np = 0, worse = 0;
            for (int t = 0; t < 2; t++) if (fsize[s[t]] == 5) pent[np++] = t + 1;
            while (len < F && ok) {
                for (;;) { int a = s[aidx], full = 1; for (int q = 0; q < fsize[a]; q++) if (!vis[drot[a][q]]) { full = 0; break; } if (!full) break; aidx++; }
                int a = s[aidx], last = s[len - 1], p = -1;
                for (int q = 0; q < fsize[a]; q++) if (drot[a][q] == last) p = q;
                if (p < 0) { ok = 0; break; }
                int nx = drot[a][((p + d) % fsize[a] + fsize[a]) % fsize[a]];
                if (vis[nx]) { ok = 0; break; }
                vis[nx] = 1; s[len++] = nx;
                if (fsize[nx] == 5) {
                    pent[np] = len;
                    if (have && !worse) { /* early exit if already lexicographically larger */
                        int cmp = 0; for (int q = 0; q <= np; q++) { if (pent[q] != best[q]) { cmp = pent[q] < best[q] ? -1 : 1; break; } }
                        if (cmp > 0) { ok = 0; break; }
                        if (cmp < 0) worse = 1;  /* strictly better prefix: keep going */
                    }
                    np++;
                }
            }
            if (!ok || np != 12) continue;
            int better = !have; if (have) for (int q = 0; q < 12; q++) if (pent[q] != best[q]) { better = pent[q] < best[q]; break; }
            if (better) { memcpy(best, pent, sizeof(best)); have = 1; }
        }
        for (int q = 0; q < 12; q++) printf("%d%c", best[q], q == 11 ? '\n' : ' ');
    }
    return 0;
}
