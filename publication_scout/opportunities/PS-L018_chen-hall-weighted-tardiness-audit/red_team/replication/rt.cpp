// Red-team independent replication for PS-L018 (Chen & Hall, arXiv:2609.28751v1).
// Written from the paper's text (Sec. 3.1 eqs (2)-(10), Table 3; Prop. 2 (29)) without
// reading or importing the discovery agent's code.
//
// Exact solver: depth-first branch-and-bound over ACTIVE schedules (Giffler-Thompson
// restriction for regular objectives) with an assignment (Hungarian) lower bound at every
// node, exact closure when every remaining job is released, and a (set, time, cost)
// dominance memo.  All arithmetic is in signed 64/128-bit integers (exact).
//
// Build: g++ -O2 -std=c++17 -o rt rt.cpp
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
typedef __int128 LL;
#ifndef USE_ERD
#define USE_ERD 1
#endif

static string s128(LL x){ if(x==0) return "0"; bool neg=x<0; if(neg) x=-x; string s; while(x>0){ s+=char('0'+(int)(x%10)); x/=10;} if(neg) s+='-'; reverse(s.begin(),s.end()); return s; }

struct Inst {
  int N=0; ll P=0; vector<ll> r,d,w; vector<string> name;
  // params
  int n=0; ll K=0, U=0, G=0, Q=0, L=0, H=0, V=0; LL Kbig=0;
};

// ---------------- construction from the paper text ----------------
// Delta given in lexicographic edge order (1,2),(1,3),...,(n-1,n)
Inst construct(int n, const vector<ll>& Delta, int mutate=0){
  Inst I; I.n=n;
  int m=n-1; ll M=(ll)n*m; ll E=M/2;
  vector<pair<int,int>> edges; for(int a=1;a<=n;a++) for(int b=a+1;b<=n;b++) edges.push_back({a,b});
  assert((ll)edges.size()==E && (ll)Delta.size()==E);
  map<pair<int,int>,int> te; for(int i=0;i<(int)E;i++) te[edges[i]]=i+1;
  vector<LL> ell(E), h(E); LL pref=0; // sum of Delta over preceding edges
  for(int i=0;i<(int)E;i++){ ell[i]=(LL)(i+1)+pref; h[i]=ell[i]+Delta[i]; pref+=Delta[i]; }
  LL V=(LL)E+pref;
  auto kr=[&](int v,int a,int b)->int{ // local rank of edge {a,b}, a<b at vertex v: other endpoint u -> u if u<v else u-1
    int u=(v==a)?b:a; return (u<v)?u:u-1; };
  auto gr=[&](int v,int a,int b)->LL{ return (LL)(v-1)*m+kr(v,a,b); };
  LL P0=2*M, L0=2;
  vector<LL> q(E); for(int i=0;i<(int)E;i++) q[i]=M-2*(LL)(i+1);
  // (5) f_v = sum_{e in E_v} Delta_e ( P0 (q_e + 3/2) + L0 (g_{v,e}-1) ); compute 2 f_v to stay integral, then halve
  vector<LL> f(n+1,0);
  for(int v=1;v<=n;v++){ LL twof=0; for(int i=0;i<(int)E;i++){ int a=edges[i].first,b=edges[i].second; if(a!=v&&b!=v) continue;
      twof += (LL)Delta[i]*( P0*(2*q[i]+(mutate==3?0:3)) + 2*L0*(gr(v,a,b)-1) ); }
    if(mutate==3 && twof%2) twof+=1;
    assert(twof%2==0); f[v]=twof/2; }
  LL fmin=f[1]; LL fsum=0; for(int v=1;v<=n;v++){ fmin=min(fmin,f[v]); fsum+=f[v]; }
  LL U=1+V*(2*M+1)*P0+fsum;                      // (6)
  LL G=0; for(int i=0;i<(int)E;i++){ int a=edges[i].first,b=edges[i].second;
    G += (U+h[i])*( P0*(2*q[i]+3) + L0*(gr(a,a,b)+gr(b,a,b)-2) ); }   // (7)
  LL Q=G/(2*P0*fmin)+(mutate==2?0:1); if(Q<1) Q=1;                          // (8)
  LL P=Q*P0, L=Q*L0, K=Q*G;                      // (9)
  vector<LL> bs(n+2); for(int s=1;s<=n+1;s++) bs[s]=(LL)(s-1)*((m+2)*P+1);   // (10)
  LL H=bs[n+1];
  // sanity: everything fits comfortably in 62 bits
  LL LIM=((LL)1)<<61; assert(K+1<LIM && H<LIM);
  I.P=(ll)P; I.K=(ll)K; I.Kbig=K; I.U=(ll)U; I.G=(ll)G; I.Q=(ll)Q; I.L=(ll)L; I.H=(ll)H; I.V=(ll)V;
  // Table 3
  for(int v=1;v<=n;v++){
    // incident edges in local order k=1..m
    vector<pair<int,int>> loc(m+1);
    for(int i=0;i<(int)E;i++){ int a=edges[i].first,b=edges[i].second; if(a!=v&&b!=v) continue; loc[kr(v,a,b)]={i,0}; }
    for(int k=1;k<=m;k++){
      int i=loc[k].first; LL g=(LL)(v-1)*m+k; LL dg=H-(g-(mutate==4?0:1))*L;
      LL rA=bs[v]+(LL)(k-1)*P, rB=rA+1;
      if(mutate==1) rB=rA;               // NC: B released together with A
      I.r.push_back((ll)rA); I.d.push_back((ll)dg); I.w.push_back((ll)(U+ell[i])); I.name.push_back("A"+to_string((ll)g));
      I.r.push_back((ll)rB); I.d.push_back((ll)dg); I.w.push_back((ll)(mutate==7?U+ell[i]+1:U+h[i]));   I.name.push_back("B"+to_string((ll)g));
    }
  }
  for(int v=1;v<=n;v++){
    I.r.push_back((ll)(bs[v]+(LL)m*P)); I.d.push_back((ll)(bs[v]+(LL)(m+1)*P)); I.w.push_back((ll)(Q*f[v])); I.name.push_back("Z"+to_string(v));
    I.r.push_back((ll)(bs[v]+(LL)(m+1)*P+1)); I.d.push_back((ll)bs[v+1]); I.w.push_back((ll)(mutate==5?K:K+1)); I.name.push_back("R"+to_string(v));
  }
  I.N=I.r.size(); assert(I.N==2*n*n);
  return I;
}

