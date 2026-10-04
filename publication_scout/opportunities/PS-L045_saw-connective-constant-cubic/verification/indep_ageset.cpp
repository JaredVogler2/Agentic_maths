// PS-L045 independent second implementation (different algorithm from work/A1_pt_automaton/build.cpp).
// Walks on Z^d (d<=3) with no loop of length <= k.  State = SET of (relative position, age) pairs of the past
// vertices that are individually still relevant: age j>=1, position p relative to the endpoint, kept iff
// j + |p|_1 <= k (a later return to p would close a loop of length <= k only if this holds; the condition is
// monotone, so a dropped vertex never becomes relevant).  NOT a suffix: irrelevant vertices in the middle are dropped.
// Symmetry: canonical form = lexicographically smallest sorted list over the 2^d d! signed permutations.
// Output: number of states, power-iteration bracket, exact integer CW upper certificate (with monotone repair),
// and counts f_k(n), n<=16.  usage: indep_ageset d k
#include <bits/stdc++.h>
using namespace std; typedef long long ll; typedef __int128 i128;
int D,K; vector<pair<array<int,3>,array<int,3>>> SY; // (perm, sign)
typedef vector<array<signed char,4>> St; // (x,y,z,age)
string key(St s){ sort(s.begin(),s.end()); string r; for(auto&a:s) for(int t=0;t<4;t++) r.push_back((char)a[t]); return r; }
string canon(const St&s){ string best; bool first=true; St t(s.size());
  for(auto&g:SY){ for(size_t i=0;i<s.size();i++){ array<signed char,4> a; for(int c=0;c<3;c++) a[g.first[c]]= (signed char)(g.second[c]*s[i][c]); a[3]=s[i][3]; t[i]=a; }
    string kk=key(t); if(first||kk<best){best=kk;first=false;} } return best; }
St fromkey(const string&k){ St s(k.size()/4); for(size_t i=0;i<s.size();i++) for(int t=0;t<4;t++) s[i][t]=(signed char)k[4*i+t]; return s; }
int main(int argc,char**argv){ D=atoi(argv[1]); K=atoi(argv[2]);
  array<int,3> p={0,1,2}; vector<int> pv(D); iota(pv.begin(),pv.end(),0);
  do{ for(int f=0;f<(1<<D);f++){ array<int,3> P={0,1,2},S={1,1,1}; for(int c=0;c<D;c++){P[c]=pv[c]; S[c]=(f>>c&1)?-1:1;} SY.push_back({P,S}); } }while(next_permutation(pv.begin(),pv.end()));
  unordered_map<string,uint32_t> id; vector<string> ks; id.reserve(1<<22);
  auto get=[&](const string&c){ auto it=id.find(c); if(it!=id.end()) return it->second; uint32_t n=ks.size(); id.emplace(c,n); ks.push_back(c); return n; };
  get(canon(St()));
  vector<ll> rp{0}; vector<uint32_t> col; vector<uint8_t> mu;
  for(size_t si=0; si<ks.size(); si++){ St s=fromkey(ks[si]); map<uint32_t,int> succ;
    for(int a=0;a<D;a++) for(int sg=-1;sg<=1;sg+=2){ array<int,3> e={0,0,0}; e[a]=sg;
      bool bad=false; for(auto&v:s) if(v[0]==e[0]&&v[1]==e[1]&&v[2]==e[2]) {bad=true;break;} if(bad) continue;
      St t; // old endpoint becomes age 1 at position -e; others age+1, position - e
      vector<array<int,4>> cand; cand.push_back({-e[0],-e[1],-e[2],1}); for(auto&v:s) cand.push_back({v[0]-e[0],v[1]-e[1],v[2]-e[2],v[3]+1});
      for(auto&c:cand){ int dist=abs(c[0])+abs(c[1])+abs(c[2]); if(c[3]+dist<=K) t.push_back({(signed char)c[0],(signed char)c[1],(signed char)c[2],(signed char)c[3]}); }
      succ[get(canon(t))]++; }
    for(auto&q:succ){col.push_back(q.first); mu.push_back(q.second);} rp.push_back(col.size()); }
  size_t N=ks.size(); fprintf(stderr,"states %zu nnz %zu\n",N,col.size());
  { vector<i128> x(N,0),y(N); x[0]=1; printf("counts"); for(int n=0;n<=16;n++){ i128 tot=0; for(auto v:x) tot+=v; printf(" %llu",(unsigned long long)tot);
      fill(y.begin(),y.end(),0); for(size_t i=0;i<N;i++) if(x[i]) for(ll j=rp[i];j<rp[i+1];j++) y[col[j]]+=x[i]*mu[j]; swap(x,y);} printf("\n"); }
  vector<double> v(N,1.0),w(N); double lo=0,hi=0; int it;
  for(it=0;it<20000;it++){ for(size_t i=0;i<N;i++){double s=0; for(ll j=rp[i];j<rp[i+1];j++) s+=mu[j]*v[col[j]]; w[i]=s;}
    lo=1e300;hi=0; for(size_t i=0;i<N;i++){ double r=w[i]/v[i]; if(v[i]>1e-6) lo=min(lo,r); hi=max(hi,r);} 
    double mx=0; for(size_t i=0;i<N;i++){v[i]+=w[i]/hi; mx=max(mx,v[i]);} for(auto&x:v) x/=mx; if(hi-lo<1e-11) break; }
  // integer certificate with repair
  ll P=(ll)ceil(hi*16777216.0)+2; vector<ll> V(N); for(size_t i=0;i<N;i++){ V[i]=llround(v[i]*17179869184.0); if(V[i]<1)V[i]=1; }
  for(int sw=0;sw<100;sw++){ size_t ch=0; for(size_t i=N;i-->0;){ i128 b=0; for(ll j=rp[i];j<rp[i+1];j++) b+=(i128)mu[j]*V[col[j]]; i128 need=(b*16777216+P-1)/P; if(need>V[i]){V[i]=(ll)need;ch++;} } if(!ch) break; }
  size_t bad=0; for(size_t i=0;i<N;i++){ i128 b=0; for(ll j=rp[i];j<rp[i+1];j++) b+=(i128)mu[j]*V[col[j]]; if(b*16777216>(i128)P*V[i]) bad++; }
  printf("d=%d k=%d ageset_states=%zu nnz=%zu iters=%d power_lo=%.12f power_hi=%.12f cert_P=%lld lambda=%.10f bad_rows=%zu\n",D,K,N,col.size(),it,lo,hi,P,P/16777216.0,bad);
}
