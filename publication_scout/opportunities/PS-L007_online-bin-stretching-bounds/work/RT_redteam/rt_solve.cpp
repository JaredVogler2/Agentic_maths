// Red-team independent solver for the Online Bin Stretching lower-bound game G(m,S,T).
// Written from the frozen statement only (deep_dive.md s1), WITHOUT reading/importing work/A1_minimax/bs.cpp.
// Game: adversary sends integer items x in [1,S]; after each item the multiset must fit offline into m bins of cap S.
// Algorithm places x in a bin with load+x <= T-1. Adversary wins if no bin is legal.
// Offline feasibility: dense boolean array DP over the load vector of bins 1..m-1 (bin m implicit), recomputed
// from scratch per multiset and memoised (the folder's solver reportedly uses DFS bin packing; its checker uses a
// sorted-configuration-set DP). Pruning: only "min bin can absorb all remaining volume" (sound for the algorithm).
// Usage: rt_solve m S T [treefile]
#include <bits/stdc++.h>
using namespace std;
int m, S, T;
unordered_map<string, bool> fitmemo, winmemo;
long long nstates = 0;

bool fits(const vector<int>& cnt) {
    string key(cnt.begin(), cnt.end());
    auto it = fitmemo.find(key);
    if (it != fitmemo.end()) return it->second;
    int total = 0;
    for (int x = 1; x <= S; x++) total += cnt[x] * x;
    bool res;
    if (total > m * S) res = false;
    else {
        int d = m - 1, B = S + 1;
        size_t N = 1;
        for (int i = 0; i < d; i++) N *= B;
        vector<char> cur(N, 0), nxt;
        cur[0] = 1;
        int placed = 0;
        for (int x = S; x >= 1; x--)
            for (int c = 0; c < cnt[x]; c++) {
                nxt.assign(N, 0);
                placed += x;
                for (size_t idx = 0; idx < N; idx++) {
                    if (!cur[idx]) continue;
                    // decode
                    size_t r = idx; int s = 0; int v[16];
                    for (int i = 0; i < d; i++) { v[i] = r % B; r /= B; s += v[i]; }
                    // implicit bin: load = placed - x - s; put x there if fits
                    if (placed - s <= S) nxt[idx] = 1;
                    size_t mul = 1;
                    for (int i = 0; i < d; i++) {
                        if (v[i] + x <= S) nxt[idx + mul * x] = 1;
                        mul *= B;
                    }
                }
                cur.swap(nxt);
            }
        res = false;
        for (size_t idx = 0; idx < N; idx++) if (cur[idx]) { res = true; break; }
    }
    fitmemo[key] = res;
    return res;
}

string key_of(const vector<int>& loads, const vector<int>& cnt) {
    string k;
    for (int l : loads) k.push_back((char)l);
    k.push_back((char)255);
    for (int x = 1; x <= S; x++) k.push_back((char)cnt[x]);
    return k;
}

// returns true iff adversary wins from (loads sorted desc, cnt)
bool adv(vector<int> loads, vector<int>& cnt, int total) {
    int mn = loads.back();
    if (mn + (m * S - total) <= T - 1) return false;
    string k = key_of(loads, cnt);
    auto it = winmemo.find(k);
    if (it != winmemo.end()) return it->second;
    nstates++;
    bool win = false;
    for (int x = S; x >= 1 && !win; x--) {
        if (total + x > m * S) continue;
        cnt[x]++;
        if (!fits(cnt)) { cnt[x]--; continue; }
        bool allwin = true; bool anylegal = false;
        set<vector<int>> done;
        for (int i = 0; i < m && allwin; i++) {
            if (loads[i] + x > T - 1) continue;
            anylegal = true;
            vector<int> nl = loads; nl[i] += x; sort(nl.rbegin(), nl.rend());
            if (done.count(nl)) continue;
            done.insert(nl);
            if (!adv(nl, cnt, total + x)) allwin = false;
        }
        cnt[x]--;
        if (!anylegal || allwin) win = true;
    }
    winmemo[k] = win;
    return win;
}

// tree extraction (same text format as the folder's trees so both checkers can read it)
map<string, int> ids; vector<string> lines;
int emit(vector<int> loads, vector<int>& cnt, int total) {
    string k = key_of(loads, cnt);
    auto it = ids.find(k);
    if (it != ids.end()) return it->second;
    int id = ids.size(); ids[k] = id; lines.push_back("");
    for (int x = S; x >= 1; x--) {
        if (total + x > m * S) continue;
        cnt[x]++;
        if (!fits(cnt)) { cnt[x]--; continue; }
        bool allwin = true; bool anylegal = false; set<vector<int>> ch;
        for (int i = 0; i < m && allwin; i++) {
            if (loads[i] + x > T - 1) continue;
            anylegal = true;
            vector<int> nl = loads; nl[i] += x; sort(nl.rbegin(), nl.rend());
            ch.insert(nl);
            if (!adv(nl, cnt, total + x)) allwin = false;
        }
        if (!anylegal || allwin) {
            string chs;
            for (auto& nl : ch) {
                int cid = emit(nl, cnt, total + x);
                if (!chs.empty()) chs += ";";
                for (int i = 0; i < m; i++) chs += (i ? "," : "") + to_string(nl[i]);
                chs += ":" + to_string(cid);
            }
            cnt[x]--;
            string ld, it2;
            for (int i = 0; i < m; i++) ld += (i ? "," : "") + to_string(loads[i]);
            for (int y = S; y >= 1; y--) for (int c = 0; c < cnt[y]; c++) it2 += (it2.empty() ? "" : ",") + to_string(y);
            lines[id] = to_string(id) + "|" + ld + "|" + it2 + "|" + to_string(x) + "|" + chs;
            return id;
        }
        cnt[x]--;
    }
    fprintf(stderr, "emit failure\n"); exit(2);
}

int main(int argc, char** argv) {
    m = atoi(argv[1]); S = atoi(argv[2]); T = atoi(argv[3]);
    vector<int> loads(m, 0), cnt(S + 1, 0);
    auto t0 = chrono::steady_clock::now();
    bool w = adv(loads, cnt, 0);
    double sec = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    printf("m=%d S=%d T=%d -> %s  states=%lld fitmemo=%zu time=%.2fs\n", m, S, T,
           w ? "ADVERSARY WINS (LB T/S certified by tree)" : "ALGORITHM WINS", nstates, fitmemo.size(), sec);
    if (w && argc > 4) {
        emit(loads, cnt, 0);
        FILE* f = fopen(argv[4], "w");
        fprintf(f, "#m=%d S=%d T=%d\n", m, S, T);
        for (auto& l : lines) fprintf(f, "%s\n", l.c_str());
        fclose(f);
        printf("tree nodes=%zu written to %s\n", lines.size(), argv[4]);
    }
}