// claimed optimum (29)
LL formula(int n,const vector<ll>& Delta,const Inst& I,LL* bestOut=nullptr){
  vector<pair<int,int>> edges; for(int a=1;a<=n;a++) for(int b=a+1;b<=n;b++) edges.push_back({a,b});
  LL best=0; for(int x=0;x<(1<<n);x++){ LL s=0; for(size_t i=0;i<edges.size();i++){ int a=edges[i].first-1,b=edges[i].second-1; if(((x>>a)&1)!=((x>>b)&1)) s+=Delta[i]; } best=max(best,s); }
  assert(I.P%2==0); if(bestOut) *bestOut=best; return (LL)I.K-(LL)(I.P/2)*best;
}

// independent evaluator: starts -> cost; returns -1 if infeasible
LL evaluate(const Inst& I,const vector<ll>& s){
  vector<int> o(I.N); iota(o.begin(),o.end(),0); sort(o.begin(),o.end(),[&](int a,int b){return s[a]<s[b];});
  for(int j=0;j<I.N;j++) if(s[j]<I.r[j]) return -1;
  for(int t=1;t<I.N;t++) if(s[o[t]]<s[o[t-1]]+I.P) return -1;
  LL c=0; for(int j=0;j<I.N;j++){ ll T=s[j]+I.P-I.d[j]; if(T>0) c+=(LL)I.w[j]*T; } return c;
}

