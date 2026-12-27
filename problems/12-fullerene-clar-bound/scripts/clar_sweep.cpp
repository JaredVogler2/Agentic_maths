// g++ -std=c++17 -O3 clar_sweep.cpp -o sweep
// buckygen -d 82d | ./sweep 82
// Requires assertions, GCC-compatible 128-bit integers, one-byte planar_code.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <cstring>
#include <algorithm>

#ifdef NDEBUG
#error "Assertions must be enabled"
#endif

using Mask = unsigned __int128;
static Mask bit(int i) { return Mask(1) << i; }
static int first(Mask m) {
    return uint64_t(m) ? __builtin_ctzll(uint64_t(m)) : 64 + __builtin_ctzll(uint64_t(m >> 64));
}

struct Graph {
    int n, target, next[128][3], nf[128], face_count;
    Mask adj[128], hex[64], incident[128][3], path[64];
    unsigned long long visits, budget;
    int start;

    void read(int order) {
        n = order;
        target = (n - 20 + 9) / 10;
        visits = face_count = 0;
        bool seen[128][3] = {};
        unsigned char buf[512];
        assert(fread(buf, 1, 4 * n, stdin) == size_t(4*n));
        for (int i=0; i<n; ++i) {
            nf[i]=0;
            adj[i]=0;
            for (int j=0; j<3; ++j) {
                int v = int(buf[4*i+j])-1;
                assert(v>=0 && v<n && v!=i && !(adj[i] & bit(v)));
                adj[i] |= bit(v);
                next[i][j]=v;
            }
            assert(buf[4*i+3]==0);
        }
        int pentagons = 0;
        // Follow one side of each unused directed edge in the cyclic order.
        for (int a=0; a<n; ++a) for (int b=0; b<3; ++b) if (!seen[a][b]) {
            int u=a, j=b, len=0;
            Mask face=0;
            do {
                assert(!seen[u][j] && !(face & bit(u)));
                seen[u][j]=true;
                face |= bit(u);
                ++len;
                int v = next[u][j];
                int back=0;
                while (back<3 && next[v][back]!=u) ++back;
                assert(back<3);
                u=v;
                j=(back+1)%3;
            } while(u!=a || j!=b);
            assert(len==5 || len==6);
            if(len==5) ++pentagons;
            else {
                assert(face_count<64);
                hex[face_count++]=face;
                for (Mask x=face; x; x&=x-1) {
                    int i=first(x);
                    assert(nf[i]<3);
                    incident[i][nf[i]++]=face;
                }
            }
        }
        assert(pentagons==12 && face_count==n/2-10);
    }

    // Cover each remaining vertex by a facial hexagon or a matching edge.
    // Once the target is met, edges suffice by alternating around any extra hexagon.
    bool solve(Mask left, int remaining, int need, int depth) {
        if (++visits > budget) return false;
        if (remaining<6*need) return false;
        if (!left) return need==0;
        int u=first(left), degree=4;
        Mask options=0;
        for (Mask x=left; x; x&=x-1) {
            int i=first(x);
            Mask m=adj[i] & left;
            if(!m) return false;
            Mask t=m&(m-1);
            int d=t==0 ? 1 : ((t&(t-1))==0 ? 2 : 3);
            if (d<degree || (d==degree && i==start)) {
                degree=d; u=i; options=m;
                if(d==1) break;
            }
        }
        if (need && degree>=2) for (int i=0; i<nf[u]; ++i) {
            Mask h=incident[u][i];
            if ((h & left)==h) {
                path[depth]=h;
                if(solve(left^h,remaining-6,need-1,depth+1)) return true;
            }
        }
        for (Mask x=options; x; x&=x-1) {
            Mask e=bit(u)|bit(first(x));
            path[depth]=e;
            if(solve(left^e,remaining-2,need,depth+1)) return true;
        }
        return false;
    }

    void check(Mask all) const {
        Mask covered=0;
        int count=0;
        for (int j=0; j<target+(n-6*target)/2; ++j) {
            Mask m=path[j];
            assert(m && !(covered&m));
            covered|=m;
            if (std::find(hex,hex+face_count,m)!=hex+face_count) ++count;
            else {
                int a=first(m);
                m^=bit(a);
                assert(m && !(m&(m-1)) && (adj[a]&m));
            }
        }
        assert(count==target && covered==all);
    }
};

int main(int argc, char** argv) {
    assert(argc==2);
    int n=atoi(argv[1]);
    assert(n>=20 && n<128 && n%2==0);
    char head[15];
    assert(fread(head,1,15,stdin)==15 && !memcmp(head,">>planar_code<<",15));
    Graph g;
    Mask all=bit(n)-1;
    int c, total=0;
    unsigned long long peak=0;
    while ((c=getchar())!=EOF) {
        assert(c==n);
        g.read(n);
        ++total;
        bool ok=false;
        // Limit costly subtrees with deterministic restarts at different initial
        // vertices. The final attempt is unbounded and searches exhaustively.
        for (int r=0; r<10 && !ok; ++r) {
            g.start=(r*17)%n;
            g.budget=(r==9 ? ~0ULL : g.visits+300);
            ok=g.solve(all,n,g.target,0);
        }
        if(!ok) {
            fprintf(stderr,"No cover at order %d, one-based record %d\n",n,total);
            return 1;
        }
        g.check(all);
        peak=std::max(peak,g.visits);
    }
    assert(total && !ferror(stdin));
    printf("%d %d %d %llu\n",n,g.target,total,peak);
    return 0;
}
