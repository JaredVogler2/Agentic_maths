// Exhaustive audit of Chen-Hall arXiv:2609.28751v1 Sec. 6 (phase-grid assignment algorithm), Theorem 2 and Lemma 6.
// Exact integer arithmetic only.
//   F*    : min over all N! permutations of the earliest (left-shifted) schedule cost (standard dominance).
//   ALG   : literal Sec. 6.2: phases A = {r_j mod p}; R_j(a) = a + p*ceil((r_j - a)/p);
//           T_a = {R_i(a) + k p : 0<=k<N}; edge (j,t) iff t >= r_j, cost w_j (t+p-d_j)^+;
//           min-cost matching covering all jobs (Hungarian, rectangular N x |T_a|); best phase.
//   GRID  : independent per-phase optimum by enumerating permutations and left-justifying on the phase-a grid
//           (checks Lemma 6: matching value == best grid schedule value).
// Checks per instance:
//   (34)  2W (F_alg - F*) <= p (W^2 - sum w^2)
//   (35)  2W^2 (F_alg + pW) <= (3W^2 - sum w^2)(F* + pW)        [Phi_alg/Phi* <= 3/2 - sum w^2/(2W^2)]
//         2N (F_alg + pW) <= (3N - 1)(F* + pW)                  [<= 3/2 - 1/(2N)]
//         2q (F_alg + pW) <= (3q - 1)(F* + pW), q = |A|          [refinement p. 32]
// Enumeration: N jobs, p in [1,pmax], r_j in [0,rmax], d_j in [0,dmax], w_j in [1,wmax]; jobs taken as a
// nondecreasing multiset (job-order symmetry) to cut the count.
// Usage: pg_audit N pmax rmax dmax wmax [rel]      (rel: d_j = r_j + delta, delta in [0,dmax])
//        pg_audit rand N count seed pmax rmax dmax wmax   (uniform random instances, absolute d in [0,dmax])
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;

static ll ceil_div(ll a, ll b) { // b>0
    return a >= 0 ? (a + b - 1) / b : -((-a) / b);
}

// Hungarian for n rows <= m cols (e-maxx), returns min cost. INF marks forbidden edges.
static const ll INF = (ll)4e18;
static ll hungarian(const vector<vector<ll>>& a, int n, int m) {
    const ll BIG = (ll)1e15;
    vector<ll> u(n + 1), v(m + 1); vector<int> p(m + 1), way(m + 1);
    for (int i = 1; i <= n; i++) {
        p[0] = i; int j0 = 0; vector<ll> minv(m + 1, INF); vector<char> used(m + 1, false);
        do { used[j0] = true; int i0 = p[j0], j1 = 0; ll delta = INF;
            for (int j = 1; j <= m; j++) if (!used[j]) { ll c = a[i0 - 1][j - 1]; ll cur = (c >= BIG ? BIG : c) - u[i0] - v[j];
                if (cur < minv[j]) { minv[j] = cur; way[j] = j0; } if (minv[j] < delta) { delta = minv[j]; j1 = j; } }
            for (int j = 0; j <= m; j++) if (used[j]) { u[p[j]] += delta; v[j] -= delta; } else minv[j] -= delta;
            j0 = j1; } while (p[j0] != 0);
        do { int j1 = way[j0]; p[j0] = p[j1]; j0 = j1; } while (j0);
    }
    ll s = 0; for (int j = 1; j <= m; j++) if (p[j]) { ll c = a[p[j] - 1][j - 1]; if (c >= BIG) return INF; s += c; }
    return s;
}

int N, pmax, rmax, dmax, wmax;
ll cnt = 0, viol34 = 0, viol35 = 0, violN = 0, violq = 0, violL6 = 0;
vector<ll> maxnum, maxden; // max ratio per N tracked as fraction Phi_alg/Phi*
ll best_num = 0, best_den = 1; string best_inst;