// canonical schedule built from my own reading of Sec. 5 (mode x_v=1: A early at b_v+(k-1)P; x_v=0: B early at +1; tail sorted by weight desc from H)
vector<ll> canonical(const Inst& I,int x){
  int n=I.n,m=n-1; vector<ll> s(I.N,-1); vector<int> tail;
  ll stride=(m+2)*I.P+1;
  // job index layout: for v, k: A at 2*((v-1)m+k-1), B at +1; then Z_v at 2M+2(v-1), R_v +1
  int M=n*m;
  for(int v=1;v<=n;v++){ ll bv=(ll)(v-1)*stride; int xv=(x>>(v-1))&1; ll off= xv?0:1;
    for(int k=1;k<=m;k++){ int g=(v-1)*m+k; int A=2*(g-1),B=A+1; int e= xv?A:B, l= xv?B:A; s[e]=bv+(ll)(k-1)*I.P+off; tail.push_back(l);}
    s[2*M+2*(v-1)]=bv+(ll)m*I.P+off; s[2*M+2*(v-1)+1]=bv+(ll)(m+1)*I.P+1; }
  stable_sort(tail.begin(),tail.end(),[&](int a,int b){return I.w[a]>I.w[b];});
  for(size_t t=0;t<tail.size();t++) s[tail[t]]=I.H+(ll)t*I.P;
  return s;
}

// ---------------- Hungarian (min-cost perfect assignment, square, int64) ----------------
static LL hungarian(int n,const vector<LL>& a){ // a[i*n+j], 0-based, __int128 (no overflow: entries capped at UB+1 < 2^62)
  const LL INF=((LL)1)<<120; vector<LL> u(n+1,0),v(n+1,0); vector<int> p(n+1,0),way(n+1,0);
  for(int i=1;i<=n;i++){ p[0]=i; int j0=0; vector<LL> minv(n+1,INF); vector<char> used(n+1,0);
    do{ used[j0]=1; int i0=p[j0],j1=0; LL delta=INF;
      for(int j=1;j<=n;j++) if(!used[j]){ LL cur=a[(i0-1)*n+(j-1)]-u[i0]-v[j]; if(cur<minv[j]){minv[j]=cur;way[j]=j0;} if(minv[j]<delta){delta=minv[j];j1=j;} }
      for(int j=0;j<=n;j++) if(used[j]){u[p[j]]+=delta;v[j]-=delta;} else minv[j]-=delta;
      j0=j1; } while(p[j0]!=0);
    do{ int j1=way[j0]; p[j0]=p[j1]; j0=j1; } while(j0); }
  LL cost=0; for(int j=1;j<=n;j++) cost+=a[(p[j]-1)*n+(j-1)]; return cost; }

// ---------------- exact B&B ----------------
struct Solver {
  const Inst& I; ll UB; // search for schedules with cost <= UB
  ll best; bool found=false; vector<int> bestSeq, seq;
  unsigned long long nodes=0, hung=0, closures=0, memoPrune=0; size_t memoCap; size_t memoSize=0;
  unordered_map<unsigned long long, vector<pair<ll,ll>>> memo;
  Solver(const Inst& I_,ll UB_,size_t cap):I(I_),UB(UB_),best(LLONG_MAX),memoCap(cap){}
  LL lb_assign(unsigned long long rem,ll C,bool& exact){
    vector<int> R; for(int j=0;j<I.N;j++) if(rem>>j&1) R.push_back(j);
    int k=R.size(); exact=true; for(int j:R) if(I.r[j]>C){exact=false;break;}
    vector<LL> a((size_t)k*k); const LL CAP=(LL)UB+1; // capping entries at UB+1 keeps a valid bound for the test LB>UB
    // e[p] = (p+1)-th completion of the ERD left-shifted schedule of R from C: a valid lower bound on the
    // (p+1)-th completion time of ANY schedule of R starting at C when all processing times equal P.
    vector<ll> rs; for(int j:R) rs.push_back(I.r[j]); sort(rs.begin(),rs.end()); vector<ll> e(k); { ll c=C; for(int p=0;p<k;p++){ c=max(c,rs[p])+I.P; e[p]=c; } }
    for(int i=0;i<k;i++){ int j=R[i]; for(int p=0;p<k;p++){ ll Cm=max(USE_ERD? e[p] : C+(ll)(p+1)*I.P, I.r[j]+I.P); ll T=Cm-I.d[j]; LL c= T>0? (LL)I.w[j]*(LL)T:0; a[(size_t)i*k+p]= c>CAP?CAP:c; } }
    hung++; return hungarian(k,a);
  }
  void dfs(unsigned long long rem,ll C,ll cost){
    nodes++;
    if(rem==0){ if(cost<=UB && cost<best){best=cost;found=true;bestSeq=seq; UB=cost;} return; }
    // cheap LB
    LL cheap=cost; for(int j=0;j<I.N;j++) if(rem>>j&1){ ll T=max(C,I.r[j])+I.P-I.d[j]; if(T>0) cheap+=(LL)I.w[j]*T; }
    if(cheap>UB) return;
    bool exact; LL lb=lb_assign(rem,C,exact);
    if((LL)cost+lb>UB) return;
    if(exact){ closures++; // remainder is an assignment problem; reconstruct is not needed for value
      LL tot=(LL)cost+lb; if(tot<=UB && tot<best){ best=(ll)tot; found=true; bestSeq=seq; bestSeq.push_back(-1); UB=(ll)tot;} return; }
    // dominance memo
    { auto it=memo.find(rem); if(it!=memo.end()){ for(auto& pr:it->second) if(pr.first<=C && pr.second<=cost){ memoPrune++; return; } }
      if(memoSize<memoCap){ memo[rem].push_back({C,cost}); memoSize++; } }
    // active-schedule branching
    ll tau=LLONG_MAX; for(int j=0;j<I.N;j++) if(rem>>j&1) tau=min(tau,max(C,I.r[j])+I.P);
    vector<pair<ll,int>> br; for(int j=0;j<I.N;j++) if(rem>>j&1){ ll s=max(C,I.r[j]); if(s<tau){ ll T=s+I.P-I.d[j]; br.push_back({ I.d[j], j}); } }
    sort(br.begin(),br.end());
    for(auto& b:br){ int j=b.second; ll s=max(C,I.r[j]); ll T=s+I.P-I.d[j]; LL nc=(LL)cost+(T>0?(LL)I.w[j]*T:0); if(nc>UB) continue;
      seq.push_back(j); dfs(rem&~(1ULL<<j), s+I.P, (ll)nc); seq.pop_back(); }
  }
};

