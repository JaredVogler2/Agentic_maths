/* Red-team independent enumeration for PS-L005 (no code shared with work/).
 * Mode "red": instances = multisets of "big" jobs (2*d > B, automatically pairwise unmergeable) plus at most one
 *   "small" job (2*d <= B) with d_small + d_big > B for every big job; all machine loads = B.
 *   Dedup up to machine permutation by keeping the arrangement that is the lexicographic MAX of the
 *   descending-sorted base-(B+1) column codes (different canonical key from work/A2).
 * Mode "raw": NO reductions, no symmetry breaking: every multiset of nonzero job vectors (d<=B) with all loads <= B and
 *   beta* = B.
 * C*: smallest T >= beta* for which a time-indexed DFS (unit time steps, idle allowed, non-preemptive) finds a
 *   schedule; every schedule found is checked by an independent checker; infeasibility at T-1 is the DFS exhausting.
 * Mode "redub": same instances as "red", but only certifies C* <= floor(4B/3) (hist then records floor(4B/3) or the
 *   exact larger C* if that bound fails). Usage: rt_enum m B red|raw|redub ; rt_enum inst < instance
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifndef MAXM
#define MAXM 5
#endif
#define MAXN 40
#define MAXV 4000
int m,B; int nv; int V[MAXV][MAXM]; int VS[MAXV]; long code[MAXV];
int nJ; int P[MAXM][MAXN];
/* schedule search state */
int T; int rem[MAXM][MAXN]; int mbusy[MAXM]; int jbusy[MAXN]; int st[MAXM][MAXN];
long nodes_dfs=0;
static int bounds_ok(int t){
  for(int i=0;i<m;i++){int w=(mbusy[i]>t?mbusy[i]-t:0);for(int j=0;j<nJ;j++)w+=rem[i][j]; if(w>T-t)return 0;}
  for(int j=0;j<nJ;j++){int w=(jbusy[j]>t?jbusy[j]-t:0);for(int i=0;i<m;i++)w+=rem[i][j]; if(w>T-t)return 0;}
  return 1;
}
static int alldone(void){for(int i=0;i<m;i++)for(int j=0;j<nJ;j++)if(rem[i][j])return 0;return 1;}
static int step(int t,int i);
static int at_time(int t){
  nodes_dfs++;
  if(alldone()){for(int i=0;i<m;i++)if(mbusy[i]>T)return 0;return 1;}
  if(t>=T)return 0;
  if(!bounds_ok(t))return 0;
  return step(t,0);
}
static int step(int t,int i){
  if(i==m) return at_time(t+1);
  if(mbusy[i]>t) return step(t,i+1);
  for(int j=0;j<nJ;j++){
    if(rem[i][j]>0 && jbusy[j]<=t){
      int p=rem[i][j]; int ob=mbusy[i], oj=jbusy[j];
      rem[i][j]=0; mbusy[i]=t+p; jbusy[j]=t+p; st[i][j]=t;
      if(t+p<=T && step(t,i+1)) return 1;
      rem[i][j]=p; mbusy[i]=ob; jbusy[j]=oj; st[i][j]=-1;
    }
  }
  return step(t,i+1); /* idle */
}
static int feasible(int TT){
  T=TT; for(int i=0;i<m;i++){mbusy[i]=0;for(int j=0;j<nJ;j++){rem[i][j]=P[i][j];st[i][j]=P[i][j]?-1:0;}}
  for(int j=0;j<nJ;j++)jbusy[j]=0;
  return at_time(0);
}
/* independent checker of st[][] against P[][] and makespan TT */
static int check(int TT){
  for(int i=0;i<m;i++)for(int j=0;j<nJ;j++){ if(P[i][j]==0)continue; if(st[i][j]<0||st[i][j]+P[i][j]>TT)return 0;}
  for(int i=0;i<m;i++)for(int a=0;a<nJ;a++)for(int b=a+1;b<nJ;b++){ if(!P[i][a]||!P[i][b])continue;
     int sa=st[i][a],ea=sa+P[i][a],sb=st[i][b],eb=sb+P[i][b]; if(sa<eb&&sb<ea)return 0;}
  for(int j=0;j<nJ;j++)for(int a=0;a<m;a++)for(int b=a+1;b<m;b++){ if(!P[a][j]||!P[b][j])continue;
     int sa=st[a][j],ea=sa+P[a][j],sb=st[b][j],eb=sb+P[b][j]; if(sa<eb&&sb<ea)return 0;}
  return 1;
}
static int beta(void){int b=0;for(int i=0;i<m;i++){int s=0;for(int j=0;j<nJ;j++)s+=P[i][j];if(s>b)b=s;}
  for(int j=0;j<nJ;j++){int s=0;for(int i=0;i<m;i++)s+=P[i][j];if(s>b)b=s;}return b;}
