// Exact method 2: dynamic programming over (set of sequenced jobs, completion time of last job),
// enumerating earliest (left-shifted) schedules of all permutations. Generic for 1|r_j,p_j=p|sum w_j T_j;
// uses none of the paper's structural lemmas. Exact integer arithmetic (__int128).
// Pruning: a state is dropped iff cost + LB(rest) > UB, where UB is the cost of a schedule that the
// caller has verified to be feasible, and LB(rest) = sum_{k in rest} w_k max(0, max(r_k,t)+p-d_k) is a valid
// lower bound (each remaining job completes no earlier than max(r_k,t)+p). Pareto dominance per subset:
// (C1,c1) dominates (C2,c2) if C1<=C2 and c1<=c2 (completion time later can only hurt).
// Closure (generic, exact): when every remaining job is released by the current completion time C, the rest is
// 1|p_j=p|sum w_jT_j started at C, solved exactly as a k x k assignment of jobs to slots C+P,...,C+kP
// (Hungarian method, integer arithmetic). Left-justification makes consecutive slots w.l.o.g.
// Input (stdin): N p UB ; then N lines r d w.  Output: OPT (min cost <= UB, or "NONE"), #states.
#include <bits/stdc++.h>
using namespace std;
typedef __int128 i128;
typedef long long ll;
typedef unsigned long long ull;

static string s128(i128 x) {
    if (x == 0) return "0";
    bool neg = x < 0; if (neg) x = -x;
    string s; while (x > 0) { s += char('0' + (int)(x % 10)); x /= 10; }
    if (neg) s += '-';
    reverse(s.begin(), s.end()); return s;
}
static i128 parse128(const string& s) { i128 v = 0; bool neg = false; size_t i = 0;
    if (s[0] == '-') { neg = true; i = 1; } for (; i < s.size(); i++) v = v * 10 + (s[i] - '0'); return neg ? -v : v; }


