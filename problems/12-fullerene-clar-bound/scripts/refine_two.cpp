// Read cubic planar_code. Search on parent faces. Verify in the order-4n child.
// Compile with assertions, C++17 and a compiler supporting unsigned __int128.
#include <algorithm>
#include <cstdint>
#include <cassert>
#include <cstdio>
#include <cstring>
#include <vector>
#ifdef NDEBUG
#error "Assertions must be enabled"
#endif

using namespace std;
using Mask = unsigned __int128;
Mask bit(int i) { return Mask(1) << i; }
int first(Mask m) {
    return uint64_t(m) ? __builtin_ctzll(uint64_t(m))
                       : 64 + __builtin_ctzll(uint64_t(m >> 64));
}

struct Move {
    Mask support;
    int x, y, p, q;
};

struct Graph {
    int n, h, target, dom[64], start, calls, budget;
    int adj[116][3], face[116][116] = {};
    vector<int> f[64];
    vector<Move> cand[128];
    Move path[128];

    void init() {
        unsigned char buf[512];
        assert(fread(buf,1,4*n,stdin)==size_t(4*n));
        bool seen[116][116] = {};
        int p=0;
        h=12;
        for (int i=0; i<n; ++i) {
            for (int j=0; j<3; ++j) {
                int b=buf[4*i+j]-1;
                assert(b>=0 && b<n && b!=i);
                for (int k=0; k<j; ++k) assert(b!=adj[i][k]);
                adj[i][j]=b;
            }
            assert(!buf[4*i+3]);
        }
        for (int i=0; i<n; ++i) for (int v:adj[i]) if (!seen[i][v]) {
            int a=i,b=v;
            vector<int> ring;
            do {
                assert(!seen[a][b] && find(ring.begin(),ring.end(),a)==ring.end());
                ring.push_back(a);
                seen[a][b]=true;
                int k=0;
                while (k<3 && adj[b][k]!=a) ++k;
                assert(k<3);
                a=b;
                b=adj[b][(k+1)%3];
            } while (a!=i);
            assert(ring.size()==5 || ring.size()==6);
            int x=(ring.size()==5 ? p++ : h++);
            assert(p<=12 && h<=64);
            f[x]=ring;
        }
        assert(p==12 && h==n/2+2);
        int mark[116][116] = {};
        auto add=[&](int a,int b,int x,int y,int u,int v) {
            Move m{bit(a)|bit(b),x,y,u,v};
            cand[a].push_back(m);
            cand[b].push_back(m);
        };
        // Each bit is one possible matching of a parent polygon, omitting
        // the assigned corner on a pentagon. A move narrows these domains.
        for (int x=0; x<h; ++x) {
            int z=f[x].size();
            dom[x]=z==5 ? 31 : 3;
            for (int i=0; i<z; ++i) {
                int a=f[x][i],b=f[x][(i+1)%z];
                if (z==5) add(a,n+x,x,x,1<<i,1<<i);
                face[a][b]=x;
                mark[a][b]=z==5 ? ((1<<((i+4)%5))|(1<<((i+2)%5))) : (1<<(i%2));
            }
        }
        for (int a=0; a<n; ++a) for (int b:adj[a]) if (a<b) {
            assert(face[a][b]!=face[b][a]);
            add(a,b,face[a][b],face[b][a],mark[a][b],mark[b][a]);
        }
        target=(4*n-20+9)/10;
        if (n==20) target=4; // known exception
    }

    bool legal(Move m, Mask left) const {
        return (m.support & left)==m.support && (dom[m.x]&m.p) && (dom[m.y]&m.q);
    }
    bool solve(Mask left, int clean, int dep) {
        if (++calls>budget || clean+n/2-6<target) return false;
        if (!left) return true;
        int deg=8,u=-1;
        for (Mask b=left; b; b&=b-1) {
            int i=first(b), d=0;
            for (auto m:cand[i]) if (legal(m,left)) ++d;
            if (d<deg || (d==deg && i==start)) {
                deg=d; u=i;
                if (d<=1) break;
            }
        }
        for (auto m:cand[u]) if (legal(m,left)) {
            int x=m.x,y=m.y,px=dom[x],py=dom[y];
            dom[x]&=m.p; dom[y]&=m.q;
            path[dep]=m;
            int next=clean-(x>=12 && px==3)-(y>=12 && py==3);
            if (solve(left^m.support,next,dep+1)) return true;
            dom[x]=px; dom[y]=py;
        }
        return false;
    }

    int verify() const {
        // Child vertices are 4*a (center) and three corners at a.
        // Use only parent incidences and returned pairs, no solver domains.
        auto corner=[&](int a,int x) {
            for (int j=0; j<3; ++j) if (face[a][adj[a][j]]==x) return 4*a+j+1;
            assert(false);
            return -1;
        };
        vector<bool> used(4*n);
        auto use=[&](int v) { assert(v>=0 && v<4*n && !used[v]); used[v]=true; };
        int count=0;
        for (int j=0; j<(n+12)/2; ++j) {
            Mask m=path[j].support;
            int a=first(m), b=first(m^bit(a));
            assert(a<n && b<n+12);
            use(4*a);
            if (b>=n) {
                use(corner(a,b-n));  // center-to-corner dimer
            } else {
                assert(find(adj[a],adj[a]+3,b)!=adj[a]+3);
                use(4*b);
                for (int x:{face[a][b],face[b][a]}) {
                    use(corner(a,x));
                    use(corner(b,x));
                }
                ++count;
            }
        }
        assert(count==n/2-6);
        for (int x=0; x<h; ++x) {
            vector<int> ring;
            for (int a:f[x]) ring.push_back(corner(a,x));
            auto start=find_if(ring.begin(),ring.end(),[&](int v){return used[v];});
            if (start==ring.end()) {
                assert(ring.size()==6);
                for (int v:ring) use(v);
                ++count;
            } else {
                rotate(ring.begin(),start,ring.end());
                for (size_t i=1; i<ring.size(); ++i) if (!used[ring[i]]) {
                    assert(i+1<ring.size());
                    use(ring[i]);
                    use(ring[++i]);  // dimer along the old face boundary
                }
            }
        }
        assert(count>=target && find(used.begin(),used.end(),false)==used.end());
        return count;
    }
};

int main() {
    char head[15];
    assert(fread(head,1,15,stdin)==15 && !memcmp(head,">>planar_code<<",15));
    int total[128]={},peak[128]={},least[128],n;
    fill(least,least+128,1000);
    while ((n=getchar())!=EOF) {
        assert(n>=20 && n<=114 && n%2==0);
        Graph g;
        g.n=n;
        g.init();
        g.calls=0;
        ++total[n];
        bool ok=false;
        for (int r=0; r<12 && !ok; ++r) {
            g.start=(r*17)%n;
            if (r) for (int i=0; i<n+12; ++i) {
                auto &c=g.cand[i];
                rotate(c.begin(),c.begin()+((i+3)*17+r)%c.size(),c.end());
            }
            g.budget=g.calls+(r==11 ? 1000000 : 300);
            ok=g.solve(bit(n+12)-1,g.h-12,0);
        }
        if (!ok) {
            fprintf(stderr,"No witness within budget at %d, record %d\n",n,total[n]);
            return 1;
        }
        least[n]=min(least[n],g.verify());
        peak[n]=max(peak[n],g.calls);
    }
    assert(!ferror(stdin));
    puts("parent child records target least_constructed peak_calls");
    for (n=0; n<128; ++n) if (total[n])
        printf("%d %d %d %d %d %d\n",n,4*n,total[n],(4*n-20+9)/10,least[n],peak[n]);
}
