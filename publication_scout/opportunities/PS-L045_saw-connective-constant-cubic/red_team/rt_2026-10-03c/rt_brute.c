// Definition-level brute force: count n-step walks on Z^d from origin with w_i != w_j for 0<j-i<=K.
// First step fixed to +e1 and result multiplied by 2d (lattice symmetry). usage: rt_brute d K nmax
#include <stdio.h>
#include <stdlib.h>
int D,K,NMAX; int W[64][3]; unsigned long long cnt[64];
static const int dv[6][3]={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
void rec(int n){ cnt[n]++; if(n==NMAX) return;
  for(int d=0;d<2*D;d++){ int x=W[n][0]+dv[d][0],y=W[n][1]+dv[d][1],z=W[n][2]+dv[d][2]; int ok=1;
    for(int i=n; i>=0 && (n+1-i)<=K; i--) if(W[i][0]==x&&W[i][1]==y&&W[i][2]==z){ok=0;break;}
    if(!ok) continue; W[n+1][0]=x;W[n+1][1]=y;W[n+1][2]=z; rec(n+1);} }
int main(int c,char**v){D=atoi(v[1]);K=atoi(v[2]);NMAX=atoi(v[3]);W[0][0]=W[0][1]=W[0][2]=0;W[1][0]=1;W[1][1]=W[1][2]=0;
  rec(1); printf("f(0)=1\n"); for(int n=1;n<=NMAX;n++) printf("f(%d)=%llu\n",n,cnt[n]*2*D); }
