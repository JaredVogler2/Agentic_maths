/* ssq_sa2.c -- simulated annealing with objective  alpha*H(w) + U(w)
   U(w) = exact number of permutations of [n] NOT contained (subset x end-position counting DP)
   H(w) = sum_S max(0, gpad(S) - (L - a(n-|S|)))  (structural hinge, see ssq_sa.c)
   Moves: point change, remove+insert (shift), swap (random / adjacent). Rounds restart from the best word with k random
   point perturbations. Descend mode: when universal at length L > Ltarget, delete the letter minimising the objective.
   Usage: ssq_sa2 n Ltarget seedword seconds rngseed alpha T0 T1 iters perturb */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#define MAXN 11
#define MAXL 160
static int n, NN, A[12]={0,1,3,7,12,19,28,39,52,66,0,0}, pc[1<<MAXN], g[1<<MAXN];
static unsigned long long rs; static long long evals=0; static double alpha;
static inline unsigned long long rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline double urand(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static int nxt[MAXL+2][MAXN]; static int *cnt;
static double eval(const int*w,int len,int*gfull,long*Uout){
  evals++;
  for(int x=0;x<n;x++) nxt[len][x]=len;
  for(int p=len-1;p>=0;p--){ memcpy(nxt[p],nxt[p+1],sizeof(int)*n); nxt[p][w[p]]=p; }
  long H=0; g[0]=0;
  for(int S=1;S<NN;S++){ int best=0,SS=S; while(SS){int x=__builtin_ctz(SS);SS&=SS-1;int pv=g[S^(1<<x)];int q=(pv>=len)?pv+1:nxt[pv][x]+1; if(q>best)best=q;}
    g[S]=best; int lim=len-A[n-pc[S]]; if(best>lim) H+=best-lim; }
  *gfull=g[NN-1];
  int W=len+2; memset(cnt,0,sizeof(int)*(size_t)NN*W); cnt[0]=1;
  for(int S=0;S<NN-1;S++){ int*c=cnt+(size_t)S*W; for(int p=pc[S];p<=len+1;p++){ int v=c[p]; if(!v) continue;
      for(int x=0;x<n;x++) if(!(S>>x&1)){ int q=(p>=len)?len+1:(nxt[p][x]>=len?len+1:nxt[p][x]+1); cnt[(size_t)(S|1<<x)*W+q]+=v; } } }
  long U=cnt[(size_t)(NN-1)*W+len+1]; *Uout=U;
  return alpha*H+U;
}
static void prw(const int*w,int len){ for(int i=0;i<len;i++) putchar(w[i]<9?'1'+w[i]:'a'+w[i]-9); }
int main(int argc,char**argv){
  n=atoi(argv[1]); int Lt=atoi(argv[2]); const char*seed=argv[3]; double secs=atof(argv[4]);
  rs=strtoull(argv[5],0,10)*2654435761ULL+88172645463325252ULL; alpha=atof(argv[6]);
  double T0=atof(argv[7]),T1=atof(argv[8]); long iters=atol(argv[9]); int pert=atoi(argv[10]);
  NN=1<<n; for(int S=0;S<NN;S++) pc[S]=__builtin_popcount(S); cnt=malloc(sizeof(int)*(size_t)NN*(MAXL+2));
  int w[MAXL],bw[MAXL],tw[MAXL],L=0;
  for(const char*p=seed;*p;p++){char c=*p; if(c>='1'&&c<='9')w[L++]=c-'1'; else if(c>='a'&&c<='z')w[L++]=c-'a'+9;}
  if(!L){L=Lt; for(int i=0;i<L;i++) w[i]=rnd()%n;}
  clock_t t0=clock(); int gf; long U; double f=eval(w,L,&gf,&U), bf=f; memcpy(bw,w,sizeof(int)*L);
  printf("start L=%d f=%.1f U=%ld gfull=%d\n",L,f,U,gf); fflush(stdout); long round=0;
  while(1){
    double el=(double)(clock()-t0)/CLOCKS_PER_SEC; if(el>secs) break;
    if(U==0 && gf<=L){ printf("UNIVERSAL L=%d t=%.1fs evals=%lld word=",L,(double)(clock()-t0)/CLOCKS_PER_SEC,evals); prw(w,L); printf("\n"); fflush(stdout);
      if(L<=Lt) break;
      int bi=0; double bh=1e18; for(int i=0;i<L;i++){int k=0; for(int j=0;j<L;j++) if(j!=i) tw[k++]=w[j]; int gg; long uu; double h=eval(tw,L-1,&gg,&uu); if(h<bh){bh=h;bi=i;}}
      for(int j=bi;j<L-1;j++) w[j]=w[j+1]; L--; f=eval(w,L,&gf,&U); bf=f; memcpy(bw,w,sizeof(int)*L);
      printf("descend: deleted pos %d -> L=%d f=%.1f U=%ld\n",bi,L,f,U); fflush(stdout); }
    round++;
    for(long it=0;it<iters;it++){
      if((it&1023)==0 && (double)(clock()-t0)/CLOCKS_PER_SEC>secs) break;
      double T=T0*pow(T1/T0,(double)it/iters); int mv=rnd()%10,i=rnd()%L,j=rnd()%L; memcpy(tw,w,sizeof(int)*L);
      if(mv<4){int c=rnd()%(n-1); if(c>=w[i])c++; tw[i]=c;}
      else if(mv<8){int c=(rnd()&1)?w[i]:(int)(rnd()%n),k=0,tmp[MAXL]; for(int q=0;q<L;q++) if(q!=i) tmp[k++]=w[q]; k=0; for(int q=0;q<L;q++){ if(q==j) tw[q]=c; else tw[q]=tmp[k++]; }}
      else { if(mv==8) j=(i+1<L)?i+1:i-1; int t=tw[i]; tw[i]=tw[j]; tw[j]=t; if(tw[i]==w[i]) continue; }
      int g2; long U2; double f2=eval(tw,L,&g2,&U2);
      if(f2<=f || urand()<exp((f-f2)/T)){ memcpy(w,tw,sizeof(int)*L); f=f2; U=U2; gf=g2; if(f<bf){bf=f; memcpy(bw,w,sizeof(int)*L);} if(U==0&&gf<=L) break; }
    }
    if(!(U==0&&gf<=L)){ memcpy(w,bw,sizeof(int)*L); for(int k=0;k<pert;k++) w[rnd()%L]=rnd()%n; f=eval(w,L,&gf,&U); }
    el=(double)(clock()-t0)/CLOCKS_PER_SEC;
    printf("round %ld L=%d best f=%.1f t=%.1fs evals=%lld (%.0f/s)\n",round,L,bf,el,evals,evals/el); fflush(stdout);
  }
  int gg; long uu; eval(bw,L,&gg,&uu);
  printf("END L=%d bestf=%.1f bestU=%ld evals=%lld best-word=",L,bf,uu,evals); prw(bw,L); printf("\n"); return 0;
}
