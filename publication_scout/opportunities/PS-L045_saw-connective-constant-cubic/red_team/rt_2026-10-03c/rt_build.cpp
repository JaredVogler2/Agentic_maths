// Red-team fresh implementation (written without importing project code), PS-L045, 2026-10-03c.
// Walks on Z^d (d=2,3) with w_i != w_j whenever 0 < j-i <= K.
// State: trimmed suffix (as step string) of the walk, keeping vertices w_{n-j} for which j + |w_n - w_{n-j}|_1 <= K
// (taking the MAX such j over all j, without assuming monotonicity -> keeps a superset if non-monotone).
// Canonical form: first-appearance axis relabelling (axis order and sign by first occurrence) -- differs from
// the project's min-over-48-images canonicalisation.  Hash: custom open addressing.
// Outputs: number of orbits, nnz, exact counts f_K(n) for n<=NMAX (unsigned __int128, via lumped DP),
// power-iteration rho, and an exact integer Collatz-Wielandt certificate checked in __int128.
// usage: rt_build d K [nmax]
#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64; typedef __int128 i128; typedef unsigned __int128 u128;
int D, K;
// direction code: 2*axis + sign (sign 0 => +1, 1 => -1)
static inline u64 encode(const int* s, int L){ u64 k = 0; for (int i = 0; i < L; i++) k = k * 8 + (u64)(s[i] + 1); return k; } // digits 1..6, so length is implicit
static inline int decode(u64 k, int* s){ int t[64]; int L = 0; while (k){ t[L++] = (int)(k % 8) - 1; k /= 8; } for (int i = 0; i < L; i++) s[i] = t[L - 1 - i]; return L; }
static inline void canon(int* s, int L){ int amap[3] = {-1,-1,-1}, smap[3] = {0,0,0}; int nxt = 0;
  for (int i = 0; i < L; i++){ int a = s[i] >> 1, g = s[i] & 1; if (amap[a] < 0){ amap[a] = nxt++; smap[a] = g; } s[i] = 2*amap[a] + (g ^ smap[a]); } }
struct HT { vector<u64> k; vector<uint32_t> v; u64 mask; size_t n = 0;
  HT(int lg){ k.assign(1ull << lg, 0); v.assign(1ull << lg, 0); mask = (1ull << lg) - 1; }
  static inline u64 h(u64 x){ x ^= x >> 33; x *= 0xff51afd7ed558ccdULL; x ^= x >> 33; x *= 0xc4ceb9fe1a85ec53ULL; x ^= x >> 33; return x; }
  // key 0 is the empty state; store key+1
  pair<uint32_t,bool> get(u64 key, uint32_t newid){ u64 kk = key + 1; u64 i = h(kk) & mask; while (k[i]){ if (k[i] == kk) return {v[i], false}; i = (i + 1) & mask; } k[i] = kk; v[i] = newid; n++; return {newid, true}; } };
