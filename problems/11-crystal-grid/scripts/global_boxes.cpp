// Verify scalar tensor Bernstein lower bounds from verify_global.py.
// Input is one lattice polynomial with the first 4 corner entries set exactly
// when the origin of the tile is a nonzero primitive frequency.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <gmpxx.h>

namespace {
using namespace std;
using cpp_int = mpz_class;
using Z = int64_t;
using Vec = vector<Z>;
constexpr int N=48, n=N-1, size3=N*N*N;
constexpr Z limit=Z(1)<<60;
constexpr int step[] = {N*N, N, 1};

struct Bounds {
    Z lo = 4*limit, hi = -4*limit;
    void take(Z x) {
        lo = min(lo,x);
        hi = max(hi,x);
    }
};

// Bound the six second derivatives from their exact Bernstein coefficients.
// For fixed lower diagonal test all vertices of the three off-diagonal intervals.
bool corner(const Vec &p) {
    if (p[0] || p[1] || p[N] || p[N*N]) throw runtime_error("corner");
    Bounds q[3][3];
    for(int i=0;i<N;++i) for(int j=0;j<N;++j) for(int k=0;k<N;++k) {
        const int x[]={i,j,k};
        const Z *a=&p[(i*N+j)*N+k];
        for(int u=0;u<3;++u) {
            if(x[u]==n) continue;
            int h=step[u];
            if(x[u]<n-1) {
                Z d=a[0]-2*a[h]+a[2*h];
                if(d<=0) return false;
                q[u][u].take(d);
            }
            for(int v=u+1;v<3;++v) if(x[v]<n) {
                int l=step[v];
                q[u][v].take(a[0]-a[h]-a[l]+a[h+l]);
            }
        }
    }
    cpp_int a=cpp_int(n-1)*q[0][0].lo, b=cpp_int(n-1)*q[1][1].lo;
    cpp_int c=cpp_int(n-1)*q[2][2].lo;
    for(Z u:{q[0][1].lo,q[0][1].hi})
        for(Z v:{q[0][2].lo,q[0][2].hi})
            for(Z w:{q[1][2].lo,q[1][2].hi}) {
                cpp_int x=cpp_int(n)*u, y=cpp_int(n)*v, z=cpp_int(n)*w;
                if(a*b-x*x<=0 || a*b*c+2*x*y*z-a*z*z-b*y*y-c*x*x<=0) return false;
            }
    return true;
}

void split(const Vec &p, int s, Vec &lo, Vec &hi) {
    for(int x=0;x<size3;x+=s*N) for(int y=0;y<s;++y) {
        Z buf[N];
        int start=x+y;
        for(int k=0;k<N;++k) buf[k]=p[start+s*k];
        for(int r=0;r<N;++r) {
            lo[start+s*r]=buf[0];
            hi[start+s*(n-r)]=buf[n-r];
            for(int k=0;k<n-r;++k) {
                Z t=buf[k]+buf[k+1];
                buf[k]=(t-(t<0))/2;  // floor, including negative even t
            }
        }
    }
}

int deepest=0;
int64_t visit(const Vec &p, int level, bool origin) {
    deepest=max(deepest,level);
    if(origin ? corner(p) : *min_element(p.begin(),p.end())>0) return 1;
    if(level>=66) throw runtime_error("unverified leaf");
    Vec lo(size3), hi(size3);
    split(p,step[level%3],lo,hi);
    // Multiplication by a positive constant preserves each positivity test.
    // Rescale the corner path to reduce integer rounding under repeated halves.
    if(origin && all_of(lo.begin(),lo.end(),[](Z x){return x > -limit/2 && x < limit/2;})) {
        for(auto &x:lo) x*=2;
    }
    int64_t a=visit(lo,level+1,origin);
    int64_t b=visit(hi,level+1,false);
    if(a+b>limit) throw runtime_error("leaf count overflow");
    return a+b;
}
}

int main() {
    int width, origin;
    if(!(std::cin>>width>>origin) || width!=N || (origin!=0 && origin!=1)) return 1;
    Vec p(size3);
    for(auto &x:p) if(!(std::cin>>x) || x<=-limit || x>=limit) return 1;
    std::cin>>std::ws;
    if(!std::cin.eof()) return 1;
    auto leaves=visit(p,0,origin!=0);
    std::cout << leaves << " " << deepest << "\n";
}
