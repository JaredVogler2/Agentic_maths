/* R2 search engine v2 (resumed run, 2026-09-26): identical op semantics and eval path to r2eng.c;
 * the search differs only in the prefix pruning, which is now sound for register-reading ops:
 *   - a prefix is pruned only if two objects reach the same (state, conflict register) pair
 *     (r2eng.c keyed on the state alone, which is unsound when a later op reads KREG);
 *   - a prefix that merges two states but keeps their registers apart is not counted as a
 *     tested program (it is not injective) but is still extended.
 * MAXDEPTH raised to 8 (r2eng.c: 6; its depth-7 runs overflowed only the printed valid5 field).
 *
 * R2 search engine: words of Bettinelli-type tail-swap moves on 3-row F1 states.
 *
 * Frame F1 (research/P06_TECHNIQUES.md sec. 1, re-verified in f1.py):
 *   rows R[0] (len n), R[1] (len n-1), R[2] (len n-2), weakly increasing, 1 <= R[r][s] <= s+1+m
 *   Magog: R[r+1][s] <= R[r][s];   Gog: R[r][s] <= R[r+1][s] and R[r][s+1] <= R[r+1][s]+1.
 *
 * An op acts on positions i<j (d = j-i boxes are transferred, so row lengths stay n,n-1,n-2).
 *   kind F (Phi-type, Bettinelli's Magog->Gog move), P = R[i] (len p), Q = R[j] (len q = p-d):
 *     k = min{ t in [1, min(p, q-al)] : Q_{t+al} > P_t + de }                      (1-based)
 *     found:  R[i] = Q_1..Q_k, P_k+tau, [P_{k+1}+tau2 if d=2], Q_{k+1}+sQ .. Q_q+sQ
 *             R[j] = P_1..P_{k-1}, P_{k+d}+sP .. P_p+sP
 *     none, end rule E:  0: if P_{p-1} < P_p use the formulas with k = q, else "append+1"
 *                        1: formulas with k = q      2: append+1      3: append+0
 *       where append+e: R[i] = Q, P_{p-d+1}+e .. P_p+e ;  R[j] = P_1..P_{p-d}
 *     Bettinelli's Phi (d = 1) = (al=1, de=1, tau=0, sP=-1, sQ=-2, E=0).
 *   kind B (Psi-type, Bettinelli's Gog->Magog move), X = R[i] (len p), Y = R[j] (len q = p-d):
 *     k = max{ t in [2, min(q+1, p-al)] : Y_{t-1} <= X_{t+al} + de }   (k = 1 if none)
 *     formula: R[i] = Y_1..Y_{k-1}, X_{k+1}-tau, [X_{k+2}-tau2], Y_k-sP .. Y_q-sP
 *              R[j] = X_1..X_k, X_{k+d+1}-sQ .. X_p-sQ
 *     end rule E: 0: if k = q and X_p > Y_q + 0 (i.e. not X_p <= Y_{p-1}) use "unappend"
 *                 1: always formula     2: if k = q always unappend
 *       unappend: R[i] = Y, X_{p-d+1}-1 .. X_p-1 ;  R[j] = X_1..X_{p-d}
 *     Bettinelli's Psi (d = 1) = (al=1, de=0, tau=0, sP=-1, sQ=-2, E=0).
 *   Optional branch (bc != 0): a comparison on the third row h at the conflict k selects the
 *   alternative parameters (atau, asP, asQ) instead of (tau, sP, sQ):
 *     bc=1: R[h]_{k+bo} <= P_k + bv      bc=2: R[h]_{k+bo} <= Q_k + bv
 *     bc=3: R[h]_{k+bo} >= P_k + bv      bc=4: R[h]_{k+bo} >= Q_k + bv   (index clipped to row)
 *
 *   kind 3 (SHIFT): R[i]_s += tau for s >= KREG + ko (if KREG = 0: E=1 shifts the last entry only,
 *     E=0 does nothing); the register is unchanged.
 *   Conflict register (non-local state): every op stores its conflict k in KREG (0 = end rule);
 *     km=0 normal scan; km=1: k := KREG + ko (forced; end rule if KREG = 0);
 *     km=2 (F only): k := min(own first conflict, first Bettinelli bug of either adjacent pair).
 *
 * Commands (all read the alphabet from stdin; one op per line, 20 ints:
 *   kind i j al de tau tau2 sP sQ E bc bo bv atau asP asQ cost id km ko):
 *   r2eng search DIR MAXDEPTH MAXCOST NMAX TOPK   DIR = 0: Magog->Gog, 1: Gog->Magog
 *   r2eng eval DIR N M < program     (full statistics of one program on (m,n,3))
 * Output: JSON lines.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXN 12
#define MAXOPS 4096
#define MAXDEPTH 8

typedef struct { int8_t v[3][MAXN]; } St;
typedef struct {
  int kind, i, j, al, de, tau, tau2, sP, sQ, E, bc, bo, bv, atau, asP, asQ, cost, id, km, ko;
} Op;
/* conflict register: every op stores its conflict k (0 = none / end rule) in KREG_ */
static int KREG_;

