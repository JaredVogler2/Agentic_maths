\\ T2-N07 fibration pilot: genus-1 fibres of the Table-1 surfaces, integral points via ellrank generators.
\\ run: gp -q -s 1024000000 fibration.gp   (driver at the bottom reads env FIBSTAGE = "validate" or "run")
default(nbthreads,1);
torspts(E)={my(t=elltors(E), G=t[3], S=List([[0]]));
  if(#G>=1, S=List(); for(i=0,t[2][1]-1, my(P=ellmul(E,G[1],i));
     if(#G==2, for(j=0,t[2][2]-1, listput(S, elladd(E,P,ellmul(E,G[2],j)))), listput(S,P))));
  Vec(S)};
\\ integral points found from: small-height search + small combinations of (saturated) generators
intpts(E)={my(r=iferr(alarm(40,ellrank(E)),err,[-1,-1,0,[]]), L=r[4], pts=List(), tors=torspts(E));
  if(#L, L=iferr(alarm(40,ellsaturation(E,L,50)),err,L));
  my(R=iferr(alarm(10,ellratpoints(E,10^4)),err,[]));
  foreach(R,P, if(denominator(P[1])==1, listput(pts,P)));
  my(rk=#L, N=[0,40,15,6,3,2,1][min(rk+1,7)]);
  if(rk>0, forvec(v=vector(rk,i,[-N,N]), my(P=[0]); for(i=1,rk, if(v[i], P=elladd(E,P,ellmul(E,L[i],v[i]))));
     foreach(tors,T, my(Q=elladd(E,P,T)); if(#Q==2 && denominator(Q[1])==1, listput(pts,Q)))));
  [r[1],r[2],rk,Set(Vec(pts))]};

\\ E1/E3/E5 family: Y^2 = 4c f(x) + c^4, f = c3 x^3+c2 x^2+c1 x+c0.  Fibre z=c (y=(Y-c^2)/(2c)) and fibre y+z=-c (D=-Y/c).
fibyz(c3,c2,c1,c0,c)={my(A=4*c*c3, E=ellinit([0,4*c*c2,0,16*c^2*c3*c1,16*c^2*c3^2*(4*c*c0+c^4)]));
  if(E==[] || E.disc==0, return([c,"singular"]));
  my(I=intpts(E), sols=List(), mx=0);
  foreach(I[4],P, my(U=P[1],V=P[2]); if(U%A || V%A, next); my(x=U/A, Y=V/A); mx=max(mx,abs(x));
    if((Y-c^2)%(2*c)==0, my(y=(Y-c^2)/(2*c)); if(y^2*c+y*c^2==((c3*x+c2)*x+c1)*x+c0, listput(sols,[x,y,c])));
    if(Y%c==0, my(D=-Y/c); if((D-c)%2==0, my(y=(-c+D)/2, z=(-c-D)/2); if(y^2*z+y*z^2==((c3*x+c2)*x+c1)*x+c0, listput(sols,[x,y,z])))));
  [c, I[1], I[2], I[3], #I[4], mx, Set(Vec(sols))]};

\\ E2 family (constant a0; a0=1 is E2): fibre x=c:  v^2 = u^3 - 3c u^2 - 27c^3(a0+2c^3), u=3cZ, z=-Z, v=9c^2 y.
fibe2(c,a0=1)={my(E=ellinit([0,-3*c,0,0,-27*c^3*(a0+2*c^3)]));
  if(E==[] || E.disc==0, return([c,"singular"]));
  my(I=intpts(E), sols=List(), mx=0);
  foreach(I[4],P, my(u=P[1],v=P[2]); if(u%(3*c) || v%(9*c^2), next); my(z=-u/(3*c), y=v/(9*c^2)); mx=max(mx,abs(z));
    if(2*c^3+3*c*y^2+z^3+z^2+a0==0, listput(sols,[c,y,z])));
  [c, I[1], I[2], I[3], #I[4], mx, Set(Vec(sols))]};

stage=getenv("FIBSTAGE");
{if(stage=="validate",
  \\ modified equations with known small solutions: every direct-search solution in the fibres must be recovered
  foreach([1,3],c0, my(F=List()); for(c=-6,6, if(c, my(r=fibyz(1,1,3,c0,c)); listput(F,r)));
    write("fib_validate.txt","yz c0=",c0," : ",Vec(F)); print("validated yz c0=",c0));
  my(F=List()); forstep(c=-15,15,1, if(c, listput(F,fibe2(c,2)))); write("fib_validate.txt","e2 a0=2 : ",Vec(F)); print("validated e2"));
 if(stage=="run",
  my(EQ=[["E1",1,1,3,-1],["E3",3,1,1,-1],["E5",6,1,0,1]], C=eval(getenv("FIBC")));
  foreach(EQ,q, for(c=-C,C, if(!c,next); my(t0=getabstime(), r=fibyz(q[2],q[3],q[4],q[5],c));
     write("fib_results.txt", q[1]," c=",c," [c,rank_lo,rank_hi,#gens,#intpts,max|x|,sols]=",r," ms=",getabstime()-t0)));
  my(C2=eval(getenv("FIBC2")));
  for(c=-C2,C2, if(c%2==0 || c%3==2 || c%5==0 || c%7==0, next); my(t0=getabstime(), r=fibe2(c,1));
     write("fib_results.txt","E2 x=",c," [c,rank_lo,rank_hi,#gens,#intpts,max|z|,sols]=",r," ms=",getabstime()-t0));
  print("run done"))}
quit
