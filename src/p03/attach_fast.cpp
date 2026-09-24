// attach_fast: C++ CEGAR engine (E1) for the n = 19, alpha >= 3 leaves of the Earth-Moon small-order problem.
//
// Vertices: B = [0,t) (base), W = [t,16), I = [16,19).  G[B] is given either
//   (a) fixed: the base H (--base FILE, one line "t m u1 v1 ... um vm"), or
//   (b) structured (--universal u --fmin fmin --fdeg fdeg --hmin --hmax): vertices [0,u) adjacent to all of B,
//       factor F = [u,t) free with e(F) >= fmin and min degree in F >= fdeg, and hmin <= e(G[B]) <= hmax.
// Static constraints: I independent; every degree >= 9; e(G) <= 102; lexicographic symmetry breaking inside W
// (rows over B), inside I (rows over B u W) and, in mode (b), inside F (rows over F, Codish-style consecutive
// comparisons ignoring the two compared columns).  Optional: --alpha3 (no independent 4-set), --gallai (degree-9
// vertices induce no C4 and no diamond).
// Lazy cuts (each a monotone clause, valid for every graph in the family):
//   colour: a proper 9-colouring c of the current graph -> some variable pair with c(u)=c(v) is an edge;
//   k9:     a 9-clique -> not all its variable pairs;
//   dens:   e(G[A]) > 6|A|-12 -> not all present variable pairs inside A;
//   bip:    e(A,B) > 4(|A|+|B|)-8 -> not all present variable pairs between A and B.
// Graphs passing all cuts are printed as SURVIVOR lines and blocked (they need a genuine thickness-2 test).
// Output: summary line; with --log FILE, every cut with its witness (JSON lines) for the independent checker.
#include "cadical.hpp"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <map>
#include <algorithm>
#include <chrono>
using namespace std;

static const int N = 19;
int t, s_, U = -1, fmin_ = 0, fdeg = 0, hmin = 0, hmax = 1000, EMAX = 102, MINDEG = 9;
bool alpha3 = false, gallai = false, fixedBase = false, counting = true; long stopAfterSurvivors = -1; int multiCut = 0; bool liftI = false;
int nvars = 0;
int var_[N][N];            // edge variable or 0 (fixed)
bool fixedEdge[N][N];      // fixed present
CaDiCaL::Solver *S;
vector<vector<int>> baseClauses;
FILE *logf = nullptr;
bool lazyGallai = false, lazyNosub = false;
int hiLit[N];   // literal <-> deg(v) >= 10 (0 if constant)
int hiConst[N] = {-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1}; // 1: always >=10, -1: never, 0: literal

int newVar() { return ++nvars; }
void addClause(const vector<int> &c) { for (int l : c) S->add(l); S->add(0); baseClauses.push_back(c); }

// sequential counter: returns r[j] (j=0..k-1) with r[j] <-> (at least j+1 of lits true), full equivalence
vector<int> counter(const vector<int> &lits, int k) {
    int n = lits.size();
    vector<vector<int>> R(n, vector<int>(k, 0));
    for (int i = 0; i < n; i++) for (int j = 0; j < k; j++) R[i][j] = newVar();
    // i = 0
    addClause({-lits[0], R[0][0]}); addClause({lits[0], -R[0][0]});
    for (int j = 1; j < k; j++) addClause({-R[0][j]});
    for (int i = 1; i < n; i++) {
        for (int j = 0; j < k; j++) {
            // R[i][j] <-> R[i-1][j] or (lits[i] and R[i-1][j-1])   (R[i-1][-1] = true)
            addClause({-R[i - 1][j], R[i][j]});
            if (j == 0) { addClause({-lits[i], R[i][0]}); addClause({-R[i][0], R[i - 1][0], lits[i]}); }
            else {
                addClause({-lits[i], -R[i - 1][j - 1], R[i][j]});
                addClause({-R[i][j], R[i - 1][j], lits[i]});
                addClause({-R[i][j], R[i - 1][j], R[i - 1][j - 1]});
            }
        }
    }
    return R[n - 1];
}
void atLeast(const vector<int> &lits, int k) { if (k <= 0) return; if (k > (int)lits.size()) { addClause({}); return; } auto r = counter(lits, k); addClause({r[k - 1]}); }
void atMost(const vector<int> &lits, int k) { if (k >= (int)lits.size()) return; if (k < 0) { addClause({}); return; } auto r = counter(lits, k + 1); addClause({-r[k]}); }

