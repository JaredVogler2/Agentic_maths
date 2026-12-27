// Fixed observation times. Exhaust threshold tuples using exact
// continuation-cost pruning. Usage: ./cutoffs multipliers.txt < retained.txt
#include <array>
#include <algorithm>
#include <cassert>
#include <fstream>
#include <iostream>
#include <gmpxx.h>
using namespace std;
using Z=mpz_class;
constexpr int M=120;
using Row=array<Z,M>;
int p,N,A,B;
Z T,best,loss_limit;
array<int,5> times,cut;
array<Row,5> w0,w1,cont;
long long visits[5]={};
Z optimum[11],common;
int winners[11]={};
void add_product(Z& z,const Z& a,const Z& b){
    mpz_addmul(z.get_mpz_t(),a.get_mpz_t(),b.get_mpz_t());
}
// All probabilities and costs in this schedule are scaled by T=20^N.
void prepare(){
    mpz_ui_pow_ui(T.get_mpz_t(),20,N);
    // Ceiling on conversion from the shared scale preserves strict tests.
    Z quantum=common/T;
    best=(optimum[p]+quantum-1)/quantum;
    loss_limit=best+(A+B)*(T/10);
    Row cur;
    Z n0=T,n1=T;
    for(int k=0,prev=0;k<5;k++){
        int n=times[k];
        while(prev<n){
            n0=(n0/20)*(20-p); n1=(n1/20)*(17-p); prev++;
        }
        w0[k][0]=n0; w1[k][0]=n1;
        for(int j=1;j<=n;j++){
            w0[k][j]=w0[k][j-1]*p/(20-p);
            w1[k][j]=w1[k][j-1]*(p+3)/(17-p);
        }
    }
    for(int k=4;k>=0;k--){
        int n=times[k],next=k==4?n:times[k+1];
        for(int t=next-1;t>=n;t--)
            for(int j=0;j<=t;j++)cur[j]+=cur[j+1];
        for(int j=0;j<=n;j++){
            if(k==4)cont[k][j]=A*w0[k][j];
            else cont[k][j]=cur[j]+(next-n)*w0[k][j];
            Z stop=B*w1[k][j];
            cur[j]=min(stop,cont[k][j]);
        }
    }
}
// paths counts histories surviving the earlier looks. en includes all
// costs through this look, beta includes prior futility terminations.
void visit(int k,const Row& paths,const Z& en,const Z& beta){
    visits[k]++;
    int n=times[k], prev=k?times[k-1]:0, lo=k?cut[k-1]:0;
    const int hi=min(n-1,lo+n-prev);
    Z cost=en+B*beta,reach=0,miss=beta;
    for(int j=lo;j<=n;j++){
        add_product(cost,paths[j],cont[k][j]);
        add_product(reach,paths[j],w0[k][j]);
    }
    for(int r=lo;r<=hi;r++){
        cut[k]=r;
        add_product(miss,paths[r],w1[k][r]);
        if(10*miss>T)break;
        reach-=paths[r]*w0[k][r];
        if(k==4){
            if(10*reach>T)continue;
            assert(en<best);
            optimum[p]=en*(common/T);
            winners[p]++;
            best=en;
            loss_limit=en+(A+B)*(T/10);
            cout<<p<<" "<<N<<" "<<mpq_class(en,T).get_d();
            for(int u=0;u<=4;u++)cout<<" "<<cut[u]<<"/"<<times[u];
            cout<<endl;
            return;
        }
        cost+=paths[r]*(B*w1[k][r]-cont[k][r]);
        if(cost>=loss_limit)continue;
        int next=times[k+1];
        Z en2=en+(next-n)*reach;
        if(en2>=best)continue;
        Row child{};
        for(int j=r+1;j<=n;j++)child[j]=paths[j];
        for(int u=n+1;u<=next;u++)
            for(int j=u;j>r+1;j--)child[j]+=child[j-1];
        visit(k+1,child,en2,miss);
    }
}
int main(int argc,char** argv){
    assert(argc==2);
    ifstream file(argv[1]); assert(file);
    int alpha[11][M]={},beta[11][M]={};
    while(file>>p>>N>>A>>B){
        assert((p==8||p==10)&&N>=69&&N<=(p==8?116:114));
        alpha[p][N]=A; beta[p][N]=B;
    }
    mpz_ui_pow_ui(common.get_mpz_t(),20,116);
    optimum[8]=common*46189000/1000000;
    optimum[10]=common*44784300/1000000;
    int bound,count=0;
    cout.precision(13);
    while(cin>>p>>N>>times[0]>>times[1]>>times[2]>>times[3]>>bound){
        assert((p==8||p==10)&&69<=N&&N<=(p==8?116:114));
        assert(0<times[0] && times[0]<times[1] && times[1]<times[2]
               && times[2]<times[3] && times[3]<N);
        times[4]=N;
        A=alpha[p][N]; B=beta[p][N];
        count++;
        // Keep records in the previous filter's deterministic order.
        if(common*bound>=optimum[p]*1000000)continue;
        prepare();
        Row first{};
        first[0]=1;
        for(int i=1;i<=times[0];i++)
            for(int j=i;j>0;j--)first[j]+=first[j-1];
        visit(0,first,T*times[0],0);
    }
    assert(count==8611 && winners[8] && winners[10]);
    cout<<"schedules "<<count<<" visited nodes by look";
    for(auto x:visits)cout<<" "<<x;
    cout<<"\n";
    for(int key:{8,10}){
        mpq_class val(optimum[key],common);
        val.canonicalize();
        cout<<key<<" optimum "<<val<<"\n";
    }
}
