// Red-team replicator for PS-L042 F02 (written 2026-10-03 without reading the discovery agent's code).
// Model: words of nonempty columns T subset {1..k}, |T|<=w; supported iff every maximal run of colour c
// contains every j<c in some column of the run. A(w,k): supported word containing colour k exists.
// Representation here: DEFICIT sets D_c = colours j<c NOT yet seen in the current run of c (complement of
// the discovery agent's "seen" sets), packed into one uint64: bit0=F, bits1..k = S (colours in current column),
// then for each c in S ascending, (c-1) bits of D_c.
// Modes:
//   fwd  w k        : forward BFS from the virtual empty state; prints #reachable states, ACCEPT/REJECT
//   bwd  w k        : backward fixpoint over the ENTIRE state space (no forward search); decides A(w,k)
//   inv  w k file   : parse an invariant file "F c:seenmask ..." (seen bit j-1 = colour j), check (I)(II)(III)
//                     with this code's own transition function, and compare it with the fwd reachable set
// Variants for negative controls (argv[last] optional): "weak" = support only requires j=c-1 (wrong model),
// "wplus" = allow columns of size w+1 (wrong model).
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <unordered_set>
#include <unordered_map>
#include <deque>
#include <algorithm>
typedef uint64_t u64;
static int W, K; static bool WEAK=false;
static std::vector<unsigned> COLS;
static inline unsigned full(int c){ return (1u<<(c-1))-1u; }
static inline unsigned need(int c){ return WEAK ? (c>=2 ? (1u<<(c-2)) : 0u) : full(c); }
struct St { int F; unsigned S; unsigned D[16]; };
static u64 pack(const St&s){ u64 x=(u64)s.F; x|=((u64)s.S)<<1; int pos=1+K;
  for(int c=1;c<=K;c++) if(s.S>>(c-1)&1){ x|=((u64)s.D[c])<<pos; pos+=c-1; } return x; }
static St unpack(u64 x){ St s; memset(&s,0,sizeof s); s.F=x&1; s.S=(unsigned)((x>>1)&((1u<<K)-1)); int pos=1+K;
  for(int c=1;c<=K;c++) if(s.S>>(c-1)&1){ s.D[c]=(unsigned)((x>>pos)&full(c)); pos+=c-1; } return s; }
// successor of s under column T; returns false if illegal
static bool step(const St&s, unsigned T, St&o){
  for(int c=1;c<=K;c++) if((s.S>>(c-1)&1) && !(T>>(c-1)&1)) { if(s.D[c]&need(c)) return false; }
  memset(&o,0,sizeof o); o.S=T; o.F = s.F | ((T>>(K-1))&1);
  for(int c=1;c<=K;c++) if(T>>(c-1)&1){ unsigned base = (s.S>>(c-1)&1) ? s.D[c] : full(c); o.D[c] = base & ~(T & full(c)); }
  return true; }
static bool accepting(const St&s){ if(!s.F) return false; for(int c=1;c<=K;c++) if(s.S>>(c-1)&1) if(s.D[c]&need(c)) return false; return true; }
static St EMPTY(){ St e; memset(&e,0,sizeof e); return e; }
static std::unordered_set<u64> fwd(bool &acc, long &ntrans, std::vector<unsigned>*witness){
  std::unordered_set<u64> R; std::unordered_map<u64,std::pair<u64,unsigned>> par; std::deque<u64> q; acc=false; ntrans=0;
  St e=EMPTY(); u64 hit=0; bool found=false;
  for(unsigned T:COLS){ St o; step(e,T,o); u64 x=pack(o); if(R.insert(x).second){ q.push_back(x); par[x]={~0ull,T}; } }
  while(!q.empty()){ u64 x=q.front(); q.pop_front(); St s=unpack(x);
    if(accepting(s) && !found){ found=true; hit=x; }
    for(unsigned T:COLS){ St o; if(!step(s,T,o)) continue; ntrans++; u64 y=pack(o); if(R.insert(y).second){ q.push_back(y); par[y]={x,T}; } } }
  acc=found;
  if(found && witness){ witness->clear(); u64 x=hit; while(x!=~0ull){ auto p=par[x]; witness->push_back(p.second); x=p.first; } std::reverse(witness->begin(),witness->end()); }
  return R; }
static void enum_all(std::vector<u64>&all){
  // every state: S nonempty, |S|<=W (or W+1 in wplus handled via COLS), any D_c subset of {1..c-1}, F in {0,1}
  int maxs=0; for(unsigned T:COLS) maxs=std::max(maxs,__builtin_popcount(T));
  for(unsigned T:COLS){ std::vector<int> cs; for(int c=1;c<=K;c++) if(T>>(c-1)&1) cs.push_back(c);
    int bits=0; for(int c:cs) bits+=c-1; for(u64 m=0;m<(1ull<<bits);m++) for(int F=0;F<2;F++){
      St s; memset(&s,0,sizeof s); s.S=T; s.F=F; int p=0; for(int c:cs){ s.D[c]=(unsigned)((m>>p)&full(c)); p+=c-1; } all.push_back(pack(s)); } } }