int main(int argc, char** argv){
  D = atoi(argv[1]); K = atoi(argv[2]); int NMAX = argc > 3 ? atoi(argv[3]) : 30;
  int lg = 4; while ((1ull << lg) < 60000000ull && lg < 27) lg++; if (K <= 12) lg = 22;
  HT ht(lg); vector<u64> keys; keys.push_back(0); ht.get(0, 0);
  vector<uint32_t> tgt; vector<uint32_t> rp{0};
  int s[64], t[64]; int pos[64][3];
  for (size_t q = 0; q < keys.size(); q++){
    int L = decode(keys[q], s);
    for (int d = 0; d < 2*D; d++){
      // positions relative to new endpoint: p_0 = 0, p_j = p_{j-1} - step_{last-j+1}
      t[0] = 0; for (int i = 0; i < L; i++) t[i] = s[i]; t[L] = d; int M = L + 1; // steps t[0..M-1]
      int c[3] = {0,0,0}; bool bad = false; int keep = 0;
      for (int j = 1; j <= M; j++){ int st = t[M - j]; c[st >> 1] -= (st & 1) ? -1 : 1; // undo step
        int dist = abs(c[0]) + abs(c[1]) + abs(c[2]);
        if (dist == 0 && j <= K){ bad = true; break; }
        if (j + dist <= K) keep = j; }
      if (bad) continue;
      int u[64]; for (int i = 0; i < keep; i++) u[i] = t[M - keep + i]; canon(u, keep);
      u64 key = encode(u, keep); auto r = ht.get(key, (uint32_t)keys.size()); if (r.second) keys.push_back(key);
      tgt.push_back(r.first); }
    rp.push_back(tgt.size()); }
  size_t N = keys.size(); fprintf(stderr, "built N=%zu edges=%zu\n", N, tgt.size());
  // count distinct nnz
  size_t nnz = 0; for (size_t i = 0; i < N; i++){ vector<uint32_t> w(tgt.begin()+rp[i], tgt.begin()+rp[i+1]); sort(w.begin(), w.end()); nnz += unique(w.begin(), w.end()) - w.begin(); }
  printf("d=%d K=%d orbits=%zu nnz=%zu edges=%zu\n", D, K, N, nnz, tgt.size());
  // exact counts: g_n(i) = # n-step continuations from state i; f(n) = g_n(0). g_{n+1} = B g_n.
  { vector<u128> g(N, 1), g2(N); for (int n = 0; n <= NMAX; n++){ u128 x = g[0]; char buf[64]; int p = 63; buf[p] = 0; if (!x) buf[--p] = '0'; while (x){ buf[--p] = '0' + (int)(x % 10); x /= 10; } printf("f(%d)=%s\n", n, buf + p);
      if (n == NMAX) break; for (size_t i = 0; i < N; i++){ u128 a = 0; for (uint32_t e = rp[i]; e < rp[i+1]; e++) a += g[tgt[e]]; g2[i] = a; } swap(g, g2); } }
  // power iteration on B (right eigenvector)
  vector<double> v(N, 1.0), w(N); double lo = 0, hi = 1e9;
  for (int it = 0; it < 3000; it++){ double mx = 0; lo = 1e18; hi = 0;
    for (size_t i = 0; i < N; i++){ double a = 0; for (uint32_t e = rp[i]; e < rp[i+1]; e++) a += v[tgt[e]]; w[i] = a; }
    for (size_t i = 0; i < N; i++){ if (v[i] > 0){ double r = w[i] / v[i]; lo = min(lo, r); hi = max(hi, r); } mx = max(mx, w[i]); }
    for (size_t i = 0; i < N; i++) v[i] = 0.5 * (v[i] + w[i] / mx); // damped (lazy) iteration to avoid periodicity
    if (it > 20 && hi - lo < 1e-11) break; }
  printf("power: lo=%.12f hi=%.12f\n", lo, hi);
  // exact certificate: V_i = floor(v_i * 2^32) + 1 (>=1), P = max ceil(2^24 (BV)_i / V_i)
  vector<long long> V(N); double vm = 0; for (double x : v) vm = max(vm, x);
  for (size_t i = 0; i < N; i++) V[i] = (long long)floor(v[i] / vm * 4294967296.0) + 1;
  long long P = 0; for (size_t i = 0; i < N; i++){ i128 a = 0; for (uint32_t e = rp[i]; e < rp[i+1]; e++) a += V[tgt[e]]; i128 num = a * ((i128)1 << 24); long long p = (long long)((num + V[i] - 1) / V[i]); P = max(P, p); }
  // independent re-check of the certificate inequality for every row
  size_t badrows = 0; for (size_t i = 0; i < N; i++){ i128 a = 0; for (uint32_t e = rp[i]; e < rp[i+1]; e++) a += V[tgt[e]]; if (a * ((i128)1 << 24) > (i128)P * V[i]) badrows++; if (V[i] < 1) badrows++; }
  printf("cert: P=%lld Q=2^24 lambda=%.10f badrows=%zu\n", P, P / 16777216.0, badrows);
  // negative control: P-1 must fail
  size_t bad2 = 0; for (size_t i = 0; i < N; i++){ i128 a = 0; for (uint32_t e = rp[i]; e < rp[i+1]; e++) a += V[tgt[e]]; if (a * ((i128)1 << 24) > (i128)(P - 1) * V[i]) bad2++; }
  printf("negctl P-1: badrows=%zu (%s)\n", bad2, bad2 ? "rejected" : "ACCEPTED");
}