static int N_, M_;

/* ---------------- generation ---------------- */
static St *objs_[2][MAXN]; static long nobj_[2][MAXN]; static long cap_;
static St cur_; static int FAM_;
static void store(int n) {
  if (nobj_[FAM_][n] == cap_) { cap_ = cap_ ? 2 * cap_ : 1024; objs_[FAM_][n] = realloc(objs_[FAM_][n], cap_ * sizeof(St)); }
  objs_[FAM_][n][nobj_[FAM_][n]++] = cur_;
}
static void gen_cell(int n, int r, int s) {
  int L = n - r;
  if (s == L) { if (r == 2) store(n); else gen_cell(n, r + 1, 0); return; }
  int lo = 1, hi = s + 1 + M_;
  if (s > 0 && cur_.v[r][s - 1] > lo) lo = cur_.v[r][s - 1];
  if (r > 0) {
    if (FAM_ == 0) { if (cur_.v[r - 1][s] < hi) hi = cur_.v[r - 1][s]; }
    else { if (cur_.v[r - 1][s] > lo) lo = cur_.v[r - 1][s]; if (cur_.v[r - 1][s + 1] - 1 > lo) lo = cur_.v[r - 1][s + 1] - 1; }
  }
  for (int v = lo; v <= hi; v++) { cur_.v[r][s] = (int8_t)v; gen_cell(n, r, s + 1); }
}
static void gen(int fam, int n) {
  FAM_ = fam; cap_ = 0; nobj_[fam][n] = 0; objs_[fam][n] = NULL;
  memset(&cur_, 0, sizeof cur_);
  gen_cell(n, 0, 0);
}

/* ---------------- validity ---------------- */
static int valid(int fam, const St *X, int n) {  /* fam 0 Magog, 1 Gog */
  for (int r = 0; r < 3; r++) {
    int L = n - r;
    for (int s = 0; s < L; s++) {
      int v = X->v[r][s];
      if (v < 1 || v > s + 1 + M_) return 0;
      if (s && X->v[r][s - 1] > v) return 0;
    }
  }
  for (int r = 0; r < 2; r++) {
    int L = n - r - 1;
    for (int s = 0; s < L; s++) {
      if (fam == 0) { if (X->v[r + 1][s] > X->v[r][s]) return 0; }
      else { if (X->v[r][s] > X->v[r + 1][s]) return 0; if (X->v[r][s + 1] > X->v[r + 1][s] + 1) return 0; }
    }
  }
  return 1;
}

