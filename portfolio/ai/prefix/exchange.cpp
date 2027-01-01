// No optimum or trace result is an input. Evaluate one or n block exchanges.
#include <algorithm>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <utility>
#include <vector>
using namespace std;
namespace {
constexpr int N=12;
int n,h[N],t[N][N];
using Order=vector<int>;
using Cost=pair<int,int>; // delay then work

Cost cost(const Order& jobs) {
    int previous=-1,work=0,delay=0;
    for (int v:jobs) {
        work += h[v]-(previous<0?0:t[previous][v]);
        delay += work;
        previous=v;
    }
    return {delay,work};
}

struct Group { Order ids; int w, label; };
Group start(const Order& jobs,int at) {
    if(jobs.size()==1) return {Order(1,jobs.front()),h[jobs.front()]-at,jobs.front()};
    int depth=h[jobs.front()];
    for(int v:jobs) depth=min(depth,t[v][jobs.front()]);
    vector<Group> kids;
    int w=depth-at;
    for(int i:jobs) {
        bool visited=false;
        Order group;
        for(int j:jobs) {
            if (t[i][j]>depth || i==j) {
                group.push_back(j);
                if (j<i) visited=true;
            }
        }
        if(!visited) {
            if (group.size()>=jobs.size()) throw runtime_error("bad prefix matrix");
            kids.push_back(start(group,depth));
            w+=kids.back().w;
        }
    }
    sort(kids.begin(),kids.end(),[](const Group& a,const Group& b){
        int x=a.w*int(b.ids.size()), y=b.w*int(a.ids.size());
        if(x!=y) return x<y;
        return a.label<b.label;
    });
    Order out;
    for(const auto& child:kids) for(int v:child.ids) out.push_back(v);
    return {move(out),w,jobs.front()};
}

void improve() {
    Order all(n);
    iota(all.begin(),all.end(),0);
    auto root=start(all,0);
    Order p=root.ids;
    auto initial=cost(p);
    if (int(p.size())!=n || initial.second!=root.w) throw runtime_error("bad initial work");
    Cost first=initial,now=initial;
    int steps=0;
    for(int pass=0;pass<n;pass++) {
        Cost best=now;
        Order choice;
        for (int i=0;i<n-1;i++) for(int j=i+1;j<n;j++) for(int k=j+1;k<=n;k++) {
            auto candidate=p;
            rotate(candidate.begin()+i,candidate.begin()+j,candidate.begin()+k);
            auto c=cost(candidate);
            if(c.first<now.first && 100*c.second<=101*initial.second && c<best){
                best=c;
                choice=move(candidate);
            }
        }
        if (choice.empty()) break;
        steps++;
        p.swap(choice);
        now=best;
        if(pass==0) first=now;
    }
    cout<<initial.first<<' '<<initial.second<<' '<<first.first<<' '<<first.second
        <<' '<<now.first<<' '<<now.second<<' '<<steps<<'\n';
}
}
int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int a,b;
    while(cin>>n>>a>>b) {
        if(n<1 || n>N) return 2;
        for(int i=0;i<n;i++){
            if(!(cin>>h[i]) || h[i]<=0 || h[i]>100000) return 2;
            t[i][i]=h[i];
        }
        for(int i=0;i<n;i++) for(int j=0;j<i;j++) {
            if(!(cin>>t[i][j]) || t[i][j]<0 || t[i][j]>min(h[i],h[j])) return 2;
            t[j][i]=t[i][j];
        }
        improve();
    }
    return cin.eof()?0:2;
}
