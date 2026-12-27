// Standalone certificate checker. No search code or shared headers.
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#ifdef NDEBUG
#error Enable assertions
#endif
int main(int argc, char**argv) {
    assert(argc==5);
    int n=atoi(argv[1]), want=atoi(argv[2]), goal=(n-11)/10;
    assert(n>=82 && n<128 && n%2==0 && want>0);
    FILE *graph=fopen(argv[3],"rb"), *proof=fopen(argv[4],"rb");
    assert(graph && proof);
    char magic[16]={};
    assert(fread(magic,1,15,graph)==15 && !strcmp(magic,">>planar_code<<"));
    unsigned char nbr[128][4], part[128];
    for(int record=0;record<want;record++){
        assert(getc(graph)==n);
        assert(fread(nbr,4,n,graph)==size_t(n));
        assert(fread(part,1,n,proof)==size_t(n));
        int sizes[128]={}, group[128][6], groups=n/2-2*goal;
        for(int i=0;i<n;i++){
            int h=part[i];
            assert(h<groups && sizes[h]<6);
            group[h][sizes[h]++]=i;
            assert(nbr[i][3]==0);
            for(int j=0;j<3;j++){
                int v=nbr[i][j]-1;
                assert(v>=0 && v<n && v!=i && nbr[i][j]!=nbr[i][(j+1)%3]);
                assert(nbr[v][0]==i+1 || nbr[v][1]==i+1 || nbr[v][2]==i+1);
            }
        }
        int hex=0;
        for(int h=0;h<groups;h++){
            auto a=group[h];
            if(sizes[h]==2){
                assert(nbr[a[0]][0]==a[1]+1 || nbr[a[0]][1]==a[1]+1 || nbr[a[0]][2]==a[1]+1);
                continue;
            }
            assert(sizes[h]==6);
            // Walk the boundary in reverse rotation from each possible start.
            bool valid=false;
            for(int j=0;j<3 && !valid;j++){
                int u=a[0],v=nbr[u][j]-1, visited[6]={u}, t=1;
                for(;t<6;t++){
                    if(part[v]!=h)break;
                    int b=0;
                    while(b<t && visited[b]!=v)b++;
                    if(b!=t)break;
                    visited[t]=v;
                    int back=0;
                    while(nbr[v][back]!=u+1)++back;
                    u=v;v=nbr[u][(back+2)%3]-1;
                }
                if(t==6 && v==visited[0] && nbr[v][(j+1)%3]==u+1)valid=true;
            }
            assert(valid);
            ++hex;
        }
        assert(hex==goal);
    }
    assert(getc(graph)==EOF && getc(proof)==EOF && !ferror(graph) && !ferror(proof));
    printf("%d %d %d PASS\n",n,goal,want);
}
