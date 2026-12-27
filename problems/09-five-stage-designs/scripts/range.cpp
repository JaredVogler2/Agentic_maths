// Exhaustive futility-only enumeration at a fixed (p0,N,R) with a
// response-adaptive lower bound. All probability and cost rounding is down.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#ifdef NDEBUG
#error Assertions are required
#endif
using namespace std;
constexpr int M=120;
using I=uint64_t;
using Wide=unsigned __int128;
constexpr I one=1ULL<<42;
using Row=array<I,M>;
int N,R,p,U,V,limit;
I cap; // denominator 10^8
int sizes[6],cuts[6];
long long nodes[6]={},solutions=0;
Row nullP[M],altP[M],C[5][M];
// Units of 2^(-42). Both arguments scaled by one.
I mul(I x,I y){return (Wide(x)*y)>>42;}
void distributions(Row *dist,int h){
    dist[0][0]=one;
    for(int t=1;t<=N;t++)for(int i=0;i<=t;i++)
        dist[t][i]=((i?dist[t-1][i-1]*h:0)+dist[t-1][i]*(20-h))/20;
}
// Values aggregate all binom(j,k) possible histories ending at (j,k).
// Partition next layer's total by the final observation.
void back(Row &a,int j){
    for(int k=0;k<=j;k++)
        a[k]=(Wide(a[k])*(j+1-k)+Wide(a[k+1])*(k+1))/(j+1);
}
void prepare(){
    distributions(nullP,p); distributions(altP,p+3);
    Row end{};
    for(int k=0;k<=N;k++){
        I yes=U*nullP[N][k],no=V*altP[N][k];
        end[k]=R<0?min(yes,no):(k>R?yes:no);
    }
    // After continuing at look four, all remaining observations are taken.
    for(int t=N-1;t>=4;t--){
        back(end,t);
        for(int k=0;k<=t;k++)C[4][t][k]=end[k]+(N-t)*nullP[t][k];
    }
    // After a decision to continue, relax the next time and all later
    // decisions independently for each response history.
    for(int stage=3;stage>=1;stage--){
        for(int t=stage;t<=N-(5-stage);t++)C[stage][t].fill(UINT64_MAX);
        for(int s=stage+1;s<=N-(4-stage);s++){
            Row future{};
            for(int k=0;k<=s;k++){
                I next=C[stage+1][s][k];
                future[k]=(R<0 || k<=R)?min(V*altP[s][k],next):next;
            }
            for(int t=s-1;t>=stage;t--){
                back(future,t);
                for(int k=0;k<=t;k++)
                    C[stage][t][k]=min(C[stage][t][k],future[k]+(s-t)*nullP[t][k]);
            }
        }
    }
}
bool expensive(I lhs){
    return Wide(lhs)*100000000>Wide(one)*(100ULL*limit+cap*(U+V));
}
// f[k] is the fraction of all k-success histories that still survive.
void extend(Row &f,int t,int last){
    for(int k=t;k>last;k--)
        f[k]=((t-k)*f[k]+(k?f[k-1]*k:0))/t;
}
void terminal(Row f,int t,int k,I beta){
    fill_n(f.begin(),k+1,0);
    for(int h=t+1;h<=N;h++)extend(f,h,k);
    Row a{};
    for(int j=N;j>k;j--)a[j]=a[j+1]+mul(f[j],nullP[N][j]);
    for(int j=k;j<=k+N-t;j++){
        beta+=mul(f[j],altP[N][j]);
        if(Wide(beta)*100000000>Wide(cap)*one)break;
        if((R<0 || R==j) && Wide(a[j+1])*100000000<=Wide(cap)*one){
            ++solutions;
            printf("keep");
            for(int h=1;h<=4;h++)printf(" %d/%d",cuts[h],sizes[h]);
            printf(" %d/%d\n",j,N);
        }
    }
}
void dfs(int stage,Row f,int prev,int last,I reach,I en,I beta){
    nodes[stage]++;
    int hi=N-(5-stage);
    for(int t=prev+1;t<=hi;t++){
        I cost=en+(t-prev)*reach;
        if(Wide(cost)*1000000>Wide(one)*limit)return;
        extend(f,t,last);
        sizes[stage]=t;
        int lo=max({0,last,R-(N-t)}),up=min(R<0?N:R,max(0,last)+t-prev);
        if(lo>up)continue;
        Row g,z;
        g[t+1]=z[t+1]=0;
        for(int i=t;i>lo;i--){
            g[i]=g[i+1]+mul(f[i],C[stage][t][i]);
            z[i]=z[i+1]+mul(f[i],nullP[t][i]);
        }
        I stop=beta;
        for(int i=last+1;i<lo;i++)stop+=mul(altP[t][i],f[i]);
        for(int k=lo;k<=up;k++){
            stop+=mul(altP[t][k],f[k]);
            if(Wide(stop)*100000000>Wide(cap)*one)break;
            if(expensive(cost+stop*V+g[k+1]))continue;
            cuts[stage]=k;
            if(stage==4){
                I total=cost+z[k+1]*(N-t);
                if(Wide(total)*1000000<=Wide(one)*limit)terminal(f,t,k,stop);
            }else{
                Row next=f;
                fill_n(next.begin()+last+1,k-last,0);
                dfs(stage+1,next,t,k,z[k+1],cost,stop);
            }
        }
    }
}
int main(int argc,char **argv){
    assert(argc==8);
    cap=atoi(argv[7]); assert(cap>=10000000 && cap<=10100000);
    p=atoi(argv[1]);N=atoi(argv[2]);R=atoi(argv[3]);
    U=atoi(argv[4]);V=atoi(argv[5]);limit=atoi(argv[6]);
    assert(0<p && p<17 && 5<=N && N<=116 && -1<=R && R<N && U>=0 && V>=0 && limit>=0 && U<=1000000 && V<=1000000);
    prepare();
    printf("p0=%d/20 N=%d R=%d weights=%d,%d limit=%d/1000000\n",p,N,R,U,V,limit);
    dfs(1,{one},0,-1,one,0,0);
    printf("prefix counts %lld %lld %lld %lld retained %lld\n",nodes[1],nodes[2],nodes[3],nodes[4],solutions);
}
