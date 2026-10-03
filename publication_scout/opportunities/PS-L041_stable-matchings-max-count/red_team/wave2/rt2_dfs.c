/* PS-L041 red team wave 2 (independent): exhaustive pruned DFS over all perfect matchings.
   Definition: matching stable iff no (m,w) unmatched to each other with both strictly preferring each other.
   Pruning is exact: a blocking pair among already-assigned people blocks every completion.
   Input: n, then n lines (side A pref lists, 1-indexed), then n lines (side B pref lists).
   Usage: rt2_dfs file [dump]   -> prints count; with dump prints each matching (A_i's partner, 1-indexed). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MX 32
int n, ar[MX][MX], br[MX][MX], M[MX], used[MX]; long long cnt=0; int dump=0;
static void rec(int i){
  if(i==n){ cnt++; if(dump){ for(int j=0;j<n;j++) printf("%d%c",M[j]+1,j==n-1?'\n':' ');} return; }
  for(int w=0;w<n;w++){ if(used[w]) continue; int ok=1;
    for(int j=0;j<i&&ok;j++){ int wj=M[j];
      if(ar[i][wj]<ar[i][w] && br[wj][i]<br[wj][j]) ok=0;      /* (i,wj) blocks */
      else if(ar[j][w]<ar[j][wj] && br[w][j]<br[w][i]) ok=0;   /* (j,w) blocks */
    }
    if(!ok) continue; used[w]=1; M[i]=w; rec(i+1); used[w]=0; }
}
int main(int c,char**v){ FILE*f=fopen(v[1],"r"); if(!f){perror("open");return 2;} dump=(c>2);
  char line[4096]; int got=0, rowsread=0; int tmp[MX];
  while(fgets(line,sizeof line,f)){ if(line[0]=='#') continue; char*p=line; int k=0; char*e; long x;
    while((x=strtol(p,&e,10)),e!=p){ tmp[k++]=(int)x; p=e; }
    if(k==0) continue;
    if(!got){ if(k!=1){fprintf(stderr,"bad header\n");return 2;} n=tmp[0]; got=1; continue; }
    if(k!=n){fprintf(stderr,"bad row len %d\n",k);return 2;}
    int seen[MX]={0}; for(int q=0;q<n;q++){ if(tmp[q]<1||tmp[q]>n||seen[tmp[q]-1]){fprintf(stderr,"not a permutation row %d\n",rowsread);return 2;} seen[tmp[q]-1]=1; }
    int r=rowsread++; if(r<n) for(int q=0;q<n;q++) ar[r][tmp[q]-1]=q; else if(r<2*n) for(int q=0;q<n;q++) br[r-n][tmp[q]-1]=q; else {fprintf(stderr,"extra rows\n");return 2;}
  }
  if(rowsread!=2*n){fprintf(stderr,"rows %d\n",rowsread);return 2;}
  rec(0); if(!dump) printf("%lld\n",cnt); else fprintf(stderr,"count %lld\n",cnt); return 0; }
