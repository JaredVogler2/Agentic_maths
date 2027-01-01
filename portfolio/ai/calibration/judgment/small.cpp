// Complete support check through k=8. See SUPPORT.md. C++17.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
using namespace std;

struct Trial {
    int k, target, den;
    int values[8]{}, ranks[8]{};
    uint64_t total=0, qualified=0;
    int cnt[9][42]{};

    void inspect(){
        ++qualified;
        int sum[256]{}, basis[8]{}, matrix[8][8]{};
        for(int j=0;j<k;++j)
            for(int z=0;z<1<<j;++z)sum[z+(1<<j)]=sum[z]+values[j];
        int rank=0;
        for(int mask=1;mask<1<<k;++mask) if(sum[mask]==target){
            if(target==4){
                // Rational rank using at most five rows and columns.
                int v[8]{};
                for(int i=0;i<k;i++)v[i]=(mask>>i)&1;
                for(int i=k-1;i>=0;--i)if(v[i]){
                    if(matrix[i][i]){
                        const int a=v[i], b=matrix[i][i];
                        for(int j=0;j<=i;j++)v[j]=b*v[j]-a*matrix[i][j];
                    } else {
                        for(int j=0;j<=i;j++)matrix[i][j]=v[j];
                        ++rank;
                        break;
                    }
                }
            }else{
                int x=mask;
                for(int j=k-1;j>=0;--j)if(x&(1<<j)){
                    if(basis[j])x^=basis[j];
                    else{basis[j]=x; ++rank; break;}
                }
            }
        }
        if(rank==k){cerr<<"Full rank found\n";exit(3);}
        ++ranks[rank];
    }

    void visit(int j,int minimum,int rest){
        if(j==k-1){
            if(rest<minimum||rest>target)return;
            ++total;
            if(cnt[j][target]+cnt[j][target-rest]<k)return;
            values[j]=rest;
            inspect();
            return;
        }
        const int a=max(minimum,rest-(k-j-1)*target);
        for(int x=a;x<=rest/(k-j);++x){
            values[j]=x;
            for(int t=0;t<=target;t++)cnt[j+1][t]=cnt[j][t]+(t<x?0:cnt[j][t-x]);
            visit(j+1,x,rest-x);
        }
    }

    void run(){
        cnt[0][0]=1;
        visit(0,1,den);
        cout<<k<<' '<<target<<' '<<den<<' '<<total<<' '<<qualified;
        for(int j=0;j<k;j++)cout<<' '<<ranks[j];
        cout<<'\n';
    }
};

int main(){
    Trial{4,3,8}.run();
    Trial{5,4,11}.run();
    for(int m=25;m<=41;m+=4)Trial{8,m,(11*m+1)/4}.run();
}
