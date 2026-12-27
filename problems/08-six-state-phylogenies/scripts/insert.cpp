// Exhaustive convex binary refinements by leaf insertion. Compile with g++ -O3 -std=c++17.
#include <cassert>
#include <cstdint>
#include <iostream>
using namespace std;
using U = uint64_t;
struct Edge { U leaves, inside, outside; };
U labels[30];
int n;
long long visits=0;
int count_trees(Edge* edges,int k) {
    ++visits;
    if(k==n) return 1;
    int m=2*k-3,total=0;
    U x=labels[k], bit=1ULL<<k, candidates=(1ULL<<m)-1, need_in=0,need_out=0;
    // Each byte represents a character, up to 8 states. In a binary tree
    // two distinct state spans sharing a vertex must share an edge.
    // New leaf cannot make a second state cross any existing edge.
    for(int i=0;i<m;i++){
        auto [s,a,b]=edges[i];
        U both=a&b;
        // Normalize each occupied byte before expanding it.
        U occupied=both;
        occupied |= occupied>>1; occupied |= occupied>>2; occupied |= occupied>>4;
        U conflict=((occupied&0x0101010101010101ULL)*255ULL)&x&~both;
        if(conflict&a) need_in|=1ULL<<i; // x must go inside, so cannot split this edge
        if(conflict&b) need_out|=1ULL<<i;
        if(conflict&(a|b)) candidates&=~(1ULL<<i);
    }
    Edge next[60];
    while(candidates){
        int j=__builtin_ctzll(candidates);
        candidates&=candidates-1;
        U s=edges[j].leaves; bool ok=true;
        for(int i=0;i<m;i++){
            auto [t,a,b]=edges[i];
            bool in=(s&t)==s && i!=j;
            if((in?need_out:need_in)&(1ULL<<i)){ok=false;break;}
            next[i]=in?Edge{t|bit,a|x,b}:Edge{t,a,b|x};
        }
        if(!ok) continue;
        next[m]={s|bit,edges[j].inside|x,edges[j].outside};
        next[m+1]={bit,x,edges[0].inside|edges[0].outside};
        total+=count_trees(next,k+1);
        if(total>=2) return 2;
    }
    return total;
}
int main(){
    while(cin>>n){
        assert(3<=n && n<=28);
        for(int i=0;i<n;i++)cin>>labels[i];
        Edge edges[3]={{6,labels[1]|labels[2],labels[0]}, {2,labels[1],labels[0]|labels[2]}, {4,labels[2],labels[0]|labels[1]}};
        visits=0;
        int t=count_trees(edges,3);
        cout<<t<<" "<<visits<<"\n";
    }
    return 0;
}
