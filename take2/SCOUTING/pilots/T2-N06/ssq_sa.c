/* ssq_sa.c -- simulated annealing / descent for short words containing all permutations of [n] as subsequences.
   Objective (exact-zero iff universal, given true lower bounds A[k] <= a(k)):
     H(w) = sum_{S nonempty} max(0, gpad(S) - (L - A[n-|S|]))
   where gpad(S) = worst greedy end position over orderings of S, with letters beyond the end costing 1 each.
   (If w is universal, every ordering of the complement of S must fit after g(S), so g(S) <= L - a(n-|S|).)
   Validity is always re-checked exactly (g([n]) <= L) before a word is reported.
   Usage: ssq_sa n Ltarget seedword seconds rngseed [T0 T1 iters_per_round]
   Mode: starts from seedword (any length). If len > Ltarget it first anneals at len until universal, then deletes the
   best letter and continues (descend); stops at Ltarget universal or on timeout. Prints every universal word found. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#define MAXN 12
#define MAXL 200
static int n, L, NN;
static int A[MAXN+1] = {0,1,3,7,12,19,28,39,52,66,0,0,0};   /* a(0..9) as published (OEIS A062714) */
static int pc[1<<MAXN];
static int g[1<<MAXN];
static unsigned long long rs;
static inline unsigned long long rnd(void){ rs ^= rs<<13; rs ^= rs>>7; rs ^= rs<<17; return rs; }
static inline double urand(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static int nxt[MAXL+1][MAXN];
static long long evals=0;
static int eval(const int *w, int len, int *gfull){
  evals++;
  for(int x=0;x<n;x++) nxt[len][x]=len;
  for(int p=len-1;p>=0;p--){ memcpy(nxt[p],nxt[p+1],sizeof(int)*n); nxt[p][w[p]]=p; }
  int H=0; g[0]=0;
  for(int S=1;S<NN;S++){
    int best=0, SS=S;
    while(SS){ int x=__builtin_ctz(SS); SS&=SS-1; int pv=g[S^(1<<x)]; int q = (pv>=len)? pv+1 : nxt[pv][x]+1; if(q>best) best=q; }
    g[S]=best;
    int lim = len - A[n-pc[S]];
    if(best>lim) H += best-lim;
  }
  *gfull=g[NN-1];
  return H;
}
static void prw(const int*w,int len){ for(int i=0;i<len;i++) putchar(w[i]<9?'1'+w[i]:'a'+w[i]-9); }
int main(int argc,char**argv){
  if(argc<6){fprintf(stderr,"usage\n");return 1;}
  n=atoi(argv[1]); int Lt=atoi(argv[2]); const char*seed=argv[3]; double secs=atof(argv[4]); rs=strtoull(argv[5],0,10)*2654435761ULL+88172645463325252ULL;
  double T0 = argc>6?atof(argv[6]):3.0, T1 = argc>7?atof(argv[7]):0.2; long iters = argc>8?atol(argv[8]):200000;
  NN=1<<n; for(int S=0;S<NN;S++) pc[S]=__builtin_popcount(S);
  int w[MAXL], bw[MAXL], tw[MAXL];
  L=0; for(const char*p=seed;*p;p++){ char c=*p; if(c>='1'&&c<='9') w[L++]=c-'1'; else if(c>='a'&&c<='z') w[L++]=c-'a'+9; }
  if(L==0){ /* random seed of length Lt */ L=Lt; for(int i=0;i<L;i++) w[i]=rnd()%n; }
  clock_t t0=clock(); int gf; int H=eval(w,L,&gf);
  printf("start L=%d H=%d gfull=%d\n",L,H,gf); fflush(stdout);
  int bestH=H; memcpy(bw,w,sizeof(int)*L);
  long round=0;
  while(1){
    double el=(double)(clock()-t0)/CLOCKS_PER_SEC; if(el>secs) break;
    if(H==0 && gf<=L){ /* universal at length L */
      printf("UNIVERSAL L=%d t=%.1fs evals=%lld word=",L,el,evals); prw(w,L); printf("\n"); fflush(stdout);
      if(L<=Lt) break;
      /* delete the letter whose removal gives the smallest H */
      int bi=-1,bh=1<<30;
      for(int i=0;i<L;i++){ int k=0; for(int j=0;j<L;j++) if(j!=i) tw[k++]=w[j]; int gg; int h=eval(tw,L-1,&gg); if(h<bh){bh=h;bi=i;} }
      for(int j=bi;j<L-1;j++) w[j]=w[j+1]; L--; H=eval(w,L,&gf); bestH=H; memcpy(bw,w,sizeof(int)*L);
      printf("descend: deleted pos %d -> L=%d H=%d\n",bi,L,H); fflush(stdout);
    }
    /* one annealing round */
    round++;
    for(long it=0; it<iters; it++){
      double T = T0*pow(T1/T0,(double)it/iters);
      int mv=rnd()%10; int i=rnd()%L, j=rnd()%L;
      memcpy(tw,w,sizeof(int)*L);
      if(mv<4){ int c=rnd()%(n-1); if(c>=w[i]) c++; tw[i]=c; }
      else if(mv<8){ int c = (rnd()&1)? w[i] : (int)(rnd()%n); /* remove i, insert c at j */
        int k=0,tmp[MAXL]; for(int q=0;q<L;q++) if(q!=i) tmp[k++]=w[q];
        k=0; for(int q=0;q<L;q++){ if(q==j) tw[q]=c; else tw[q]=tmp[k++]; } }
      else { if(mv==8) j=(i+1<L)?i+1:i-1; int t=tw[i]; tw[i]=tw[j]; tw[j]=t; if(tw[i]==w[i]) continue; }
      int g2; int H2=eval(tw,L,&g2);
      if(H2<=H || urand()<exp((H-H2)/T)){ memcpy(w,tw,sizeof(int)*L); H=H2; gf=g2;
        if(H<bestH){ bestH=H; memcpy(bw,w,sizeof(int)*L); }
        if(H==0 && gf<=L) break; }
    }
    if(!(H==0&&gf<=L)){ memcpy(w,bw,sizeof(int)*L); H=eval(w,L,&gf); }
    el=(double)(clock()-t0)/CLOCKS_PER_SEC;
    printf("round %ld L=%d bestH=%d t=%.1fs evals=%lld (%.0f/s)\n",round,L,bestH,el,evals,evals/el); fflush(stdout);
  }
  printf("END L=%d H=%d gfull=%d evals=%lld best-word=",L,H,gf,evals); prw(bw,L); printf("\n");
  return 0;
}
