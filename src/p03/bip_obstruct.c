/* Exact bipartite-subgraph obstruction to biplanarity.
   For a graph G on n<=31 vertices (adjacency bitmasks), compute
     B(G) = max over disjoint A,B (|A|+|B|>=3) of e(A,B) - 4(|A|+|B|) + 8.
   For fixed A the optimal B takes exactly the vertices b not in A with d_A(b) >= 5 (gain d_A(b)-4 > 0);
   vertices with gain 0 do not change the value. B(G) > 0 implies G is not biplanar
   (a planar bipartite graph on m>=3 vertices has <= 2m-4 edges).
   Also computes D(G) = max over U of e(G[U]) - 6|U| + 12 exactly by brute force over U.
   Input: lines "n e u1 v1 u2 v2 ..." ; output: B, D, and a witness. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(){
  int n,m;
  while(scanf("%d %d",&n,&m)==2){
    unsigned adj[32]; memset(adj,0,sizeof adj);
    for(int i=0;i<m;i++){int u,v; if(scanf("%d %d",&u,&v)!=2) return 1; adj[u]|=1u<<v; adj[v]|=1u<<u;}
    long best=-1000000; unsigned bestA=0,bestB=0;
    long bestD=-1000000; unsigned bestU=0;
    unsigned full=(n==32)?0xffffffffu:((1u<<n)-1);
    for(unsigned A=1; A<=full; A++){
      int a=__builtin_popcount(A);
      /* bipartite */
      long val=-4L*a+8; unsigned B=0; int b=0;
      for(int v=0;v<n;v++) if(!(A>>v&1)){ int d=__builtin_popcount(adj[v]&A); if(d>4){val+=d-4; B|=1u<<v; b++;} }
      if(a+b>=3 && val>best){best=val;bestA=A;bestB=B;}
      /* density on U=A */
      if(a>=3){ long e=0; for(int v=0;v<n;v++) if(A>>v&1) e+=__builtin_popcount(adj[v]&A); e/=2;
        long dv=e-6L*a+12; if(dv>bestD){bestD=dv;bestU=A;} }
      if(A==full) break;
    }
    printf("B %ld A %u B %u D %ld U %u\n",best,bestA,bestB,bestD,bestU);
    fflush(stdout);
  }
  return 0;
}
