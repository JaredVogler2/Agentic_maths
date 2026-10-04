/* Redelmeier enumeration of fixed polyominoes, n <= NMAX.
   For every polyomino P of size n and every cell c of P, records the 12-bit occupancy mask of the window
   dx in {-1,0,1,2} x dy in {-1,0,1} around c: bit = (dy+1)*4 + (dx+1).  hist[n][mask] += 1.
   Output: lines "n A(n)" then "H n mask count" for nonzero entries.                     */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static int NMAX, W, Hh;
static unsigned char *occ, *seen;
static uint64_t A[40]; static uint64_t (*hist)[4096];
static int cells[40];
static int nbr[4];
static void record(int n){
  A[n]++;
  for(int k=0;k<n;k++){ int c=cells[k]; int m=0;
    for(int dy=-1;dy<=1;dy++) for(int dx=-1;dx<=2;dx++)
      if(occ[c+dy*W+dx]) m|=1<<((dy+1)*4+(dx+1));
    hist[n][m]++; }
}
static void rec(int *unt, int nu, int n){
  int *nl = malloc(sizeof(int)*(nu+4*NMAX+8));
  for(int i=0;i<nu;i++){
    int c=unt[i]; occ[c]=1; cells[n]=c; record(n+1);
    if(n+1<NMAX){
      int k=0; for(int j=i+1;j<nu;j++) nl[k++]=unt[j];
      int added[4],na=0;
      for(int d=0;d<4;d++){int e=c+nbr[d]; if(!seen[e]){seen[e]=1; nl[k++]=e; added[na++]=e;}}
      rec(nl,k,n+1);
      for(int a=0;a<na;a++) seen[added[a]]=0;
    }
    occ[c]=0;
  }
  free(nl);
}
int main(int argc,char**argv){
  NMAX=atoi(argv[1]); W=2*NMAX+8; Hh=NMAX+6;
  occ=calloc(W*Hh,1); seen=calloc(W*Hh,1);
  hist=calloc(NMAX+2,sizeof(*hist));
  nbr[0]=1;nbr[1]=-1;nbr[2]=W;nbr[3]=-W;
  int oy=2, ox=NMAX+3; int origin=oy*W+ox;
  /* disallow: rows below oy, and row oy with x<ox; also borders */
  for(int y=0;y<Hh;y++) for(int x=0;x<W;x++){
    int p=y*W+x;
    if(y<oy || (y==oy && x<ox) || x<2 || x>=W-3 || y>=Hh-2) seen[p]=1; }
  seen[origin]=1; int unt[1]={origin};
  rec(unt,1,0);
  for(int n=1;n<=NMAX;n++) printf("%d %llu\n",n,(unsigned long long)A[n]);
  for(int n=1;n<=NMAX;n++) for(int m=0;m<4096;m++) if(hist[n][m]) printf("H %d %d %llu\n",n,m,(unsigned long long)hist[n][m]);
  return 0;
}