// literal "edge uv present": returns 0 if fixed present (true), INT_MIN-ish if absent
const int TRUE_ = 1 << 30, FALSE_ = -(1 << 30);
int E(int u, int v) { if (u == v) return FALSE_; if (fixedEdge[u][v]) return TRUE_; if (var_[u][v]) return var_[u][v]; return FALSE_; }

// lex: row(i) >= row(j) over columns cols (excluding i,j)
void lexGE(int i, int j, const vector<int> &cols) {
    int eqPrev = 0; vector<int> cs;
    for (int c : cols) if (c != i && c != j) cs.push_back(c);
    for (size_t k = 0; k < cs.size(); k++) {
        int A = E(i, cs[k]), B = E(j, cs[k]);
        // clause: eqPrev -> (A or not B)
        auto lit = [](int x) { return x; };
        vector<int> cl;
        if (eqPrev) cl.push_back(-eqPrev);
        bool sat = false;
        if (A == TRUE_) sat = true; else if (A != FALSE_) cl.push_back(A);
        if (B == FALSE_) sat = true; else if (B != TRUE_) cl.push_back(-B);
        if (!sat) addClause(cl);
        if (k + 1 == cs.size()) break;
        // e <-> eqPrev and (A <-> B)
        int e = newVar();
        auto val = [](int x) { return x; };
        (void)lit; (void)val;
        // encode with constants handled
        auto addC = [&](vector<int> c) { vector<int> out; for (int l : c) { if (l == TRUE_) return; if (l == -FALSE_) return; if (l == FALSE_ || l == -TRUE_) continue; out.push_back(l); } addClause(out); };
        if (eqPrev) addC({-e, eqPrev});
        addC({-e, -A, B}); addC({-e, A, -B});
        vector<int> base; if (eqPrev) base.push_back(-eqPrev);
        vector<int> c1 = base; c1.push_back(e); c1.push_back(A); c1.push_back(B); addC(c1);
        vector<int> c2 = base; c2.push_back(e); c2.push_back(-A); c2.push_back(-B); addC(c2);
        eqPrev = e;
    }
}

// ---------- graph utilities on bitmasks ----------
unsigned adj[N];
int colour_[N];
bool colourRec(int nColoured, unsigned used[], int k) {
    if (nColoured == N) return true;
    // DSATUR: pick uncoloured vertex with max saturation
    int best = -1, bestSat = -1, bestDeg = -1;
    for (int v = 0; v < N; v++) if (colour_[v] < 0) {
        unsigned sat = 0; for (int u = 0; u < N; u++) if ((adj[v] >> u & 1) && colour_[u] >= 0) sat |= 1u << colour_[u];
        int ss = __builtin_popcount(sat), dd = __builtin_popcount(adj[v]);
        if (ss > bestSat || (ss == bestSat && dd > bestDeg)) { best = v; bestSat = ss; bestDeg = dd; }
    }
    unsigned sat = 0; for (int u = 0; u < N; u++) if ((adj[best] >> u & 1) && colour_[u] >= 0) sat |= 1u << colour_[u];
    int maxUsed = 0; for (int v = 0; v < N; v++) if (colour_[v] >= 0) maxUsed = max(maxUsed, colour_[v] + 1);
    for (int c = 0; c < k && c <= maxUsed; c++) if (!(sat >> c & 1)) {
        colour_[best] = c;
        if (colourRec(nColoured + 1, used, k)) return true;
        colour_[best] = -1;
    }
    return false;
}
bool colourable(int k) { for (int v = 0; v < N; v++) colour_[v] = -1; unsigned used[1]; return colourRec(0, used, k); }

int cliqueBest; unsigned cliqueSet;
void cliqueRec(unsigned R, unsigned P, int size) {
    if (!P) { if (size > cliqueBest) { cliqueBest = size; cliqueSet = R; } return; }
    if (size + __builtin_popcount(P) <= cliqueBest) return;
    while (P) {
        if (size + __builtin_popcount(P) <= cliqueBest) return;
        int v = __builtin_ctz(P); P &= P - 1;
        cliqueRec(R | 1u << v, P & adj[v], size + 1);
    }
}