/* ---------------- ops ---------------- */
/* returns 0 on success, -1 if values leave the representable window */
static int apply(const Op *o, St *S, int n) {
  if (o->kind == 3) {                    /* SHIFT: add tau to row i from KREG+ko on */
    int L = n - o->i, start;
    if (KREG_ > 0) start = KREG_ + o->ko;
    else if (o->E == 1) start = L;       /* end rule: last entry only */
    else return 0;
    if (start < 1) start = 1;
    for (int s = start; s <= L; s++) {
      int v = S->v[o->i][s - 1] + o->tau;
      if (v < -8 || v > 23) return -1;
      S->v[o->i][s - 1] = (int8_t)v;
    }
    return 0;
  }
  int i = o->i, j = o->j, d = j - i, h = 3 - i - j;
  int p = n - i, q = n - j;
  int8_t P[MAXN + 2], Q[MAXN + 2];  /* 1-based copies */
  for (int s = 0; s < p; s++) P[s + 1] = S->v[i][s];
  for (int s = 0; s < q; s++) Q[s + 1] = S->v[j][s];
  int8_t A[MAXN + 2], B[MAXN + 2]; int la = 0, lb = 0;
  int tau = o->tau, sP = o->sP, sQ = o->sQ;
  if (o->kind == 1) {
    int k = 0, tmax = q - o->al; if (tmax > p) tmax = p;
    if (o->km == 1) {                       /* reuse the previous conflict (forced) */
      if (KREG_ > 0) { k = KREG_ + o->ko; if (k < 1) k = 1; if (k > q) k = q; }
    } else {
      for (int t = 1; t <= tmax; t++) if (Q[t + o->al] > P[t] + o->de) { k = t; break; }
      if (o->km == 2) {                     /* global first conflict over both adjacent pairs */
        for (int pr = 0; pr < 2; pr++) {
          int L2 = n - pr - 1;              /* length of lower row of pair (pr, pr+1) */
          for (int t = 1; t <= L2 - 1 && (!k || t < k); t++)
            if (S->v[pr + 1][t] > S->v[pr][t - 1] + 1) { if (!k || t < k) k = t; break; }
        }
        if (k > q) k = q;
      }
    }
    int app = -1;  /* -1: formula; e >= 0: append+e */
    if (!k) {
      if (o->E == 0) { if (P[p - 1] < P[p]) k = q; else app = 1; }
      else if (o->E == 1) k = q;
      else if (o->E == 2) app = 1;
      else app = 0;
    }
    KREG_ = (app >= 0) ? 0 : k;
    if (app >= 0) {
      for (int s = 1; s <= q; s++) A[la++] = Q[s];
      for (int s = p - d + 1; s <= p; s++) A[la++] = (int8_t)(P[s] + app);
      for (int s = 1; s <= p - d; s++) B[lb++] = P[s];
    } else {
      if (o->bc && k >= 1) {
        int idx = k + o->bo, Lh = n - h; if (idx < 1) idx = 1; if (idx > Lh) idx = Lh;
        int hv = S->v[h][idx - 1], cond = 0;
        switch (o->bc) {
          case 1: cond = hv <= P[k] + o->bv; break;
          case 2: cond = hv <= Q[k < q ? k : q] + o->bv; break;
          case 3: cond = hv >= P[k] + o->bv; break;
          case 4: cond = hv >= Q[k < q ? k : q] + o->bv; break;
        }
        if (cond) { tau = o->atau; sP = o->asP; sQ = o->asQ; }
      }
      for (int s = 1; s <= k; s++) A[la++] = Q[s];
      A[la++] = (int8_t)(P[k] + tau);
      if (d == 2) A[la++] = (int8_t)(P[k + 1] + o->tau2);
      for (int s = k + 1; s <= q; s++) A[la++] = (int8_t)(Q[s] + sQ);
      for (int s = 1; s <= k - 1; s++) B[lb++] = P[s];
      for (int s = k + d; s <= p; s++) B[lb++] = (int8_t)(P[s] + sP);
    }
  } else {  /* kind 2: B-type; X = P (long), Y = Q (short) */
    int k = 0, tmax = p - (o->al > d ? o->al : d); if (tmax > q + 1) tmax = q + 1;
    if (o->km == 1 && KREG_ > 0) { k = KREG_ + o->ko; if (k < 1) k = 1; if (k > tmax) k = tmax; }
    else for (int t = tmax; t >= 2; t--) if (Q[t - 1] <= P[t + o->al] + o->de) { k = t; break; }
    if (!k) k = 1;
    KREG_ = k;
    int unapp = 0;
    if (k == q) {
      if (o->E == 0) unapp = !(P[p] <= Q[q]);
      else if (o->E == 2) unapp = 1;
    }
    if (unapp) {
      for (int s = 1; s <= q; s++) A[la++] = Q[s];
      for (int s = p - d + 1; s <= p; s++) A[la++] = (int8_t)(P[s] - 1);
      for (int s = 1; s <= p - d; s++) B[lb++] = P[s];
    } else {
      if (o->bc) {
        int idx = k + o->bo, Lh = n - h; if (idx < 1) idx = 1; if (idx > Lh) idx = Lh;
        int hv = S->v[h][idx - 1], cond = 0;
        switch (o->bc) {
          case 1: cond = hv <= P[k] + o->bv; break;
          case 2: cond = hv <= Q[k < q ? k : q] + o->bv; break;
          case 3: cond = hv >= P[k] + o->bv; break;
          case 4: cond = hv >= Q[k < q ? k : q] + o->bv; break;
        }
        if (cond) { tau = o->atau; sP = o->asP; sQ = o->asQ; }
      }
      for (int s = 1; s <= k - 1; s++) A[la++] = Q[s];
      A[la++] = (int8_t)(P[k + 1] - tau);
      if (d == 2) A[la++] = (int8_t)(P[k + 2] - o->tau2);
      for (int s = k; s <= q; s++) A[la++] = (int8_t)(Q[s] - sP);
      for (int s = 1; s <= k; s++) B[lb++] = P[s];
      for (int s = k + d + 1; s <= p; s++) B[lb++] = (int8_t)(P[s] - sQ);
    }
  }
  if (la != p || lb != q) { fprintf(stderr, "length bug op %d: %d %d vs %d %d\n", o->id, la, lb, p, q); exit(3); }
  for (int s = 0; s < p; s++) { if (A[s] < -8 || A[s] > 23) return -1; S->v[i][s] = A[s]; }
  for (int s = 0; s < q; s++) { if (B[s] < -8 || B[s] > 23) return -1; S->v[j][s] = B[s]; }
  return 0;
}

