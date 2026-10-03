// Exhaustive search over profiles invariant under a group G (|G| = n) acting regularly and
// simultaneously on men and women: man g ranks women g*L[0], g*L[1], ...; woman g ranks men
// g*W[0], g*W[1], ....  WLOG L[0] = e (right-multiplying the women's labels by a fixed element
// commutes with the left action).  Counts stable matchings by backtracking (same pruning rule as
// A1 but separate code).  Usage: grp n group(cyc|dih) outfile
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 10
static int n, mul[MAXN][MAXN];
static int mr[MAXN][MAXN], wr[MAXN][MAXN], partner[MAXN];
static long cnt;
static void rec(int i, unsigned used) {
  if (i == n) { cnt++; return; }
  for (int w = 0; w < n; w++) {
    if (used & (1u << w)) continue;
    int ok = 1;
    for (int j = 0; j < i; j++) {
      int wj = partner[j];
      if ((mr[i][wj] < mr[i][w] && wr[wj][i] < wr[wj][j]) || (mr[j][w] < mr[j][wj] && wr[w][j] < wr[w][i])) { ok = 0; break; }
    }
    if (!ok) continue;
    partner[i] = w; rec(i + 1, used | (1u << w));
  }
}
static int perms[40320][MAXN], np;
static void genperms(int *p, int k) {
  if (k == n) { memcpy(perms[np++], p, sizeof(int) * n); return; }
  for (int i = k; i < n; i++) { int t = p[k]; p[k] = p[i]; p[i] = t; genperms(p, k + 1); t = p[k]; p[k] = p[i]; p[i] = t; }
}
int main(int argc, char **argv) {
  n = atoi(argv[1]); const char *g = argv[2];
  if (!strcmp(g, "cyc")) { for (int a = 0; a < n; a++) for (int b = 0; b < n; b++) mul[a][b] = (a + b) % n; }
  else { // dihedral of order n=2k: element (r^i s^e) -> index i + k*e ; (r^i s^e)(r^j s^f) = r^{i + (-1)^e j} s^{e+f}
    int k = n / 2;
    for (int a = 0; a < n; a++) for (int b = 0; b < n; b++) {
      int i = a % k, e = a / k, j = b % k, f = b / k;
      int ii = ((i + (e ? -j : j)) % k + k) % k, ee = (e + f) % 2;
      mul[a][b] = ii + k * ee;
    }
  }
  int p[MAXN]; for (int i = 0; i < n; i++) p[i] = i; genperms(p, 0);
  long hist[100000]; memset(hist, 0, sizeof hist);
  long best = -1; int bL = 0, bW = 0; long checked = 0;
  for (int a = 0; a < np; a++) {
    if (perms[a][0] != 0) continue;
    for (int b = 0; b < np; b++) {
      for (int x = 0; x < n; x++) for (int k = 0; k < n; k++) {
        mr[x][mul[x][perms[a][k]]] = k;
        wr[x][mul[x][perms[b][k]]] = k;
      }
      cnt = 0; rec(0, 0); checked++;
      hist[cnt < 99999 ? cnt : 99999]++;
      if (cnt > best) { best = cnt; bL = a; bW = b; }
    }
  }
  printf("n=%d group=%s profiles_checked=%ld best=%ld\n", n, g, checked, best);
  printf("histogram (count: #profiles) top values:\n");
  int shown = 0;
  for (long c = 99999; c >= 0 && shown < 12; c--) if (hist[c]) { printf("  %ld: %ld\n", c, hist[c]); shown++; }
  FILE *f = fopen(argv[3], "w");
  fprintf(f, "# group-invariant profile (%s, n=%d) with %ld stable matchings (search counter)\n%d\n", g, n, best, n);
  for (int x = 0; x < n; x++) { for (int k = 0; k < n; k++) fprintf(f, "%d ", mul[x][perms[bL][k]] + 1); fprintf(f, "\n"); }
  for (int x = 0; x < n; x++) { for (int k = 0; k < n; k++) fprintf(f, "%d ", mul[x][perms[bW][k]] + 1); fprintf(f, "\n"); }
  fclose(f);
  return 0;
}
