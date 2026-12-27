// Independent proof by propagation of partial splits. C++17.
#include <algorithm>
#include <unordered_set>
#include <cassert>
#include <fstream>
#include <iostream>
#include <string>
#ifdef NDEBUG
#error Enable assertions
#endif
#include <gmpxx.h>
using Big = mpz_class;
std::string decimal(Big x) {return x.get_str();}
using namespace std;
using Set=unsigned long long;
struct Node {int p=-1,deg=0,mask=0; Set tips=0;};
struct Split {Set a,b;};
// Enforce a canonical leaf centroid encoding. Recover the order of the
// automorphism group from equal subbranches and a possible central swap.
struct Symmetry {
    const string &s;
    int at=0;
    unsigned long long order=1;
    int visit(int arity=2) {
        if(s.at(at)=='.'){ ++at; return 1; }
        assert(s.at(at++)=='(');
        int last=-1, prev=0, run=1, size=0;
        for(int j=0;j<arity;j++){
            int begin=at, leaves=visit();
            assert(leaves>=last);
            if(leaves==last){
                int cmp=s.compare(prev,begin-prev,s,begin,at-begin);
                assert(cmp<=0);
                if(cmp==0)order*=++run;
                else run=1;
            } else run=1;
            size+=leaves; prev=begin; last=leaves;
        }
        assert(s.at(at++)==')');
        if(arity==3)assert(2*last<size);
        return size;
    }
    unsigned long long check(int n){
        if(s.find('|')!=string::npos){
            assert(2*visit()==n);
            int half=at;
            assert(s.at(at++)=='|');
            assert(2*visit()==n);
            int cmp=s.compare(0,half,s,half+1,s.size()-half-1);
            assert(cmp<=0);
            if(!cmp)order*=2;
        }else assert(visit(3)==n);
        assert(at==int(s.size()));
        return order;
    }
};
struct Tree {
    int n=0;
    Node v[34];
    int col[34]={};
    Set all=0;
    void read(const string& code, int leaves) {
        int depth=0, stack[34], k=0;
        for(char token:code){
            if(token=='('){
                int i=n++;
                if(i){
                    int p=depth?stack[depth-1]:0;
                    v[i].p=p; v[i].deg++;v[p].deg++;
                }
                stack[depth++]=i;
            }else if(token==')')--depth;
            else if(token=='.'){
                Set bit=1ULL<<k++;
                v[stack[depth-1]].tips|=bit;
                all|=bit;
            }else assert(token=='|' && depth==0);
        }
        assert(depth==0 && n==leaves-2 && k==leaves);
        for(int i=0;i<n;i++)assert(v[i].deg+__builtin_popcountll(v[i].tips)==3);
    }
    void colors(const string &digits){
        int load[5]={};
        assert(int(digits.size())==n-1);
        for(int i=1;i<n;i++){
            int p=v[i].p, c=digits[i-1]-'0';
            assert(c>=0 && c<(n+4)/6);
            assert(load[c]<6 && !(v[p].mask & (1<<c)));
            load[c]++;v[p].mask|=1<<c;v[i].mask=1<<c;col[i]=c;
        }
    }
    bool proof(bool extra=false) const {
        // Start with states adjoining each cut. If required, add every
        // pair of states in the same character as auxiliary information.
        Split edges[150];
        int bound=n;
        for(int c=0;c<(n+4)/6;c++){
            Set component[34]={};
            int id[34]={};
            for(int i=0;i<n;i++){
                if(i)id[i]=col[i]==c?i:id[v[i].p];
                component[id[i]]|=v[i].tips;
            }
            if(extra)for(int i=0;i<n;i++)if(component[i])
                for(int j=0;j<i;j++)if(component[j])
                    edges[bound++]={component[i],component[j]};
            for(int i=1;i<n;i++)if(col[i]==c){
                edges[i]={component[i],component[id[v[i].p]]};
                assert(__builtin_popcountll(edges[i].a)>=2 && __builtin_popcountll(edges[i].b)>=2);
            }
        }
        bool changed=true;
        while(changed){
            changed=false;
            for(int i=1;i<bound;i++){
                auto &[a,b]=edges[i];
                if((a|b)==all)continue;
                // Three occupied intersections make the fourth impossible.
                for(int j=1;j<bound;j++)if(i!=j){
                    auto [c,d]=edges[j];
                    if((a&c)&&(b&c)){
                        if((b&d)&&(d&~b)){b|=d;changed=true;}
                        if((a&d)&&(d&~a)){a|=d;changed=true;}
                    }
                    if((a&d)&&(b&d)){
                        if((b&c)&&(c&~b)){b|=c;changed=true;}
                        if((a&c)&&(c&~a)){a|=c;changed=true;}
                    }
                    if((a|b)==all)break;
                }
                assert(!(a&b));
            }
        }
        Set target[34]={};
        for(int i=n-1;i>0;i--){
            target[i]|=v[i].tips;
            target[v[i].p]|=target[i];
            if(edges[i].a!=target[i] || edges[i].b!=(all^target[i]))return false;
        }
        return true;
    }
};
#ifndef SEVEN_GENERATE
int main(int argc,char**argv){
    assert(argc==3);
    int n=stoi(argv[1]),extra=0;
    assert(n>=22 && n<=33);
    ifstream in(argv[2]);
    assert(in);
    string s,col;
    unordered_set<string> seen;
    Big fact=1, labelled=0, expected=1;
    for(int i=2;i<=n;i++)fact*=i;
    for(int i=4;i<=n;i++)expected*=2*i-5;
    unsigned long histogram[64]={};
    while(in>>s){
        assert(in>>col);
        assert(seen.insert(s).second);
        Symmetry sym{s};
        auto order=sym.check(n);
        // Only the root can contribute a factor 3.
        bool triple=order%3==0;
        if(triple)order/=3;
        assert(order && !(order&(order-1)));
        int index=2*__builtin_ctzll(order)+triple;
        assert(index<64);
        ++histogram[index];
        Tree t;
        t.read(s,n); t.colors(col);
        if(n>=28){
            int cherry[34]={}, c=0, p=0;
            for(int i=1;i<t.n;i++){
                if(t.v[i].deg==1){++c; ++cherry[t.v[i].p];}
                if(t.v[t.v[i].p].deg==1)++cherry[i];
            }
            if(t.v[0].deg==1)++c;
            for(int j:cherry){assert(j<=2);p+=j==2;}
            assert(c-p<=5);
        }
        if(!t.proof()){
            ++extra;
            cout<<"All state pairs needed by this check on row "<<seen.size()
                <<" of "<<n<<": "<<s<<" "<<col<<endl;
            assert(t.proof(true));
        }
    }
    assert(in.eof());
    for(int i=0;i<64;i++)if(histogram[i]){
        Big order=Big((i&1)?3:1)<<(i/2);
        assert(fact%order==0);
        labelled+=histogram[i]*(fact/order);
    }
    if(n<=27)assert(labelled==expected);
    // Required counts from the separate dissymmetry program.
    const int required[]={52233,114796,254371,565734,1265579,2841632,
                          161087,222430,302556,405608,536904,702082};
    assert(seen.size()==size_t(required[n-22]));
    cout<<n<<" distinct "<<seen.size()<<" extended "<<extra
        <<" labelled "<<decimal(labelled)<<" PASS"<<endl;
}
#endif
