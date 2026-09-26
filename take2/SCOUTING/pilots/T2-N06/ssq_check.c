/* ssq_check.c -- exact test "word w over [n] contains every permutation of [n] as a subsequence".
   Method 1 (subset DP): g(empty)=0, g(S)=max_{x in S} (next(g(S\x),x)+1), next(p,x)=first index q>=p with w[q]=x.
   w is universal iff g([n]) <= L.  Also counts uncovered permutations exactly with a (subset, end-position) DP.
   Usage: ssq_check n word    (word: letters 1..9 then a,b,c,... for 10,11,12; or comma-separated integers)
   Output: n L universal(0/1) g_full uncovered_count  */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 16
#define MAXL 400
static int n, L, w[MAXL], nxt[MAXL+1][MAXN];
static int parse(const char *s){ /* returns length */
  int len=0;
  if(strchr(s,',')){ const char*p=s; while(*p){ w[len++]=atoi(p)-1; while(*p && *p!=',') p++; if(*p==',') p++; } }
  else for(const char*p=s;*p;p++){ char c=*p; if(c>='1'&&c<='9') w[len++]=c-'1'; else if(c>='a'&&c<='z') w[len++]=c-'a'+9; else if(c>='A'&&c<='Z') w[len++]=c-'A'+9; }
  return len;
}
int main(int argc,char**argv){
  if(argc<3){fprintf(stderr,"usage\n");return 1;}
  n=atoi(argv[1]); L=parse(argv[2]);
  for(int i=0;i<L;i++) if(w[i]<0||w[i]>=n){printf("bad letter at %d\n",i);return 1;}
  for(int x=0;x<n;x++) nxt[L][x]=L;
  for(int p=L-1;p>=0;p--){ for(int x=0;x<n;x++) nxt[p][x]=nxt[p+1][x]; nxt[p][w[p]]=p; }
  int N=1<<n; int *g=malloc(sizeof(int)*N); g[0]=0;
  for(int S=1;S<N;S++){ int best=0; for(int x=0;x<n;x++) if(S>>x&1){ int pv=g[S^(1<<x)]; int q=(pv>=L)?L+1:(nxt[pv][x]>=L?L+1:nxt[pv][x]+1); if(q>best)best=q; } g[S]=best; }
  int gf=g[N-1];
  /* exact count of contained permutations: cnt[S][p], p in 0..L, p=L+1 means failed */
  long long *cnt=calloc((size_t)N*(L+2),sizeof(long long));
  cnt[0]=1;
  for(int S=0;S<N;S++){ long long *c=cnt+(size_t)S*(L+2);
    for(int p=0;p<=L+1;p++) if(c[p]) for(int x=0;x<n;x++) if(!(S>>x&1)){
      int q=(p>=L)?L+1:(nxt[p][x]>=L?L+1:nxt[p][x]+1);
      cnt[(size_t)(S|1<<x)*(L+2)+q]+=c[p]; } }
  long long contained=0,total=0; for(int p=0;p<=L+1;p++){ total+=cnt[(size_t)(N-1)*(L+2)+p]; if(p<=L) contained+=cnt[(size_t)(N-1)*(L+2)+p]; }
  printf("n=%d L=%d universal=%d g_full=%d uncovered=%lld (total perms %lld)\n",n,L,gf<=L,gf,total-contained,total);
  return 0;
}