/* ---------------- hashing of states (for injectivity) ---------------- */
typedef struct { uint64_t a, b; } Key;
static Key key_of(const St *S, int n) {
  Key K = {0, 0}; int bit = 0;
  for (int r = 0; r < 3; r++)
    for (int s = 0; s < n - r; s++) {
      uint64_t v = (uint64_t)(S->v[r][s] + 8) & 31;
      if (bit < 60) K.a |= v << bit; else K.b |= v << (bit - 60);
      bit += 5;
    }
  return K;
}
static int keycmp(const void *x, const void *y) {
  const Key *p = x, *q = y;
  if (p->a != q->a) return p->a < q->a ? -1 : 1;
  if (p->b != q->b) return p->b < q->b ? -1 : 1;
  return 0;
}
/* open-addressing set */
static Key *tab_; static uint8_t *used_; static long tabsz_;
static void set_init(long want) {
  long sz = 1; while (sz < 2 * want + 16) sz <<= 1;
  if (sz > tabsz_) { free(tab_); free(used_); tab_ = malloc(sz * sizeof(Key)); used_ = malloc(sz); tabsz_ = sz; }
  memset(used_, 0, tabsz_);
}
static int set_add(Key K) {  /* returns 1 if newly added, 0 if present */
  uint64_t h = (K.a * 0x9E3779B97F4A7C15ULL) ^ (K.b * 0xC2B2AE3D27D4EB4FULL);
  long m = tabsz_ - 1, pos = (long)(h >> 7) & m;
  while (used_[pos]) { if (tab_[pos].a == K.a && tab_[pos].b == K.b) return 0; pos = (pos + 1) & m; }
  used_[pos] = 1; tab_[pos] = K; return 1;
}

