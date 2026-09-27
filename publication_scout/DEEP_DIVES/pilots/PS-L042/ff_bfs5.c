/* PS-L042 pilot: THIRD implementation (C, independent of the Python ones) of the sweep automaton for
   FF(w) = max First-Fit colour on interval graphs with clique number <= w.
   State = up to 4 open intervals, each packed as 16 bits: (colour << 12) | seen_mask (colour <= 15, K <= 13),
   sorted by colour, absent slots = 0.  Exact BFS over all reachable states (no pruning), explicit edge list,
   reverse BFS from the empty state for completability, answer = max colour c of an OPEN move whose target state
   is completable.  Build: gcc -O2 -o ff_bfs ff_bfs.c ; run: ./ff_bfs <w<=4> <K<=13> */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

typedef unsigned __int128 u64;
static int W, K;
static u64 *keys; static int32_t *vals; static u64 cap;
static u64 *st; static int64_t nst = 0, stcap;
static int32_t *eu, *ev; static int8_t *ec; static int64_t ne = 0, ecap;

static uint64_t h64(uint64_t x){ x ^= x >> 33; x *= 0xff51afd7ed558ccdULL; x ^= x >> 33; x *= 0xc4ceb9fe1a85ec53ULL; x ^= x >> 33; return x; }
static uint64_t hsh(u64 x){ return h64((uint64_t)x ^ h64((uint64_t)(x >> 64) + 0x9e3779b97f4a7c15ULL)); }
static int32_t lookup_or_add(u64 s, int *isnew){
  uint64_t h = hsh(s + 1) & (cap - 1);
  while (vals[h] >= 0){ if (keys[h] == s){ *isnew = 0; return vals[h]; } h = (h + 1) & (cap - 1); }
  if (nst >= stcap){ stcap *= 2; st = realloc(st, stcap * sizeof(u64)); }
  keys[h] = s; vals[h] = (int32_t)nst; st[nst] = s; *isnew = 1; return (int32_t)(nst++);
}
static void add_edge(int32_t u, int32_t v, int c){
  if (ne >= ecap){ ecap *= 2; eu = realloc(eu, ecap*4); ev = realloc(ev, ecap*4); ec = realloc(ec, ecap); }
  eu[ne] = u; ev[ne] = v; ec[ne] = (int8_t)c; ne++;
}
static int unpack(u64 s, int *col, int *seen){ int n = 0; for (int i = 0; i < 5; i++){ int f = (int)((s >> (21*i)) & 0x1FFFFF); if (!f) break; col[n] = f >> 16; seen[n] = f & 0xFFFF; n++; } return n; }
static u64 pack(int n, int *col, int *seen){ /* sort by colour */
  int c2[5], s2[5]; memcpy(c2, col, n*sizeof(int)); memcpy(s2, seen, n*sizeof(int));
  for (int i = 1; i < n; i++){ int c = c2[i], s = s2[i], j = i - 1; while (j >= 0 && c2[j] > c){ c2[j+1] = c2[j]; s2[j+1] = s2[j]; j--; } c2[j+1] = c; s2[j+1] = s; }
  u64 r = 0; for (int i = 0; i < n; i++) r |= ((u64)((c2[i] << 16) | s2[i])) << (21*i); return r;
}
int main(int argc, char **argv){
  W = atoi(argv[1]); K = atoi(argv[2]);
  if (W > 5 || K > 16){ fprintf(stderr, "w<=5, K<=16\n"); return 1; }
  cap = 1ULL << 27; keys = malloc(cap * sizeof(u64)); vals = malloc(cap * sizeof(int32_t)); memset(vals, 0xFF, cap * sizeof(int32_t));
  stcap = 1 << 20; st = malloc(stcap * sizeof(u64)); ecap = 1 << 22; eu = malloc(ecap*4); ev = malloc(ecap*4); ec = malloc(ecap);
  int isnew; lookup_or_add(0, &isnew);
  for (int64_t q = 0; q < nst; q++){ if (nst > 90000000LL){ printf("state cap 9e7 exceeded at q=%lld\n", (long long)q); return 2; }
    int col[5], seen[5]; int n = unpack(st[q], col, seen);
    if (n < W) for (int c = 1; c <= K; c++){
      int present = 0; for (int i = 0; i < n; i++) if (col[i] == c) present = 1; if (present) continue;
      int nc[5], ns[5], below = 0;
      for (int i = 0; i < n; i++){ nc[i] = col[i]; ns[i] = seen[i]; if (col[i] < c) below |= 1 << (col[i]-1); else ns[i] |= 1 << (c-1); }
      nc[n] = c; ns[n] = below;
      int32_t v = lookup_or_add(pack(n+1, nc, ns), &isnew); add_edge((int32_t)q, v, c);
    }
    for (int i = 0; i < n; i++) if (seen[i] == (1 << (col[i]-1)) - 1){
      int nc[5], ns[5], m = 0; for (int j = 0; j < n; j++) if (j != i){ nc[m] = col[j]; ns[m] = seen[j]; m++; }
      int32_t v = lookup_or_add(pack(m, nc, ns), &isnew); add_edge((int32_t)q, v, 0);
    }
  }
  /* reverse adjacency (CSR) and reverse BFS from state 0 (empty) */
  int64_t *start = calloc(nst + 1, sizeof(int64_t)); int32_t *radj = malloc(ne * 4);
  for (int64_t e = 0; e < ne; e++) start[ev[e] + 1]++;
  for (int64_t i = 0; i < nst; i++) start[i+1] += start[i];
  int64_t *fill = malloc((nst + 1) * sizeof(int64_t)); memcpy(fill, start, (nst + 1) * sizeof(int64_t));
  for (int64_t e = 0; e < ne; e++) radj[fill[ev[e]]++] = eu[e];
  char *good = calloc(nst, 1); int32_t *qq = malloc(nst * 4); int64_t h = 0, t = 0; good[0] = 1; qq[t++] = 0;
  while (h < t){ int32_t v = qq[h++]; for (int64_t k = start[v]; k < start[v+1]; k++){ int32_t u = radj[k]; if (!good[u]){ good[u] = 1; qq[t++] = u; } } }
  int best = 0; for (int64_t e = 0; e < ne; e++) if (ec[e] > best && good[ev[e]]) best = ec[e];
  printf("[C bfs w<=5] clique <= %d, cap K = %d: max First-Fit colour = %d%s; reachable states %lld, transitions %lld, completable %lld\n",
         W, K, best, best == K ? "  (cap reached)" : "", (long long)nst, (long long)ne, (long long)t); fflush(stdout);
  return 0;
}
