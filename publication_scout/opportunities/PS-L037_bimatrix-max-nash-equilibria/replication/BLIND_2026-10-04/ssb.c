/* Blind replicator: exact stable-set bound k* = max k such that the graph has two
   disjoint stable sets of size k each. Method: k*>=K iff some set D, |D|<=V-2K, makes
   G-D bipartite with an orientation of its components giving both sides >= K.
   Search: branch on vertices of a shortest odd closed walk (complete, since every odd
   cycle transversal must hit it). Input: hull output lines (facet bitmasks of a
   simplicial 4-polytope); graph = facets adjacent iff they share 3 vertices
   (= vertex-edge graph of the dual simple polytope). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64;
static int V; static u64 adj[64]; static int K;
static long nodes;
static int feasible(u64 alive){
  int col[64]; for(int i=0;i<V;i++)col[i]=-1;
  u64 reach=1; /* bitset of achievable side-1 sums */
  int T=0;
  for(int r=0;r<V;r++) if((alive>>r&1)&&col[r]<0){
    int q[64],h=0,t=0,a=0,b=0; q[t++]=r; col[r]=0;
    while(h<t){int u=q[h++]; if(col[u])b++; else a++; u64 nb=adj[u]&alive;
      while(nb){int w=__builtin_ctzll(nb); nb&=nb-1; if(col[w]<0){col[w]=col[u]^1;q[t++]=w;} else if(col[w]==col[u]) return -1;}}
    reach=(reach<<a)|(reach<<b); T+=a+b;
  }
  for(int s=K;s<=T-K;s++) if(reach>>s&1) return 1;
  return 0;
}
static u64 oddwalk(u64 alive){ /* vertex set of a shortest odd closed walk, 0 if bipartite */
  int bestlen=1000; u64 best=0;
  for(int r=0;r<V;r++) if(alive>>r&1){
    int d[64],par[64]; for(int i=0;i<V;i++)d[i]=-1; int q[64],h=0,t=0; q[t++]=r; d[r]=0; par[r]=-1;
    while(h<t){int u=q[h++]; u64 nb=adj[u]&alive; while(nb){int w=__builtin_ctzll(nb);nb&=nb-1;
      if(d[w]<0){d[w]=d[u]+1;par[w]=u;q[t++]=w;}
      else if(d[w]==d[u] && 2*d[u]+1<bestlen){bestlen=2*d[u]+1; u64 s=0; for(int x=u;x>=0;x=par[x])s|=1ULL<<x; for(int x=w;x>=0;x=par[x])s|=1ULL<<x; best=s;}}}
  }
  return best;
}
static int solve(u64 alive,int budget){
  nodes++;
  u64 w=oddwalk(alive);
  if(!w) return feasible(alive)==1;
  if(budget==0) return 0;
  /* quick bound: alive count must be >= 2K */
  while(w){int v=__builtin_ctzll(w); w&=w-1; if(solve(alive&~(1ULL<<v),budget-1)) return 1;}
  return 0;
}
int main(int argc,char**argv){
  int KMIN = argc>1?atoi(argv[1]):0; /* only decide k>=KMIN; prints k=<KMIN when k*<KMIN */
  static char line[1<<16];
  while(fgets(line,sizeof line,stdin)){
    char name[64]; int bad,c0,n,f1,f2,nf; int off;
    if(sscanf(line,"%63s %d %d %d %d %d %d%n",name,&bad,&c0,&n,&f1,&f2,&nf,&off)<7) continue;
    if(bad){printf("%s BAD\n",name);continue;}
    int F[64]; char *p=line+off; for(int i=0;i<nf;i++){F[i]=strtol(p,&p,10);}
    V=nf; for(int i=0;i<V;i++){adj[i]=0; for(int j=0;j<V;j++) if(i!=j && __builtin_popcount(F[i]&F[j])==3) adj[i]|=1ULL<<j;}
    int edges=0; for(int i=0;i<V;i++) edges+=__builtin_popcountll(adj[i]);
    nodes=0; u64 all=(V==64)?~0ULL:((1ULL<<V)-1);
    int k; for(k=V/2;k>=KMIN;k--){K=k; if(solve(all,V-2*k)) break;}
    if(k<KMIN) printf("%s V=%d E=%d k=<%d nodes=%ld\n",name,V,edges/2,KMIN,nodes);
    else printf("%s V=%d E=%d k=%d bound=%d nodes=%ld\n",name,V,edges/2,k,2*k,nodes);
  }
}