/* second open-addressing set (state only), used next to the (state, register) set in dfs */
static Key *tab2_; static uint8_t *used2_; static long tabsz2_;
static void set2_init(long want) {
  long sz = 1; while (sz < 2 * want + 16) sz <<= 1;
  if (sz > tabsz2_) { free(tab2_); free(used2_); tab2_ = malloc(sz * sizeof(Key)); used2_ = malloc(sz); tabsz2_ = sz; }
  memset(used2_, 0, tabsz2_);
}
static int set2_add(Key K) {
  uint64_t h = (K.a * 0x9E3779B97F4A7C15ULL) ^ (K.b * 0xC2B2AE3D27D4EB4FULL);
  long m = tabsz2_ - 1, pos = (long)(h >> 7) & m;
  while (used2_[pos]) { if (tab2_[pos].a == K.a && tab2_[pos].b == K.b) return 0; pos = (pos + 1) & m; }
  used2_[pos] = 1; tab2_[pos] = K; return 1;
}
static long regsplit_;   /* prefixes that merge states but not (state, register) pairs */

/* ---------------- program evaluation ---------------- */
typedef struct { long total, valid, distinct_valid, collisions, invalid, oob; uint64_t sig; } Stats;
/* full statistics */
static Stats eval_full(const Op *prog, int len, int dir, int n) {
  int src = dir == 0 ? 0 : 1, dst = dir == 0 ? 1 : 0;
  Stats st = {0, 0, 0, 0, 0, 0, 0};
  st.total = nobj_[src][n];
  set_init(st.total);
  for (long o = 0; o < st.total; o++) {
    St S = objs_[src][n][o];
    int bad = 0; KREG_ = 0;
    for (int t = 0; t < len; t++) if (apply(&prog[t], &S, n)) { bad = 1; break; }
    if (bad) { st.oob++; st.invalid++; st.sig += 0x9E3779B97F4A7C15ULL * (uint64_t)(o + 1); continue; }
    { Key K = key_of(&S, n); uint64_t h = (K.a ^ (K.b * 0xC2B2AE3D27D4EB4FULL)) * 0xFF51AFD7ED558CCDULL; h ^= h >> 29;
      st.sig += h * (2 * (uint64_t)o + 1); }
    if (!valid(dst, &S, n)) { st.invalid++; continue; }
    st.valid++;
    if (set_add(key_of(&S, n))) st.distinct_valid++; else st.collisions++;
  }
  return st;
}
/* quick test: 1 if valid and injective on all objects (early exit) */
static int eval_quick(const Op *prog, int len, int dir, int n, long *fails_out, long maxfail) {
  int src = dir == 0 ? 0 : 1, dst = dir == 0 ? 1 : 0;
  long tot = nobj_[src][n], fails = 0;
  set_init(tot);
  for (long o = 0; o < tot; o++) {
    St S = objs_[src][n][o];
    int bad = 0; KREG_ = 0;
    for (int t = 0; t < len; t++) if (apply(&prog[t], &S, n)) { bad = 1; break; }
    if (bad || !valid(dst, &S, n) || !set_add(key_of(&S, n))) { if (++fails > maxfail) { *fails_out = fails; return 0; } }
  }
  *fails_out = fails;
  return fails == 0;
}