// Hungarian (min-cost perfect matching), square n x n, __int128 costs. e-maxx formulation.
static i128 hungarian(const vector<vector<i128>>& a) {
    int n = a.size(); const i128 INF = ((i128)1) << 120;
    vector<i128> u(n + 1, 0), v(n + 1, 0); vector<int> pp(n + 1, 0), way(n + 1, 0);
    for (int i = 1; i <= n; i++) {
        pp[0] = i; int j0 = 0; vector<i128> minv(n + 1, INF); vector<char> used(n + 1, 0);
        do { used[j0] = 1; int i0 = pp[j0], j1 = 0; i128 delta = INF;
            for (int j = 1; j <= n; j++) if (!used[j]) { i128 cur = a[i0 - 1][j - 1] - u[i0] - v[j];
                if (cur < minv[j]) { minv[j] = cur; way[j] = j0; } if (minv[j] < delta) { delta = minv[j]; j1 = j; } }
            for (int j = 0; j <= n; j++) if (used[j]) { u[pp[j]] += delta; v[j] -= delta; } else minv[j] -= delta;
            j0 = j1; } while (pp[j0] != 0);
        do { int j1 = way[j0]; pp[j0] = pp[j1]; j0 = j1; } while (j0);
    }
    i128 s = 0; for (int j = 1; j <= n; j++) s += a[pp[j] - 1][j - 1]; return s;
}
int main() {
    int N; string ps, ubs; cin >> N >> ps >> ubs;
    i128 p = parse128(ps), UB = parse128(ubs);
    vector<i128> r(N), d(N), w(N);
    for (int i = 0; i < N; i++) { string a, b, c; cin >> a >> b >> c; r[i] = parse128(a); d[i] = parse128(b); w[i] = parse128(c); }
    if (N > 64) { cerr << "N>64\n"; return 1; }
    ull full = (N == 64) ? ~0ULL : ((1ULL << N) - 1);
    // LB1: each remaining job individually at its earliest completion max(r_k,t)+p.
    // LB2: remaining jobs complete at distinct times >= t+p, t+2p, ...; with D = max remaining due date,
    //      cost >= sum_i w_(i) (t + i p - D)^+ (weights sorted nonincreasing; rearrangement inequality).
    vector<int> byw(N); iota(byw.begin(), byw.end(), 0);
    sort(byw.begin(), byw.end(), [&](int a, int b) { return w[a] > w[b]; });
    auto LB = [&](ull rest, i128 t) {
        i128 s1 = 0, Dm = -(((i128)1) << 100);
        for (int k = 0; k < N; k++) if (rest >> k & 1ULL) {
            i128 c = max(r[k], t) + p - d[k]; if (c > 0) s1 += w[k] * c; if (d[k] > Dm) Dm = d[k]; }
        i128 s2 = 0; int i = 0;
        for (int idx = 0; idx < N; idx++) { int k = byw[idx]; if (rest >> k & 1ULL) { i++;
            i128 c = t + p * i - Dm; if (c > 0) s2 += w[k] * c; } }
        return s1 > s2 ? s1 : s2;
    };
    // layer: map mask -> pareto vector of (C, cost)
    unordered_map<ull, vector<pair<i128, i128>>> cur, nxt;
    cur[0].push_back({(i128)0, (i128)0});  // machine free at time 0 (all r >= 0)
    long long total_states = 1;
    i128 closed_best = -1; long long closures = 0;
    for (int layer = 0; layer < N; layer++) {
        nxt.clear();
        for (auto& kv : cur) {
            ull mask = kv.first;
            for (auto& st : kv.second) {
                i128 C = st.first, cost = st.second;
                {   // closure test
                    vector<int> rest; bool allrel = true;
                    for (int k = 0; k < N; k++) if (!(mask >> k & 1ULL)) { rest.push_back(k); if (r[k] > C) allrel = false; }
                    if (allrel && !rest.empty()) {
                        int kk = rest.size(); vector<vector<i128>> a(kk, vector<i128>(kk));
                        for (int x = 0; x < kk; x++) for (int y = 0; y < kk; y++) {
                            i128 t = C + p * (y + 1) - d[rest[x]]; a[x][y] = t > 0 ? w[rest[x]] * t : 0; }
                        i128 tot = cost + hungarian(a); closures++;
                        if (tot <= UB && (closed_best < 0 || tot < closed_best)) closed_best = tot;
                        continue;
                    }
                }
                for (int j = 0; j < N; j++) if (!(mask >> j & 1ULL)) {
                    i128 s = max(r[j], C), Cn = s + p;
                    i128 tard = Cn - d[j]; i128 cn = cost + (tard > 0 ? w[j] * tard : 0);
                    if (cn > UB) continue;
                    ull nm = mask | (1ULL << j);
                    if (cn + LB(full & ~nm, Cn) > UB) continue;
                    auto& vec = nxt[nm];
                    bool dom = false;
                    for (auto& q : vec) if (q.first <= Cn && q.second <= cn) { dom = true; break; }
                    if (dom) continue;
                    vector<pair<i128, i128>> keep; keep.reserve(vec.size() + 1);
                    for (auto& q : vec) if (!(Cn <= q.first && cn <= q.second)) keep.push_back(q);
                    keep.push_back({Cn, cn}); vec.swap(keep);
                }
            }
        }
        long long cnt = 0; for (auto& kv : nxt) cnt += kv.second.size();
        total_states += cnt;
        cerr << "layer " << layer + 1 << " masks " << nxt.size() << " states " << cnt << "\n";
        swap(cur, nxt);
        if (cur.empty()) break;
    }
    i128 best = closed_best;
    if (cur.count(full)) for (auto& q : cur[full]) if (best < 0 || q.second < best) best = q.second;
    cout << (best < 0 ? string("NONE") : s128(best)) << " " << total_states << " closures " << closures << "\n";
    return 0;
}
