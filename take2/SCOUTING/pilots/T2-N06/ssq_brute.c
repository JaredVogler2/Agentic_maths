/* ssq_brute.c -- INDEPENDENT second check: enumerate all n! permutations explicitly (lexicographic next_permutation)
   and test each by a greedy left-to-right subsequence scan of the word. No subset DP, no shared code with ssq_check.c.
   Usage: ssq_brute n word   -> prints number of permutations NOT contained and the first missing one (if any). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc,char**argv){
  int n=atoi(argv[1]); const char*s=argv[2]; int L=0; int w[1000];
  for(const char*p=s;*p;p++){ char c=*p; if(c>='1'&&c<='9') w[L++]=c-'0'; else if(c>='a'&&c<='z') w[L++]=c-'a'+10; }
  int perm[20]; for(int i=0;i<n;i++) perm[i]=i+1;
  long long missing=0, total=0; int shown=0;
  while(1){
    total++;
    int j=0; for(int i=0;i<L && j<n;i++) if(w[i]==perm[j]) j++;
    if(j<n){ missing++; if(!shown){ shown=1; printf("first missing:"); for(int k=0;k<n;k++) printf(" %d",perm[k]); printf("\n"); } }
    int i=n-2; while(i>=0 && perm[i]>perm[i+1]) i--; if(i<0) break;
    int k=n-1; while(perm[k]<perm[i]) k--; int t=perm[i]; perm[i]=perm[k]; perm[k]=t;
    for(int a=i+1,b=n-1;a<b;a++,b--){ t=perm[a]; perm[a]=perm[b]; perm[b]=t; }
  }
  printf("n=%d L=%d permutations=%lld missing=%lld -> %s\n",n,L,total,missing,missing?"NOT universal":"UNIVERSAL");
  return 0;
}
