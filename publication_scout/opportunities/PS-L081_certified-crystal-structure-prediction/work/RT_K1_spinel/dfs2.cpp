// RED TEAM exhaustive DFS over orbit->species assignments (exact stoichiometry Mg8 Al16 O32, closeness pruning),
// reading orbit-pair energies exported by k1_spinel.py. Exhaustive: no energy-based pruning.
#include <cstdio>
#include <vector>
#include <cmath>
#include <cstdlib>
using namespace std;
int n; vector<int> sz; vector<double> E; vector<unsigned char> FB; int NEED[3];
inline double e(int o1,int a,int o2,int b){return E[((o1*3+a)*n+o2)*3+b];}
inline bool f(int o1,int a,int o2,int b){return FB[((o1*3+a)*n+o2)*3+b];}
vector<int> remsz; long long leaves=0, nodes=0; double best=1e300, second=1e300; long long nbest=0;
vector<pair<int,int>> ch, bestch;
void dfs(int i,int c0,int c1,int c2,double en){
  nodes++;
  if((NEED[0]-c0)+(NEED[1]-c1)+(NEED[2]-c2) > remsz[i]) return;
  if(i==n){ if(c0==NEED[0]&&c1==NEED[1]&&c2==NEED[2]){ leaves++;
      if(en<best-1e-7){ if(best<1e299) second=best; best=en; nbest=1; bestch=ch;} else if(en<=best+1e-7) nbest++; else if(en<second-1e-7) second=en; }
    return; }
  dfs(i+1,c0,c1,c2,en);
  int c[3]={c0,c1,c2};
  for(int s=0;s<3;s++){
    if(c[s]+sz[i]>NEED[s]) continue;
    if(f(i,s,i,s)) continue;
    bool bad=false; double de=e(i,s,i,s);
    for(auto&p:ch){ if(f(i,s,p.first,p.second)){bad=true;break;} de+=e(i,s,p.first,p.second)+e(p.first,p.second,i,s); }
    if(bad) continue;
    ch.push_back({i,s}); int d[3]={c0,c1,c2}; d[s]+=sz[i]; dfs(i+1,d[0],d[1],d[2],en+de); ch.pop_back();
  }
}
int main(int argc,char**argv){
  NEED[0]=atoi(argv[2]);NEED[1]=atoi(argv[3]);NEED[2]=atoi(argv[4]);
  FILE*fh=fopen(argv[1],"rb"); fread(&n,4,1,fh); sz.resize(n); fread(sz.data(),4,n,fh);
  E.resize((size_t)n*3*n*3); fread(E.data(),8,E.size(),fh); FB.resize(E.size()); fread(FB.data(),1,FB.size(),fh); fclose(fh);
  remsz.assign(n+1,0); for(int i=n-1;i>=0;i--) remsz[i]=remsz[i+1]+sz[i];
  dfs(0,0,0,0,0.0);
  printf("orbits=%d nodes=%lld feasible_stoichiometric_allocations_checked=%lld\nEmin=%.8f n_at_min=%lld second=%.8f gap=%.6f\n",n,nodes,leaves,best,nbest,second,second-best);
  printf("optimum (orbit_size:species 0=Mg 1=Al 2=O):"); for(auto&p:bestch) printf(" %d:%d",sz[p.first],p.second); printf("\n");
}
