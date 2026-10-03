// Red-team replicator for PS-L034 F03 (independent of discovery code).
// Enumerates all multisets of n item lengths in [1,L-1], computes z_IP EXACTLY
// by subset DP over the n individual items (bitmask), and applies the exact dual
// bound z_LP <= sum(l)/L (u_i = l_i/L is dual feasible since every packing
// pattern has l.a >= L). If sum <= L*(z+1) the instance has gap <= 1 certified.
// Otherwise the instance is written to stdout as "L z l1 ... ln" for exact
// LP treatment in Python. Per-cell counts go to stderr.
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace std;
int L, n; int it[16]; long long cnt, resid; int f[1<<12]; int ss[1<<12];
long long zhist[20];
int zexact(){
  int N=1<<n;
  ss[0]=0; for(int S=1;S<N;S++){int b=__builtin_ctz(S); ss[S]=ss[S&(S-1)]+it[b];}
  f[0]=0;
  for(int S=1;S<N;S++){
    int low=S&(-S); int best=f[S^low];
    int rest=S^low;
    // T = low | sub, sub subset of rest
    for(int sub=rest;;sub=(sub-1)&rest){
      int T=sub|low;
      if(ss[T]>=L){int v=1+f[S^T]; if(v>best)best=v;}
      if(sub==0)break;
    }
    f[S]=best;
  }
  return f[N-1];
}
void rec(int pos,int mn){
  if(pos==n){
    cnt++; int z=zexact(); zhist[z]++;
    int sum=0; for(int i=0;i<n;i++)sum+=it[i];
    if(sum> L*(z+1)){ resid++; printf("%d %d",L,z); for(int i=0;i<n;i++)printf(" %d",it[i]); printf("\n"); }
    return;
  }
  for(int v=mn;v<=L-1;v++){it[pos]=v;rec(pos+1,v);}
}
int main(int argc,char**argv){
  int L0=atoi(argv[1]),L1=atoi(argv[2]),n0=atoi(argv[3]),n1=atoi(argv[4]);
  long long tot=0,totr=0;
  for(L=L0;L<=L1;L++)for(n=n0;n<=n1;n++){cnt=0;resid=0;rec(0,1);tot+=cnt;totr+=resid;
    fprintf(stderr,"L=%d n=%d multisets=%lld residual=%lld\n",L,n,cnt,resid);}
  fprintf(stderr,"TOTAL multisets=%lld residual=%lld\n",tot,totr);
}