// counting obstruction; returns kind 0 none, 1 dens, 2 bip, sets masks
int countingObstruction(unsigned &Aout, unsigned &Bout) {
    unsigned full = (1u << N) - 1; int bestKind = 0, bestSize = 1 << 30;
    for (unsigned A = 1; A <= full; A++) {
        int a = __builtin_popcount(A);
        if (a >= 3) {
            int e2 = 0; for (unsigned X = A; X; X &= X - 1) { int v = __builtin_ctz(X); e2 += __builtin_popcount(adj[v] & A); }
            int e = e2 / 2; if (e > 6 * a - 12 && e < bestSize) { bestKind = 1; Aout = A; Bout = 0; bestSize = e; }
        }
        int val = -4 * a + 8, cnt = 0, b = 0; unsigned Bm = 0;
        for (int v = 0; v < N; v++) if (!(A >> v & 1)) { int d = __builtin_popcount(adj[v] & A); if (d > 4) { val += d - 4; cnt += d; Bm |= 1u << v; b++; } }
        if (a + b >= 3 && val > 0 && cnt < bestSize) { bestKind = 2; Aout = A; Bout = Bm; bestSize = cnt; }
        if (A == full) break;
    }
    return bestKind;
}


long nns = 0, ngal = 0;
double tSolve = 0, tColour = 0;
// literal meaning "edge uv present" in the CURRENT solver sense; returns 0 for constants (and sets cval)
static bool isEdge(int u, int v) { return adj[u] >> v & 1; }
// no dominated non-neighbour: x !~ y and N(x) subset of N(y) is impossible in a vertex-critical graph
bool nosubViolation(vector<int> &cut, string &wit) {
    for (int x = 0; x < N; x++) for (int y = 0; y < N; y++) if (x != y && !isEdge(x, y) && (adj[x] & ~adj[y]) == 0) {
        // clause: E(x,y) or OR_{z not adj x} E(x,z) or OR_{z adj x and y} not E(y,z)
        bool sat = false; cut.clear();
        auto push = [&](int l, bool pos) { if (l == TRUE_) { if (pos) sat = true; return; } if (l == FALSE_) { if (!pos) sat = true; return; } cut.push_back(pos ? l : -l); };
        push(E(x, y), true);
        for (int z = 0; z < N; z++) if (z != x && z != y) {
            if (!isEdge(x, z)) push(E(x, z), true);
            else push(E(y, z), false);
        }
        if (sat) { cut.clear(); continue; } // cannot happen for a genuine violation
        wit = "\"x\":" + to_string(x) + ",\"y\":" + to_string(y);
        return true;
    }
    return false;
}
// Gallai: degree-9 vertices (deg exactly 9) induce no C4 and no diamond
bool gallaiViolation(vector<int> &cut, string &wit) {
    int deg[N]; for (int v = 0; v < N; v++) deg[v] = __builtin_popcount(adj[v]);
    for (int a = 0; a < N; a++) if (deg[a] == 9) for (int b = a + 1; b < N; b++) if (deg[b] == 9) for (int c = b + 1; c < N; c++) if (deg[c] == 9) for (int d = c + 1; d < N; d++) if (deg[d] == 9) {
        int Q[4] = {a, b, c, d}; int m = 0;
        for (int i = 0; i < 4; i++) for (int j = i + 1; j < 4; j++) m += isEdge(Q[i], Q[j]);
        bool bad = false;
        if (m == 5) bad = true; // diamond
        if (m == 4) { bool tri = false; for (int i = 0; i < 4; i++) { int q[3], k = 0; for (int j = 0; j < 4; j++) if (j != i) q[k++] = Q[j]; if (isEdge(q[0], q[1]) && isEdge(q[0], q[2]) && isEdge(q[1], q[2])) tri = true; }
                      bool deg2 = true; for (int i = 0; i < 4; i++) { int dd = 0; for (int j = 0; j < 4; j++) if (j != i) dd += isEdge(Q[i], Q[j]); if (dd != 2) deg2 = false; }
                      if (deg2 && !tri) bad = true; } // induced C4
        if (!bad) continue;
        // clause: some vertex gets degree >= 10, or the induced subgraph on Q changes
        cut.clear(); bool sat = false;
        for (int i = 0; i < 4; i++) { int v = Q[i]; if (hiConst[v] == 1) sat = true; else if (hiConst[v] == 0) cut.push_back(hiLit[v]); }
        for (int i = 0; i < 4; i++) for (int j = i + 1; j < 4; j++) {
            int l = E(Q[i], Q[j]); bool present = isEdge(Q[i], Q[j]);
            if (l == TRUE_) { if (!present) sat = true; continue; } if (l == FALSE_) { if (present) sat = true; continue; }
            cut.push_back(present ? -l : l);
        }
        if (sat) { cut.clear(); continue; }
        wit = "\"Q\":[" + to_string(a) + "," + to_string(b) + "," + to_string(c) + "," + to_string(d) + "],\"pattern\":\"" + (m == 5 ? "diamond" : "C4") + "\"";
        return true;
    }
    return false;
}

