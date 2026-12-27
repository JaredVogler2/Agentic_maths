// Reuse the archived search, serialize a proof independently of the checker.
#define main earlier_main
#include "clar_sweep.cpp"
#undef main
int main(int argc,char **argv){
    // Input order affects runtime. A third argument asks for extra
    // restart positions when working with the fullgen stream.
    assert(argc==2 || argc==3);
    int n=atoi(argv[1]);
    assert(n>=82 && n<128 && n%2==0);
    char header[15];
    assert(fread(header,1,15,stdin)==15 && !memcmp(header,">>planar_code<<",15));
    int c;
    Graph g;
    Mask all=bit(n)-1;
    while((c=getchar())!=EOF){
        assert(c==n);
        g.read(n);
        bool ok=false;
        int attempts=argc==2?10:n+1;
        for(int r=0;r<attempts && !ok;r++){
            g.start=(r*17)%n;
            g.budget=(r+1==attempts ? ~0ULL : g.visits+300);
            ok=g.solve(all,n,g.target,0);
        }
        assert(ok);
        // One byte per vertex. Equal bytes must form a matching edge or a face.
        unsigned char labels[128];
        memset(labels,255,sizeof(labels));
        for(int j=0;j<n/2-2*g.target;j++)
            for(Mask x=g.path[j];x;x&=x-1)labels[first(x)]=j;
        assert(fwrite(labels,1,n,stdout)==size_t(n));
    }
    assert(!ferror(stdin)&&!fflush(stdout));
}