void check(ll p, const vector<ll>& r, const vector<ll>& d, const vector<ll>& w) {
    int n = r.size();
    vector<int> perm(n); iota(perm.begin(), perm.end(), 0);
    ll Fstar = INF;
    do { ll C = 0, F = 0; for (int k = 0; k < n; k++) { int j = perm[k]; ll s = max(r[j], C); C = s + p; F += w[j] * max(0LL, C - d[j]); }
        Fstar = min(Fstar, F); } while (next_permutation(perm.begin(), perm.end()));
    set<ll> A; for (ll x : r) A.insert(((x % p) + p) % p);
    ll Falg = INF;
    for (ll a : A) {
        vector<ll> R(n); for (int j = 0; j < n; j++) R[j] = a + p * ceil_div(r[j] - a, p);
        set<ll> Ts; for (int i = 0; i < n; i++) for (int k = 0; k < n; k++) Ts.insert(R[i] + k * p);
        vector<ll> T(Ts.begin(), Ts.end()); int m = T.size();
        vector<vector<ll>> cost(n, vector<ll>(m));
        for (int j = 0; j < n; j++) for (int t = 0; t < m; t++)
            cost[j][t] = (T[t] >= r[j]) ? w[j] * max(0LL, T[t] + p - d[j]) : (ll)2e15;
        ll val = hungarian(cost, n, m);
        // Lemma 6 cross-check: best grid schedule by permutations + left-justify on grid
        ll g = INF; iota(perm.begin(), perm.end(), 0);
        do { ll C = LLONG_MIN / 4, F = 0; bool first = true;
            for (int k = 0; k < n; k++) { int j = perm[k]; ll s = first ? R[j] : max(R[j], C); first = false; C = s + p; F += w[j] * max(0LL, C - d[j]); }
            g = min(g, F); } while (next_permutation(perm.begin(), perm.end()));
        if (g != val) { violL6++; if (violL6 < 5) fprintf(stderr, "L6 mismatch p=%lld a=%lld match=%lld grid=%lld\n", p, a, val, g); }
        Falg = min(Falg, val);
    }
    ll W = 0, S2 = 0; for (ll x : w) { W += x; S2 += x * x; }
    ll q = A.size();
    cnt++;
    if (2 * W * (Falg - Fstar) > p * (W * W - S2)) { viol34++; }
    __int128 lhs = (__int128)2 * W * W * (Falg + p * W), rhs = (__int128)(3 * W * W - S2) * (Fstar + p * W);
    if (lhs > rhs) viol35++;
    if ((__int128)2 * n * (Falg + p * W) > (__int128)(3 * n - 1) * (Fstar + p * W)) violN++;
    if ((__int128)2 * q * (Falg + p * W) > (__int128)(3 * q - 1) * (Fstar + p * W)) violq++;
    ll num = Falg + p * W, den = Fstar + p * W;
    if ((__int128)num * best_den > (__int128)best_num * den) { best_num = num; best_den = den;
        char buf[512]; string s = "p=" + to_string(p) + " jobs(r,d,w):";
        for (int j = 0; j < n; j++) { snprintf(buf, sizeof buf, " (%lld,%lld,%lld)", r[j], d[j], w[j]); s += buf; }
        s += " F*=" + to_string(Fstar) + " Falg=" + to_string(Falg); best_inst = s; }
}

int main(int argc, char** argv) {
    if (string(argv[1]) == "rand") {
        N = atoi(argv[2]); ll count = atoll(argv[3]); unsigned seed = atoi(argv[4]);
        pmax = atoi(argv[5]); rmax = atoi(argv[6]); dmax = atoi(argv[7]); wmax = atoi(argv[8]);
        mt19937_64 g(seed);
        for (ll it = 0; it < count; it++) {
            ll p = 1 + g() % pmax; vector<ll> r(N), d(N), w(N);
            for (int j = 0; j < N; j++) { r[j] = g() % (rmax + 1); d[j] = g() % (dmax + 1); w[j] = 1 + g() % wmax; }
            check(p, r, d, w);
        }
        printf("RAND N=%d count=%lld seed=%u pmax=%d rmax=%d dmax=%d wmax=%d instances=%lld viol34=%lld viol35=%lld viol_N=%lld viol_q=%lld lemma6_mismatch=%lld max_ratio=%lld/%lld=%.6f bound=%.6f\n",
               N, count, seed, pmax, rmax, dmax, wmax, cnt, viol34, viol35, violN, violq, violL6, best_num, best_den, (double)best_num / best_den, 1.5 - 0.5 / N);
        printf("argmax: %s\n", best_inst.c_str());
        return 0;
    }
    bool rel = (argc > 6 && string(argv[6]) == "rel");
    N = atoi(argv[1]); pmax = atoi(argv[2]); rmax = atoi(argv[3]); dmax = atoi(argv[4]); wmax = atoi(argv[5]);
    // job types encoded as integer index
    vector<array<ll, 3>> types;
    for (ll r = 0; r <= rmax; r++) for (ll d = 0; d <= dmax; d++) for (ll w = 1; w <= wmax; w++) types.push_back({r, d, w});
    int K = types.size();
    for (ll p = 1; p <= pmax; p++) {
        vector<int> idx(N, 0);
        while (true) {
            vector<ll> r(N), d(N), w(N);
            for (int j = 0; j < N; j++) { r[j] = types[idx[j]][0]; d[j] = types[idx[j]][1] + (rel ? r[j] : 0); w[j] = types[idx[j]][2]; }
            check(p, r, d, w);
            int j = N - 1; while (j >= 0 && idx[j] == K - 1) j--;
            if (j < 0) break;
            idx[j]++; for (int k = j + 1; k < N; k++) idx[k] = idx[j];
        }
    }
    double ratio = (double)best_num / best_den, bound = 1.5 - 0.5 / N;
    printf("%sN=%d pmax=%d rmax=%d dmax=%d wmax=%d instances=%lld viol34=%lld viol35=%lld viol_N=%lld viol_q=%lld lemma6_mismatch=%lld max_ratio=%lld/%lld=%.6f bound=%.6f\n", rel ? "REL " : "",
           N, pmax, rmax, dmax, wmax, cnt, viol34, viol35, violN, violq, violL6, best_num, best_den, ratio, bound);
    printf("argmax: %s\n", best_inst.c_str());
    return 0;
}