/* number of valid, pairwise distinct images, or -1 once more than maxfail objects failed */
static long eval_bounded(const Op *prog, int len, int dir, int n, long maxfail) {
  int src = dir == 0 ? 0 : 1, dst = dir == 0 ? 1 : 0;
  long tot = nobj_[src][n], fails = 0, good = 0;
  set_init(tot);
  for (long o = 0; o < tot; o++) {
    St S = objs_[src][n][o];
    int bad = 0; KREG_ = 0;
    for (int t = 0; t < len; t++) if (apply(&prog[t], &S, n)) { bad = 1; break; }
    if (bad || !valid(dst, &S, n) || !set_add(key_of(&S, n))) { if (++fails > maxfail) return -1; }
    else good++;
  }
  return good;   /* note: an image shared by k objects counts once as good, k-1 times as failures */
}

/* ---------------- search ---------------- */
static Op alpha_[MAXOPS]; static int nalpha_;
static int DIR_, MAXD_, MAXC_, NMAX_, TOPK_;
static long nodes_, leaves_, pruned_, pass4_, pass5_, survivors_;
/* prefix states for the pruning set (n = 4 only) */
static St pre_[MAXDEPTH + 2][64];
static int preK_[MAXDEPTH + 2][64];
typedef struct { double score; long f4; int len; int cost; uint64_t sig; int ids[MAXDEPTH]; long v5, d5, tot5; } Near;
static Near near_[256]; static int nnear_;
static Near near5_[256]; static int nnear5_; static int F4MAX_ = 20;
static int better5(long d5, long f4, const Near *b) { return d5 > b->d5 || (d5 == b->d5 && f4 < b->f4); }
static void record_near5(const Op *prog, int len, long f4, Stats s5) {
  int cost = 0; for (int t = 0; t < len; t++) cost += prog[t].cost;
  for (int t = 0; t < nnear5_; t++) if (near5_[t].sig == s5.sig) {
    if (cost < near5_[t].cost) { near5_[t].cost = cost; near5_[t].len = len; for (int u = 0; u < len; u++) near5_[t].ids[u] = prog[u].id; }
    return;
  }
  if (nnear5_ == TOPK_ && !better5(s5.distinct_valid, f4, &near5_[nnear5_ - 1])) return;
  if (nnear5_ < TOPK_) nnear5_++;
  int pos = nnear5_ - 1;
  while (pos > 0 && better5(s5.distinct_valid, f4, &near5_[pos - 1])) { near5_[pos] = near5_[pos - 1]; pos--; }
  near5_[pos].score = (double)s5.distinct_valid / (double)s5.total; near5_[pos].f4 = f4; near5_[pos].len = len;
  near5_[pos].cost = cost; near5_[pos].sig = s5.sig; near5_[pos].v5 = s5.valid; near5_[pos].d5 = s5.distinct_valid; near5_[pos].tot5 = s5.total;
  for (int t = 0; t < len; t++) near5_[pos].ids[t] = prog[t].id;
}

/* near-miss list: ranked by n=4 failures (fewest first), then by n=5 distinct-valid fraction */
static int better(long f4, double sc, const Near *b) { return f4 < b->f4 || (f4 == b->f4 && sc > b->score); }
static int would_enter(long f4) { return nnear_ < TOPK_ || f4 <= near_[nnear_ - 1].f4; }
static void record_near(const Op *prog, int len, long f4, Stats s5) {
  double sc = (double)s5.distinct_valid / (double)s5.total;
  if (nnear_ == TOPK_ && !better(f4, sc, &near_[nnear_ - 1])) return;
  int cost = 0; for (int t = 0; t < len; t++) cost += prog[t].cost;
  for (int t = 0; t < nnear_; t++) if (near_[t].sig == s5.sig) {   /* same behaviour at n=5 */
    if (cost < near_[t].cost) { near_[t].cost = cost; near_[t].len = len; for (int u = 0; u < len; u++) near_[t].ids[u] = prog[u].id; }
    return;
  }
  if (nnear_ < TOPK_) nnear_++;
  int pos = nnear_ - 1;
  while (pos > 0 && better(f4, sc, &near_[pos - 1])) { near_[pos] = near_[pos - 1]; pos--; }
  near_[pos].score = sc; near_[pos].f4 = f4; near_[pos].len = len; near_[pos].cost = cost; near_[pos].sig = s5.sig; near_[pos].v5 = s5.valid; near_[pos].d5 = s5.distinct_valid; near_[pos].tot5 = s5.total;
  for (int t = 0; t < len; t++) near_[pos].ids[t] = prog[t].id;
}

