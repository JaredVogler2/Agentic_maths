#include <stdio.h>
#include <stdlib.h>
int n; char cov[400]; char used[400]; int div3;long nodes;
int rec(int x){ while(x<=n && cov[x]) x++; if(x>n) return 1;
 for(int m=(x>2?x:2); m<=n-x; m++){ if(used[m]) continue; if(div3==1 && m%3) continue; if(div3==2 && m%3==0) continue;
  int ok=1; for(int y=x;y<=n;y+=m) if(cov[y]){ok=0;break;} if(!ok) continue;
  nodes++; used[m]=1; for(int y=x;y<=n;y+=m) cov[y]=1;
  int r=rec(x+1); for(int y=x;y<=n;y+=m) cov[y]=0; used[m]=0; if(r) return 1;}
 return 0;}
int main(int c,char**v){int lo=atoi(v[1]),hi=atoi(v[2]);div3=atoi(v[3]);
 for(n=lo;n<=hi;n++){nodes=0;int r=rec(1);printf("n=%d %s nodes=%ld\n",n,r?"EXISTS":"none",nodes);fflush(stdout);} }