int main(int argc,char**argv){
  if(argc<4){ fprintf(stderr,"usage\n"); return 2; }
  std::string mode=argv[1]; W=atoi(argv[2]); K=atoi(argv[3]); int cw=W;
  std::string var = argc>=5 ? argv[argc-1] : ""; if(var!="weak"&&var!="wplus") var=""; if(var=="weak") WEAK=true; if(var=="wplus") cw=W+1;
  for(unsigned T=1;T<(1u<<K);T++) if(__builtin_popcount(T)<=cw) COLS.push_back(T);
  printf("mode=%s w=%d k=%d variant=%s alphabet=%zu columns\n",mode.c_str(),W,K,var.empty()?"none":var.c_str(),COLS.size());
  if(mode=="fwd"){ bool acc; long nt; std::vector<unsigned> wit; auto R=fwd(acc,nt,&wit);
    printf("reachable_states=%zu legal_transitions_from_reachable=%ld result=%s\n",R.size(),nt,acc?"ACCEPT":"REJECT");
    if(acc){ printf("witness_word(len=%zu):",wit.size()); for(unsigned T:wit){ printf(" {"); bool f=1; for(int c=1;c<=K;c++) if(T>>(c-1)&1){ printf(f?"%d":",%d",c); f=0;} printf("}"); } printf("\n"); }
    return 0; }
  if(mode=="bwd"){ std::vector<u64> all; enum_all(all); std::unordered_map<u64,int> idx; idx.reserve(all.size()*2);
    for(size_t i=0;i<all.size();i++) idx[all[i]]=(int)i;
    std::vector<char> win(all.size(),0); size_t nw=0;
    for(size_t i=0;i<all.size();i++) if(accepting(unpack(all[i]))){ win[i]=1; nw++; }
    int sweeps=0; bool ch=true; while(ch){ ch=false; sweeps++;
      for(size_t i=0;i<all.size();i++) if(!win[i]){ St s=unpack(all[i]);
        for(unsigned T:COLS){ St o; if(!step(s,T,o)) continue; auto it=idx.find(pack(o)); if(it==idx.end()){ fprintf(stderr,"BUG succ outside space\n"); return 3; }
          if(win[it->second]){ win[i]=1; nw++; ch=true; break; } } } }
    int startwin=0, nstart=0; St e=EMPTY(); for(unsigned T:COLS){ St o; step(e,T,o); nstart++; if(win[idx[pack(o)]]) startwin++; }
    printf("total_states=%zu winning_states=%zu sweeps=%d start_states=%d winning_start_states=%d result=%s\n",all.size(),nw,sweeps,nstart,startwin,startwin?"ACCEPT":"REJECT");
    return 0; }
  if(mode=="inv"){ if(argc<5){ fprintf(stderr,"need file\n"); return 2; } FILE*f=fopen(argv[4],"r"); if(!f){ perror("open"); return 2; }
    std::unordered_set<u64> V; char line[4096]; long nl=0, bad=0;
    while(fgets(line,sizeof line,f)){ if(line[0]=='\n'||line[0]==0) continue; nl++; St s; memset(&s,0,sizeof s); char*p=line; s.F=(int)strtol(p,&p,10);
      while(*p){ while(*p==' ') p++; if(*p=='\n'||!*p) break; int c=(int)strtol(p,&p,10); if(*p!=':'){bad++;break;} p++; unsigned m=(unsigned)strtoul(p,&p,10);
        if(c<1||c>K||(m&~full(c))){ bad++; break; } if(s.S>>(c-1)&1){bad++;break;} s.S|=1u<<(c-1); s.D[c]=full(c)&~m; }
      if(s.S==0||__builtin_popcount(s.S)>W||(s.F!=0&&s.F!=1)) bad++;
      if(!V.insert(pack(s)).second) bad++; }
    fclose(f);
    long fI=0,fII=0,fIII=0,ntr=0; St e=EMPTY(); for(unsigned T:COLS){ St o; step(e,T,o); if(!V.count(pack(o))) fI++; }
    for(u64 x:V){ St s=unpack(x); if(accepting(s)) fIII++; for(unsigned T:COLS){ St o; if(!step(s,T,o)) continue; ntr++; if(!V.count(pack(o))) fII++; } }
    bool acc; long nt; auto R=fwd(acc,nt,nullptr); long missing=0, extra=0; for(u64 x:R) if(!V.count(x)) missing++; for(u64 x:V) if(!R.count(x)) extra++;
    printf("lines=%ld parsed_states=%zu malformed_or_duplicate=%ld transitions_checked=%ld fail_I=%ld fail_II=%ld fail_III=%ld\n",nl,V.size(),bad,ntr,fI,fII,fIII);
    printf("own_reachable=%zu file_minus_own=%ld own_minus_file=%ld\n",R.size(),extra,missing);
    bool ok = !bad && !fI && !fII && !fIII && nl>0;
    printf("INVARIANT %s\n", ok?"OK":"FAIL"); return ok?0:1; }
  return 2; }