static void print_prog(FILE *f, const Op *prog, int len) {
  fprintf(f, "[");
  for (int t = 0; t < len; t++) fprintf(f, "%s%d", t ? "," : "", prog[t].id);
  fprintf(f, "]");
}

/* prefix non-injectivity at n = 4 prunes (later ops cannot separate merged objects) */
static void dfs(Op *prog, int depth, int cost) {
  int src = DIR_ == 0 ? 0 : 1, dst = DIR_ == 0 ? 1 : 0;
  long tot4 = nobj_[src][4];
  for (int a = 0; a < nalpha_; a++) {
    const Op *o = &alpha_[a];
    if (cost + o->cost > MAXC_) continue;
    prog[depth] = *o;
    nodes_++;
    int dead = 0, merged = 0; long f4 = 0;
    set_init(tot4); set2_init(tot4);
    for (long ob = 0; ob < tot4; ob++) {
      St S = pre_[depth][ob];
      KREG_ = preK_[depth][ob];
      if (apply(o, &S, 4)) { dead = 1; break; }
      Key K = key_of(&S, 4);            /* n = 4 uses 45 bits of K.a; K.b is free for the register */
      Key KR = K; KR.b = (uint64_t)(KREG_ + 1);
      if (!set_add(KR)) { dead = 1; break; }       /* same (state, register): no extension separates */
      if (!merged && !set2_add(K)) merged = 1;     /* same state, different register */
      if (!valid(dst, &S, 4)) f4++;
      pre_[depth + 1][ob] = S; preK_[depth + 1][ob] = KREG_;
    }
    if (dead) { pruned_++; continue; }
    if (merged) { regsplit_++; if (depth + 1 < MAXD_) dfs(prog, depth + 1, cost + o->cost); continue; }
    leaves_++;
    if (f4 <= F4MAX_) {
      long tot5 = nobj_[src][5];
      long maxfail = (nnear5_ < TOPK_) ? tot5 : tot5 - near5_[nnear5_ - 1].d5;
      if (eval_bounded(prog, depth + 1, DIR_, 5, maxfail) >= 0) {
        Stats s5b = eval_full(prog, depth + 1, DIR_, 5);
        record_near5(prog, depth + 1, f4, s5b);
      }
    }
    if (f4 == 0 || would_enter(f4)) {
      Stats s5 = eval_full(prog, depth + 1, DIR_, 5);
      record_near(prog, depth + 1, f4, s5);
      if (f4 == 0) {
        pass4_++;
        if (s5.distinct_valid == s5.total) {
          pass5_++;
          int ok = 1; long ff;
          for (int n = 6; n <= NMAX_ && ok; n++) ok = eval_quick(prog, depth + 1, DIR_, n, &ff, 0);
          if (ok) {
            survivors_++;
            printf("{\"survivor\":"); print_prog(stdout, prog, depth + 1); printf(",\"nmax\":%d}\n", NMAX_);
            fflush(stdout);
          }
        }
      }
    }
    if (depth + 1 < MAXD_) dfs(prog, depth + 1, cost + o->cost);
  }
}

static int read_ops(FILE *f, Op *ops, int maxn) {
  int k = 0; Op o;
  while (k < maxn && fscanf(f, "%d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d",
                            &o.kind, &o.i, &o.j, &o.al, &o.de, &o.tau, &o.tau2, &o.sP, &o.sQ, &o.E,
                            &o.bc, &o.bo, &o.bv, &o.atau, &o.asP, &o.asQ, &o.cost, &o.id, &o.km, &o.ko) == 20)
    ops[k++] = o;
  return k;
}

