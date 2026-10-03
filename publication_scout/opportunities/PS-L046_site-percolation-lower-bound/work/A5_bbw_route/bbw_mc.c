/* NON-RIGOROUS Monte Carlo gauge of the Balister-Bollobas-Walters 1-independent route for a lower bound on
   p_c^site(Z^2) via the matching lattice S* (8-neighbour) site percolation at density q (closed sites of Z^2).
   Event E_e for a horizontal bond: in a 2s x s rectangle, an S*-open left-right crossing of the rectangle AND
   S*-open top-bottom crossings of both s x s squares. BBW Lemma: if P(E_e) >= 0.8639 the 1-independent model
   percolates => S* percolates at q => p_c^site(Z^2) >= 1-q (by p_c(S)+p_c(S*)=1, or Fisher's inequality).
   Usage: bbw_mc s trials seed q1 q2 ... */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static uint64_t st[2];
static inline uint64_t rotl(uint64_t x,int k){return (x<<k)|(x>>(64-k));}
static uint64_t nxt(void){uint64_t s0=st[0],s1=st[1],r=s0+s1;s1^=s0;st[0]=rotl(s0,55)^s1^(s1<<14);st[1]=rotl(s1,36);return r;}
static double urand(void){return (nxt()>>11)*(1.0/9007199254740992.0);}
static int *par; static int fnd(int x){while(par[x]!=x){par[x]=par[par[x]];x=par[x];}return x;}
static void uni(int a,int b){a=fnd(a);b=fnd(b);if(a!=b)par[a]=b;}
static char *op; static int W,H;
/* crossing in sub-rectangle [x0,x1) x [0,H), dir 0 = left-right, 1 = top-bottom, S* adjacency */
static int cross(int x0,int x1,int dir){int w=x1-x0,N=w*H+2;for(int i=0;i<N;i++)par[i]=i;int A=N-2,B=N-1;
  for(int y=0;y<H;y++)for(int x=x0;x<x1;x++){if(!op[y*W+x])continue;int v=y*w+(x-x0);
    if(dir==0){if(x==x0)uni(v,A);if(x==x1-1)uni(v,B);}else{if(y==0)uni(v,A);if(y==H-1)uni(v,B);}
    for(int dy=0;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){if(dy==0&&dx<=0)continue;int xx=x+dx,yy=y+dy;
      if(xx<x0||xx>=x1||yy>=H)continue;if(op[yy*W+xx])uni(v,yy*w+(xx-x0));}}
  return fnd(A)==fnd(B);}
int main(int argc,char**argv){int s=atoi(argv[1]),T=atoi(argv[2]);st[0]=atoll(argv[3])*0x9E3779B97F4A7C15ULL+7;st[1]=99;
  W=2*s;H=s;par=malloc(sizeof(int)*(W*H+2));op=malloc(W*H);
  for(int a=4;a<argc;a++){double q=atof(argv[a]);long hit=0;
    for(int t=0;t<T;t++){for(int i=0;i<W*H;i++)op[i]=urand()<q;
      if(cross(0,W,0)&&cross(0,s,1)&&cross(s,W,1))hit++;}
    printf("s=%d q=%.4f trials=%d P(E)=%.4f\n",s,q,T,(double)hit/T);fflush(stdout);}
  return 0;}
