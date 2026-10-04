/* RT01 independent enumerator (red team, written without reading the discovery enumerator's internals beyond
   its I/O format).  Redelmeier-type enumeration of fixed polyominoes, but ROOTED DIFFERENTLY: root = topmost
   cell of the LEFTMOST column (discovery code roots at leftmost cell of the BOTTOM row).  Occupancy is stored
   as per-column 64-bit words (bit = row), windows are extracted by shifts.
   For every polyomino P with |P| = n <= NMAX and every cell c of P, the 4x3 window (dx=-1..2, dy=-1..1) is
   encoded as idx = sum_{dx,dy} bit * 2^((dx+1)*3 + (dy+1))   [column-major; different from discovery].
   Output: "A n count" and "W n idx count".  Parallel split: args NMAX NPROC ID.                         */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#define MAXN 24
static int NMAX, NPROC, ID, SPLIT=6;
static uint64_t colw[3*MAXN+8];          /* column x -> bits of rows */
static uint8_t blocked[3*MAXN+8][64];    /* cell already in untried-set history or forbidden */
static int cx[MAXN+2], cy[MAXN+2];
static uint64_t Acnt[MAXN+2]; static uint64_t (*Wh)[4096];
static uint64_t splitctr=0;
static inline void record(int n){
  Acnt[n]++;
  for(int k=0;k<n;k++){
    int x=cx[k], y=cy[k]; unsigned idx=0;
    for(int dx=-1;dx<=2;dx++){ unsigned b=(unsigned)((colw[x+dx]>>(y-1))&7u); idx|=b<<((dx+1)*3); }
    Wh[n][idx]++;
  }
}
typedef struct {int x,y;} P2;
static void rec(P2 *unt, int nu, int n){
  /* n = current size; unt = untried list */
  P2 nl[4*MAXN+8];
  for(int i=0;i<nu;i++){
    int x=unt[i].x, y=unt[i].y;
    int depth=n+1;
    if(depth==SPLIT){ uint64_t c=splitctr++; if((int)(c%NPROC)!=ID) continue; }
    colw[x]|=1ull<<y; cx[n]=x; cy[n]=y;
    if(depth>=SPLIT || ID==0) record(depth);
    if(depth<NMAX){
      int k=0; for(int j=i+1;j<nu;j++) nl[k++]=unt[j];
      int ax[4],ay[4],na=0;
      const int ddx[4]={1,-1,0,0}, ddy[4]={0,0,1,-1};
      for(int d=0;d<4;d++){int ex=x+ddx[d], ey=y+ddy[d];
        if(!blocked[ex][ey]){blocked[ex][ey]=1; nl[k].x=ex; nl[k].y=ey; k++; ax[na]=ex; ay[na]=ey; na++;}}
      rec(nl,k,depth);
      for(int a=0;a<na;a++) blocked[ax[a]][ay[a]]=0;
    }
    colw[x]&=~(1ull<<y);
  }
}
int main(int argc,char**argv){
  NMAX=atoi(argv[1]); NPROC=argc>2?atoi(argv[2]):1; ID=argc>3?atoi(argv[3]):0;
  if(NMAX>MAXN) return 1;
  Wh=calloc(NMAX+2,sizeof(*Wh));
  int x0=2, y0=MAXN+4;           /* columns x0..x0+NMAX-1 ; rows y0-NMAX+1 .. y0+NMAX-1 within 1..62 */
  for(int x=0;x<3*MAXN+8;x++) for(int y=0;y<64;y++){
    int forb = (x<x0) || (x==x0 && y>y0) || y<2 || y>61 || x>=3*MAXN+6;
    blocked[x][y]=forb; }
  blocked[x0][y0]=1;
  P2 r={x0,y0}; rec(&r,1,0);
  for(int n=1;n<=NMAX;n++) printf("A %d %llu\n",n,(unsigned long long)Acnt[n]);
  for(int n=1;n<=NMAX;n++) for(int m=0;m<4096;m++) if(Wh[n][m]) printf("W %d %d %llu\n",n,m,(unsigned long long)Wh[n][m]);
  return 0;
}
