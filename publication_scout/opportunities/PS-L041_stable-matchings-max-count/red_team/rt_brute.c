/* Red-team brute-force counter: enumerate all n! perfect matchings (lexicographic
   next_permutation), test every (m,w) pair for blocking. Input: same list format
   (n, n men lists, n women lists, 1-indexed best first; '#' comments). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int n, mr[16][16], wr[16][16];
static int next_perm(int *a,int k){int i=k-2;while(i>=0&&a[i]>=a[i+1])i--;if(i<0)return 0;int j=k-1;while(a[j]<=a[i])j--;int t=a[i];a[i]=a[j];a[j]=t;for(int l=i+1,r=k-1;l<r;l++,r--){t=a[l];a[l]=a[r];a[r]=t;}return 1;}
int main(int argc,char**argv){FILE*f=fopen(argv[1],"r");char line[4096];int vals[1000],nv=0;
 while(fgets(line,sizeof line,f)){char*h=strchr(line,'#');if(h)*h=0;char*p=line;int v,c;while(sscanf(p,"%d%n",&v,&c)==1){vals[nv++]=v;p+=c;}}
 n=vals[0]; if(nv!=1+2*n*n){fprintf(stderr,"bad count %d\n",nv);return 1;}
 for(int m=0;m<n;m++)for(int k=0;k<n;k++)mr[m][vals[1+m*n+k]-1]=k;
 for(int w=0;w<n;w++)for(int k=0;k<n;k++)wr[w][vals[1+n*n+w*n+k]-1]=k;
 int a[16],inv[16];for(int i=0;i<n;i++)a[i]=i;long long tot=0,st=0;
 do{tot++;for(int m=0;m<n;m++)inv[a[m]]=m;int ok=1;
   for(int m=0;m<n&&ok;m++)for(int w=0;w<n;w++){if(mr[m][w]<mr[m][a[m]]&&wr[w][m]<wr[w][inv[w]]){ok=0;break;}}
   st+=ok;}while(next_perm(a,n));
 printf("%s n=%d matchings_checked=%lld stable=%lld\n",argv[1],n,tot,st);return 0;}
