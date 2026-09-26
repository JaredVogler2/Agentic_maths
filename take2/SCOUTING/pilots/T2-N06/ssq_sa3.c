/* ssq_sa3.c -- simulated annealing on U(w) = number of permutations of [n] not contained in w, with an incremental
   time-forward counting DP: state M[S][c] = #(ordering of S already greedily matched, next letter c) pairs; reading
   letter c moves M[S][c] to M[S+c][d] for every d outside S+c (or to F when S+c = [n]).  U = n! - F.
   Prefix states are checkpointed every K positions, so a move at position i recomputes only from the checkpoint <= i.
   Moves: point change, remove+insert (shift), swap. Rounds restart from the best word with `perturb` random changes.
   Descend mode: when universal at L > Ltarget, delete the letter minimising U and continue.
   Usage: ssq_sa3 n Ltarget seedword seconds rngseed T0 T1 iters perturb */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#define MAXN 11
#define MAXL 160
#define K 6
static int n, NN, SZ; static long long FACT;
static unsigned long long rs; static long long evals=0;
static inline unsigned long long rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline double urand(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static int *ck, *sk; static long long ckF[MAXL/K+2], skF[MAXL/K+2]; static int *Mw;
static int *subsNo[MAXN]; static int nsubsNo;  /* subsets not containing c */
static long long run(const int*w,int len,int from){   /* returns U; fills scratch checkpoints for p>from0 */
  evals++;
  int k0=from/K; memcpy(Mw,ck+(size_t)k0*SZ,sizeof(int)*SZ); long long F=ckF[k0];
  int full=NN-1;
  for(int p=k0*K;p<len;p++){
    if(p%K==0 && p>k0*K){ memcpy(sk+(size_t)(p/K)*SZ,Mw,sizeof(int)*SZ); skF[p/K]=F; }
    int c=w[p]; int *lst=subsNo[c];
    for(int t=0;t<nsubsNo;t++){ int S=lst[t]; int v=Mw[S*n+c]; if(!v) continue; Mw[S*n+c]=0; int T=S|(1<<c);
      if(T==full){ F+=v; continue; }
      int R=full&~T; while(R){ int d=__builtin_ctz(R); R&=R-1; Mw[T*n+d]+=v; } }
  }
  if(len%K==0 && len>k0*K){ memcpy(sk+(size_t)(len/K)*SZ,Mw,sizeof(int)*SZ); skF[len/K]=F; }
  return FACT-F;
}
static void accept(int len,int from){ int k0=from/K; for(int k=k0+1;k*K<=len;k++){ memcpy(ck+(size_t)k*SZ,sk+(size_t)k*SZ,sizeof(int)*SZ); ckF[k]=skF[k]; } }
static long long full_eval(const int*w,int len){ long long U=run(w,len,0); accept(len,0); return U; }
static void prw(const int*w,int len){ for(int i=0;i<len;i++) putchar(w[i]<9?'1'+w[i]:'a'+w[i]-9); }
int main(int argc,char**argv){
  n=atoi(argv[1]); int Lt=atoi(argv[2]); const char*seed=argv[3]; double secs=atof(argv[4]);
  rs=strtoull(argv[5],0,10)*2654435761ULL+88172645463325252ULL;
  double T0=atof(argv[6]),T1=atof(argv[7]); long iters=atol(argv[8]); int pert=atoi(argv[9]);
  NN=1<<n; SZ=NN*n; FACT=1; for(int i=2;i<=n;i++) FACT*=i;
  ck=calloc((size_t)(MAXL/K+2)*SZ,sizeof(int)); sk=calloc((size_t)(MAXL/K+2)*SZ,sizeof(int)); Mw=malloc(sizeof(int)*SZ);
  for(int c=0;c<n;c++) ck[0*n+c]=1; ckF[0]=0;
  nsubsNo=NN/2; for(int c=0;c<n;c++){ subsNo[c]=malloc(sizeof(int)*nsubsNo); int t=0; for(int S=0;S<NN;S++) if(!(S>>c&1)) subsNo[c][t++]=S; }
  int w[MAXL],bw[MAXL],tw[MAXL],L=0;
  for(const char*p=seed;*p;p++){char c=*p; if(c>='1'&&c<='9')w[L++]=c-'1'; else if(c>='a'&&c<='z')w[L++]=c-'a'+9;}
  if(!L){L=Lt; for(int i=0;i<L;i++) w[i]=rnd()%n;}
  clock_t t0=clock(); long long U=full_eval(w,L), bU=U; memcpy(bw,w,sizeof(int)*L);
  printf("start L=%d U=%lld\n",L,U); fflush(stdout); long round=0;
  while(1){
    double el=(double)(clock()-t0)/CLOCKS_PER_SEC; if(el>secs) break;
    if(U==0){ printf("UNIVERSAL L=%d t=%.1fs evals=%lld word=",L,el,evals); prw(w,L); printf("\n"); fflush(stdout);
      if(L<=Lt) break;
      int bi=0; long long bh=1LL<<62; for(int i=0;i<L;i++){int k=0; for(int j=0;j<L;j++) if(j!=i) tw[k++]=w[j]; long long h=run(tw,L-1,i); if(h<bh){bh=h;bi=i;}}
      for(int j=bi;j<L-1;j++) w[j]=w[j+1]; L--; U=full_eval(w,L); bU=U; memcpy(bw,w,sizeof(int)*L);
      printf("descend: deleted pos %d -> L=%d U=%lld\n",bi,L,U); fflush(stdout); }
    round++;
    for(long it=0;it<iters;it++){
      if((it&1023)==0 && (double)(clock()-t0)/CLOCKS_PER_SEC>secs) break;
      double T=T0*pow(T1/T0,(double)it/iters); int mv=rnd()%10,i=rnd()%L,j=rnd()%L,from;
      memcpy(tw,w,sizeof(int)*L);
      if(mv<4){int c=rnd()%(n-1); if(c>=w[i])c++; tw[i]=c; from=i;}
      else if(mv<8){int c=(rnd()&1)?w[i]:(int)(rnd()%n),k=0,tmp[MAXL]; for(int q=0;q<L;q++) if(q!=i) tmp[k++]=w[q]; k=0; for(int q=0;q<L;q++){ if(q==j) tw[q]=c; else tw[q]=tmp[k++]; } from=i<j?i:j;}
      else { if(mv==8) j=(i+1<L)?i+1:i-1; int t=tw[i]; tw[i]=tw[j]; tw[j]=t; if(tw[i]==w[i]) continue; from=i<j?i:j; }
      long long U2=run(tw,L,from);
      if(U2<=U || urand()<exp((double)(U-U2)/T)){ memcpy(w,tw,sizeof(int)*L); accept(L,from); U=U2; if(U<bU){bU=U; memcpy(bw,w,sizeof(int)*L);} if(U==0) break; }
    }
    if(U!=0){ memcpy(w,bw,sizeof(int)*L); for(int k=0;k<pert;k++) w[rnd()%L]=rnd()%n; U=full_eval(w,L); }
    el=(double)(clock()-t0)/CLOCKS_PER_SEC;
    printf("round %ld L=%d bestU=%lld t=%.1fs evals=%lld (%.0f/s)\n",round,L,bU,el,evals,evals/el); fflush(stdout);
  }
  printf("END L=%d bestU=%lld evals=%lld best-word=",L,bU,evals); prw(bw,L); printf("\n"); return 0;
}
