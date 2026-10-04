/* Blind replicator: exact convex hull (facets) of 10 rational points in R^4,
   via GMP integer Bareiss determinants; validation as simplicial 3-sphere;
   canonical form of the facet complex (flag-BFS relabeling, lexicographic min).
   GMP header absent on this machine -> minimal hand-written prototypes. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { int a; int s; void *d; } mpz_struct; typedef mpz_struct mpz_t[1];
void __gmpz_init(mpz_t); void __gmpz_clear(mpz_t); int __gmpz_set_str(mpz_t,const char*,int);
void __gmpz_set(mpz_t,const mpz_t); void __gmpz_mul(mpz_t,const mpz_t,const mpz_t);
void __gmpz_sub(mpz_t,const mpz_t,const mpz_t); void __gmpz_divexact(mpz_t,const mpz_t,const mpz_t);
void __gmpz_lcm(mpz_t,const mpz_t,const mpz_t); void __gmpz_set_ui(mpz_t,unsigned long);
#define SGN(z) ((z)->s<0?-1:((z)->s>0))
#define NP 10
#define DIM 5
static mpz_t P[NP][DIM];
static mpz_t M[DIM][DIM], t1, t2, prevp;
static int detsign(const int *idx){
  for(int i=0;i<DIM;i++)for(int j=0;j<DIM;j++)__gmpz_set(M[i][j],P[idx[i]][j]);
  int sg=1; __gmpz_set_ui(prevp,1);
  for(int k=0;k<DIM-1;k++){
    if(SGN(M[k][k])==0){int r=-1;for(int i=k+1;i<DIM;i++)if(SGN(M[i][k])){r=i;break;}
      if(r<0)return 0; for(int j=0;j<DIM;j++){mpz_struct tmp=M[k][j][0];M[k][j][0]=M[r][j][0];M[r][j][0]=tmp;} sg=-sg;}
    for(int i=k+1;i<DIM;i++)for(int j=k+1;j<DIM;j++){
      __gmpz_mul(t1,M[i][j],M[k][k]); __gmpz_mul(t2,M[i][k],M[k][j]); __gmpz_sub(t1,t1,t2);
      __gmpz_divexact(M[i][j],t1,prevp);}
    __gmpz_set(prevp,M[k][k]);
  }
  return sg*SGN(M[DIM-1][DIM-1]);
}
static int popc(int x){return __builtin_popcount(x);}
/* canonical form */
static int nf; static int F[64];
static int code[64], best[64];
static int nbr(int f,int ridge){ for(int g=0;g<nf;g++) if(g!=f && (F[g]&ridge)==ridge) return g; return -1;}
static int NB[64][4]; static int OPP[64][4]; /* neighbor across ridge opposite vertex OPP */
static void canon(void){
  int have=0;
  for(int f0=0;f0<nf;f0++){
    int vs[4],c=0; for(int v=0;v<NP;v++) if(F[f0]>>v&1) vs[c++]=v;
    int perm[24][4],np=0;
    for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int cc=0;cc<4;cc++)for(int d=0;d<4;d++)
      if(a!=b&&a!=cc&&a!=d&&b!=cc&&b!=d&&cc!=d){perm[np][0]=vs[a];perm[np][1]=vs[b];perm[np][2]=vs[cc];perm[np][3]=vs[d];np++;}
    for(int p=0;p<24;p++){
      int lab[NP]; for(int v=0;v<NP;v++)lab[v]=-1; int nl=0;
      for(int i=0;i<4;i++)lab[perm[p][i]]=nl++;
      int vis[64]={0}, q[64],qh=0,qt=0; q[qt++]=f0; vis[f0]=1;
      while(qh<qt){int f=q[qh++];
        /* vertices of f ordered by label */
        int ord[4],c2=0; for(int L=0;L<nl&&c2<4;L++) for(int v=0;v<NP;v++) if(lab[v]==L && (F[f]>>v&1)) ord[c2++]=v;
        for(int i=0;i<4;i++){ int v=ord[i]; int g=-1; for(int j=0;j<4;j++) if(OPP[f][j]==v) g=NB[f][j];
          int nv = F[g] & ~F[f]; int w=__builtin_ctz(nv); if(lab[w]<0) lab[w]=nl++;
          if(!vis[g]){vis[g]=1;q[qt++]=g;} }
      }
      for(int g=0;g<nf;g++){int m=0;for(int v=0;v<NP;v++) if(F[g]>>v&1) m|=1<<lab[v]; code[g]=m;}
      /* sort codes */
      for(int i=1;i<nf;i++){int x=code[i],j=i-1;while(j>=0&&code[j]>x){code[j+1]=code[j];j--;}code[j+1]=x;}
      if(!have || memcmp(code,best,sizeof(int)*nf)<0){memcpy(best,code,sizeof(int)*nf);have=1;}
    }
  }
}
int main(int argc,char**argv){
  int npts = NP; (void)npts;
  for(int i=0;i<NP;i++)for(int j=0;j<DIM;j++)__gmpz_init(P[i][j]);
  for(int i=0;i<DIM;i++)for(int j=0;j<DIM;j++)__gmpz_init(M[i][j]);
  __gmpz_init(t1);__gmpz_init(t2);__gmpz_init(prevp);
  mpz_t num[4],den[4],L; for(int i=0;i<4;i++){__gmpz_init(num[i]);__gmpz_init(den[i]);} __gmpz_init(L);
  static char line[1<<20]; int modk = argc>2?atoi(argv[1]):1, rem = argc>2?atoi(argv[2]):0; long ln=0;
  int npt_expected = argc>3?atoi(argv[3]):NP;
  while(fgets(line,sizeof line,stdin)){
    ln++; if((ln-1)%modk!=rem) continue;
    char name[64]; char *p=strchr(line,':'); *p=0; strcpy(name,line); p++;
    int npt=0; char buf[4096];
    while(*p && npt<NP){
      while(*p && *p!='[') p++; if(!*p)break; p++; if(*p=='[') p++;
      for(int c=0;c<4;c++){ while(*p==' ')p++; int b=0; while(*p!=','&&*p!=']') buf[b++]=*p++; buf[b]=0; p++;
        char *sl=strchr(buf,'/'); if(sl){*sl=0;__gmpz_set_str(num[c],buf,10);__gmpz_set_str(den[c],sl+1,10);} else {__gmpz_set_str(num[c],buf,10);__gmpz_set_ui(den[c],1);} }
      __gmpz_set_ui(L,1); for(int c=0;c<4;c++)__gmpz_lcm(L,L,den[c]);
      __gmpz_set(P[npt][0],L);
      for(int c=0;c<4;c++){__gmpz_divexact(t1,L,den[c]);__gmpz_mul(P[npt][c+1],t1,num[c]);}
      npt++;
    }
    if(npt!=npt_expected){fprintf(stderr,"parse error %s npt=%d\n",name,npt);return 1;}
    int n=npt;
    /* chirotope */
    static signed char chi[1<<NP]; int cnt0=0;
    for(int m=0;m<(1<<n);m++) if(popc(m)==5){int idx[5],c=0;for(int v=0;v<n;v++)if(m>>v&1)idx[c++]=v; chi[m]=detsign(idx); if(!chi[m])cnt0++;}
    nf=0;
    for(int m=0;m<(1<<n);m++) if(popc(m)==4){int s=0,ok=1;
      for(int v=0;v<n;v++) if(!(m>>v&1)){int c=chi[m|1<<v]; /* sign relative orientation: det with v inserted at sorted position; parity fix */
          int pos=popc(m&((1<<v)-1)); if((4-pos)&1) c=-c; /* move v to last column */
          if(c==0){ok=0;break;} if(s==0)s=c; else if(s!=c){ok=0;break;} }
      if(ok){ if(nf>=64){fprintf(stderr,"too many facets\n");return 1;} F[nf++]=m; } }
    /* validation */
    int bad=0, allv=0; for(int f=0;f<nf;f++) allv|=F[f]; if(allv!=(1<<n)-1) bad|=1;
    int f1=0,f2=0;
    for(int m=0;m<(1<<n);m++){int pc=popc(m); if(pc==2||pc==3){int c=0; for(int f=0;f<nf;f++) if((F[f]&m)==m)c++;
        if(pc==3){ if(c) f2++; if(c!=0&&c!=2) bad|=2; } if(pc==2&&c) f1++; }}
    if(n-f1+f2-nf!=0) bad|=4;
    for(int f=0;f<nf;f++){int c=0; for(int v=0;v<n;v++) if(F[f]>>v&1){ int g=nbr(f,F[f]&~(1<<v)); if(g<0){bad|=8;g=f;} NB[f][c]=g;OPP[f][c]=v;c++;} }
    if(!bad) canon();
    printf("%s %d %d %d %d %d %d",name,bad,cnt0,n,f1,f2,nf);
    for(int f=0;f<nf;f++)printf(" %d",F[f]);
    printf(" |");
    if(!bad) for(int f=0;f<nf;f++)printf(" %d",best[f]);
    printf("\n");
  }
  return 0;
}
