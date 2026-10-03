// PS-L007 A1: exact minimax solver for the Online Bin Stretching lower-bound game, written from the definition.
// Game(m, S, T, mon): offline capacity S (integer scale), algorithm must keep every bin load <= T-1.
// Adversary sends an integer item x in [1, S] such that all items sent so far plus x fit into m bins of capacity S.
// Algorithm places x into some bin with load + x <= T-1; if no such bin exists the adversary wins.
// If the adversary has a winning strategy, the stretching factor of every deterministic online algorithm is >= T/S.
// Optional restriction (only weakens the adversary, so a found tree is still a valid lower bound):
//   mon >= 0: each item must be >= (previous item) - mon   (Boehm-Simon "monotonicity"); mon = -1: unrestricted.
// Only sound pruning used: GS1 (if some bin can absorb all remaining volume m*S - total, the algorithm wins).
// Output (if adversary wins): a DAG file, one line per adversary node:
//   id | loads (sorted desc) | items (sorted desc) | x | children "childloads:childid;..."  (leaf if no children)
// The checker (check_tree.py) recomputes everything from the root and does not trust stored loads/items.
#include <bits/stdc++.h>
using namespace std;

int m, S, T, MON;
unordered_map<string, char> feasMemo;   // multiset -> fits offline?
unordered_map<string, int> memo;        // state -> winning item (>0) or 0 (alg wins)
long long nodes = 0;

static string mkey(const vector<int>& cnt) { return string(cnt.begin(), cnt.end()); }

// exact bin packing of a multiset (counts) into m bins of capacity S: DFS, items largest first, symmetry on equal bins
static bool packDFS(vector<int>& items, int idx, vector<int>& bins) {
    if (idx == (int)items.size()) return true;
    int it = items[idx];
    for (int b = 0; b < m; b++) {
        if (bins[b] + it > S) continue;
        bool dup = false;
        for (int c = 0; c < b; c++) if (bins[c] == bins[b]) { dup = true; break; }
        if (dup) continue;
        bins[b] += it;
        if (packDFS(items, idx + 1, bins)) { bins[b] -= it; return true; }
        bins[b] -= it;
    }
    return false;
}
static bool feasible(const vector<int>& cnt) {
    string k = mkey(cnt);
    auto f = feasMemo.find(k);
    if (f != feasMemo.end()) return f->second;
    vector<int> items; int tot = 0;
    for (int s = S; s >= 1; s--) for (int j = 0; j < cnt[s]; j++) { items.push_back(s); tot += s; }
    bool ok;
    if (tot > m * S) ok = false;
    else { vector<int> bins(m, 0); ok = packDFS(items, 0, bins); }
    feasMemo[k] = ok;
    return ok;
}

static string skey(const vector<int>& loads, const vector<int>& cnt, int last) {
    string k(loads.begin(), loads.end());
    k.push_back((char)(MON >= 0 ? last : 0));
    k += mkey(cnt);
    return k;
}

// returns winning item (>0) if adversary wins from this state, else 0
static int adv(vector<int>& loads, vector<int>& cnt, int last, int total) {
    string k = skey(loads, cnt, last);
    auto f = memo.find(k);
    if (f != memo.end()) return f->second;
    nodes++;
    int res = 0;
    int remaining = m * S - total;
    // GS1: a bin can absorb everything that can still come
    if (loads[m - 1] + remaining <= T - 1) { memo[k] = 0; return 0; }
    int lo = 1;
    if (MON >= 0 && last > 0) lo = max(1, last - MON);
    for (int x = min(S, remaining); x >= lo && !res; x--) {
        cnt[x]++;
        bool ok = feasible(cnt);
        if (ok) {
            bool anyLegal = false, allWin = true;
            for (int b = 0; b < m && allWin; b++) {
                if (loads[b] + x > T - 1) continue;
                if (b > 0 && loads[b] == loads[b - 1]) continue;  // same load, symmetric
                anyLegal = true;
                vector<int> nl = loads; nl[b] += x; sort(nl.rbegin(), nl.rend());
                if (!adv(nl, cnt, x, total + x)) allWin = false;
            }
            if (!anyLegal || allWin) res = x;
        }
        cnt[x]--;
    }
    memo[k] = res;
    return res;
}

// tree output
unordered_map<string, long long> ids;
long long nextId = 0;
FILE* out;
static long long emit(vector<int>& loads, vector<int>& cnt, int last, int total) {
    string k = skey(loads, cnt, last);
    auto f = ids.find(k);
    if (f != ids.end()) return f->second;
    int x = memo.at(k);
    if (x <= 0) { fprintf(stderr, "emit on non-winning state\n"); exit(2); }
    long long id = nextId++;
    ids[k] = id;
    cnt[x]++;
    vector<pair<string, long long>> ch;
    for (int b = 0; b < m; b++) {
        if (loads[b] + x > T - 1) continue;
        if (b > 0 && loads[b] == loads[b - 1]) continue;
        vector<int> nl = loads; nl[b] += x; sort(nl.rbegin(), nl.rend());
        long long cid = emit(nl, cnt, x, total + x);
        string ls; for (int i = 0; i < m; i++) { if (i) ls += ","; ls += to_string(nl[i]); }
        ch.push_back({ls, cid});
    }
    cnt[x]--;
    string ls, is;
    for (int i = 0; i < m; i++) { if (i) ls += ","; ls += to_string(loads[i]); }
    bool first = true;
    for (int s = S; s >= 1; s--) for (int j = 0; j < cnt[s]; j++) { if (!first) is += ","; is += to_string(s); first = false; }
    fprintf(out, "%lld|%s|%s|%d|", id, ls.c_str(), is.c_str(), x);
    for (size_t i = 0; i < ch.size(); i++) fprintf(out, "%s%s:%lld", i ? ";" : "", ch[i].first.c_str(), ch[i].second);
    fprintf(out, "\n");
    return id;
}

int main(int argc, char** argv) {
    if (argc < 5) { fprintf(stderr, "usage: bs m S T mon [treefile]\n"); return 1; }
    m = atoi(argv[1]); S = atoi(argv[2]); T = atoi(argv[3]); MON = atoi(argv[4]);
    auto t0 = chrono::steady_clock::now();
    vector<int> loads(m, 0), cnt(S + 1, 0);
    int r = adv(loads, cnt, 0, 0);
    double sec = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    printf("m=%d S=%d T=%d mon=%d result=%s first_item=%d states=%lld feas_memo=%zu time=%.2fs\n", m, S, T, MON,
           r ? "ADVERSARY_WINS(lower bound T/S holds)" : "ALGORITHM_WINS(no LB found in this restricted game)", r, nodes,
           feasMemo.size(), sec);
    if (r && argc >= 6) {
        out = fopen(argv[5], "w");
        fprintf(out, "#m=%d S=%d T=%d mon=%d\n", m, S, T, MON);
        emit(loads, cnt, 0, 0);
        fclose(out);
        printf("tree nodes written=%lld\n", nextId);
    }
    return 0;
}
