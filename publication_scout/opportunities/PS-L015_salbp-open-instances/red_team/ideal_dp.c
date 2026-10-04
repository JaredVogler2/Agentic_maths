/* Red-team independent exact SALBP-1 solver for n <= 26 (written from the definition).
   Exact DP over bitmask task sets S (only precedence-closed S are ever reached):
   value(S) = lexicographic min (stations_opened, load_of_last_station).
   Transition: add task j with all predecessors in S; if load+t_j <= c put in current station,
   else open a new station (load t_j). (k,l) dominates (k',l') iff k<k' or (k==k' && l<=l').
   Optimum = value(all).k.  Also reconstructs an assignment (task -> station) and prints it.
   Usage: ideal_dp file.alb  -> prints "m=<opt> states=<reached> assign=<a1,...,an>" */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int n,c,t[32]; unsigned pred[32];
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); char line[256]; int sec=0;
  while(fgets(line,256,f)){
    if(line[0]=='<'){ if(!strncmp(line,"<number of tasks>",17))sec=1; else if(!strncmp(line,"<cycle time>",12))sec=2;
      else if(!strncmp(line,"<task times>",12))sec=3; else if(!strncmp(line,"<precedence relations>",22))sec=4; else sec=0; continue;}
    int a,b;
    if(sec==1&&sscanf(line,"%d",&a)==1)n=a;
    else if(sec==2&&sscanf(line,"%d",&a)==1)c=a;
    else if(sec==3&&sscanf(line,"%d %d",&a,&b)==2)t[a-1]=b;
    else if(sec==4&&sscanf(line,"%d,%d",&a,&b)==2)pred[b-1]|=1u<<(a-1);
  }
  fclose(f);
  if(n>26){printf("n too large\n");return 1;}
  size_t N=(size_t)1<<n; const unsigned INF=0xFFFFFFFFu;
  unsigned *val=malloc(N*sizeof(unsigned)); unsigned char *from=malloc(N);
  for(size_t i=0;i<N;i++)val[i]=INF;
  val[0]=(0u<<16)|0; /* k=0 stations, load 0: first task opens station 1 */
  long reached=0;
  /* masks in increasing numeric order: any superset-by-one has larger index, so DP order is valid */
  for(size_t S=0;S<N;S++){ if(val[S]==INF)continue; reached++;
    unsigned k=val[S]>>16,l=val[S]&0xFFFF;
    for(int j=0;j<n;j++){ if(S>>j&1)continue; if((pred[j]&S)!=pred[j])continue;
      unsigned nk,nl; if(k>0&&l+t[j]<=(unsigned)c){nk=k;nl=l+t[j];} else {nk=k+1;nl=t[j];}
      if(t[j]>c){printf("task exceeds cycle\n");return 1;}
      unsigned v=(nk<<16)|nl; size_t T=S|((size_t)1<<j);
      if(v<val[T]){val[T]=v;from[T]=j;} } }
  size_t full=N-1; unsigned m=val[full]>>16;
  /* reconstruct order backwards, then re-simulate forward to get station assignment */
  int ord[32]; size_t S=full; for(int i=n-1;i>=0;i--){int j=from[S];ord[i]=j;S&=~((size_t)1<<j);}
  int st[32]; unsigned k=0,l=0; for(int i=0;i<n;i++){int j=ord[i]; if(k>0&&l+t[j]<=(unsigned)c)l+=t[j]; else {k++;l=t[j];} st[j]=k;}
  printf("m=%u states=%ld assign=",m,reached); for(int j=0;j<n;j++)printf("%d%s",st[j],j<n-1?",":"\n");
  return 0;}
