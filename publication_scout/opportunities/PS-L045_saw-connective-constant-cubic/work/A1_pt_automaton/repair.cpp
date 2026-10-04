// Repair an integer Collatz–Wielandt vector to a target lambda = P/2^24:
// iterate V_i <- max(V_i, ceil(2^24 (BV)_i / P)) (Gauss-Seidel order) until 2^24 (BV)_i <= P V_i for all i.
// usage: repair prefix P maxsweeps   -> writes prefix_vecR.bin and prefix_certR.txt
#include <bits/stdc++.h>
using namespace std; typedef unsigned long long u64; typedef __int128 i128;
int main(int argc,char**argv){ string pre=argv[1]; long long P=atoll(argv[2]); int maxs=argc>3?atoi(argv[3]):1000;
  FILE*f=fopen((pre+"_matrix.bin").c_str(),"rb"); u64 N,nnz; fread(&N,8,1,f); fread(&nnz,8,1,f);
  vector<u64> rp(N+1); vector<uint32_t> col(nnz); vector<uint8_t> mu(nnz);
  fread(rp.data(),8,N+1,f); fread(col.data(),4,nnz,f); fread(mu.data(),1,nnz,f); fclose(f);
  vector<long long> V(N); f=fopen((pre+"_vec.bin").c_str(),"rb"); fread(V.data(),8,N,f); fclose(f);
  const i128 Q=(i128)1<<24; int s; long long vmax=0;
  for(s=0;s<maxs;s++){ size_t changed=0;
    for(u64 i=N;i-->0;){ i128 b=0; for(u64 j=rp[i];j<rp[i+1];j++) b+=(i128)mu[j]*V[col[j]];
      i128 need=(b*Q+P-1)/P; if(need>V[i]){ V[i]=(long long)need; changed++; } }
    fprintf(stderr,"sweep %d changed %zu\n",s,changed); if(!changed) break; }
  // final exact check
  size_t bad=0; for(u64 i=0;i<N;i++){ i128 b=0; for(u64 j=rp[i];j<rp[i+1];j++) b+=(i128)mu[j]*V[col[j]]; if(b*Q>(i128)P*V[i]) bad++; if(V[i]<1) bad++; vmax=max(vmax,V[i]);}
  printf("prefix %s N=%llu P=%lld lambda=%.10f sweeps=%d bad_rows=%zu vmax=%lld\n",pre.c_str(),N,P,(double)P/16777216.0,s,bad,vmax);
  if(!bad){ f=fopen((pre+"_vecR.bin").c_str(),"wb"); fwrite(V.data(),8,N,f); fclose(f);
    f=fopen((pre+"_certR.txt").c_str(),"w"); fprintf(f,"states %llu\nnnz %llu\nP %lld\nQ 16777216\n",N,nnz,P); fclose(f);} 
  return bad?1:0; }