int main(int argc, char **argv) {
  if (argc < 2) { fprintf(stderr, "usage: see header\n"); return 2; }
  if (!strcmp(argv[1], "search")) {
    DIR_ = atoi(argv[2]); MAXD_ = atoi(argv[3]); MAXC_ = atoi(argv[4]); NMAX_ = atoi(argv[5]); TOPK_ = atoi(argv[6]);
    if (TOPK_ > 256) TOPK_ = 256;
    M_ = 0;
    for (int n = 4; n <= NMAX_; n++) { gen(0, n); gen(1, n); }
    nalpha_ = read_ops(stdin, alpha_, MAXOPS);
    int src = DIR_ == 0 ? 0 : 1;
    for (long o = 0; o < nobj_[src][4]; o++) { pre_[0][o] = objs_[src][4][o]; preK_[0][o] = 0; }
    Op prog[MAXDEPTH + 1];
    dfs(prog, 0, 0);
    printf("{\"summary\":{\"alphabet\":%d,\"maxdepth\":%d,\"maxcost\":%d,\"dir\":%d,\"nodes\":%ld,\"programs_tested\":%ld,"
           "\"prefix_pruned\":%ld,\"register_split\":%ld,\"pass_n4\":%ld,\"pass_n5\":%ld,\"survivors\":%ld,\"counts\":[%ld,%ld,%ld]}}\n",
           nalpha_, MAXD_, MAXC_, DIR_, nodes_, leaves_, pruned_, regsplit_, pass4_, pass5_, survivors_,
           nobj_[0][4], nobj_[0][5], NMAX_ >= 6 ? nobj_[0][6] : 0);
    for (int t = 0; t < nnear5_; t++) {
      printf("{\"near5\":%d,\"cost\":%d,\"fail4\":%ld,\"score5\":%.6f,\"valid5\":%ld,\"distinct5\":%ld,\"total5\":%ld,\"prog\":[",
             t, near5_[t].cost, near5_[t].f4, near5_[t].score, near5_[t].v5, near5_[t].d5, near5_[t].tot5);
      for (int u = 0; u < near5_[t].len; u++) printf("%s%d", u ? "," : "", near5_[t].ids[u]);
      printf("]}\n");
    }
    for (int t = 0; t < nnear_; t++) {
      printf("{\"near\":%d,\"cost\":%d,\"fail4\":%ld,\"score5\":%.6f,\"valid5\":%ld,\"distinct5\":%ld,\"total5\":%ld,\"prog\":[", t, near_[t].cost, near_[t].f4, near_[t].score,
             near_[t].v5, near_[t].d5, near_[t].tot5);
      for (int u = 0; u < near_[t].len; u++) printf("%s%d", u ? "," : "", near_[t].ids[u]);
      printf("]}\n");
    }
    return 0;
  }
  if (!strcmp(argv[1], "eval")) {
    DIR_ = atoi(argv[2]); int n = atoi(argv[3]); M_ = atoi(argv[4]);
    gen(0, n); gen(1, n);
    Op prog[MAXDEPTH + 1]; int len = read_ops(stdin, prog, MAXDEPTH);
    Stats s = eval_full(prog, len, DIR_, n);
    printf("{\"n\":%d,\"m\":%d,\"total\":%ld,\"valid\":%ld,\"distinct_valid\":%ld,\"collisions\":%ld,\"invalid\":%ld,\"oob\":%ld,\"counts\":[%ld,%ld]}\n",
           n, M_, s.total, s.valid, s.distinct_valid, s.collisions, s.invalid, s.oob, nobj_[0][n], nobj_[1][n]);
    return 0;
  }
  fprintf(stderr, "unknown command\n");
  return 2;
}
