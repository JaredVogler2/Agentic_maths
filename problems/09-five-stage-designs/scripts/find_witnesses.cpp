// Candidate generation only. The separate Python program uses integer
// arithmetic to verify every retained design. No global EN claim.
// A and B store cumulative sizes and cutoffs. Alive paths have weight
// a[i] under the null and b[i] under the alternative at success count i.
#include <algorithm>
#include <iostream>
#include <array>
#include <cmath>
using namespace std;
double p[2],tail[2][125][125],best;
int refn[5],refr[5],A[5],B[5],width;
bool fixed_n;
using V=array<double,125>;
void probe(V a,V b,int prev,int old,int stage,double en,double alive){
 int lo=max(prev+1,refn[stage]-width),hi=refn[stage]+width;
 if(stage==4&&fixed_n)lo=hi=refn[stage];
 for(int n=prev+1;n<=hi;n++){
    double e=en+alive*(n-prev);
    if(e>=best)return;
    if(stage<4){
       for(int i=n;i>old;i--){
          a[i]=a[i]*(1-p[0])+(i?a[i-1]*p[0]:0);
          b[i]=b[i]*(1-p[1])+(i?b[i-1]*p[1]:0);
       }
    }
    if(n<lo)continue;
    int mid=refr[stage]+round((n-refn[stage])*(p[0]+.075));
    A[stage]=n;
    for(int r=max({0,old,mid-1});r<=min(mid+1,max(0,old)+n-prev);r++){
       // The terminal stage needs only a binomial upper-tail lookup.
       if(stage==4){
          double x=0,y=0;
          for(int i=old+1;i<=prev;i++){
             int threshold=max(0,r+1-i);
             x+=a[i]*tail[0][n-prev][threshold];
             y+=b[i]*tail[1][n-prev][threshold];
          }
          if(x<=.100000000001&&y>=.899999999999){
             best=e;
             B[4]=r;
             cout<<p[0]<<" "<<fixed_n<<" "<<best;
             for(int j=0;j<5;j++)cout<<" "<<B[j]<<"/"<<A[j];
             cout<<endl;
             return;
          }
       }else{
          V u=a,v=b;
          for(int i=old+1;i<=r;i++)u[i]=v[i]=0;
          double x=0,y=0;
          for(int i=r+1;i<=n;i++){x+=u[i];y+=v[i];}
          if(y<.8999999999)break;
          B[stage]=r;
          probe(u,v,n,r,stage+1,e,x);
       }
    }
 }
}
void search(double q,bool fix,array<int,5> N,array<int,5> R,double start,int w){
 p[0]=q;p[1]=q+.15;fixed_n=fix;best=start;width=w;
 for(int i=0;i<5;i++){refn[i]=N[i];refr[i]=R[i];}
 for(int j=0;j<2;j++){
   auto T=tail[j];
   for(int n=0;n<120;n++){
      T[n][0]=1;
      for(int i=1;i<=n;i++)T[n][i]=(1-p[j])*T[n-1][i]+p[j]*T[n-1][i-1];
   }
 }
 probe({1},{1},0,-1,0,0,1);
}
int main(){
 cout.precision(10);
 search(.3,true,{29,42,53,62,69},{7,12,17,21,25},48.92,6);
 search(.5,true,{31,43,55,65,72},{13,20,28,34,41},53.52,6);
 search(.4,false,{19,33,48,66,89},{6,12,20,29,40},46.34,6);
 search(.5,false,{19,33,48,66,89},{8,16,25,36,49},45.11,6);
}