// brute force over permutations (left-shifted) for validation
ll brute(const Inst& I){ vector<int> p(I.N); iota(p.begin(),p.end(),0); ll best=LLONG_MAX;
  do{ ll C=0,c=0; for(int j:p){ ll s=max(C,I.r[j]); C=s+I.P; ll T=C-I.d[j]; if(T>0) c+=I.w[j]*T; } best=min(best,c);} while(next_permutation(p.begin(),p.end())); return best; }

int main(int argc,char**argv){
  string mode=argc>1?argv[1]:"";
  if(mode=="validate"){ // random small instances incl. ties, d<r, d<0? (d nonneg per paper), compare B&B vs brute
    int cnt=atoi(argv[2]); mt19937_64 rng(12345); int bad=0, done=0; map<int,int> hist;
    for(int it=0;it<cnt;it++){ Inst I; I.N=1+rng()%9; I.P=1+rng()%6; int rr=1+rng()%25;
      for(int j=0;j<I.N;j++){ I.r.push_back(rng()%rr); int typ=rng()%4; ll d;
        if(typ==0) d=I.r.back()+ (ll)(rng()%(3*I.P+2)); else if(typ==1) d= (ll)(rng()% (I.r.back()+1)); else if(typ==2) d=I.r.back()+I.P; else d=rng()%(rr+5*I.P);
        I.d.push_back(d); I.w.push_back(1+rng()%(it%3==0?3:20)); }
      ll bf=brute(I); Solver S(I,LLONG_MAX/8,1<<20); S.dfs((I.N==64?~0ULL:((1ULL<<I.N)-1)),0,0);
      // decision check: UB = bf-1 must be infeasible
      Solver S2(I,bf-1,1<<20); S2.dfs(((1ULL<<I.N)-1),0,0);
      Solver S3(I,bf,1<<20); S3.dfs(((1ULL<<I.N)-1),0,0); if(!S3.found){bad++; printf("UB=bf not found it=%d\n",it);} 
      hist[I.N]++;
      done++; if(S.best!=bf || S2.found) { bad++; printf("MISMATCH it=%d N=%d bf=%lld bb=%lld dec=%d\n",it,I.N,bf,S.best,(int)S2.found); }
    }
    for(auto&h:hist) printf("N=%d:%d ",h.first,h.second); printf("\n");
    printf("validate: %d instances, %d mismatches (checks: opt==brute, UB=opt-1 infeasible, UB=opt feasible)\n",done,bad); return bad?1:0; }
  if(mode=="build"||mode=="solve"||mode=="decide"||mode=="canon"){
    // args: n mutate memoCapMillions Delta_1 ... Delta_E
    int n=atoi(argv[2]); int mut=atoi(argv[3]); size_t cap=(size_t)atoll(argv[4])*1000000ULL; vector<ll> D; for(int i=5;i<argc;i++) D.push_back(atoll(argv[i]));
    Inst I=construct(n,D,mut); LL bestcut; LL V=formula(n,D,I,&bestcut);
    if(mode=="build"){ printf("P %lld K %lld U %lld G %lld Q %lld L %lld H %lld V %lld N %d\n",I.P,I.K,I.U,I.G,I.Q,I.L,I.H,I.V,I.N);
      for(int j=0;j<I.N;j++) printf("%s %lld %lld %lld\n",I.name[j].c_str(),I.r[j],I.d[j],I.w[j]); return 0; }
    if(mode=="canon"){ // every x: canonical cost vs formula C(x)
      vector<pair<int,int>> edges; for(int a=1;a<=n;a++) for(int b=a+1;b<=n;b++) edges.push_back({a,b});
      int ok=0,tot=0; for(int x=0;x<(1<<n);x++){ auto s=canonical(I,x); LL c=evaluate(I,s); LL cut=0; for(size_t i=0;i<edges.size();i++){int a=edges[i].first-1,b=edges[i].second-1; if(((x>>a)&1)!=((x>>b)&1)) cut+=D[i];}
        LL want=(LL)I.K-(LL)(I.P/2)*cut; tot++; if(c==want) ok++; else printf("canon mismatch x=%d cost=%s want=%s\n",x,s128(c).c_str(),s128(want).c_str()); }
      // reference schedule (all A-mode) cost == K ?
      LL ref=evaluate(I,canonical(I,(1<<n)-1));
      printf("canon n=%d checked=%d ok=%d refcost==K %d\n",n,tot,ok,(int)(ref==I.K)); return ok==tot?0:1; }
    unsigned long long full=(I.N==64?~0ULL:((1ULL<<I.N)-1));
    auto t0=chrono::steady_clock::now();
    if(mode=="solve"){ Solver S(I,I.K,cap); S.dfs(full,0,0); double el=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
      printf("solve n=%d N=%d K=%lld formula=%s opt=%lld found=%d nodes=%llu hung=%llu memo=%zu time=%.2f\n",n,I.N,I.K,s128(V).c_str(),S.best,(int)S.found,S.nodes,S.hung,S.memoSize,el); return 0; }
    if(mode=="decide"){ // certify OPT >= V by showing no schedule of cost <= V-1, and OPT <= V by canonical schedule
      int bx=-1; vector<pair<int,int>> edges; for(int a=1;a<=n;a++) for(int b=a+1;b<=n;b++) edges.push_back({a,b});
      for(int x=0;x<(1<<n);x++){ LL cut=0; for(size_t i=0;i<edges.size();i++){int a=edges[i].first-1,b=edges[i].second-1; if(((x>>a)&1)!=((x>>b)&1)) cut+=D[i];} if(cut==bestcut){bx=x;break;} }
      LL attained=evaluate(I,canonical(I,bx));
      Solver Spos(I,(ll)V,cap); Spos.dfs(full,0,0);   // positive control: the search MUST find a schedule of cost <= V
      Solver S(I,(ll)V-1,cap); S.dfs(full,0,0); double el=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
      printf("decide n=%d N=%d mut=%d formula=%s attained=%s below_found=%d below_value=%lld nodes=%llu hung=%llu closures=%llu memo=%zu memoPrune=%llu time=%.2f VERDICT=%s\n",
        n,I.N,mut,s128(V).c_str(),s128(attained).c_str(),(int)S.found,S.found?S.best:-1LL,S.nodes,S.hung,S.closures,S.memoSize,S.memoPrune,el,
        (!Spos.found)?"POSITIVE_CONTROL_FAILED":(!S.found && attained==V)?"OPT_EQUALS_FORMULA":(S.found?"FORMULA_NOT_OPTIMAL":"ATTAIN_FAIL"));
      return 0; }
  }
  fprintf(stderr,"usage\n"); return 2;
}
