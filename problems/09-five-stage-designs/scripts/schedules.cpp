// All schedules passing the dual lower bounds. Fixed-point arithmetic
// rounds every expectation down. Compile with GCC, link GMP.
#include <array>
#include <cassert>
#include <vector>
#include <algorithm>
#include <iostream>
#include <gmpxx.h>
using namespace std;
using I=long long;
using Wide=__int128;
using Z=mpz_class;
constexpr I K=1000000000L, M=120, INF=2000000*K;
using Row=array<I,M>;
using Table=array<Row,M>;
int p,n,a,b;
I limit;
Table stop,prob,t4,t3,t2;
void init() {

  // Form exact likelihoods and binomial weights, then round down.
  for(int i=0;i<=n;i++){
    Z w=1,den=1;
    for(int k=0;k<i;k++)den*=20;
    for(int j=0;j<=i;j++){
      Z x=1,y=b;
      for(int k=0;k<i;k++){x*=k<j?p:20-p;y*=k<j?p+3:17-p;}
      Z ratio=(y*long(K))/x;
      stop[i][j]=ratio>=long(INF)?INF:ratio.get_si();
      Z each=x*w*long(K)/den;
      prob[i][j]=each.get_si();
      w=w*(i-j)/(j+1);
    }
  }
  if(n==69){
      // All smaller horizons embed into 69 by ignoring later responses.
      Z w=1,loss=0,total=1;
      for(int k=0;k<n;k++)total*=20;
      for(int j=0;j<=n;j++){
          Z x=a,y=b;
          for(int k=0;k<n;k++){x*=k<j?p:20-p;y*=k<j?p+3:17-p;}
          loss+=w*min(x,y);
          w=w*(n-j)/(j+1);
      }
      assert(10*loss>total*(a+b));
      cerr<<p<<" N<=69 excluded by weighted testing errors"<<endl;
  }
}
inline void back(Row &x,int i){
 if(p==8){
    for(int j=0;j<=i;j++)x[j]=(x[j]*3+x[j+1]*2)/5;
 } else {
    for(int j=0;j<=i;j++)x[j]=(x[j]+x[j+1])/2;
 }
}
inline void relax(Row &dst,const Row &x,int i,int next){
 for(int j=0;j<=i;j++)dst[j]=min(dst[j],x[j]+(next-i)*K);
}
void adaptive(const Table &src,Table &dst,int last){
 dst=stop;
 for(int s=last;s>=2;s--){
   Row x=src[s];
   for(int i=s-1;i>=1;i--){back(x,i);relax(dst[i],x,i,s);}
 }
}
I best;
long long kept,pc2,pc3;
using Saved=array<vector<int>,M>;
Saved saved2;
array<Saved,M> saved3;
void test(int s,const Row &y,int m,int t){
 int low=1;
 if(m && t){
   if(saved3[m][s].empty())return;
   low=saved3[m][s].back();
 } else if(m){
   if(saved2[s].empty())return;
   low=saved2[s].back();
 }
 Row x=y;
 for(int i=s-1;i>=low;i--){
    back(x,i);
    Wide v=0;
    for(int j=0;j<=i;j++) v+=Wide(prob[i][j])*min(stop[i][j],x[j]+(s-i)*K);
    I cost=I(v/K)+i*K-(a+b)*(K/10);
    if(cost>=limit)continue;
    if(!m){saved2[s].push_back(i);pc2++;}
    else if(!t){saved3[m][s].push_back(i);pc3++;}
    else{
       best=min(best,cost);
       kept++;
       cout<<p<<" "<<n<<" "<<i<<" "<<s<<" "<<m<<" "<<t<<" "<<cost/1000<<"\n";
    }
 }
}
void solve(){
 init();
 limit=(p==8?46189000LL:44784300LL)*1000;
 best=limit;
 kept=pc2=pc3=0;
 saved2={};saved3={};
 Row x;
 for(int j=0;j<=n;j++)x[j]=min(stop[n][j],a*K);
 t4=stop;
 for(int i=n-1;i>=1;i--){back(x,i);relax(t4[i],x,i,n);}
 adaptive(t4,t3,n-1);
 adaptive(t3,t2,n-2);
 for(int s=2;s<=n-3;s++)test(s,t2[s],0,0);
 for(int m=3;m<=n-2;m++){
    x=t3[m];
    for(int s=m-1;s>=2;s--){
       back(x,s);
       if(saved2[s].empty())continue;
       Row y=stop[s];relax(y,x,s,m);
       test(s,y,m,0);
    }
 }
 for(int t=4;t<=n-1;t++){
    x=t4[t];
    for(int m=t-1;m>=3;m--){
       back(x,m);
       Row y=stop[m];relax(y,x,m,t);
       for(int s=m-1;s>=2;s--){
          back(y,s);
          if(saved3[m][s].empty())continue;
          Row z=stop[s];relax(z,y,s,m);
          test(s,z,m,t);
       }
    }
 }
 cerr<<p<<" "<<n<<" "<<best/1000<<" "<<kept<<" "<<pc2<<" "<<pc3<<endl;
}
int main(){
 int expected=116,group=8;
 while(cin>>p>>n>>a>>b){
    assert((p==8||p==10)&&n>=5&&n<M&&a>=0&&a<=1000000&&b>=0&&b<=1000000);
    assert(n==expected && p==group);
    solve();
    if(n==69 && group==8){group=10; expected=114;}
    else --expected;
 }
 assert(cin.eof() && expected==68 && group==10);
}
