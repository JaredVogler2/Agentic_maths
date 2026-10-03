/* Independent inductive-invariant checker for the REJECT results of the automaton search (PS-L042).
 *
 * Input: a text file, one automaton state per line:  "<flag> c1:m1 c2:m2 ..."  (colour c present in the current
 * column, m = bitmask of lower colours already seen in the current run of c, bit j-1 <-> colour j; flag = colour k
 * already seen).  The file is produced by the search (untrusted).
 *
 * Checked here directly from the definitions (deep_dive.md, section 3, model M):
 *   (I) every one-column start state (from the empty column) is in V;
 *  (II) for every s in V and every nonempty column T (|T| <= w, colours in 1..k) such that every colour of s that
 *       is absent from T has a full mask (its run may legally end), the successor state is in V;
 *       ALL such T are tried (no incomparability restriction, so Lemma L4 is not used);
 * (III) no s in V has flag = 1 and all masks full (i.e. no accepting move to the empty column).
 * (I)-(III) imply that no word of the model containing colour k exists, i.e. f(w) < k.
 * States are re-encoded here as an array of k signed shorts (-1 = colour absent) and stored in an
 * open-addressing hash table written for this checker (no code shared with the search).
 * usage: check_invariant w k states.txt
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <ctype.h>
#include <errno.h>

static int W, K;
#define MAXK 20
typedef struct { short m[MAXK + 1]; char flag; } state;

static uint64_t hashst(const state *s) {
  uint64_t h = 1469598103934665603ULL;
  for (int c = 1; c <= K; c++) { h ^= (uint16_t)s->m[c]; h *= 1099511628211ULL; }
  h ^= (uint64_t)s->flag; h *= 1099511628211ULL;
  return h;
}
static int eqst(const state *a, const state *b) {
  if (a->flag != b->flag) return 0;
  for (int c = 1; c <= K; c++) if (a->m[c] != b->m[c]) return 0;
  return 1;
}
static state *tab; static char *used; static size_t cap;
static void ins(const state *s) {
  size_t i = hashst(s) & (cap - 1);
  while (used[i]) { if (eqst(&tab[i], s)) return; i = (i + 1) & (cap - 1); }
  used[i] = 1; tab[i] = *s;
}
static int has(const state *s) {
  size_t i = hashst(s) & (cap - 1);
  while (used[i]) { if (eqst(&tab[i], s)) return 1; i = (i + 1) & (cap - 1); }
  return 0;
}
static int full(int c) { return (1 << (c - 1)) - 1; }

static void bad(const char *why) { fprintf(stderr, "BAD INPUT: %s\n", why); exit(2); }
static long number(char **p) {
  char *end; errno = 0; long x = strtol(*p, &end, 10);
  if (errno || end == *p) bad("integer expected");
  *p = end; return x;
}
int main(int argc, char **argv) {
  if (argc != 4) bad("usage: check_invariant W K FILE");
  char *arg = argv[1]; long w = number(&arg); if (*arg) bad("W");
  arg = argv[2]; long k = number(&arg); if (*arg) bad("K");
  /* signed short stores masks: K <= 16 keeps every valid mask <= 32767. */
  if (w < 1 || w > k || k > 16) bad("require 1 <= W <= K <= 16");
  W = (int)w; K = (int)k;
  FILE *f = fopen(argv[3], "r"); if (!f) bad("cannot open file");
  size_t n = 0; char line[4096];
  while (fgets(line, sizeof line, f)) {
    if (!strchr(line, '\n') && !feof(f)) bad("overlong line");
    n++;
  }
  if (ferror(f) || !n) bad("empty or unreadable invariant");
  cap = 1; while (cap < 3 * n) { if (cap > SIZE_MAX / 2) bad("too many states"); cap <<= 1; }
  tab = malloc(cap * sizeof(state)); used = calloc(cap, 1);
  state *all = malloc(n * sizeof(state)); if (!tab || !used || !all) bad("allocation failed");
  rewind(f); size_t idx = 0;
  while (fgets(line, sizeof line, f)) {
    state s; for (int c = 0; c <= MAXK; c++) s.m[c] = -1;
    char *p = line; long flag = number(&p);
    if (flag != 0 && flag != 1) bad("flag must be 0 or 1");
    s.flag = (char)flag; int cnt = 0;
    while (*p) {
      if (!isspace((unsigned char)*p)) bad("token separator");
      while (isspace((unsigned char)*p)) p++;
      if (!*p) break;
      long c = number(&p); if (*p++ != ':') bad("colon expected");
      long m = number(&p);
      if (c < 1 || c > K || m < 0 || m > full((int)c)) bad("colour or mask out of range");
      if (s.m[c] >= 0) bad("duplicate colour");
      s.m[c] = (short)m; cnt++;
    }
    if (cnt < 1 || cnt > W) bad("column size");
    ins(&s); all[idx++] = s;
  }
  if (ferror(f) || idx != n) bad("read failed");
  fclose(f);
  printf("states loaded=%zu\n", n);
  long long checkedI = 0, checkedII = 0;
  /* (I) */
  for (unsigned T = 1; T < (1u << K); T++) {
    if (__builtin_popcount(T) > W) continue;
    state s; for (int c = 0; c <= MAXK; c++) s.m[c] = -1;
    for (int c = 1; c <= K; c++) if (T >> (c - 1) & 1) s.m[c] = (short)(T & full(c));
    s.flag = (T >> (K - 1)) & 1;
    checkedI++;
    if (!has(&s)) { printf("FAIL (I) start state missing T=%u\n", T); return 1; }
  }
  /* (II) and (III) */
  for (size_t i = 0; i < n; i++) {
    state *s = &all[i];
    int allfull = 1; unsigned must = 0;
    for (int c = 1; c <= K; c++) if (s->m[c] >= 0 && s->m[c] != full(c)) { allfull = 0; must |= 1u << (c - 1); }
    if (allfull && s->flag) { printf("FAIL (III) accepting state in invariant\n"); return 1; }
    for (unsigned T = 1; T < (1u << K); T++) {
      if (__builtin_popcount(T) > W) continue;
      if ((T & must) != must) continue;
      state t; for (int c = 0; c <= MAXK; c++) t.m[c] = -1;
      for (int c = 1; c <= K; c++) if (T >> (c - 1) & 1) {
        int old = s->m[c] >= 0 ? s->m[c] : 0;
        t.m[c] = (short)((old | (int)T) & full(c));
      }
      t.flag = s->flag | ((T >> (K - 1)) & 1);
      checkedII++;
      if (!has(&t)) { printf("FAIL (II) successor missing (state %zu, T=%u)\n", i, T); return 1; }
    }
  }
  printf("w=%d k=%d INVARIANT OK: start states checked=%lld, transitions checked=%lld, states=%zu -> no wall with colour %d and clique <= %d\n",
         W, K, checkedI, checkedII, n, K, W);
  return 0;
}

