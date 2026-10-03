// Lower Collatz–Wielandt certificate with downward repair, denominator Q = 2^30.
// Given target Plow, iterate V_i <- min(V_i, floor(Q (BV)_i / Plow)) until Q (BV)_i >= Plow V_i for all i.
// Then V >= 0, V != 0, BV >= (Plow/Q) V, hence rho(B) >= Plow/Q (Collatz–Wielandt, nonnegative B).
// usage: lowcert prefix vecfile Plow   -> writes prefix_vecL.bin when valid
#include <bits/stdc++.h>
using namespace std; typedef unsigned long long u64; typedef __int128 i128;
int main(int argc,char**argv){ string pre=argv[1]; string vf=argv[2]; long long P=atoll(argv[3]); const i128 Q=(i128)1<<30;
  FILE*f=fopen((pre+"_matrix.bin").c_str(),"rb"); u64 N,nnz; if(fread(&N,8,1,f)!=1||fread(&nnz,8,1,f)!=1) return 2;
  vector<u64> rp(N+1); vector<uint32_t> col(nnz); vector<uint8_t> mu(nnz);
  if(fread(rp.data(),8,N+1,f)!=N+1||fread(col.data(),4,nnz,f)!=nnz||fread(mu.data(),1,nnz,f)!=nnz) return 2; fclose(f);
  vector<long long> V(N); f=fopen(vf.c_str(),"rb"); if(fread(V.data(),8,N,f)!=N) return 2; fclose(f);
  int s; for(s=0;s<2000;s++){ size_t ch=0; for(u64 i=0;i<N;i++){ i128 b=0; for(u64 j=rp[i];j<rp[i+1];j++) b+=(i128)mu[j]*V[col[j]];
      i128 cap=(b*Q)/P; if(cap<V[i]){V[i]=(long long)cap; ch++;} } if(!ch) break; }
  size_t bad=0,pos=0; for(u64 i=0;i<N;i++){ i128 b=0; for(u64 j=rp[i];j<rp[i+1];j++) b+=(i128)mu[j]*V[col[j]]; if(b*Q<(i128)P*V[i]) bad++; if(V[i]>0) pos++; }
  printf("prefix %s N=%llu Plow=%lld Q=2^30 lambda_low=%.12f sweeps=%d support=%zu bad_rows=%zu\n",pre.c_str(),N,P,(double)P/1073741824.0,s,pos,bad);
  if(!bad && pos){ f=fopen((pre+"_vecL.bin").c_str(),"wb"); fwrite(V.data(),8,N,f); fclose(f);} return bad||!pos; }
