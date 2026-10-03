// PS-L045 A1: Pönitz–Tittmann memory-k automaton for walks on Z^d with no loop of length <= k
// (i.e. w_i != w_j whenever 0 < j-i <= k).  State = trimmed suffix of the walk (Manhattan rule),
// quotiented by the hyperoctahedral group.  Writes CSR matrix, state list, power-iteration vector,
// integer Collatz–Wielandt certificate, and walk counts f_k(n) for small n.
// usage: build d k outprefix [maxiter]
#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64; typedef __int128 i128;
int D,K; vector<array<int,6>> G; // symmetry maps on directions
static inline int ax(int dir){return dir>>1;} static inline int sg(int dir){return (dir&1)?-1:1;}
u64 enc(const vector<int>&s){u64 key=s.size(); for(int x: s) key=(key<<3)|(u64)x; return key;}
u64 canon(const vector<int>&s){u64 best=~0ULL; vector<int> t(s.size());
  for(auto&g:G){for(size_t i=0;i<s.size();i++)t[i]=g[s[i]]; u64 e=enc(t); if(e<best)best=e;} return best;}
vector<int> dec(u64 key){int L=0; vector<int> s; // length stored in top bits: decode by length
  // key = len followed by 3*len bits; find len such that key>>(3*len)==len
  for(L=0;L<=20;L++){ if((key>>(3*L))==(u64)L) break;}
  s.resize(L); for(int i=L-1;i>=0;i--){s[i]=key&7; key>>=3;} return s;}
