// Exact independent order oracles for small n. C++17, no third-party libraries.
// Input format is specified in REPLAY.md. All arithmetic is integral.
#include <algorithm>
#include <array>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <tuple>
#include <utility>
#include <vector>

using namespace std;
namespace {
constexpr int N=12, M=1<<N, INF=1000000000;
int n, h[N], lcp[N][N], sz[M], base_work[M];
using Point=pair<int,int>; // latency, work
Point best[M][N];
vector<Point> frontier[M][N];
int ord[M];
void require(bool test) {
    if (!test) throw runtime_error("oracle input or consistency failure");
}

struct Batch {int size, work, latency;};

Batch contiguous(vector<int> ids, int start) {
    int m=static_cast<int>(ids.size());
    if (m==1) {
        const int delta=h[ids[0]]-start;
        return {m,delta,delta};
    }
    int depth=INF;
    for (int i:ids) for (int j:ids) if(i!=j) depth=min(depth,lcp[i][j]);
    require(depth>=start);
    int work=depth-start, latency=m*work;
    vector<Batch> children;
    while(!ids.empty()) {
        int p=ids.back();
        vector<int> group, rest;
        for (int i:ids) (i==p || lcp[i][p]>depth ? group : rest).push_back(i);
        require((int)group.size()<m);
        children.push_back(contiguous(group,depth));
        ids.swap(rest);
    }
    sort(children.begin(),children.end(),[](Batch a,Batch b){
        return a.work*b.size<b.work*a.size;
    });
    int prev=0;
    for(auto c:children) {
        latency+=prev*c.size+c.latency;
        prev+=c.work;
    }
    return {m,work+prev,latency};
}

void add(vector<Point>& f, Point p) {
    for (auto x:f) if (x.first<=p.first && x.second<=p.second) return;
    f.erase(remove_if(f.begin(),f.end(),[&](Point x){
        return x.first>=p.first && x.second>=p.second;
    }),f.end());
    f.push_back(p);
}

int first(int bits) {return ord[bits & -bits];}

void solve() {
    vector<int> ids;
    int input_order=0;
    for(int i=0;i<n;i++) {
        ids.push_back(i);
        input_order+=(n-i)*(h[i]-(i?lcp[i-1][i]:0));
        for (int j=0;j<n;j++) {
            require(lcp[i][j]>=0 && lcp[i][j]<=min(h[i],h[j]));
            for(int k=0;k<n;k++)
                require(lcp[i][j]>=min(lcp[i][k],lcp[j][k]));
        }
    }
    auto [count,W,D]=contiguous(ids,0);
    const int all=(1<<n)-1;
    // Held-Karp with current number of unfinished requests as the edge multiplier.
    Point optimum={INF,INF};
    for(int S=1;S<=all;S++) {
        int j0=first(S), T=S^(1<<j0), common=0;
        for(int p=T;p;p&=p-1) common=max(common,lcp[j0][first(p)]);
        base_work[S]=base_work[T]+h[j0]-common;
        for(int p=S;p;p&=p-1) {
            int j=first(p), R=S^(1<<j);
            Point b={INF,INF};
            if (!R) b={n*h[j],h[j]};
            for(int r=R;r;r&=r-1) {
                int i=first(r), length=h[j]-lcp[i][j];
                Point t=best[R][i];
                t.first+=(n-sz[R])*length;
                t.second+=length;
                b=min(b,t);
            }
            best[S][j]=b;
            if(S==all) optimum=min(optimum,b);
        }
    }
    auto [O,Ow]=optimum;
    require(base_work[all]==W && O<=D && O<=input_order && O>0 && Ow>=W);
    require((O==D)==(Ow==W));
    int one=O, five=O;
    if (100*Ow>101*W) {
        one=five=D;
        for(int S=1;S<=all;S++) {
            for(int p=S;p;p&=p-1) {
                int j=first(p),R=S^(1<<j);
                auto& f=frontier[S][j];
                f.clear();
                if (!R) f.push_back({n*h[j],h[j]});
                for(int r=R;r;r&=r-1) {
                    int i=first(r), length=h[j]-lcp[i][j];
                    for (Point x:frontier[R][i]) {
                        x.second+=length;
                        x.first+=(n-sz[R])*length;
                        // Unseen edges still have to be paid for at least once.
                        if (100*(x.second-base_work[S])<=5*W && x.first<D)
                            add(f,x);
                    }
                }
                if(S==all) for (auto x:f) {
                    if(100*x.second<=101*W) one=min(one,x.first);
                    five=min(five,x.first);
                }
            }
        }
    }
    require(O<=five && five<=one && one<=D);
    if (100*Ow<=105*W) require(five==O);
    cout<<W<<' '<<D<<' '<<O<<' '<<Ow<<' '<<one<<' '<<five<<' '<<input_order<<'\n';
}
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    for(int i=0;i<N;i++) ord[1<<i]=i;
    for(int i=1;i<M;i++) sz[i]=sz[i&(i-1)]+1;
    int overlap,distinct;
    while(cin>>n) {
        require(n>=1 && n<=N && bool(cin>>overlap>>distinct));
        for(int j=0;j<n;j++) {
            require(bool(cin>>h[j]) && h[j]>0 && h[j]<=100000);
            lcp[j][j]=h[j];
        }
        for(int j=0;j<n;j++) for(int i=0;i<j;i++) {
            require(bool(cin>>lcp[i][j]));
            lcp[j][i]=lcp[i][j];
        }
        solve();
    }
    require(cin.eof());
}
