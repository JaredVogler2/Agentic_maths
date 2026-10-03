// Exact automaton decision for "First-Fit forced to colour k on an interval graph of clique number <= w"
// (PS-L042, attack A2, C++ version of ffauto.py).  Model and lemmas: see deep_dive.md section 3.
// State = current column (set of <= w colours) + for each colour in it the mask of lower colours seen in
// its current run + flag "colour k already seen".  Start = empty column; accept = return to empty column
// with flag set.  Transitions restricted (WLOG, Lemma L4) to columns incomparable with the current one
// (except entering from / leaving to the empty column).
// Exact visited set (no dominance pruning).  Single-threaded.  On ACCEPT prints a witness word (parent map).
// usage: ffauto w k [maxstates] [restrict=1|0] [dumpfile]
//   restrict=0 drops the Lemma-L4 incomparability restriction (full alphabet); dumpfile writes visited states
#include <bits/stdc++.h>
using namespace std;
typedef unsigned long long u64; typedef unsigned __int128 u128;
int W, K;
struct St { u64 a; u128 b; bool operator==(const St&o)const{return a==o.a&&b==o.b;} };
struct H { size_t operator()(const St&s)const{ u64 lo=(u64)s.b, hi=(u64)(s.b>>64); return s.a*0x9E3779B97F4A7C15ULL ^ (lo+0x632BE59BD9B4E019ULL+(s.a<<6)+(s.a>>2)) ^ (hi*0xC2B2AE3D27D4EB4FULL); } };
// encoding: a = colour-set bitmask (bits 0..K-1) | flag<<20 ; b = concatenated masks in increasing colour order,
// each of (c-1) bits -- K<=20, sum of (c-1) over the column <= 128 bits.
int main(int argc,char**argv){
  W=atoi(argv[1]); K=atoi(argv[2]); long long maxst = argc>3? atoll(argv[3]) : 400000000LL;
  int RESTRICT = argc>4? atoi(argv[4]) : 1; const char* dump = argc>5? argv[5] : nullptr;
  vector<unsigned> cols;
  for(unsigned T=1; T<(1u<<K); ++T) if(__builtin_popcount(T)<=W) cols.push_back(T);
  auto fullm=[&](int c){ return (1u<<(c-1))-1; };
  unordered_map<St,St,H> vis; St NONE; NONE.a=~0ULL; NONE.b=0; vis.reserve(1<<20);
  vector<St> stack;
  // start: transitions from empty column to any nonempty column
  auto mk=[&](unsigned set, const unsigned*mask, bool flag){ St s; s.a=set | ((u64)flag<<20); s.b=0; int sh=0;
    for(int c=1;c<=K;c++) if(set>>(c-1)&1){ s.b |= (u128)mask[c] << sh; sh += c-1; } return s; };
  auto dec=[&](const St&s, unsigned&set, unsigned*mask, bool&flag){ set=s.a & 0xFFFFF; flag=(s.a>>20)&1; int sh=0;
    for(int c=1;c<=K;c++) if(set>>(c-1)&1){ mask[c]=(unsigned)((s.b>>sh) & fullm(c)); sh+=c-1; } };
  long long expanded=0;
  unsigned mask[20], nm[20];
  for(unsigned T: cols){
    for(int c=1;c<=K;c++) if(T>>(c-1)&1) nm[c]= T & fullm(c);
    St s=mk(T,nm, (T>>(K-1))&1);
    if(vis.emplace(s,NONE).second) stack.push_back(s);
  }
  bool found=false;
  while(!stack.empty()){
    St s=stack.back(); stack.pop_back(); expanded++;
    unsigned S; bool flag; dec(s,S,mask,flag);
    // try closing everything (go to empty column)
    bool allfull=true;
    for(int c=1;c<=K;c++) if(S>>(c-1)&1) if(mask[c]!=fullm(c)) {allfull=false;break;}
    if(allfull && flag){ found=true;
      vector<unsigned> word; St x=s; while(!(x.a==NONE.a)){ word.push_back((unsigned)(x.a & 0xFFFFF)); x=vis[x]; }
      printf("witness columns: ["); for(size_t i=word.size(); i-->0;){ printf("["); bool first=true;
        for(int c=1;c<=K;c++) if(word[i]>>(c-1)&1){ printf(first?"%d":", %d",c); first=false; } printf(i?"], ":"]"); } printf("]\n");
      break; }
    // colours that are not full must continue
    unsigned must=0; for(int c=1;c<=K;c++) if(S>>(c-1)&1) if(mask[c]!=fullm(c)) must|=1u<<(c-1);
    for(unsigned T: cols){
      if((T&must)!=must) continue;
      if(RESTRICT && ((S&T)==S || (S&T)==T)) continue; // incomparable (Lemma L4)
      for(int c=1;c<=K;c++) if(T>>(c-1)&1){ unsigned old = (S>>(c-1)&1)? mask[c]:0; nm[c]=(old | T) & fullm(c); }
      St ns=mk(T,nm, flag || ((T>>(K-1))&1));
      if(vis.emplace(ns,s).second){ stack.push_back(ns); }
    }
    if((long long)vis.size()>maxst){ printf("w=%d k=%d ABORT state limit %lld\n",W,K,maxst); return 2; }
  }
  if(dump && !found){ FILE*f=fopen(dump,"w"); for(const auto&pr: vis){ const St&s=pr.first; unsigned S; bool fl; dec(s,S,mask,fl);
      fprintf(f,"%d",(int)fl); for(int c=1;c<=K;c++) if(S>>(c-1)&1) fprintf(f," %d:%u",c,mask[c]); fprintf(f,"\n"); } fclose(f); }
  printf("restrict=%d ",RESTRICT);
  printf("w=%d k=%d %s visited_states=%zu expanded=%lld\n",W,K, found?"ACCEPT":"REJECT", vis.size(), expanded);
  return 0;
}
