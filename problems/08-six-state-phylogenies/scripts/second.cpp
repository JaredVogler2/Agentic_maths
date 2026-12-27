// Independent verifier for 22- and 23-leaf certificates.
// Usage: g++ -O3 -std=c++20 -fopenmp second.cpp -o second
//        ./second 22 witness22.txt
// For a binary tree, two distinct state spans intersect iff they share
// an edge. At a common internal vertex each span uses two of three edges.
// An edge is shared iff both states occur on both sides of the split.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using U = uint32_t;
using B = uint64_t;

void require(bool ok) {
    if (!ok) throw runtime_error("invalid certificate");
}

struct Parse {
    string shape, digits;
    int pos = 0, color = 0, leaves = 0;
    int count[4] = {1,1,1,1};
    U leaf[24] = {};
    vector<vector<int>> adj;
    U subtree(U states, int parent = -1) {
        bool root = parent == -1;
        int node = adj.size();
        adj.emplace_back();
        if (!root) {
            adj[parent].push_back(node);
            adj[node].push_back(parent);
        }
        char ch = shape.at(pos++);
        if (ch == '.') {
            require(!root && leaves < 23);
            leaf[leaves++] = states;
            return states;
        }
        require(ch == '(');
        if (!root) {
            int c = digits.at(color++) - '0';
            require(c >= 0 && c < 4 && count[c] < 6);
            // Descending a cut edge starts a fresh state in that character.
            states &= ~(63u << (7*c));
            states |= 1u << (7*c + count[c]++);
        }
        U seen = 0;
        int arity = 0;
        while (shape.at(pos) != ')') {
            seen |= subtree(states, node);
            ++arity;
        }
        ++pos;
        if (root && pos < int(shape.size()) && shape[pos] == '|') {
            ++pos;
            seen |= subtree(states, node);
            ++arity;
        }
        require(arity == (root ? 3 : 2));
        return seen;
    }
    string encode(int node, int parent) const {
        vector<string> children;
        for (int v: adj[node])
            if (v != parent) children.push_back(encode(v, node));
        sort(children.begin(), children.end());
        string result = "(";
        for (const string &s: children) result += s;
        return result + ")";
    }
    // Prune all current leaves together to find the center vertex or
    // center edge, independent of the root chosen in the witness.
    string canonical() const {
        vector<int> degree;
        for (const auto &a: adj) degree.push_back(a.size());
        int left = degree.size();
        while (left > 2) {
            vector<int> layer;
            for (int i=0; i<int(degree.size()); ++i)
                if (degree[i] == 1) layer.push_back(i);
            require(!layer.empty());
            for (int i: layer) {
                degree[i] = -1;
                for (int v: adj[i]) if (degree[v]>0) --degree[v];
            }
            left -= layer.size();
        }
        vector<int> center;
        for (int i=0; i<int(degree.size()); ++i)
            if (degree[i] >= 0) center.push_back(i);
        if (center.size() == 1) return encode(center[0], -1);
        require(center.size() == 2);
        string a = encode(center[0], center[1]), b = encode(center[1], center[0]);
        return min(a,b) + "|" + max(a,b);
    }
    void read(int n) {
        U seen = subtree(1u | 1u<<7 | 1u<<14 | 1u<<21);
        require(pos == int(shape.size()) && color == int(digits.size()));
        require(leaves == n && color == n-3);
        for (int c = 0; c < 4; ++c)
            require(((seen >> (7*c)) & 63u) == (1u << count[c])-1);
    }
};

struct Tree {
    // Each edge is represented by the set of leaves away from leaf 0
    // and a mask of its own index and those of all descendant edges.
    U side[43];
    B below[43];
};

struct Search {
    int n, solutions = 0;
    U low[4096], high[2048];
    Tree stack[24];
    U states(U x) const { return low[x & 4095] | high[x >> 12]; }
    static bool conflict(U x) {
        // Four 6-bit state sets with a guard bit each to avoid borrow.
        constexpr U ones = 1u | 1u<<7 | 1u<<14 | 1u<<21;
        return (x & ((x | (ones << 6)) - ones)) != 0;
    }
    void extend(int k) {
        if (k == n) { ++solutions; return; }
        Tree &p = stack[k], &q = stack[k+1];
        int m = 2*k-3;
        U next = 1u << k, s = states(next);
        B options = (B(1)<<m)-1;
        for (int i = 0; i < m; ++i) {
            U a = states(p.side[i]), b = states((next-1)^p.side[i]);
            // If the new leaf lies outside this side, the original split
            // has states a vs (b|s). Inside gives (a|s) vs b. Insertion
            // exactly on this edge creates both splits and must pass both.
            if (conflict(a & (b|s))) options &= p.below[i] ^ (B(1)<<i);
            if (conflict((a|s) & b)) options &= ~p.below[i];
            if (!options) return;
        }
        while (options && solutions < 2) {
            int j = countr_zero(options);
            options &= options-1;
            B added = B(3)<<m;
            for (int i = 0; i < m; ++i) {
                bool ancestor = i != j && (p.below[i] & (B(1)<<j));
                q.side[i] = p.side[i] | (ancestor ? next : 0);
                q.below[i] = p.below[i] | (ancestor ? added : 0);
            }
            q.side[m] = next;
            q.below[m] = B(1)<<m;
            q.side[m+1] = p.side[j] | next;
            q.below[m+1] = p.below[j] | added;
            extend(k+1);
        }
    }
    bool unique(Parse &p) {
        n = p.leaves;
        low[0] = high[0] = 0;
        for (U i=1; i<4096; ++i)
            low[i] = low[i & (i-1)] | p.leaf[countr_zero(i)];
        for (U i=1; i<(1u<<(n-12)); ++i)
            high[i] = high[i & (i-1)] | p.leaf[12+countr_zero(i)];
        Tree &t = stack[3];
        t.side[0]=2; t.side[1]=4; t.side[2]=6;
        t.below[0]=1; t.below[1]=2; t.below[2]=7;
        // Every labeled binary tree has one predecessor obtained by
        // pruning the last leaf and suppressing its degree-two neighbor.
        // Nonconvex restrictions cannot become convex by adding leaves.
        extend(3);
        return solutions == 1;
    }
};

int main(int argc, char **argv) {
    require(argc == 3);
    int n = stoi(argv[1]);
    require(n == 22 || n == 23);
    ifstream f(argv[2]);
    require(bool(f));
    vector<pair<string,string>> data;
    set<string> shapes;
    string shape, colors;
    while (f >> shape) {
        require(bool(f >> colors) && shapes.insert(shape).second);
        data.emplace_back(shape, colors);
    }
    vector<string> canonical(data.size());
    int pass = 0;
    #pragma omp parallel for schedule(dynamic,16) reduction(+:pass)
    for (int i=0; i<int(data.size()); ++i) {
        Parse p;
        p.shape = data[i].first;
        p.digits = data[i].second;
        p.read(n);
        canonical[i] = p.canonical();
        Search search;
        if (search.unique(p)) ++pass;
        else cerr << "nonunique certificate on row " << (i+1) << '\n';
    }
    sort(canonical.begin(), canonical.end());
    require(adjacent_find(canonical.begin(), canonical.end()) == canonical.end());
    cout << n << " leaves, " << data.size() << " nonisomorphic shapes, "
         << pass << " unique convex realizations, "
         << data.size()-pass << " failures\n";
    return pass == int(data.size()) && pass == (n==22 ? 52233 : 114796) ? 0 : 1;
}
