// Red-team RCPSP schedule checker (C++, event-sweep algorithm; independent of verification/check_schedule.py).
// Usage: chk instance.rcp startsfile claimed_makespan   (startsfile: whitespace-separated S_1..S_n)
// Exit 0 = PASS. Resource check by sorted event sweep (+r at S_j, -r at S_j+d_j), not per-time-unit.
#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
  if(argc<4){fprintf(stderr,"usage\n");return 2;}
  ifstream f(argv[1]); long n,K; f>>n>>K; vector<long> cap(K); for(auto&c:cap)f>>c;
  vector<long> d(n); vector<vector<long>> r(n,vector<long>(K)); vector<vector<long>> s(n);
  for(long j=0;j<n;j++){f>>d[j]; for(long k=0;k<K;k++)f>>r[j][k]; long m;f>>m; s[j].resize(m); for(auto&x:s[j]){f>>x; if(x<1||x>n){puts("FAIL bad succ id");return 1;}}}
  if(!f){puts("FAIL instance parse");return 1;}
  string extra; if(f>>extra){puts("FAIL trailing tokens in instance");return 1;}
  ifstream g(argv[2]); vector<long> S; long x; while(g>>x)S.push_back(x);
  if((long)S.size()!=n){printf("FAIL %zu starts for %ld activities\n",S.size(),n);return 1;}
  for(long j=0;j<n;j++) if(S[j]<0){puts("FAIL negative start");return 1;}
  long arcs=0; for(long i=0;i<n;i++) for(long j:s[i]){arcs++; if(S[i]+d[i]>S[j-1]){printf("FAIL prec %ld->%ld\n",i+1,j);return 1;}}
  long ms=0; for(long j=0;j<n;j++) ms=max(ms,S[j]+d[j]);
  long events=0;
  for(long k=0;k<K;k++){ vector<pair<long,long>> ev; for(long j=0;j<n;j++) if(d[j]>0&&r[j][k]>0){ev.push_back({S[j],r[j][k]});ev.push_back({S[j]+d[j],-r[j][k]});}
    sort(ev.begin(),ev.end()); // at equal time, negative (release) sorts first
    long u=0; for(auto&e:ev){u+=e.second; events++; if(u>cap[k]){printf("FAIL resource %ld overloaded at t=%ld (%ld>%ld)\n",k+1,e.first,u,cap[k]);return 1;}}}
  long claimed=atol(argv[3]);
  if(claimed!=ms){printf("FAIL claimed makespan %ld != %ld\n",claimed,ms);return 1;}
  printf("PASS n=%ld arcs=%ld events=%ld makespan=%ld\n",n,arcs,events,ms); return 0;}
