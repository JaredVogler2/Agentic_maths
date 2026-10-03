/* Fast parameter-homotopy path tracker for the K4 Kuramoto / lossless 4-bus PV system (screening only).
   z = (x1,y1,x2,y2,x3,y3) complex; params p = (b12,b13,b14,b23,b24,b34,P1,P2,P3) complex.
   path: p(s) = (1-s) p0 + s p1 + s(1-s) d,  s in [0,1]. */
#include <complex.h>
#include <math.h>
#include <string.h>
typedef double complex cplx;
static const int PI_[6]={1,1,1,2,2,3}, PK_[6]={2,3,4,3,4,4};

static void FJ(const cplx *z, const cplx *p, cplx *F, cplx J[6][6], cplx *Fp /*6x9 or NULL*/){
  cplx x[5],y[5],B[5][5];
  x[4]=1; y[4]=0;
  for(int i=1;i<=3;i++){x[i]=z[2*(i-1)]; y[i]=z[2*(i-1)+1];}
  memset(B,0,sizeof(B));
  for(int t=0;t<6;t++){B[PI_[t]][PK_[t]]=p[t]; B[PK_[t]][PI_[t]]=p[t];}
  memset(J,0,sizeof(cplx)*36);
  if(Fp) memset(Fp,0,sizeof(cplx)*54);
  for(int i=1;i<=3;i++){
    int r1=2*(i-1), r2=r1+1, c0=2*(i-1), c1=c0+1;
    F[r1]=x[i]*x[i]+y[i]*y[i]-1.0;
    J[r1][c0]=2.0*x[i]; J[r1][c1]=2.0*y[i];
    cplx s=-p[5+i];
    for(int k=1;k<=4;k++){ if(k==i) continue;
      cplx b=B[i][k]; cplx term=y[i]*x[k]-x[i]*y[k];
      s+=b*term;
      J[r2][c0]+=-b*y[k]; J[r2][c1]+=b*x[k];
      if(k!=4){ J[r2][2*(k-1)]+=b*y[i]; J[r2][2*(k-1)+1]+=-b*x[i]; }
      if(Fp){ int a=i<k?i:k, c=i<k?k:i, t; for(t=0;t<6;t++) if(PI_[t]==a&&PK_[t]==c) break; Fp[r2*9+t]=term; }
    }
    F[r2]=s;
    if(Fp) Fp[r2*9+5+i]=-1.0;
  }
}

static int lsolve(cplx A[6][6], cplx *b){ /* in place, returns 0 if singular */
  int n=6;
  for(int c=0;c<n;c++){
    int piv=c; double mx=cabs(A[c][c]);
    for(int r=c+1;r<n;r++){double v=cabs(A[r][c]); if(v>mx){mx=v;piv=r;}}
    if(mx<1e-300) return 0;
    if(piv!=c){ for(int j=0;j<n;j++){cplx t=A[c][j];A[c][j]=A[piv][j];A[piv][j]=t;} cplx t=b[c];b[c]=b[piv];b[piv]=t; }
    for(int r=c+1;r<n;r++){ cplx f=A[r][c]/A[c][c]; if(f==0) continue; for(int j=c;j<n;j++) A[r][j]-=f*A[c][j]; b[r]-=f*b[c]; }
  }
  for(int r=n-1;r>=0;r--){ cplx s=b[r]; for(int j=r+1;j<n;j++) s-=A[r][j]*b[j]; b[r]=s/A[r][r]; }
  return 1;
}

static void par(const cplx*p0,const cplx*p1,const cplx*d,double s,cplx*p,cplx*dp){
  for(int j=0;j<9;j++){ p[j]=(1-s)*p0[j]+s*p1[j]+s*(1-s)*d[j]; dp[j]=p1[j]-p0[j]+(1-2*s)*d[j]; }
}
static int vel(const cplx*z,const cplx*p,const cplx*dp,cplx*v){
  cplx F[6],J[6][6],Fp[54];
  FJ(z,p,F,J,Fp);
  for(int r=0;r<6;r++){ cplx s=0; for(int j=0;j<9;j++) s+=Fp[r*9+j]*dp[j]; v[r]=-s; }
  return lsolve(J,v);
}
static double nrm(const cplx*v){double m=0; for(int i=0;i<6;i++){double a=cabs(v[i]); if(a>m)m=a;} return m;}

