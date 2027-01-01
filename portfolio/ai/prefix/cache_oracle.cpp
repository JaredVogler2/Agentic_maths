// Offline serial requests, with either request slots or a cap on distinct tokens.
// See CACHE.md for the models. Standard C++17, single threaded.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#include <unordered_map>
using namespace std;

namespace {
constexpr int N=12,M=1<<N,INF=1000000000;
int n,h[N],L[N][N],all,height;
int size_of[M],first[M],lengths[M],maximum[M][N];
int bits(int S){return S & -S;}
void check(bool b){if(!b)throw runtime_error("resource calculation failed");}
struct Result{int ideal,slots,tokens; int paired[4];};
Result best[M];
constexpr int CAPS=4;
int cap[CAPS];
struct Constraints{int slot[4],token[CAPS],joint[CAPS];};
Constraints bounds[M];
vector<int> masks;
int transitions[M][N];

void bases() {
    height=*max_element(h,h+n);
    check(height>0 && height<1000000);
    all=(1<<n)-1;
    cap[0]=height; cap[1]=height*101/100; cap[2]=height*5/4; cap[3]=2*height;
    masks.clear();
    for(int i=0;i<n;i++){
        check(h[i]>0 && L[i][i]==h[i]);
        for(int j=0;j<i;j++){
            int z=L[i][j], mask=0;
            check(z>=0 && z<=min(h[i],h[j]));
            for(int a=0;a<n;a++){
                check(z>=min(L[a][i],L[a][j]));
                if(L[i][a]>=z)mask|=1<<a;
            }
            if(z)masks.push_back(mask);
        }
    }
    sort(masks.begin(),masks.end()); // a strict subset has smaller mask
    masks.erase(unique(masks.begin(),masks.end()),masks.end());
    for(int S=1;S<=all;S++){
        int j=first[S],U=S^bits(S);
        for(int i=0;i<n;i++)maximum[S][i]=max(maximum[U][i],L[i][j]);
        lengths[S]=lengths[U]+h[j]-maximum[U][j];
    }
}
void first_use(){
    best[all]={0,0,0,{0,0,0,0}};
    for(int j=0;j<4;j++)bounds[all].slot[j]=0;
    for(int j=0;j<CAPS;j++)bounds[all].joint[j]=bounds[all].token[j]=0;
    // Backward dynamic program. For a service i, S is the served set,
    // V includes i, and U is all as yet unserved, including i.
    for(int S=all-1;S>=0;S--){
        int U=all^S,seen=0,count=0;
        for(int a:masks)if((a&S) && (a&U) && !(a&seen)){seen|=a;count++;}
        auto &r=best[S];
        r={INF,INF,INF,{INF,INF,INF,INF}};
        auto &b=bounds[S];
        for(int j=0;j<4;j++)b.slot[j]=INF;
        for(int j=0;j<CAPS;j++)b.joint[j]=b.token[j]=INF;
        for(int m=U;m;m-=bits(m)){
            int i=first[m],V=S|bits(m);
            int need=count+((seen&bits(m))==0);
            int store=lengths[U]+lengths[V]-lengths[all];
            int charge=(lengths[V]-lengths[S])*size_of[U];
            check(need>=1 && 2*need<=n+1 && store>=h[i]);
            int value=charge+best[V].ideal;
            if(value<=r.ideal){
                if(value<r.ideal)r={value,INF,INF,{INF,INF,INF,INF}};
                r.slots=min(r.slots,max(need,best[V].slots));
                r.tokens=min(r.tokens,max(store,best[V].tokens));
                for(int j=need-1;j<4;j++)
                    r.paired[j]=min(r.paired[j],max(store,best[V].paired[j]));
            }
            for(int j=need-1;j<4;j++)
                b.slot[j]=min(b.slot[j],charge+bounds[V].slot[j]);
            for(int j=0;j<CAPS;j++)if(store<=cap[j]){
                b.token[j]=min(b.token[j],charge+bounds[V].token[j]);
                if(need<=2)b.joint[j]=min(b.joint[j],charge+bounds[V].joint[j]);
            }
            transitions[S][i]=charge;
        }
    }
}

// In the slot model retain complete prior paths as representatives.
// C is a subset of S of size min(k,|S|), including the just-served path.
// Ternary digit 0 is unserved, 1 served and absent, 2 retained.
constexpr int states=531441; // 3^12
int memo[states],stamp[states],code[M],generation=0;
int search(int S,int C,int k){
    if(S==all)return 0;
    int pos=code[S]+code[C];
    int& r=memo[pos];
    if(stamp[pos]==generation)return r;
    stamp[pos]=generation;
    r=INF;
    int U=all^S;
    for(int m=U;m;m-=bits(m)){
        int i=first[m],V=S|bits(m);
        int charge=(h[i]-maximum[C][i])*size_of[U];
        if(charge+best[V].ideal>=r)continue;
        int keep=C|bits(m);
        if(size_of[C]<k){
            r=min(r,charge+search(V,keep,k));
        }else{
            for(int c=C;c;c-=bits(c)){
                r=min(r,charge+search(V,keep^bits(c),k));
                if(r==charge+best[V].ideal)break;
            }
        }
        if(r==best[S].ideal)break;
    }
    return r;
}
int unlimited_slots(int k){
    if(k>=best[0].slots)return best[0].ideal;
    ++generation;
    return search(0,0,k);
}

// For a fixed order off-path capacity at time t is limit-h[t].
// Bucket j records how many retained tokens are next needed at j.
// When necessary, drop the farthest future bucket first.
int order_of[N];
int cost_of_order(int count,int limit,int cutoff){
    int retained[N]={}, cost=0;
    for(int j=0;j<count;j++){
        int i=order_of[j];
        check(0<=retained[j] && retained[j]<=h[i]);
        cost+=(n-j)*(h[i]-retained[j]);
        if(cost>=cutoff)return cost;
        int room=limit-h[i],covered=0;
        for(int a=j+1;a<count;a++){
            int keep=min(room,retained[a]);
            room-=keep;
            int common=L[i][order_of[a]];
            retained[a]=keep+max(0,common-covered);
            covered=max(covered,common);
        }
    }
    return cost;
}
int visit(int S,int paid,int limit,int incumbent){
    if(paid+best[S].ideal>=incumbent)return incumbent;
    int t=size_of[S];
    if(S==all)return min(incumbent,cost_of_order(n,limit,incumbent));
    // The best policy for the partial permutation alone is an admissible
    // lower bound, as it may discard anything not useful to that prefix.
    if(n>8 && t>=5){
        paid=cost_of_order(t,limit,incumbent-best[S].ideal);
        if(paid+best[S].ideal>=incumbent)return incumbent;
    }
    for(int m=all^S;m;m-=bits(m)){
        int i=first[m],V=S|bits(m);
        order_of[t]=i;
        if(paid+transitions[S][i]+best[V].ideal<incumbent)
            incumbent=visit(V,paid+transitions[S][i],limit,incumbent);
    }
    return incumbent;
}

struct Joint {
    int limit,upper,lower;
    unordered_map<uint64_t,int> cache;
    // Last is the full path. Older (or -1) supplies one spare prefix of
    // length depth. A prefix already on Last is redundant.
    void walk(int S,int last,int older,int depth,int paid) {
        if(upper==lower || paid+best[S].ideal>=upper)return;
        if(S==all) {
            upper=paid;
            return;
        }
        uint64_t label=uint64_t((S*13+last)*13+(older+1))*1000000+depth;
        auto it=cache.find(label);
        if(it!=cache.end() && it->second<=paid)return;
        cache[label]=paid;
        int U=all^S;
        for(int remaining=U;remaining;remaining-=bits(remaining)){
            int i=first[remaining],V=S|bits(remaining);
            int match=L[i][last];
            if(older>=0)match=max(match,min(depth,L[i][older]));
            int cost=paid+size_of[U]*(h[i]-match);
            if(cost+best[V].ideal>=upper)continue;
            bool saved=false;
            for(int id:{last,older})if(id>=0){
                int len=min(id==last?h[last]:depth,limit-h[i]+L[id][i]);
                if(len>L[id][i]){
                    walk(V,i,id,len,cost);
                    saved=true;
                }
            }
            if(!saved)walk(V,i,-1,0,cost);
        }
    }
    int solve(int budget,int lo,int hi) {
        limit=budget;lower=lo;upper=hi;
        if(lower==upper)return lower;
        for(int i=0;i<n;i++)walk(1<<i,i,-1,0,n*h[i]);
        return upper;
    }
};


void emit(bool detailed){
    bases();
    first_use();
    auto &r=best[0];
    auto &b=bounds[0];
    cout<<r.ideal<<' '<<r.slots<<' '<<r.tokens;
    for(int j=0;j<4;j++){
        check((b.slot[j]==r.ideal)==(j+1>=r.slots));
        cout<<' '<<b.slot[j];
    }
    for(int j=0;j<CAPS;j++){
        check((b.token[j]==r.ideal)==(cap[j]>=r.tokens));
        cout<<' '<<b.token[j];
    }
    // 2B <= (2+floor((n-2)/2))H is the universal token bound.
    check(2*r.tokens<=(2+max(0,(n-2)/2))*height);
    if(*min_element(h,h+n)==height){
        check(6*r.tokens<=(6+max(0,n-2))*height);
        check(3*r.slots<=n+1+int(n==1));
    }
    int slots[3]={},tokens[CAPS]={};
    if(detailed){
        int last=INF;
        for(int k=1;k<=3;k++){
            int u=slots[k-1]=unlimited_slots(k);
            check(r.ideal<=u && u<=last && u<=b.slot[k-1]);
            cout<<' '<<u;
            last=u;
        }
    }
    if(detailed){
        int last=INF;
        for(int i=0;i<CAPS;i++){
            int u=tokens[i]=visit(0,0,cap[i],min(last,b.token[i]));
            check(r.ideal<=u && u<=last && u<=b.token[i]);
            cout<<' '<<u;
            last=u;
        }
    }
    for(int j=0;j<4;j++){
        check((r.paired[j]<INF)==(j+1>=r.slots));
        if(r.paired[j]<INF){
            check(r.paired[j]>=r.tokens && r.paired[j]<=(j+1)*height);
            if(j)check(r.paired[j]<=r.paired[j-1]);
        }
        cout<<' '<<(r.paired[j]<INF?r.paired[j]:-1);
    }
    for(int j=0;j<CAPS;j++){
        check((b.joint[j]==r.ideal)==(cap[j]>=r.paired[1]));
        check(b.joint[j]>=max(b.token[j],b.slot[1]));
        cout<<' '<<b.joint[j];
    }
    if(detailed){
        int last=slots[0];
        for(int j=0;j<CAPS;j++){
            int lo=max(slots[1],tokens[j]),hi=min(last,b.joint[j]);
            check(lo<=hi);
            int value=cap[j]>=2*height?slots[1]:Joint().solve(cap[j],lo,hi);
            check(lo<=value && value<=hi);
            cout<<' '<<value;
            last=value;
        }
    }
    cout<<'\n';
}
}

int main(int argc,char **argv){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    bool detail=argc<2 || string(argv[1])!="--first-use";
    for(int s=1;s<M;s++){
        size_of[s]=size_of[s/2]+(s%2);
        code[s]=3*code[s/2]+(s%2);
        first[s]=(s%2)?0:1+first[s/2];
    }
    int overlap,distinct;
    while(cin>>n>>overlap>>distinct){
        check(1<=n && n<=N);
        for(int i=0;i<n;i++){cin>>h[i];L[i][i]=h[i];}
        for(int i=0;i<n;i++)for(int j=0;j<i;j++)cin>>L[i][j],L[j][i]=L[i][j];
        check(bool(cin));
        emit(detail);
    }
}