int main(int argc,char**argv){D=atoi(argv[1]);K=atoi(argv[2]);string out=argv[3];int maxit=argc>4?atoi(argv[4]):100000;
  // build symmetry group: axis permutations x sign flips
  vector<int> perm(D); iota(perm.begin(),perm.end(),0);
  do{ for(int f=0;f<(1<<D);f++){ array<int,6> m{}; for(int dir=0;dir<2*D;dir++){int a=ax(dir); int b=perm[a]; int s=(dir&1)^((f>>b)&1); m[dir]=2*b+s;} G.push_back(m);} }while(next_permutation(perm.begin(),perm.end()));
  unordered_map<u64,uint32_t> idx; vector<u64> keys; idx.reserve(1<<20);
  auto getid=[&](u64 c)->uint32_t{auto it=idx.find(c); if(it!=idx.end())return it->second; uint32_t id=keys.size(); idx.emplace(c,id); keys.push_back(c); return id;};
  vector<int> empty; getid(canon(empty));
  vector<uint64_t> rowptr{0}; vector<uint32_t> col; vector<uint8_t> mult;
  for(size_t si=0; si<keys.size(); si++){
    vector<int> s=dec(keys[si]); int L=s.size();
    // positions relative to A (endpoint): pos[L]=0, pos[i] = -(sum of steps i..L-1)
    vector<array<int,3>> pos(L+1); pos[L]={0,0,0};
    for(int i=L-1;i>=0;i--){pos[i]=pos[i+1]; pos[i][ax(s[i])]-=sg(s[i]);}
    map<uint32_t,int> succ;
    for(int e=0;e<2*D;e++){
      array<int,3> np={0,0,0}; np[ax(e)]+=sg(e);
      bool bad=false; for(int i=0;i<=L;i++) if(pos[i]==np){bad=true;break;}
      if(bad) continue; // closes a loop of length <= L+1 <= k
      // new suffix s+e, vertices pos[0..L], np ; trim from front
      int start=0; int NL=L+1;
      for(start=0; start<=NL; start++){ int l=NL-start; // steps from vertex start to new endpoint
        int dist=0; for(int a=0;a<3;a++) dist+=abs(pos[start<=L?start:0][a]-np[a]);
        if(start==NL){dist=0;}
        if(l+dist<=K) break; }
      vector<int> t(s.begin()+start, s.end()); t.push_back(e);
      // invariant: t has length NL-start
      uint32_t id=getid(canon(t)); succ[id]++;
    }
    for(auto&p:succ){col.push_back(p.first); mult.push_back((uint8_t)p.second);} rowptr.push_back(col.size());
  }
  size_t N=keys.size(); fprintf(stderr,"d=%d k=%d states=%zu nnz=%zu\n",D,K,N,col.size());
  // walk counts f_k(n), n<=16, exact (u64 enough here; asserted)
  { vector<i128> x(N,0),y(N); x[0]=1; FILE*f=fopen((out+"_counts.txt").c_str(),"w");
    for(int n=0;n<=16;n++){ i128 tot=0; for(auto v:x) tot+=v; fprintf(f,"%d %llu\n",n,(u64)tot);
      fill(y.begin(),y.end(),0); for(size_t i=0;i<N;i++) if(x[i]) for(u64 j=rowptr[i];j<rowptr[i+1];j++) y[col[j]]+=x[i]*mult[j]; swap(x,y);} fclose(f);}
  // power iteration
  vector<double> v(N,1.0),w(N); double lo=0,hi=0; int it;
  double tol=argc>5?atof(argv[5]):1e-11;
  for(it=0;it<maxit;it++){ for(size_t i=0;i<N;i++){double s=0; for(u64 j=rowptr[i];j<rowptr[i+1];j++) s+=mult[j]*v[col[j]]; w[i]=s; }
    lo=1e300;hi=0; for(size_t i=0;i<N;i++){double r=w[i]/v[i]; if(v[i]>1e-6) lo=min(lo,r); hi=max(hi,r);}
    double mx=0; for(size_t i=0;i<N;i++){ v[i]=v[i]+w[i]/hi; mx=max(mx,v[i]); } // shifted iteration (B/hi + I)
    for(size_t i=0;i<N;i++) v[i]/=mx;
    if(it%200==0) fprintf(stderr,"it %d lo %.12f hi %.12f\n",it,lo,hi);
    if(hi-lo<tol) break; }
  fprintf(stderr,"final it %d lo %.12f hi %.12f\n",it,lo,hi);
  // integer certificate: V_i = round(v_i/max * 2^34) (>=1); P = max ceil(2^24 (BV)_i / V_i); lambda = P/2^24
  double mx=*max_element(v.begin(),v.end()); vector<long long> V(N);
  for(size_t i=0;i<N;i++){ V[i]=llround(v[i]/mx*17179869184.0); if(V[i]<1)V[i]=1; }
  long long P=0; size_t argmx=0;
  for(size_t i=0;i<N;i++){ i128 s=0; for(u64 j=rowptr[i];j<rowptr[i+1];j++) s+=(i128)mult[j]*V[col[j]];
    i128 num=s*((i128)1<<24); i128 p=(num+V[i]-1)/V[i]; if((long long)p>P){P=(long long)p;argmx=i;} }
  printf("d=%d k=%d states=%zu nnz=%zu power_lo=%.12f power_hi=%.12f cert_P=%lld cert_lambda=P/2^24=%.10f\n",D,K,N,col.size(),lo,hi,P,(double)P/16777216.0);
  // dump
  FILE*f=fopen((out+"_matrix.bin").c_str(),"wb"); u64 n64=N, nnz=col.size(); fwrite(&n64,8,1,f); fwrite(&nnz,8,1,f);
  fwrite(rowptr.data(),8,N+1,f); fwrite(col.data(),4,nnz,f); fwrite(mult.data(),1,nnz,f); fclose(f);
  f=fopen((out+"_vec.bin").c_str(),"wb"); fwrite(V.data(),8,N,f); fclose(f);
  f=fopen((out+"_states.bin").c_str(),"wb"); fwrite(keys.data(),8,N,f); fclose(f);
  f=fopen((out+"_cert.txt").c_str(),"w"); fprintf(f,"d %d\nk %d\nstates %zu\nnnz %zu\nP %lld\nQ 16777216\n",D,K,N,col.size(),P); fclose(f);
}