/* track one path; returns 1 ok */
static int track1(cplx *z, const cplx*p0,const cplx*p1,const cplx*d, double hmin_steps){
  double s=0, h=1.0/hmin_steps; cplx p[9],dp[9],k1[6],k2[6],k3[6],k4[6],zt[6],zc[6];
  int nacc=0, iter=0;
  while(s<1.0){
    if(++iter>20000) return 0;
    if(h>1.0-s) h=1.0-s;
    par(p0,p1,d,s,p,dp); if(!vel(z,p,dp,k1)) return 0;
    for(int i=0;i<6;i++) zt[i]=z[i]+0.5*h*k1[i];
    par(p0,p1,d,s+0.5*h,p,dp); if(!vel(zt,p,dp,k2)) {h*=0.5; if(h<1e-9) return 0; continue;}
    for(int i=0;i<6;i++) zt[i]=z[i]+0.5*h*k2[i];
    if(!vel(zt,p,dp,k3)) {h*=0.5; if(h<1e-9) return 0; continue;}
    for(int i=0;i<6;i++) zt[i]=z[i]+h*k3[i];
    par(p0,p1,d,s+h,p,dp); if(!vel(zt,p,dp,k4)) {h*=0.5; if(h<1e-9) return 0; continue;}
    for(int i=0;i<6;i++) zc[i]=z[i]+h*(k1[i]+2.0*k2[i]+2.0*k3[i]+k4[i])/6.0;
    /* corrector */
    int ok=1; double n0=0, nl=0, zn=nrm(zc);
    for(int it=0;it<3;it++){
      cplx F[6],J[6][6]; FJ(zc,p,F,J,NULL);
      if(!lsolve(J,F)){ok=0;break;}
      for(int i=0;i<6;i++) zc[i]-=F[i];
      nl=nrm(F); if(it==0) n0=nl;
      if(!(nl==nl)) {ok=0;break;}
      if(nl<1e-11*(1.0+zn)) break;
    }
    double sc=1.0+zn;
    if(!ok || n0>1e-3*sc || nl>1e-9*sc){
      h*=0.5; nacc=0; if(h<1e-9) return 0; continue;
    }
    memcpy(z,zc,sizeof(cplx)*6); s+=h; nacc++;
    if(n0<1e-6*sc && nacc>=2){ h*=2.0; if(h>0.2) h=0.2; }
  }
  /* polish */
  for(int it=0;it<4;it++){ cplx F[6],J[6][6]; FJ(z,p1,F,J,NULL); if(!lsolve(J,F)) return 0; for(int i=0;i<6;i++) z[i]-=F[i]; }
  return 1;
}

/* Track m start points. p0,p1,d: 9 complex as (re,im) pairs. Zin/Zout: m*6 complex. ok: m ints. */
void track_set(int m, const double *Zin, const double *p0r, const double *p1r, const double *dr,
               double *Zout, int *ok, double nsteps){
  cplx p0[9],p1[9],d[9];
  for(int j=0;j<9;j++){p0[j]=p0r[2*j]+I*p0r[2*j+1]; p1[j]=p1r[2*j]+I*p1r[2*j+1]; d[j]=dr[2*j]+I*dr[2*j+1];}
  for(int a=0;a<m;a++){
    cplx z[6]; for(int i=0;i<6;i++) z[i]=Zin[12*a+2*i]+I*Zin[12*a+2*i+1];
    ok[a]=track1(z,p0,p1,d,nsteps);
    for(int i=0;i<6;i++){Zout[12*a+2*i]=creal(z[i]); Zout[12*a+2*i+1]=cimag(z[i]);}
  }
}
/* residual max-norm at real params p (9 real) */
double residual(const double *Zr, const double *pr){
  cplx z[6],p[9],F[6],J[6][6]; for(int i=0;i<6;i++) z[i]=Zr[2*i]+I*Zr[2*i+1]; for(int j=0;j<9;j++) p[j]=pr[j];
  FJ(z,p,F,J,NULL); return nrm(F);
}
