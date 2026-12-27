// Generate seven-state witnesses. Each must pass two uniqueness checks.
#define SEVEN_GENERATE
#include "seven_verify.cpp"
#include <cassert>
#include <cstdint>
#include <iostream>
using namespace std;
using U = uint64_t;
struct Edge { U leaves, inside, outside; };
U labels[34];
int n;
long long visits=0;
int count_trees(Edge* edges,int k) {
    ++visits;
    if(k==n) return 1;
    int m=2*k-3,total=0;
    U x=labels[k], bit=1ULL<<k, candidates=(1ULL<<m)-1, need_in=0,need_out=0;
    // Each byte represents a character, up to 8 states. In a binary tree
    // two distinct state spans sharing a vertex must share an edge.
    // New leaf cannot make a second state cross any existing edge.
    for(int i=0;i<m;i++){
        auto [s,a,b]=edges[i];
        U both=a&b;
        // Normalize each occupied byte before expanding it.
        U occupied=both;
        occupied |= occupied>>1; occupied |= occupied>>2; occupied |= occupied>>4;
        U conflict=((occupied&0x0101010101010101ULL)*255ULL)&x&~both;
        if(conflict&a) need_in|=1ULL<<i; // x must go inside, so cannot split this edge
        if(conflict&b) need_out|=1ULL<<i;
        if(conflict&(a|b)) candidates&=~(1ULL<<i);
    }
    Edge next[66];
    while(candidates){
        int j=__builtin_ctzll(candidates);
        candidates&=candidates-1;
        U s=edges[j].leaves; bool ok=true;
        for(int i=0;i<m;i++){
            auto [t,a,b]=edges[i];
            bool in=(s&t)==s && i!=j;
            if((in?need_out:need_in)&(1ULL<<i)){ok=false;break;}
            next[i]=in?Edge{t|bit,a|x,b}:Edge{t,a,b|x};
        }
        if(!ok) continue;
        next[m]={s|bit,edges[j].inside|x,edges[j].outside};
        next[m+1]={bit,x,edges[0].inside|edges[0].outside};
        total+=count_trees(next,k+1);
        if(total>=2) return 2;
    }
    return total;
}

#include <algorithm>
#include <array>
#include <random>
#include <string>
#include <vector>
vector<string> rooted[17];
long long histogram[17]{}, attempts[2001]{}, total=0;
mt19937 rng(918231);
// Branch score is cherries minus paired cherries.
int score(const string &s) {
    int k=0;
    for (int i=0; i<int(s.size()); ++i) {
        k += s.compare(i,4,"(..)")==0;
        k -= s.compare(i,10,"((..)(..))")==0;
    }
    return k;
}
void check(const string &s){
    int parent[34], deg[34]{}, st[34], depth=0, size=0;
    for(char z:s){
        if(z=='('){
            int v=size++;
            if(v){
                int p=parent[v]=depth?st[depth-1]:0;
                deg[p]++;deg[v]++;
            }
            st[depth++]=v;
        }else if(z==')')--depth;
    }
    assert(size==n-2 && !depth);
    int cherries=0;
    for(int v=0;v<size;v++){
        assert(1<=deg[v]&&deg[v]<=3);
        cherries+=deg[v]==1;
    }
    histogram[cherries]++;
    const int m=(n+2)/6;
    assert(m==4||m==5);
    for(int trial=1;trial<=2000;trial++){
        int mask[34]{}, used[5]{}, k=0;
        U ids[34]={m==4?0x01010101ULL:0x0101010101ULL};
        string colors;
        for(int v=0;v<size;v++){
            if(v){
                int p=parent[v], best=5, num=0, allowed[5];
                for(int c=0;c<m;c++){
                    if(mask[p]>>c&1 || used[c]>best)continue;
                    if(used[c]<best){best=used[c];num=0;}
                    allowed[num++]=c;
                }
                if(!num)break;
                int c=allowed[rng()%num];
                colors+=char('0'+c);
                mask[p]|=1<<c;mask[v]=1<<c;
                ids[v]=(ids[p]&~(255ULL<<(8*c))) | (1ULL<<(8*c+(++used[c])));
            }
            for(int i=deg[v];i<3;i++) labels[k++]=ids[v];
        }
        if((int)colors.size()!=n-3)continue;
        assert(k==n);
        Edge edges[3]={{6,labels[1]|labels[2],labels[0]}, {2,labels[1],labels[0]|labels[2]}, {4,labels[2],labels[0]|labels[1]}};
        int ways=count_trees(edges,3);
        assert(ways>0);
        if(ways==1){
            Tree test;
            test.read(s,n); test.colors(colors);
            if(!test.proof() && !test.proof(true)){
                cerr<<"Stalled at "<<total+1<<" of "<<n<<" "<<s<<" "<<colors<<endl;
                continue;
            }
            attempts[trial]++;
            cout<<s<<" "<<colors<<"\n";
            ++total;
            return;
        }
    }
    cerr<<"NO WITNESS "<<s<<endl;
    exit(1);
}
int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    assert(argc==2); n=stoi(argv[1]);assert(n>=22&&n<=33);
    rooted[1]={"."};
    for(int r=2;r<=n/2;r++)
        for(int a=1;a<=r-a;a++)
            for(auto &x:rooted[a])for(auto &y:rooted[r-a])
                if(a!=r-a||x<=y)rooted[r].push_back("("+x+y+")");
    vector<string> byScore[17][17];
    for(int a=1;a<=n/2;a++)for(auto &x:rooted[a])byScore[a][score(x)].push_back(x);
    for(int a=1;a<=n/3;a++)for(int b=a;b<=(n-a)/2;b++){
        int c=n-a-b;
        if(2*c>=n)continue;
        for(auto &x:rooted[a])for(auto &y:rooted[b])if(a<b||x<=y){
            int left=n<=27?100:5-score(x)-score(y);
            for(int k=0;k<=min(16,left);k++)for(auto &z:byScore[c][k])
                if(b<c||y<=z)check("("+x+y+z+")");
        }
    }
    if(n%2==0)for(auto &x:rooted[n/2])for(auto &y:rooted[n/2])if(x<=y && (n<=27 || score(x)+score(y)<=5))check(x+"|"+y);
    cout.flush();assert(cout.good());
    cerr<<n<<" total "<<total<<" by cherries";
    for(int j=2;j<=n/2;j++)cerr<<" "<<histogram[j];
    cerr<<" trials";
    for(int t=1;t<=2000;t++)if(attempts[t])cerr<<" "<<t<<"="<<attempts[t];
    cerr<<endl;
}
