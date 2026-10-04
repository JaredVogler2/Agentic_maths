// PS-L012 A1: exact adversary-vs-algorithm game for online-list P||Cmax (deterministic, non-preemptive).
// Adversary presents integer job sizes from {1..G} (optionally non-decreasing), at most N jobs.
// The algorithm assigns each job irrevocably to one of m identical machines.
// The adversary WINS at ratio p/q if it can force  q * (online makespan) >= p * OPT(jobs so far)
// at some point. A win proves: every deterministic online algorithm has competitive ratio >= p/q.
// OPT is computed exactly (integers) by a branch-and-bound decision procedure.
// Usage: game m G N p q mono [treefile]
//   mono = 1 : adversary restricted to non-decreasing sizes (a restriction of the adversary only;
//              any tree found is still a valid lower-bound certificate).
#include <bits/stdc++.h>
using namespace std;
static int M, G, N, P, Q, MONO;
static unordered_map<string, int> optCache;
static unordered_map<string, int> memo;   // key -> 0 (algorithm survives) or s (adversary wins by playing s)
static long long nodes = 0;

static bool fits(const vector<int>& js, size_t i, vector<int>& bins, int C) {
    if (i == js.size()) return true;
    int last = -1;
    for (int b = 0; b < M; b++) {
        if (bins[b] == last) continue;      // symmetric bin
        last = bins[b];
        if (bins[b] + js[i] > C) continue;
        bins[b] += js[i];
        bool ok = fits(js, i + 1, bins, C);
        bins[b] -= js[i];
        if (ok) return true;
        if (bins[b] == 0) break;            // empty bins are symmetric
    }
    return false;
}

static int OPT(const vector<int>& jobsAsc) {
    string k(jobsAsc.begin(), jobsAsc.end());
    auto it = optCache.find(k);
    if (it != optCache.end()) return it->second;
    vector<int> js(jobsAsc.rbegin(), jobsAsc.rend());
    int sum = 0;
    for (int x : js) sum += x;
    int lb = max(js[0], (sum + M - 1) / M);
    if ((int)js.size() > M) lb = max(lb, js[M - 1] + js[M]);
    int C = lb;
    while (true) {
        vector<int> bins(M, 0);
        if (fits(js, 0, bins, C)) break;
        C++;
    }
    optCache[k] = C;
    return C;
}

static string key(const vector<int>& loads, const vector<int>& jobs) {
    string k;
    for (int l : loads) { k.push_back((char)(l & 255)); k.push_back((char)(l >> 8)); }
    k.push_back('|');
    for (int j : jobs) k.push_back((char)j);
    return k;
}

static bool advWins(const vector<int>& loads, const vector<int>& jobs, int last) {
    if ((int)jobs.size() >= N) return false;
    string k = key(loads, jobs);
    auto it = memo.find(k);
    if (it != memo.end()) return it->second > 0;
    nodes++;
    int lo = MONO ? max(1, last) : 1;
    int result = 0;
    int maxload = loads[M - 1];
    for (int s = G; s >= lo && !result; s--) {
        vector<int> nj = jobs;
        nj.insert(upper_bound(nj.begin(), nj.end(), s), s);
        int opt = OPT(nj);
        bool allLose = true;
        // try machines from least loaded (usually best for the algorithm) for early cut-off
        int prev = -1;
        for (int b = 0; b < M && allLose; b++) {
            if (loads[b] == prev) continue;
            prev = loads[b];
            int nl = loads[b] + s;
            int mk = max(nl, maxload);
            if ((long long)Q * mk >= (long long)P * opt) continue;   // algorithm loses immediately
            vector<int> L = loads;
            L[b] = nl;
            sort(L.begin(), L.end());
            if (!advWins(L, nj, s)) allLose = false;
        }
        if (allLose) result = s;
    }
    memo[k] = result;
    return result > 0;
}

static long long treeNodes = 0;
static void emit(ostream& o, const vector<int>& loads, const vector<int>& jobs) {
    string k = key(loads, jobs);
    int s = memo.at(k);
    treeNodes++;
    vector<int> nj = jobs;
    nj.insert(upper_bound(nj.begin(), nj.end(), s), s);
    int opt = OPT(nj);
    o << "{\"s\":" << s << ",\"c\":{";
    int prev = -1;
    bool first = true;
    for (int b = 0; b < M; b++) {
        if (loads[b] == prev) continue;
        prev = loads[b];
        if (!first) o << ",";
        first = false;
        o << "\"" << loads[b] << "\":";
        int nl = loads[b] + s;
        int mk = max(nl, loads[M - 1]);
        if ((long long)Q * mk >= (long long)P * opt) { o << "\"W\""; continue; }
        vector<int> L = loads;
        L[b] = nl;
        sort(L.begin(), L.end());
        emit(o, L, nj);
    }
    o << "}}";
}

int main(int argc, char** argv) {
    if (argc < 7) { fprintf(stderr, "usage: game m G N p q mono [treefile]\n"); return 2; }
    M = atoi(argv[1]); G = atoi(argv[2]); N = atoi(argv[3]); P = atoi(argv[4]); Q = atoi(argv[5]); MONO = atoi(argv[6]);
    auto t0 = chrono::steady_clock::now();
    vector<int> loads(M, 0), jobs;
    bool w = advWins(loads, jobs, 0);
    double sec = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    printf("m=%d G=%d N=%d ratio=%d/%d=%.6f mono=%d : %s  states=%lld optcache=%zu time=%.2fs\n", M, G, N, P, Q,
           (double)P / Q, MONO, w ? "ADVERSARY_WINS" : "ALGORITHM_SURVIVES", nodes, optCache.size(), sec);
    if (w && argc > 7) {
        ofstream o(argv[7]);
        o << "{\"m\":" << M << ",\"p\":" << P << ",\"q\":" << Q << ",\"root\":";
        emit(o, loads, jobs);
        o << "}\n";
        printf("tree nodes (adversary requests) = %lld written to %s\n", treeNodes, argv[7]);
    }
    return 0;
}
