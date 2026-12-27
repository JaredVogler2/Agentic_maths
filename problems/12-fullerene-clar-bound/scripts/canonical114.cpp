// Canonical embedded cubic C114 maps, with both orientations identified.
// Input: normalized one-byte planar_code. Output: exact sorted codes.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <cstring>
#include <vector>
#ifdef NDEBUG
#error assertions are required
#endif
using namespace std;
constexpr int N=114, D=3*N;
using Byte=unsigned char;
using Code=array<Byte,D>;
struct Graph {
    int head[D],rev[D],turn[2][D],len[D],root[120];
    void read(const Byte *b){
        for(int v=0;v<N;++v){
            assert(b[4*v+3]==0);
            for(int i=0;i<3;++i){
                int e=3*v+i;
                head[e]=int(b[4*v+i])-1;
                assert(head[e]>=0 && head[e]<N && head[e]!=v);
                for(int j=3*v;j<e;++j)assert(head[j]!=head[e]);
                turn[0][e]=3*v+(i+1)%3;
                turn[1][e]=3*v+(i+2)%3;
            }
        }
        for(int e=0;e<D;++e){
            int f=3*head[e];
            if(head[f]!=e/3)++f;
            if(head[f]!=e/3)++f;
            assert(head[f]==e/3);
            rev[e]=f;
        }
        // Each pentagon contributes five roots with that pentagon on
        // the chosen side. Include the reversed roots for reflection.
        fill_n(len,D,0);
        int t=0;
        for(int e=0;e<D;++e)if(!len[e]){
            int f=e,size=0,darts[6];
            do {
                assert(size<6 && !len[f]);
                darts[size++]=f;
                f=turn[0][rev[f]];
            } while(f!=e);
            assert(size==5 || size==6);
            for(int i=0;i<size;++i){
                int h=darts[i];
                len[h]=size;
                if(size==5){
                    assert(t<120);
                    root[t++]=h;
                    root[t++]=rev[h];
                }
            }
        }
        assert(t==120);
    }
    void try_root(int e,int side,Code &best)const{
        int q[N],count=1,pos=0;
        Byte label[N]={};
        label[e/3]=1;
        q[0]=e;
        bool smaller=false;
        for(int i=0;i<N;++i){
            assert(i<count);
            int f=q[i];
            for(int j=0;j<3;++j){
                int v=head[f];
                if(!label[v]){
                    assert(count<N);
                    q[count++]=rev[f];
                    label[v]=count;
                }
                if(!smaller){
                    if(label[v]>best[pos])return;
                    if(label[v]<best[pos])smaller=true;
                }
                best[pos++]=label[v];
                f=turn[side][f];
            }
        }
        assert(count==N && pos==D);
    }
    Code canonical()const{
        // A short invariant filters roots. Equal keys are all retained.
        Code best;
        best.fill(255);
        int keys[120],minimum=32;
        for(int i=0;i<120;++i){
            int f=root[i],s=i%2,key=0;
            for(int j=0;j<5;++j){
                key=2*key+len[s?f:rev[f]]-5;
                f=turn[s][rev[f]];
            }
            assert(f==root[i]);
            keys[i]=key;
            minimum=min(minimum,key);
        }
        for(int i=0;i<120;++i)if(keys[i]==minimum)
            try_root(root[i],i%2,best);
        assert(best[0]==2);
        return best;
    }
};
int main(int argc,char**argv){
    assert(argc==1);
    char header[15];
    assert(fread(header,1,15,stdin)==15 && !memcmp(header,">>planar_code<<",15));
    vector<Code> all;
    all.reserve(1008444);
    Byte b[4*N];
    int n;
    while((n=getchar())!=EOF){
        assert(n==N && fread(b,1,4*N,stdin)==4*N);
        Graph g;
        g.read(b);
        all.push_back(g.canonical());
    }
    assert(!ferror(stdin) && all.size()==1008444);
    sort(all.begin(),all.end());
    assert(adjacent_find(all.begin(),all.end())==all.end());
    for(const auto &code:all)assert(fwrite(code.data(),1,D,stdout)==D);
    assert(fflush(stdout)==0);
    fprintf(stderr,"%zu distinct canonical C114 maps\n",all.size());
    return 0;
}
