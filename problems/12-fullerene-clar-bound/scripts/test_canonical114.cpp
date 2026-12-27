// Re-label, locally rotate, and globally reflect a sample of maps.
// The full comparison uses both complete streams without sampling.
#define main census_main
#include "canonical114.cpp"
#undef main
#include <numeric>
#include <random>
int main(){
    char header[15];
    assert(fread(header,1,15,stdin)==15 && !memcmp(header,">>planar_code<<",15));
    mt19937 rng(1142026);
    Byte orig[4*N], changed[4*N]={};
    int perm[N];
    iota(perm,perm+N,0);
    for(int i=0;i<1024;++i){
        assert(getchar()==N && fread(orig,1,4*N,stdin)==4*N);
        Graph g;
        g.read(orig);
        Code c=g.canonical();
        for(int sign:{-1,1}){
            shuffle(perm,perm+N,rng);
            for(int v=0;v<N;++v){
                int rot=rng()%3;
                for(int j=0;j<3;++j)
                    changed[4*perm[v]+j]=perm[orig[4*v+(rot+sign*j+3)%3]-1]+1;
            }
            Graph h;
            h.read(changed);
            assert(h.canonical()==c);
        }
    }
    puts("PASS. 1024 records, both orientations, randomized local rotations and vertex relabellings.");
}
