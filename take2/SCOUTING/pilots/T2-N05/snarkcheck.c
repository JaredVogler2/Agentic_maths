/* snarkcheck.c -- T2-N05 pilot: exact structural checks for cubic graphs.
   Input (stdin): "n m" then m lines "u v" (0-based).
   Output: simple/cubic/connected flags, girth, 3-edge-connectivity, cyclic 4-edge-connectivity
   (exact: all 2-edge cuts and all 3-edge cuts are enumerated), and with argument "5" also cyclic
   5-edge-connectivity (exact: all 4-edge cuts are enumerated; O(m^3 (n+m)), use only for small m).
   Build: gcc -O2 -o snarkcheck snarkcheck.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 4096
#define MAXM 8192
int n,m,eu[MAXM],ev[MAXM];
int deg[MAXN],adj[MAXN][8],adje[MAXN][8];
char rem[MAXM];
int disc[MAXN],low[MAXN],timer_,isbridge[MAXM];
int stk_v[MAXN],stk_pe[MAXN],stk_i[MAXN];
static void bridges(void){ /* iterative Tarjan on G minus removed edges */
  for(int i=0;i<n;i++)disc[i]=-1; for(int e=0;e<m;e++)isbridge[e]=0; timer_=0;
  for(int s=0;s<n;s++){ if(disc[s]>=0)continue; int sp=0; stk_v[0]=s;stk_pe[0]=-1;stk_i[0]=0;disc[s]=low[s]=timer_++;
    while(sp>=0){ int v=stk_v[sp];
      if(stk_i[sp]<deg[v]){ int k=stk_i[sp]++; int e=adje[v][k]; if(rem[e]||e==stk_pe[sp])continue; int w=adj[v][k];
        if(disc[w]<0){disc[w]=low[w]=timer_++; sp++; stk_v[sp]=w;stk_pe[sp]=e;stk_i[sp]=0;}
        else if(disc[w]<low[v])low[v]=disc[w]; }
      else { int pe=stk_pe[sp]; sp--; if(sp>=0){int p=stk_v[sp]; if(low[v]<low[p])low[p]=low[v]; if(low[v]>disc[p])isbridge[pe]=1;} } } } }
static int ncomp(void){ /* number of components of G minus removed edges */
  static int seen[MAXN],q[MAXN]; for(int i=0;i<n;i++)seen[i]=0; int c=0;
  for(int s=0;s<n;s++){ if(seen[s])continue; c++; int h=0,t=0;q[t++]=s;seen[s]=1;
    while(h<t){int v=q[h++]; for(int k=0;k<deg[v];k++){ if(rem[adje[v][k]])continue; int w=adj[v][k]; if(!seen[w]){seen[w]=1;q[t++]=w;}}}} return c; }
static int compsize_of(int s){ static int seen[MAXN],q[MAXN]; for(int i=0;i<n;i++)seen[i]=0; int h=0,t=0;q[t++]=s;seen[s]=1;
  while(h<t){int v=q[h++]; for(int k=0;k<deg[v];k++){ if(rem[adje[v][k]])continue; int w=adj[v][k]; if(!seen[w]){seen[w]=1;q[t++]=w;}}} return t; }
static int girth(void){ static int dist[MAXN],par[MAXN],q[MAXN]; int g=1<<30;
  for(int s=0;s<n;s++){ for(int i=0;i<n;i++)dist[i]=-1; int h=0,t=0; q[t++]=s; dist[s]=0; par[s]=-1;
    while(h<t){ int v=q[h++]; if(2*dist[v]+1>=g)break; for(int k=0;k<deg[v];k++){ int e=adje[v][k],w=adj[v][k]; if(e==par[v])continue;
        if(dist[w]<0){dist[w]=dist[v]+1;par[w]=e;q[t++]=w;} else { int L=dist[v]+dist[w]+1; if(L<g)g=L; } } } }
  return g; }
int main(int argc,char**argv){
  int do5=(argc>1&&atoi(argv[1])==5);
  if(scanf("%d %d",&n,&m)!=2)return 1;
  int simple=1;
  for(int e=0;e<m;e++){ if(scanf("%d %d",&eu[e],&ev[e])!=2)return 1; int u=eu[e],v=ev[e];
    if(u==v)simple=0; for(int k=0;k<deg[u];k++)if(adj[u][k]==v)simple=0;
    if(deg[u]>=8||deg[v]>=8){printf("degree overflow\n");return 1;}
    adj[u][deg[u]]=v;adje[u][deg[u]++]=e; adj[v][deg[v]]=u;adje[v][deg[v]++]=e; }
  int cubic=1; for(int i=0;i<n;i++)if(deg[i]!=3)cubic=0;
  memset(rem,0,sizeof rem); int conn=(ncomp()==1);
  int g=girth();
  printf("n=%d m=%d simple=%d cubic=%d connected=%d girth=%d\n",n,m,simple,cubic,conn,g);
  if(!cubic||!conn){printf("cyc4=0 (not cubic/connected)\n");return 0;}
  /* bridges */
  bridges(); for(int e=0;e<m;e++)if(isbridge[e]){printf("bridge e%d -> cyc4=0\n",e);return 0;}
  /* 2-cuts and 3-cuts */
  long ncut3=0; int cyc4=1;
  for(int a=0;a<m&&cyc4;a++){ rem[a]=1; bridges();
    for(int b=a+1;b<m;b++) if(isbridge[b]){ printf("2-edge-cut {e%d,e%d} -> cyc4=0\n",a,b); cyc4=0; break; }
    if(cyc4) for(int b=a+1;b<m&&cyc4;b++){ rem[b]=1; if(ncomp()>1){printf("2-edge-cut {e%d,e%d}\n",a,b);cyc4=0;}
      else { bridges(); for(int c=b+1;c<m;c++) if(isbridge[c]){ ncut3++;
          /* trivial iff a,b,c share an endpoint */
          int common=0; int ends[3][2]={{eu[a],ev[a]},{eu[b],ev[b]},{eu[c],ev[c]}};
          for(int i=0;i<2;i++){int x=ends[0][i]; if((x==ends[1][0]||x==ends[1][1])&&(x==ends[2][0]||x==ends[2][1]))common=1;}
          if(!common){ printf("nontrivial 3-edge-cut {e%d,e%d,e%d} -> cyc4=0\n",a,b,c); cyc4=0; break; } } }
      rem[b]=0; }
    rem[a]=0; }
  printf("3-edge-cuts found=%ld cyc4=%d\n",ncut3,cyc4);
  if(do5&&cyc4){ int cyc5=1; long n4=0;
    for(int a=0;a<m&&cyc5;a++){rem[a]=1; for(int b=a+1;b<m&&cyc5;b++){rem[b]=1; for(int c=b+1;c<m&&cyc5;c++){rem[c]=1; if(ncomp()>1){rem[c]=0;continue;} bridges();
      for(int d=c+1;d<m;d++) if(isbridge[d]){ rem[d]=1; int s1=compsize_of(eu[d]); rem[d]=0; int s2=n-s1; n4++;
          if(s1>=4&&s2>=4){ printf("nontrivial 4-edge-cut {e%d,e%d,e%d,e%d} sides %d/%d -> cyc5=0\n",a,b,c,d,s1,s2); cyc5=0; break; } }
      rem[c]=0;} rem[b]=0;} rem[a]=0;}
    printf("4-edge-cuts found=%ld cyc5=%d\n",n4,cyc5); }
  return 0; }
