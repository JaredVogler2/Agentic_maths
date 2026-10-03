/* Independent IRDCS checker (C, integer arithmetic only). Definition (MPS manuscript p.1/abstract,
   WCNT 006:13): a set of congruence classes S(m,a) with distinct moduli m>1 such that every x in [1,n]
   lies in exactly one class and every class contains >=2 integers of [1,n].
   Input on stdin:  n  k  then k records. Record "C m a" = congruence; record "P r x1..xr" = explicit
   point list, which is accepted only if it is the WHOLE trace in [1,n] of a single class x1 mod d.
   Algorithm: per point, count hits by enumerating x = a', a'+m, ... over [1,n] directly from (m,a mod m);
   moduli distinctness via a seen[] array. Prints PASS/FAIL, reason, and min modulus. */
#include <stdio.h>
#include <stdlib.h>
int main(void){
  long n,k; if(scanf("%ld %ld",&n,&k)!=2){puts("FAIL parse");return 2;}
  long *hit=calloc(n+2,sizeof(long)); char *seen=calloc(4*n+10,1); long minm=-1; int ok=1;
  for(long i=0;i<k;i++){
    char t[4]; long m,a; scanf("%3s",t);
    if(t[0]=='C'){ scanf("%ld %ld",&m,&a); }
    else { long r; scanf("%ld",&r); long *x=malloc(sizeof(long)*(r>0?r:1));
      for(long j=0;j<r;j++) scanf("%ld",&x[j]);
      if(r<2){printf("FAIL class %ld has <2 listed points\n",i); ok=0; m=n+1; a=x[0];}
      else { m=x[1]-x[0]; a=x[0];
        for(long j=1;j<r;j++) if(x[j]-x[j-1]!=m){printf("FAIL class %ld not an AP\n",i);ok=0;}
        /* the listed points must equal the full trace of a mod m in [1,n] */
        long cnt=0; if(m>0) for(long y=((a-1)%m+m)%m+1; y<=n; y+=m) cnt++;
        if(m<=0||cnt!=r){printf("FAIL class %ld list is not the full trace (trace %ld, listed %ld)\n",i,cnt,r);ok=0;}
      } free(x); }
    if(m<2){printf("FAIL modulus %ld<2\n",m);ok=0;continue;}
    if(m<=4*n+9){ if(seen[m]){printf("FAIL repeated modulus %ld\n",m);ok=0;} seen[m]=1; }
    long c=0; for(long y=((a-1)%m+m)%m+1; y<=n; y+=m){hit[y]++;c++;}
    if(c<2){printf("FAIL class S(%ld,%ld) has %ld points in [1,%ld]\n",m,a,c,n);ok=0;}
    if(minm<0||m<minm)minm=m;
  }
  long un=0,mul=0; for(long y=1;y<=n;y++){ if(hit[y]==0)un++; if(hit[y]>1)mul++; }
  if(un||mul){printf("FAIL uncovered=%ld multiply-covered=%ld\n",un,mul);ok=0;}
  printf("%s n=%ld classes=%ld minmod=%ld\n",ok?"PASS":"FAIL",n,k,minm);
  return ok?0:1;
}
