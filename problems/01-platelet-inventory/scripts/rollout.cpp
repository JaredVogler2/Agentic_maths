// Eight-day model. Each State stores ages 1..7, oldest first.
#include <algorithm>
#include <array>
#include <cmath>
#include <unordered_map>
using namespace std;
using State = array<int,7>;
using Key = long long;
Key code(int day, State s) {
    Key z=day;
    for(int x:s)z=z*21+x;
    return z;
}
struct Model {
    int setup,expiry,fix;
    double *coef,*vf,*cdf;
    int *demands;
    int samples[21][100][8]{};
    unordered_map<Key,int> decisions;
    void fill(int q,double* u,int* out){
        for(int i=0;i<q;i++){
            int j=0;
            while(j<7 && u[i]>cdf[8*q+j]) j++;
            ++out[j];
        }
    }
    double estimate(State s,int day){
        int total=0;
        double* b=coef+16*day;
        double value=b[0];
        for(int j=0;j<7;j++){
            int x=s[6-j];
            total+=x;
            value+=(b[2+2*j]+b[3+2*j]*x)*x;
        }
        return value+b[1]*vf[21*day+total];
    }
    int update(State& s,int d,int* y,int q){
        int left=0,exp=0;
        for(int j=0;j<8;j++){
            int z=(j==7?0:s[j])+y[j];
            int rem=max(0,z-d);
            d=max(0,d-z);
            left+=rem;
            if(j==0)exp=rem;
            else s[j-1]=rem;
        }
        return (q>0)*setup+left+d*20+expiry*exp;
    }
    int choose(State s,int day){
        auto key=code(day,s);
        auto it=decisions.find(key);
        if(it!=decisions.end()) return it->second;
        int cap=20;
        for(int x:s)cap-=x;
        double best=1e100;
        int action=0;
        for(int q=0;q<=cap;q++){
            double cost=0;
            for(int k=0;k<100;k++){
                State tmp=s;
                int now=update(tmp,demands[100*day+k],samples[q][fix?k:7],q);
                cost+=now+.95*estimate(tmp,(day+1)%7);
            }
            if(cost<best){action=q;best=cost;}
        }
        decisions.emplace(key,action);
        return action;
    }
};
// Arrays passed as contiguous int32 / float64, initialized by train_m8.py.
extern "C" void run(int setup,int expiry,int fix,double* coef,double* vf,
        double* cdf,int* demands,double* u,int* starts,int* explore_d,double* explore_u,
        int* exploit_d,double* exploit_u,int* eval_d,double* eval_u,
        int* states,double* values,int* count,double* out,int train){
    Model m{setup,expiry,fix,coef,vf,cdf,demands};
    for(int q=0;q<=20;q++)
        for(int k=0;k<100;k++)m.fill(q,u+20*k,m.samples[q][k]);
    unordered_map<Key,int> seen;
    *count=0;
    auto path=[&](State s,int day,int* d,double* w,bool collect){
        double cost=0;
        for(int t=0;t<100;t++){
            if(collect && seen.emplace(code(day,s),1).second){
                int* dst=states+8*(*count)++;
                dst[0]=day;
                copy(s.begin(),s.end(),dst+1);
            }
            int q=m.choose(s,day);
            int y[8]{};
            m.fill(q,w+20*t,y);
            cost+=pow(.95,t)*m.update(s,d[t],y,q);
            day=(day+1)%7;
        }
        return cost;
    };
    for(int i=0;i<200;i++)out[i]=path({},0,eval_d+100*i,eval_u+2000*i,false);
    if(!train)return;
    for(int i=0;i<30;i++){
        State s;
        copy_n(starts+8*i+1,7,s.begin());
        path(s,starts[8*i],explore_d+100*i,explore_u+2000*i,true);
    }
    for(int i=0;i<*count;i++){
        int day=states[8*i];
        State s;
        copy_n(states+8*i+1,7,s.begin());
        double val=0;
        for(int j=0;j<30;j++)
            val+=path(s,day,exploit_d+100*(day*30+j),exploit_u+2000*j,false);
        values[i]=val/30;
    }
}
