// Exhaustive nine-plan obstruction in BLIND.md. C++17, integer arithmetic.
// No text, evaluator data or external libraries. See nine.py for a second check.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
using namespace std;
constexpr int n=9, target=57, den=157;
array<int,n> part{}, ranks{};
int ways[n+1][target+1]{};
uint64_t total=0, possible=0;

void span(){
    // If a 9 by 9 minor has determinant +/-57, its rows must span
    // modulo two. Construct the span of every allowed incidence row.
    ++possible;
    int subset[1<<n]{},basis[n]{};
    for(int j=0;j<n;++j)
        for(int u=0;u<(1<<j);++u)subset[u+(1<<j)]=subset[u]+part[j];
    int rank=0;
    for(int s=1;s<(1<<n);++s)if(subset[s]==target){
        int z=s;
        for(int j=n-1;j>=0;--j)if(z&(1<<j)){
            if(basis[j])z^=basis[j];
            else{basis[j]=z; ++rank; break;}
        }
    }
    if(rank==n){cerr<<"full rank found\n";exit(2);}
    ++ranks[rank];
}

void enumerate(int j,int minimum,int rest){
    if(j==n-1){
        if(rest>target||rest<minimum)return;
        ++total;
        if(ways[j][target]+ways[j][target-rest]<n)return;
        part[j]=rest;
        span();
    }else{
        int lo=max(minimum,rest-(n-j-1)*target),hi=rest/(n-j);
        for(int w=lo;w<=hi;++w){
            part[j]=w;
            for(int t=0;t<=target;++t)
                ways[j+1][t]=ways[j][t]+(t>=w?ways[j][t-w]:0);
            enumerate(j+1,w,rest-w);
        }
    }
}

int main(){
    ways[0][0]=1;
    enumerate(0,1,den);
    cout<<total<<' '<<possible;
    for(int z:ranks)cout<<' '<<z;
    cout<<'\n';
    return 0;
}
