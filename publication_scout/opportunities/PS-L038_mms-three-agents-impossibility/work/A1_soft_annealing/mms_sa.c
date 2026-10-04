/* Simulated annealing search for 3-agent MMS negative examples (goods or chores).
   Discovery tool only; candidates are re-verified by verification/mms_exact.py.
   Objective (goods): soft-max over all 3^m allocations of min_i v_i(A_i)/MMS_i (minimise);
   (chores): soft-min over allocations of max_i c_i(A_i)/MMS_i (maximise; we minimise its negative).
   Exact best ratio tracked as integer fraction alongside.
   usage: mms_sa goods|chores m seed seconds K init(file|-) maxval  */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#define N 3
static int m, chores;
static int V[N][16];
static long long M[N];
static double K;
static double soft; static long long bnum, bden; /* exact best ratio bnum/bden */
static int s[N];

static long long mmsbest; static int ms[N];
static void mmsrec(int a,int j){
  if(j==m){ int w=ms[0]; for(int b=1;b<N;b++){ if(!chores){ if(ms[b]<w) w=ms[b]; } else { if(ms[b]>w) w=ms[b]; } }
    if(!chores){ if(w>mmsbest) mmsbest=w; } else { if(w<mmsbest) mmsbest=w; } return; }
  for(int b=0;b<N;b++){ ms[b]+=V[a][j]; mmsrec(a,j+1); ms[b]-=V[a][j]; if(j==0) break; }
}
static void allocrec(int j){
  if(j==m){
    /* goods: worst agent = min s_i/M_i ; chores: worst = max */
    int w=0; for(int i=1;i<N;i++){ long long l=(long long)s[i]*M[w], r=(long long)s[w]*M[i];
      if(!chores ? (l<r) : (l>r)) w=i; }
    double r=(double)s[w]/(double)M[w];
    soft += chores ? exp(-K*(r-1.0)) : exp(K*(r-1.0));
    long long l=(long long)s[w]*bden, rr=bnum*M[w];
    if(!chores ? (l>rr) : (l<rr)){ bnum=s[w]; bden=M[w]; }
    return; }
  for(int a=0;a<N;a++){ s[a]+=V[a][j]; allocrec(j+1); s[a]-=V[a][j]; }
}
static double evaluate(void){
  for(int a=0;a<N;a++){ memset(ms,0,sizeof ms); mmsbest = chores ? (1LL<<60) : -1; mmsrec(a,0); M[a]=mmsbest; if(M[a]<=0) return 1e9; }
  soft=0; memset(s,0,sizeof s);
  if(!chores){ bnum=-1; bden=1; } else { bnum=1LL<<40; bden=1; }
  allocrec(0);
  double f = log(soft)/K; /* goods: ~ max ratio-1 ; chores: ~ -(min ratio -1) */
  return f; /* minimise in both cases */
}
static unsigned long long rs;
static unsigned long long rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static double ur(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
int main(int argc,char**argv){
  chores = !strcmp(argv[1],"chores"); m=atoi(argv[2]); rs=0x9E3779B97F4A7C15ULL ^ (unsigned long long)atoll(argv[3])*2654435761ULL; if(!rs) rs=1;
  double secs=atof(argv[4]); K=atof(argv[5]); int maxval=atoi(argv[7]);
  for(int i=0;i<20;i++) rnd();
  if(strcmp(argv[6],"-")){ FILE*f=fopen(argv[6],"r"); for(int a=0;a<N;a++) for(int j=0;j<m;j++) if(fscanf(f,"%d",&V[a][j])!=1){fprintf(stderr,"bad init\n");return 1;} fclose(f); }
  else { for(int j=0;j<m;j++){ int base=1+rnd()%maxval; for(int a=0;a<N;a++){ int x=base+(int)(rnd()%5)-2; V[a][j]=x<0?0:x; } } }
  double f=evaluate(); double T0=0.02, T1=0.0002;
  long long gbn=bnum, gbd=bden; int GV[N][16]; memcpy(GV,V,sizeof V); double gf=f;
  clock_t st=clock(); long it=0;
  while(1){
    double el=(double)(clock()-st)/CLOCKS_PER_SEC; if(el>secs) break;
    double T=T0*pow(T1/T0, el/secs);
    int OV[N][16]; memcpy(OV,V,sizeof V);
    int mv=rnd()%4, j=rnd()%m, d=(rnd()%2?1:-1)*(1+rnd()%2);
    if(mv==0){ for(int a=0;a<N;a++){ V[a][j]+=d; if(V[a][j]<0) V[a][j]=0; if(V[a][j]>maxval) V[a][j]=maxval; } }
    else if(mv==3){ int k=rnd()%m; int a=rnd()%N; V[a][j]+=d; V[a][k]-=d; if(V[a][j]<0||V[a][k]<0){memcpy(V,OV,sizeof V); continue;} }
    else { int a=rnd()%N; V[a][j]+=d; if(V[a][j]<0) V[a][j]=0; if(V[a][j]>maxval) V[a][j]=maxval; }
    long long pbn=bnum,pbd=bden;
    double nf=evaluate(); it++;
    if(nf<=f || ur()<exp((f-nf)/T)){ f=nf;
      /* track exact best: goods smaller ratio better; chores larger ratio better */
      int better = !chores ? (bnum*gbd < gbn*bden) : (bnum*gbd > gbn*bden);
      if(better){ gbn=bnum; gbd=bden; memcpy(GV,V,sizeof V); gf=f;
        fprintf(stderr,"it %ld t %.0f best %lld/%lld = %.6f\n",it,el,gbn,gbd,(double)gbn/gbd); }
    } else { memcpy(V,OV,sizeof V); bnum=pbn; bden=pbd; }
  }
  printf("RESULT %s m=%d seed=%s evals=%ld best=%lld/%lld=%.7f\n",argv[1],m,argv[3],it,gbn,gbd,(double)gbn/gbd);
  for(int a=0;a<N;a++){ for(int j=0;j<m;j++) printf("%d ",GV[a][j]); printf("\n"); }
  return 0;
}
