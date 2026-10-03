/* Monte Carlo (NON-RIGOROUS, exploratory) estimate of the site threshold of the vdBE lattice L:
   vertices Z^2 x {0,1}; edges: in-layer square edges, vertical (v,0)-(v,1), diagonals (x,y,1)-(x+1,y,0), (x,y,1)-(x,y+1,0).
   Estimator: probability of an open left-right crossing of an n x n box (both layers), at several p; also the same for
   the square lattice S (single layer) as a control (p_c(S) = 0.592746).
   Usage: mc_L n trials seed mode(0=L,1=S) p1 p2 ... */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static uint64_t s[2];
static inline uint64_t rotl(uint64_t x,int k){return (x<<k)|(x>>(64-k));}
static uint64_t nxt(void){uint64_t s0=s[0],s1=s[1],r=s0+s1;s1^=s0;s[0]=rotl(s0,55)^s1^(s1<<14);s[1]=rotl(s1,36);return r;}
static double urand(void){return (nxt()>>11)*(1.0/9007199254740992.0);}
static int *par; static int fnd(int x){while(par[x]!=x){par[x]=par[par[x]];x=par[x];}return x;}
static void uni(int a,int b){a=fnd(a);b=fnd(b);if(a!=b)par[a]=b;}
int main(int argc,char**argv){
  int n=atoi(argv[1]),T=atoi(argv[2]);s[0]=atoll(argv[3])*0x9E3779B97F4A7C15ULL+1;s[1]=0x12345678ULL;int mode=atoi(argv[4]);
  int L=(mode==0)?2:1; int N=n*n*L+2; par=malloc(sizeof(int)*N); char*op=malloc(N);
  for(int a=5;a<argc;a++){double p=atof(argv[a]);long hit=0;
    for(int t=0;t<T;t++){
      for(int i=0;i<N;i++)par[i]=i;
      for(int i=0;i<n*n*L;i++)op[i]=urand()<p;
      #define ID(x,y,z) (((z)*n+(y))*n+(x))
      int SRC=N-2,SNK=N-1;
      for(int z=0;z<L;z++)for(int y=0;y<n;y++)for(int x=0;x<n;x++){int v=ID(x,y,z);if(!op[v])continue;
        if(x==0)uni(v,SRC); if(x==n-1)uni(v,SNK);
        if(x+1<n&&op[ID(x+1,y,z)])uni(v,ID(x+1,y,z));
        if(y+1<n&&op[ID(x,y+1,z)])uni(v,ID(x,y+1,z));
        if(L==2&&z==0&&op[ID(x,y,1)])uni(v,ID(x,y,1));
        if(L==2&&z==1){ if(x+1<n&&op[ID(x+1,y,0)])uni(v,ID(x+1,y,0)); if(y+1<n&&op[ID(x,y+1,0)])uni(v,ID(x,y+1,0)); }
      }
      if(fnd(SRC)==fnd(SNK))hit++;}
    printf("mode=%s n=%d p=%.4f trials=%d cross=%.4f\n",mode?"S":"L",n,p,T,(double)hit/T);fflush(stdout);}
  return 0;}
