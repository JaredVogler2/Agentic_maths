/* PS-L041 red team wave 2: no-pruning brute force over all n! matchings via Heap's algorithm; full O(n^2) test each. */
#include <stdio.h>
#include <stdlib.h>
#define MX 16
int n, ar[MX][MX], br[MX][MX], P[MX], W[MX];
static int stable(void){ for(int m=0;m<n;m++) W[P[m]]=m;
  for(int m=0;m<n;m++){ int rm=ar[m][P[m]]; for(int w=0;w<n;w++) if(ar[m][w]<rm && br[w][m]<br[w][W[w]]) return 0; } return 1; }
int main(int c,char**v){ FILE*f=fopen(v[1],"r"); char line[4096]; int rows=0,got=0;
  while(fgets(line,sizeof line,f)){ if(line[0]=='#')continue; int t[MX*2],k=0; char*p=line,*e; long x;
    while((x=strtol(p,&e,10)),e!=p){t[k++]=x;p=e;} if(!k)continue;
    if(!got){n=t[0];got=1;continue;} int r=rows++; for(int q=0;q<n;q++){ if(r<n) ar[r][t[q]-1]=q; else br[r-n][t[q]-1]=q; } }
  int C[MX]={0}; long long cnt=0, tested=0; for(int i=0;i<n;i++)P[i]=i;
  tested++; cnt+=stable(); int i=0;
  while(i<n){ if(C[i]<i){ int j=(i%2==0)?0:C[i]; int tmp=P[j];P[j]=P[i];P[i]=tmp; tested++; cnt+=stable(); C[i]++; i=0; } else { C[i]=0; i++; } }
  printf("%lld stable of %lld matchings tested\n",cnt,tested); return 0; }