int mode_ub=0;
long hist[200]; long ninst=0, nbad=0; int bestC=-1; int bestP[MAXM][MAXN]; int bestn;
int perms[200][MAXM]; int np=0;
static void genperm(int k,int *a,int *used){ if(k==m){memcpy(perms[np++],a,sizeof(int)*m);return;}
  for(int x=0;x<m;x++)if(!used[x]){used[x]=1;a[k]=x;genperm(k+1,a,used);used[x]=0;}}
static int cmpdesc(const void*a,const void*b){long x=*(long*)a,y=*(long*)b;return x<y?1:(x>y?-1:0);}
int chosen[MAXN]; int nch;
static long enc(int *v,int *p){long c=0;for(int i=0;i<m;i++)c=c*(B+1)+v[p[i]];return c;}
static int is_canonical(void){
  long id[MAXN],al[MAXN];
  for(int k=0;k<nch;k++)id[k]=enc(V[chosen[k]],perms[0]);
  qsort(id,nch,sizeof(long),cmpdesc);
  for(int q=1;q<np;q++){ for(int k=0;k<nch;k++)al[k]=enc(V[chosen[k]],perms[q]); qsort(al,nch,sizeof(long),cmpdesc);
    for(int k=0;k<nch;k++){ if(al[k]>id[k])return 0; if(al[k]<id[k])break; } }
  return 1;
}
static void evaluate(void){
  nJ=nch; for(int i=0;i<m;i++)for(int k=0;k<nch;k++)P[i][k]=V[chosen[k]][i];
  int b=beta(); int C=b;
  if(mode_ub){ /* upper-bound-only mode: certify C* <= floor(4b/3) by a checked schedule; else fall back to exact */
    C=(4*b)/3; if(!feasible(C)){ C++; while(!feasible(C))C++; } }
  else while(!feasible(C))C++;
  if(!check(C)){nbad++;}
  ninst++; hist[C]++;
  if(C*1L*B > bestC*1L*b || bestC<0){ /* track by ratio only in raw mode b may differ; here b==B */ }
  if(C>bestC){bestC=C;bestn=nJ;memcpy(bestP,P,sizeof(P));}
}
int load[MAXM]; int mode_raw=0;
static void rec_raw(int start){
  if(nch>0){ int full=0; for(int i=0;i<m;i++)if(load[i]==B)full=1; for(int k=0;k<nch;k++)if(VS[chosen[k]]==B)full=1;
    if(full) evaluate(); }
  for(int x=start;x<nv;x++){ int ok=1; for(int i=0;i<m;i++)if(load[i]+V[x][i]>B){ok=0;break;} if(!ok)continue;
    chosen[nch++]=x; for(int i=0;i<m;i++)load[i]+=V[x][i]; rec_raw(x);
    for(int i=0;i<m;i++)load[i]-=V[x][i]; nch--; }
}
static int allfull(void){for(int i=0;i<m;i++)if(load[i]!=B)return 0;return 1;}
static void rec_big(int start,int minbig){
  /* option: stop adding bigs, add 0 or 1 small job */
  if(nch>0 && allfull()){ if(is_canonical()) evaluate(); }
  else {
    for(int x=0;x<nv;x++){ if(2*VS[x]>B)continue; if(nch>0 && VS[x]+minbig<=B)continue;
      int ok=1; for(int i=0;i<m;i++)if(load[i]+V[x][i]!=B){ok=0;break;} if(!ok)continue;
      chosen[nch++]=x; if(is_canonical())evaluate(); nch--; }
  }
  for(int x=start;x<nv;x++){ if(2*VS[x]<=B)continue; int ok=1; for(int i=0;i<m;i++)if(load[i]+V[x][i]>B){ok=0;break;} if(!ok)continue;
    chosen[nch++]=x; for(int i=0;i<m;i++)load[i]+=V[x][i]; rec_big(x, VS[x]<minbig?VS[x]:minbig);
    for(int i=0;i<m;i++)load[i]-=V[x][i]; nch--; }
}
static int inst_mode(void){
  /* stdin: m n then m rows of n entries. Prints beta, C*, feasibility at C*-1, and mutation-control results. */
  if(scanf("%d %d",&m,&nJ)!=2)return 1;
  for(int i=0;i<m;i++)for(int j=0;j<nJ;j++)if(scanf("%d",&P[i][j])!=1)return 1;
  int b=beta(); int C=b; while(!feasible(C))C++;
  int ok=check(C); int saved[MAXM][MAXN]; memcpy(saved,st,sizeof(st));
  int fm1 = C>0 ? feasible(C-1) : 0;
  memcpy(st,saved,sizeof(st));
  int nmut=0,rej=0;
  for(int i=0;i<m;i++)for(int a=0;a<nJ;a++)for(int c=0;c<nJ;c++){ if(a==c||!P[i][a]||!P[i][c])continue;
     memcpy(st,saved,sizeof(st)); st[i][a]=st[i][c]; nmut++; rej+=!check(C);} /* machine overlap */
  for(int j=0;j<nJ;j++)for(int a=0;a<m;a++)for(int c=0;c<m;c++){ if(a==c||!P[a][j]||!P[c][j])continue;
     memcpy(st,saved,sizeof(st)); st[a][j]=st[c][j]; nmut++; rej+=!check(C);} /* job overlap */
  for(int i=0;i<m;i++)for(int j=0;j<nJ;j++){ if(!P[i][j])continue;
     memcpy(st,saved,sizeof(st)); st[i][j]=C-P[i][j]+1; nmut++; rej+=!check(C);   /* exceeds makespan */
     memcpy(st,saved,sizeof(st)); st[i][j]=-1; nmut++; rej+=!check(C);}           /* unscheduled/negative */
  memcpy(st,saved,sizeof(st)); int okC1 = check(C-1);
  printf("{\"beta\":%d,\"C\":%d,\"schedule_ok\":%d,\"feasible_at_C_minus_1\":%d,\"schedule_valid_for_C_minus_1\":%d,\"mutants\":%d,\"mutants_rejected\":%d}\n",b,C,ok,fm1,okC1,nmut,rej);
  return 0;
}
int main(int argc,char**argv){
  if(argc>1&&strcmp(argv[1],"inst")==0) return inst_mode();
  m=atoi(argv[1]);B=atoi(argv[2]);mode_raw=(strcmp(argv[3],"raw")==0); mode_ub=(strcmp(argv[3],"redub")==0);
  int v[MAXM]; nv=0; long tot=1; for(int i=0;i<m;i++)tot*=(B+1);
  for(long c=0;c<tot;c++){long x=c;int s=0;for(int i=m-1;i>=0;i--){v[i]=x%(B+1);x/=(B+1);s+=v[i];}
    if(s>0&&s<=B){memcpy(V[nv],v,sizeof(int)*m);VS[nv]=s;nv++;}}
  int a[MAXM],used[MAXM]={0}; genperm(0,a,used);
  if(mode_raw) rec_raw(0); else rec_big(0,1<<20);
  printf("{\"m\":%d,\"B\":%d,\"mode\":\"%s\",\"instances\":%ld,\"schedule_check_failures\":%ld,\"maxC\":%d,\"hist\":{",m,B,argv[3],ninst,nbad,bestC);
  int first=1; for(int c=0;c<200;c++)if(hist[c]){printf("%s\"%d\":%ld",first?"":",",c,hist[c]);first=0;}
  printf("},\"dfs_nodes\":%ld,\"argmaxP\":[",nodes_dfs);
  for(int i=0;i<m;i++){printf("%s[",i?",":"");for(int j=0;j<bestn;j++)printf("%s%d",j?",":"",bestP[i][j]);printf("]");}
  printf("]}\n"); return 0;
}
