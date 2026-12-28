// Input: cubic planar_code records (one-byte labels). Search perfect matchings
// avoiding opposite pairs, then independently check the free runs of every face.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstring>
#ifdef NDEBUG
#error "Assertions must be enabled"
#endif

using namespace std;
constexpr int cap = 128;
struct Edge { int a = -1, b = -1; };

struct Map {
    int n, adj[cap][3], id[cap][cap], partner[cap];
    int calls = 0;
    Edge forbidden[3*cap];

    void read() {
        memset(id, -1, sizeof(id));
        for (int i = 0; i < n; ++i) {
            for (int &x : adj[i]) {
                x = getchar()-1;
                assert(0 <= x && x < n && x != i);
            }
            assert(getchar() == 0);
            assert(adj[i][0] != adj[i][1] && adj[i][1] != adj[i][2]
                   && adj[i][0] != adj[i][2]);
        }
        int next = 0;
        for (int x = 0; x < n; ++x) for (int y : adj[x]) if (id[x][y] < 0) {
            int u = x, v = y, ring[6], length = 0;
            do {
                assert(length < 6 && id[u][v] == -1);
                ring[length++] = u;
                id[u][v] = next++;
                int k = 0;
                while (k < 3 && adj[v][k] != u) ++k;
                assert(k < 3);
                u = v;
                v = adj[v][(k+1)%3];
            } while (x != u);
            assert(y == v && (length == 5 || length == 6));
            if (length == 6) for (int i = 0; i < 6; ++i)
                forbidden[id[ring[i]][ring[(i+1)%6]]] = {ring[(i+3)%6],ring[(i+4)%6]};
        }
        assert(next == 3*n);
        fill(partner, partner+n, -1);
    }

    bool blocked(int x, int y) const {
        Edge e = forbidden[id[x][y]];
        return e.a >= 0 && partner[e.a] == e.b;
    }

    bool solve() {
        ++calls;
        int deg = 4, a = -1, b[3];
        for (int i = 0; i < n; ++i) if (partner[i] == -1) {
            int d = 0, list[3];
            for (int k : adj[i]) if (partner[k] == -1 && !blocked(i,k) && !blocked(k,i))
                list[d++] = k;
            if (!d) return false;
            if (d < deg) {
                deg = d;
                a = i;
                copy(list, list+d, b);
                if (d == 1) break;
            }
        }
        if (a < 0) return true;
        for (int i = 0; i < deg; ++i) {
            partner[a] = b[i];
            partner[b[i]] = a;
            if (solve()) return true;
            partner[a] = partner[b[i]] = -1;
        }
        return false;
    }

    void verify() const {
        // Use only the rotation and the proposed partner array. Walk faces
        // backwards and count disjoint consecutive pairs of free vertices.
        bool seen[cap][3] = {};
        int pent = 0, hex = 0, pairs = 0;
        for (int x = 0; x < n; ++x) {
            assert(0 <= partner[x] && partner[x] < n && partner[partner[x]] == x);
            assert(find(adj[x], adj[x]+3, partner[x]) != adj[x]+3);
            for (int i = 0; i < 3; ++i) if (!seen[x][i]) {
                int u = x, j = i, r[6], len = 0;
                do {
                    assert(!seen[u][j] && len < 6 && find(r,r+len,u) == r+len);
                    seen[u][j] = true;
                    r[len++] = u;
                    int v = adj[u][j];
                    j = find(adj[v],adj[v]+3,u) - adj[v];
                    assert(j < 3);
                    j = (j+2)%3;
                    u = v;
                } while (u != x);
                assert(j == i && (len == 5 || len == 6));
                pent += len == 5;
                hex += len == 6;
                bool free_site[6];
                int start = 0;
                for (int k = 0; k < len; ++k) {
                    int s = partner[r[k]];
                    free_site[k] = s != r[(k+1)%len] && s != r[(k+len-1)%len];
                    if (!free_site[k]) start = k;
                }
                int run = 0, odd = 0;
                for (int k = 1; k <= len; ++k) {
                    if (free_site[(start+k)%len]) ++run;
                    else {
                        odd += run%2;
                        pairs += run/2;
                        run = 0;
                    }
                }
                odd += run%2;
                pairs += run/2;
                assert(odd == len%2);
            }
        }
        assert(pent == 12 && hex == n/2-10 && pairs == n/2-6);
    }
};

int main() {
    char h[15];
    assert(fread(h,1,15,stdin) == 15 && !memcmp(h,">>planar_code<<",15));
    int n, count[cap] = {}, peak[cap] = {};
    while ((n = getchar()) != EOF) {
        assert(20 <= n && n < cap && n%2 == 0);
        Map g;
        g.n = n;
        g.read();
        ++count[n];
        if (!g.solve()) {
            fprintf(stderr,"No matching at order %d record %d\n",n,count[n]);
            return 1;
        }
        g.verify();
        peak[n] = max(peak[n],g.calls);
    }
    assert(!ferror(stdin));
    puts("parent records max_calls pairs");
    for (int i = 0; i < cap; ++i) if (count[i])
        printf("%d %d %d %d\n",i,count[i],peak[i],i/2-6);
}