int main(int argc, char **argv) {
    string baseFile, logFile, resumeFile; long maxIter = 1L << 40;
    for (int i = 1; i < argc; i++) {
        string a = argv[i];
        if (a == "--t") t = atoi(argv[++i]);
        else if (a == "--base") { baseFile = argv[++i]; fixedBase = true; }
        else if (a == "--universal") U = atoi(argv[++i]);
        else if (a == "--fmin") fmin_ = atoi(argv[++i]);
        else if (a == "--fdeg") fdeg = atoi(argv[++i]);
        else if (a == "--hmin") hmin = atoi(argv[++i]);
        else if (a == "--hmax") hmax = atoi(argv[++i]);
        else if (a == "--emax") EMAX = atoi(argv[++i]);
        else if (a == "--alpha3") alpha3 = true;
        else if (a == "--gallai") gallai = true;
        else if (a == "--log") logFile = argv[++i];
        else if (a == "--resume") resumeFile = argv[++i];
        else if (a == "--multi-cut") multiCut = atoi(argv[++i]);
        else if (a == "--lift") liftI = true;
        else if (a == "--no-counting") counting = false;
        else if (a == "--lazy-gallai") lazyGallai = true;
        else if (a == "--lazy-nosub") lazyNosub = true;
        else if (a == "--stop-after-survivors") stopAfterSurvivors = atol(argv[++i]);
        else if (a == "--max-iter") maxIter = atol(argv[++i]);
        else { fprintf(stderr, "unknown option %s\n", a.c_str()); return 2; }
    }
    s_ = 16 - t;
    S = new CaDiCaL::Solver();
    memset(var_, 0, sizeof var_); memset(fixedEdge, 0, sizeof fixedEdge);
    int nfixedB = 0;
    if (fixedBase) {
        FILE *f = fopen(baseFile.c_str(), "r"); int tt, m; if (fscanf(f, "%d %d", &tt, &m) != 2 || tt != t) { fprintf(stderr, "bad base\n"); return 2; }
        for (int i = 0; i < m; i++) { int u, v; if (fscanf(f, "%d %d", &u, &v) != 2) return 2; fixedEdge[u][v] = fixedEdge[v][u] = true; nfixedB++; }
        fclose(f);
    } else {
        for (int u = 0; u < U; u++) for (int v = 0; v < t; v++) if (u != v && !fixedEdge[u][v]) { fixedEdge[u][v] = fixedEdge[v][u] = true; nfixedB++; }
    }
    // variables
    for (int u = 0; u < N; u++) for (int v = u + 1; v < N; v++) {
        if (fixedEdge[u][v]) continue;
        bool inB = u < t && v < t, inI = u >= 16 && v >= 16;
        if (inI) continue;
        if (inB && fixedBase) continue;
        var_[u][v] = var_[v][u] = newVar();
    }
    int nEdgeVars = nvars;
    auto litsOf = [&](int v) { vector<int> L; for (int u = 0; u < N; u++) if (u != v && var_[u][v]) L.push_back(var_[u][v]); return L; };
    auto fixedDeg = [&](int v) { int d = 0; for (int u = 0; u < N; u++) if (fixedEdge[u][v]) d++; return d; };
    for (int v = 0; v < N; v++) atLeast(litsOf(v), MINDEG - fixedDeg(v));
    vector<int> all; for (int u = 0; u < N; u++) for (int v = u + 1; v < N; v++) if (var_[u][v]) all.push_back(var_[u][v]);
    int nfixed = 0; for (int u = 0; u < N; u++) for (int v = u + 1; v < N; v++) if (fixedEdge[u][v]) nfixed++;
    atMost(all, EMAX - nfixed);
    vector<int> Bcols, BWcols; for (int c = 0; c < t; c++) Bcols.push_back(c); for (int c = 0; c < 16; c++) BWcols.push_back(c);
    if (!fixedBase) {
        vector<int> hb; for (int u = 0; u < t; u++) for (int v = u + 1; v < t; v++) if (var_[u][v]) hb.push_back(var_[u][v]);
        atMost(hb, hmax - nfixedB); atLeast(hb, hmin - nfixedB);
        vector<int> fe; for (int u = U; u < t; u++) for (int v = u + 1; v < t; v++) fe.push_back(var_[u][v]);
        atLeast(fe, fmin_);
        for (int v = U; v < t; v++) { vector<int> L; for (int u = U; u < t; u++) if (u != v) L.push_back(var_[u][v]); atLeast(L, fdeg); }
        vector<int> Fcols; for (int c = U; c < t; c++) Fcols.push_back(c);
        for (int i = U; i + 1 < t; i++) lexGE(i, i + 1, Fcols);
    }
    for (int i = t; i + 1 < 16; i++) lexGE(i, i + 1, Bcols);
    for (int i = 16; i + 1 < N; i++) lexGE(i, i + 1, BWcols);
    if (alpha3) {
        for (int a = 0; a < N; a++) for (int b = a + 1; b < N; b++) for (int c = b + 1; c < N; c++) for (int d = c + 1; d < N; d++) {
            int q[4] = {a, b, c, d}; vector<int> cl; bool sat = false;
            for (int x = 0; x < 4; x++) for (int y = x + 1; y < 4; y++) { int l = E(q[x], q[y]); if (l == TRUE_) sat = true; else if (l != FALSE_) cl.push_back(l); }
            if (!sat) addClause(cl);
        }
    }
    if (gallai) {
        int low[N];
        for (int v = 0; v < N; v++) {
            auto L = litsOf(v); int need = 10 - fixedDeg(v); // deg >= 10  <->  at least `need` variable edges
            low[v] = newVar();
            if (need <= 0) { addClause({-low[v]}); continue; }
            if (need > (int)L.size()) { addClause({low[v]}); continue; }
            auto r = counter(L, need);
            addClause({-low[v], -r[need - 1]}); addClause({low[v], r[need - 1]});
        }
        for (int a = 0; a < N; a++) for (int b = a + 1; b < N; b++) for (int c = b + 1; c < N; c++) for (int d = c + 1; d < N; d++) {
            int Q[4] = {a, b, c, d};
            int cyc3[3][4] = {{a, b, c, d}, {a, b, d, c}, {a, c, b, d}};
            for (int z = 0; z < 3; z++) {
                int p = cyc3[z][0], q = cyc3[z][1], r = cyc3[z][2], w = cyc3[z][3];
                int cy[4][2] = {{p, q}, {q, r}, {r, w}, {w, p}}; int ch[2][2] = {{p, r}, {q, w}};
                for (int pat = 0; pat < 3; pat++) { // 0: no chords (C4), 1: only chord0, 2: only chord1  (diamonds)
                    vector<int> cl; bool sat = false;
                    for (int x = 0; x < 4; x++) cl.push_back(-low[Q[x]]);
                    for (int x = 0; x < 4; x++) { int l = E(cy[x][0], cy[x][1]); if (l == FALSE_) sat = true; else if (l != TRUE_) cl.push_back(-l); }
                    int c0 = E(ch[0][0], ch[0][1]), c1 = E(ch[1][0], ch[1][1]);
                    bool want0 = (pat == 1), want1 = (pat == 2); // pattern: chord0 present iff want0, chord1 present iff want1
                    // forbid: (c0 == want0) and (c1 == want1)
                    auto addNeg = [&](int l, bool want) { if (want) { if (l == FALSE_) sat = true; else if (l != TRUE_) cl.push_back(-l); } else { if (l == TRUE_) sat = true; else if (l != FALSE_) cl.push_back(l); } };
                    addNeg(c0, want0); addNeg(c1, want1);
                    if (!sat) addClause(cl);
                }
            }
        }
    }
    if (lazyGallai) {
        for (int v = 0; v < N; v++) {
            auto L = litsOf(v); int need = 10 - fixedDeg(v);
            if (need <= 0) { hiConst[v] = 1; hiLit[v] = 0; continue; }
            if (need > (int)L.size()) { hiConst[v] = -1; hiLit[v] = 0; continue; }
            auto r = counter(L, need); hiConst[v] = 0; hiLit[v] = r[need - 1];
        }
    }
    if (!logFile.empty()) { logf = fopen(logFile.c_str(), "w");
        fprintf(logf, "{\"kind\":\"header\",\"t\":%d,\"s\":%d,\"mode\":\"%s\",\"U\":%d,\"fmin\":%d,\"fdeg\":%d,\"hmin\":%d,\"hmax\":%d,\"emax\":%d,\"alpha3\":%d,\"gallai\":%d,\"fixed_edges\":[", t, s_, fixedBase ? "fixed" : "universal", U, fmin_, fdeg, hmin, hmax, EMAX, (int)alpha3, (int)gallai);
        bool first = true; for (int u = 0; u < N; u++) for (int v = u + 1; v < N; v++) if (fixedEdge[u][v]) { fprintf(logf, "%s[%d,%d]", first ? "" : ",", u, v); first = false; }
        fprintf(logf, "]}\n"); }
    fprintf(stderr, "vars %d (edge vars %d) clauses %zu\n", nvars, nEdgeVars, baseClauses.size());
    long resumed = 0;
    if (!resumeFile.empty()) {
        FILE *rf = fopen(resumeFile.c_str(), "r");
        if (!rf) { fprintf(stderr, "cannot open resume file\n"); return 2; }
        static char line[1 << 20];
        while (fgets(line, sizeof line, rf)) {
            size_t L = strlen(line); if (L == 0 || line[L - 1] != '\n') break;   // truncated last line: ignore
            char *p = strstr(line, "\"clause\":[");
            if (!p) continue;
            if (!strstr(line, "]}")) continue;
            p += strlen("\"clause\":[");
            vector<int> cl; bool ok = true;
            while (*p == '[') {
                int sg, u, v, n2 = 0;
                if (sscanf(p, "[%d,%d,%d]%n", &sg, &u, &v, &n2) != 3) { ok = false; break; }
                p += n2; if (*p == ',') p++;
                int lit;
                if (sg == 1 || sg == -1) { if (u < 0 || v < 0 || u >= N || v >= N || !var_[u][v]) { ok = false; break; } lit = sg * var_[u][v]; }
                else if (sg == 2 || sg == -2) { if (!(lazyGallai && hiConst[u] == 0)) { ok = false; break; } lit = (sg > 0 ? 1 : -1) * hiLit[u]; }
                else { ok = false; break; }
                cl.push_back(lit);
            }
            if (!ok) { fprintf(stderr, "resume: unparsable or incompatible clause line skipped\n"); continue; }
            for (int l : cl) S->add(l); S->add(0);
            if (logf) { fputs(line, logf); }
            resumed++;
        }
        fclose(rf);
        fprintf(stderr, "resumed %ld clauses from %s\n", resumed, resumeFile.c_str());
    }

    long it = 0, nc = 0, nk = 0, nd = 0, nb = 0, nsurv = 0; nns = 0; ngal = 0;
    auto t0 = chrono::steady_clock::now();
    while (it < maxIter) {
        it++;
        auto tS0 = chrono::steady_clock::now();
        int res = S->solve();
        tSolve += chrono::duration<double>(chrono::steady_clock::now() - tS0).count();
        if (res == 20) break;
        if (res != 10) { fprintf(stderr, "solver error %d\n", res); return 3; }
        for (int v = 0; v < N; v++) adj[v] = 0;
        for (int u = 0; u < N; u++) for (int v = u + 1; v < N; v++) {
            bool p = fixedEdge[u][v] || (var_[u][v] && S->val(var_[u][v]) > 0);
            if (p) { adj[u] |= 1u << v; adj[v] |= 1u << u; }
        }
        vector<int> cut; string kind; string wit;
        auto tC0 = chrono::steady_clock::now();
        bool isCol = colourable(9);
        tColour += chrono::duration<double>(chrono::steady_clock::now() - tC0).count();
        if (isCol && liftI) {
            // lifted cut: psi = colouring restricted to V \ I (vertices 0..15). Constraint:
            //   OR_{u<v<16, psi(u)=psi(v), var} e(u,v)  OR  y_16 OR y_17 OR y_18,
            //   y_i -> OR_{v<16, psi(v)=c} e(i,v)   for every colour c (i sees all 9 colours of psi).
            int y[3];
            for (int k = 0; k < 3; k++) {
                y[k] = newVar(); int i = 16 + k;
                for (int c = 0; c < 9; c++) {
                    vector<int> cl = {-y[k]}; bool sat = false;
                    for (int v = 0; v < 16; v++) if (colour_[v] == c) { int l = E(i, v); if (l == TRUE_) sat = true; else if (l != FALSE_) cl.push_back(l); }
                    if (!sat) { for (int l : cl) S->add(l); S->add(0); }
                }
            }
            for (int u = 0; u < 16; u++) for (int v = u + 1; v < 16; v++) if (var_[u][v] && colour_[u] == colour_[v]) cut.push_back(var_[u][v]);
            for (int k = 0; k < 3; k++) cut.push_back(y[k]);
            kind = "lift"; nc++;
            wit = "\"psi\":["; for (int v = 0; v < 16; v++) wit += to_string(colour_[v]) + (v + 1 < 16 ? "," : "]");
            wit += ",\"y\":[" + to_string(y[0]) + "," + to_string(y[1]) + "," + to_string(y[2]) + "]";
        } else if (isCol) {
            for (int u = 0; u < N; u++) for (int v = u + 1; v < N; v++) if (var_[u][v] && colour_[u] == colour_[v]) cut.push_back(var_[u][v]);
            kind = "colour"; nc++;
            wit = "\"colouring\":["; for (int v = 0; v < N; v++) wit += to_string(colour_[v]) + (v + 1 < N ? "," : "]");
        } else {
            cliqueBest = 0; cliqueSet = 0; cliqueRec(0, (1u << N) - 1, 0);
            if (cliqueBest >= 9) {
                vector<int> C; for (int v = 0; v < N; v++) if (cliqueSet >> v & 1) C.push_back(v); C.resize(9);
                for (int x = 0; x < 9; x++) for (int y = x + 1; y < 9; y++) if (var_[C[x]][C[y]]) cut.push_back(-var_[C[x]][C[y]]);
                kind = "k9"; nk++; wit = "\"C\":["; for (int x = 0; x < 9; x++) wit += to_string(C[x]) + (x < 8 ? "," : "]");
            } else {
                unsigned A = 0, Bm = 0; int k = counting ? countingObstruction(A, Bm) : 0;
                if (k == 1) {
                    for (int u = 0; u < N; u++) for (int v = u + 1; v < N; v++) if ((A >> u & 1) && (A >> v & 1) && var_[u][v] && (adj[u] >> v & 1)) cut.push_back(-var_[u][v]);
                    kind = "dens"; nd++; wit = "\"U\":["; bool f = true; for (int v = 0; v < N; v++) if (A >> v & 1) { wit += (f ? "" : ",") + to_string(v); f = false; } wit += "]";
                } else if (k == 2) {
                    for (int u = 0; u < N; u++) for (int v = 0; v < N; v++) if ((A >> u & 1) && (Bm >> v & 1) && var_[u][v] && (adj[u] >> v & 1)) cut.push_back(-var_[u][v]);
                    kind = "bip"; nb++; wit = "\"A\":["; bool f = true; for (int v = 0; v < N; v++) if (A >> v & 1) { wit += (f ? "" : ",") + to_string(v); f = false; }
                    wit += "],\"B\":["; f = true; for (int v = 0; v < N; v++) if (Bm >> v & 1) { wit += (f ? "" : ",") + to_string(v); f = false; } wit += "]";
                } else if (lazyNosub && nosubViolation(cut, wit)) {
                    kind = "nosub"; nns++;
                } else if (lazyGallai && gallaiViolation(cut, wit)) {
                    kind = "gallai"; ngal++;
                } else {
                    kind = "survivor"; nsurv++;
                    printf("SURVIVOR"); for (int u = 0; u < N; u++) for (int v = u + 1; v < N; v++) if (adj[u] >> v & 1) printf(" %d-%d", u, v); printf("\n"); fflush(stdout);
                    for (int u = 0; u < N; u++) for (int v = u + 1; v < N; v++) if (var_[u][v] && (adj[u] >> v & 1)) cut.push_back(-var_[u][v]);
                }
            }
        }
        for (int l : cut) S->add(l); S->add(0);
        vector<vector<int>> extraCuts; vector<vector<int>> extraCols;
        if (kind == "colour" && multiCut > 0) {
            int base[N]; for (int v = 0; v < N; v++) base[v] = colour_[v];
            for (int x = 0; x < N && (int)extraCuts.size() < multiCut; x++) {
                unsigned nbrCols = 0; for (int u = 0; u < N; u++) if (adj[x] >> u & 1) nbrCols |= 1u << base[u];
                for (int j = 0; j < 9 && (int)extraCuts.size() < multiCut; j++) {
                    if (j == base[x] || (nbrCols >> j & 1)) continue;
                    int c2[N]; for (int v = 0; v < N; v++) c2[v] = base[v]; c2[x] = j;   // still proper on the current graph
                    vector<int> cl;
                    for (int u = 0; u < N; u++) for (int v = u + 1; v < N; v++) if (var_[u][v] && c2[u] == c2[v]) cl.push_back(var_[u][v]);
                    for (int l : cl) S->add(l); S->add(0);
                    extraCuts.push_back(cl); extraCols.push_back(vector<int>(c2, c2 + N));
                }
            }
            nc += extraCuts.size();
        }
        if (logf) for (size_t e = 0; e < extraCuts.size(); e++) {
            fprintf(logf, "{\"kind\":\"colour\",\"colouring\":[");
            for (int v = 0; v < N; v++) fprintf(logf, "%d%s", extraCols[e][v], v + 1 < N ? "," : "]");
            fprintf(logf, ",\"clause\":[");
            for (size_t x = 0; x < extraCuts[e].size(); x++) {
                int l = extraCuts[e][x], v = abs(l), uu = -1, vv = -1;
                for (int a = 0; a < N && uu < 0; a++) for (int b = a + 1; b < N; b++) if (var_[a][b] == v) { uu = a; vv = b; break; }
                fprintf(logf, "%s[1,%d,%d]", x ? "," : "", uu, vv);
            }
            fprintf(logf, "]}\n");
        }
        if (logf) {
            fprintf(logf, "{\"kind\":\"%s\"%s%s,\"clause\":[", kind.c_str(), wit.empty() ? "" : ",", wit.c_str());
            for (size_t x = 0; x < cut.size(); x++) {
                int l = cut[x], v = abs(l), uu = -1, vv = -1, kindLit = 1;
                for (int a = 0; a < N && uu < 0; a++) for (int b = a + 1; b < N; b++) if (var_[a][b] == v) { uu = a; vv = b; break; }
                if (uu < 0) for (int a = 0; a < N; a++) if (hiConst[a] == 0 && hiLit[a] == v) { uu = a; vv = 10; kindLit = 2; break; }
                if (uu < 0 && kind == "lift") { uu = 16 + (int)(x - (cut.size() - 3)); vv = 0; kindLit = 3; }
                if (uu < 0) { fprintf(stderr, "internal error: unknown literal %d in cut\n", l); return 4; }
                fprintf(logf, "%s[%d,%d,%d]", x ? "," : "", l > 0 ? kindLit : -kindLit, uu, vv);
            }
            fprintf(logf, "]}\n");
        }
        if (stopAfterSurvivors > 0 && nsurv >= stopAfterSurvivors) break;
        if (logf && it % 1000 == 0) fflush(logf);
        if (it % 20000 == 0) {
            double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
            fprintf(stderr, "it %ld colour %ld k9 %ld dens %ld bip %ld nosub %ld gallai %ld surv %ld  %.1fs\n", it, nc, nk, nd, nb, nns, ngal, nsurv, el);
            if (logf) fflush(logf);
        }
    }
    double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    const char *status = (stopAfterSurvivors > 0 && nsurv >= stopAfterSurvivors) ? "STOPPED" : (it < maxIter ? "UNSAT" : "LIMIT");
    fprintf(stderr, "timing: solve %.2fs colour %.2fs\n", tSolve, tColour);
    printf("RESULT %s iters %ld colour %ld k9 %ld dens %ld bip %ld nosub %ld gallai %ld survivors %ld time %.1f\n", status, it, nc, nk, nd, nb, nns, ngal, nsurv, el);
    if (logf) { fprintf(logf, "{\"kind\":\"result\",\"status\":\"%s\",\"iters\":%ld,\"survivors\":%ld,\"time\":%.1f}\n", status, it, nsurv, el); fclose(logf); }
    return 0;
}
