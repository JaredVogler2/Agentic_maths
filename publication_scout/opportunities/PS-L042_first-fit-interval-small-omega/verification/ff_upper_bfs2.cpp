// Third implementation (C++ port of verification/ff_upper_bfs.py, written 2026-10-03 independently of
// work/A2_automaton/ffauto.cpp and verification/check_invariant.c) of the exhaustive reachability search of
// deep_dive.md section 3.  Full alphabet (all nonempty colour sets of size <= w), no restriction, no pruning.
// State = (k-seen flag, for each colour c = 1..k: -1 if c not in current column, else the set of lower colours
// seen in the current run of c), stored as a std::string key of k+1 bytes-pairs in a std::unordered_set.
// Prints the exact number of reachable states (must agree with ff_upper_bfs.py on small cases and with the
// invariant file checked by check_invariant.c) and ACCEPT/REJECT.
// usage: ff_upper_bfs2 w k
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
#include <deque>
#include <unordered_set>
using namespace std;
int W, K;
// key layout: byte 0 = flag; then for c=1..K two bytes: (present?1:0) then ... masks need up to K-1<=15 bits,
// so we store 3 bytes per colour: present, low byte, high byte.
static string enc(bool flag, const vector<int>& m) {  // m[c] = -1 or mask (bit j-1 <-> colour j)
  string s(1 + 3 * K, '\0');
  s[0] = flag ? 1 : 0;
  for (int c = 1; c <= K; c++) {
    if (m[c] < 0) continue;
    s[1 + 3 * (c - 1)] = 1;
    s[2 + 3 * (c - 1)] = (char)(m[c] & 0xFF);
    s[3 + 3 * (c - 1)] = (char)((m[c] >> 8) & 0xFF);
  }
  return s;
}
static void dec(const string& s, bool& flag, vector<int>& m) {
  flag = s[0] != 0;
  for (int c = 1; c <= K; c++) {
    if (s[1 + 3 * (c - 1)] == 0) { m[c] = -1; continue; }
    m[c] = (unsigned char)s[2 + 3 * (c - 1)] | ((unsigned char)s[3 + 3 * (c - 1)] << 8);
  }
}
int main(int argc, char** argv) {
  W = atoi(argv[1]); K = atoi(argv[2]);
  vector<vector<int>> alph;  // each column as explicit list of colours
  for (int T = 1; T < (1 << K); T++) {
    vector<int> cs;
    for (int c = 1; c <= K; c++) if (T >> (c - 1) & 1) cs.push_back(c);
    if ((int)cs.size() <= W) alph.push_back(cs);
  }
  auto lowerOf = [](const vector<int>& cs, int c) { int m = 0; for (int j : cs) if (j < c) m |= 1 << (j - 1); return m; };
  auto completeMask = [](int c) { return (1 << (c - 1)) - 1; };
  unordered_set<string> seen; seen.reserve(8000000);
  deque<string> q;
  vector<int> m(K + 1), nm(K + 1);
  for (auto& cs : alph) {
    for (int c = 1; c <= K; c++) nm[c] = -1;
    bool fl = false;
    for (int c : cs) { nm[c] = lowerOf(cs, c); if (c == K) fl = true; }
    string s = enc(fl, nm);
    if (seen.insert(s).second) q.push_back(s);
  }
  long long trans = 0; bool accept = false;
  while (!q.empty()) {
    string s = q.front(); q.pop_front();
    bool fl; dec(s, fl, m);
    bool allc = true;
    for (int c = 1; c <= K; c++) if (m[c] >= 0 && m[c] != completeMask(c)) allc = false;
    if (fl && allc) { accept = true; break; }
    for (auto& cs : alph) {
      trans++;
      vector<char> inT(K + 1, 0); for (int c : cs) inT[c] = 1;
      bool ok = true;
      for (int c = 1; c <= K && ok; c++) if (m[c] >= 0 && !inT[c] && m[c] != completeMask(c)) ok = false;
      if (!ok) continue;
      bool nf = fl;
      for (int c = 1; c <= K; c++) nm[c] = -1;
      for (int c : cs) { nm[c] = (m[c] >= 0 ? m[c] : 0) | lowerOf(cs, c); if (c == K) nf = true; }
      string t = enc(nf, nm);
      if (seen.insert(t).second) q.push_back(t);
    }
  }
  printf("w=%d k=%d reachable_states=%zu transitions_tried=%lld -> %s\n", W, K, seen.size(), trans,
         accept ? "ACCEPT (colour k forceable)" : "REJECT (FF(w) < k)");
  return 0;
}
