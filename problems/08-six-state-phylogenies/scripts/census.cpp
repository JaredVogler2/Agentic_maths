// Recreate all unlabelled shapes by leaf centroid; output one witness per tree.
// g++ -O3 -std=c++17 census.cpp -o census && ./census 24 > 24.txt
#define main stream_main
#include "insert.cpp"
#undef main
#include <algorithm>
#include <array>
#include <random>
#include <string>
#include <vector>
vector<string> rooted[16];
long long histogram[16]{}, attempts[201]{}, total=0;
mt19937 rng(918231);
void check(const string &s){
    int parent[30], deg[30]{}, st[30], depth=0, size=0;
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
    const int m=(n+1)/5;
    assert(m==4||m==5);
    for(int trial=1;trial<=200;trial++){
        int mask[30]{}, used[5]{}, k=0;
        U ids[30]={m==4?0x01010101ULL:0x0101010101ULL};
        string colors;
        for(int v=0;v<size;v++){
            if(v){
                int p=parent[v], best=4, num=0, allowed[5];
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
    assert(argc==2); n=stoi(argv[1]);assert(n>=19&&n<=28);
    rooted[1]={"."};
    for(int r=2;r<=n/2;r++)
        for(int a=1;a<=r-a;a++)
            for(auto &x:rooted[a])for(auto &y:rooted[r-a])
                if(a!=r-a||x<=y)rooted[r].push_back("("+x+y+")");
    for(int a=1;a<=n/3;a++)for(int b=a;b<=(n-a)/2;b++){
        int c=n-a-b;
        if(2*c>=n)continue;
        for(auto &x:rooted[a])for(auto &y:rooted[b])if(a<b||x<=y)
            for(auto &z:rooted[c])if(b<c||y<=z)check("("+x+y+z+")");
    }
    if(n%2==0)for(auto &x:rooted[n/2])for(auto &y:rooted[n/2])if(x<=y)check(x+"|"+y);
    cout.flush();assert(cout.good());
    cerr<<n<<" total "<<total<<" by cherries";
    for(int j=2;j<=n/2;j++)cerr<<" "<<histogram[j];
    cerr<<" trials";
    for(int t=1;t<=200;t++)if(attempts[t])cerr<<" "<<t<<"="<<attempts[t];
    cerr<<endl;
}
