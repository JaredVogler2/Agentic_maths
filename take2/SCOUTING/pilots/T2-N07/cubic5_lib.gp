\\ T2-N07 pilot library (PARI/GP 2.15.4). Complete per-slice searches for the five Table-1 equations.
\\ E1/E3/E5: y^2 z + y z^2 = f(x) = c3 x^3 + c2 x^2 + c1 x + c0.  E2: 2x^3+3xy^2+z^3+z^2+1=0 (general: +a0 instead of +1).
\\ E4: (3x-1) y^2 + x z^2 = x^3 + a  (a = -2 for E4).
\\ run with: gp -q -s 512000000  (do not change parisize inside a read() file: it aborts the read)
default(nbthreads,1);

\\ ---------- local filters (bitmaps of allowed x residues mod m) ----------
yzmask(c3,c2,c1,c0,m)={my(V=vector(m),M=vector(m));
  for(y=0,m-1,for(z=0,m-1,V[(y^2*z+y*z^2)%m+1]=1));
  for(x=0,m-1, M[x+1]=V[(((c3*x+c2)*x+c1)*x+c0)%m+1]); M};
FMODS=[16,81,49,25,11,13,17,19,23];
yzmasks(c3,c2,c1,c0)=vector(#FMODS,i,yzmask(c3,c2,c1,c0,FMODS[i]));
okx(x,MS)={for(i=1,#FMODS,if(!MS[i][x%FMODS[i]+1],return(0))); 1};

\\ ---------- E1/E3/E5: x-first, complete for each x (s=y+z runs over all divisors of f(x)) ----------
yzsearch(c3,c2,c1,c0,X,usefilter=1)={my(MS=yzmasks(c3,c2,c1,c0),sols=List(),cnt=0);
  for(x=-X,X, if(usefilter && !okx(x,MS), next); cnt++;
    my(N=((c3*x+c2)*x+c1)*x+c0);
    if(N==0, listput(sols,[x,"f(x)=0"]); next);
    fordiv(abs(N),d, foreach([d,-d],t, my(D2=t^2-4*(N/t),D);
      if(D2>=0 && issquare(D2,&D) && (t-D)%2==0, listput(sols,[x,(t+D)/2,(t-D)/2])))));
  [Vec(sols),cnt]};

\\ ---------- E2 (general constant a0): z-first, complete for each z ----------
\\ z^3+z^2+a0 = -x(2x^2+3y^2): x | N:=-(z^3+z^2+a0), sign(x)=sign(N), 2x^3 <= |N|.
e2search(Z,a0=1)={my(sols=List());
  for(z=-Z,Z, my(N=-(z^3+z^2+a0));
    if(N==0, listput(sols,[0,"any y",z]); next);
    my(B=sqrtnint(abs(N)\2,3)+1);
    fordiv(abs(N),d, if(d>B,break); my(x=sign(N)*d, r=N/x-2*x^2, q);
      if(r>=0 && r%3==0 && issquare(r/3,&q), listput(sols,[x,q,z]))));
  Vec(sols)};

\\ ---------- E4 (general a): y-first as in Grechuk MO 508919 ----------
\\ mod x: y^2 = kx - a;  then z^2 = x^2 - 3kx + 3a + k.  (x=0 would need y^2=-a.)
e4ysearch(Y,a=-2)={my(sols=List());
  for(y=0,Y, my(N=y^2+a);  \\ = k*x
    if(N==0, next);
    fordiv(abs(N),d, foreach([d,-d],x, my(k=N/x, z2=x^2-3*k*x+3*a+k, z);
      if(z2>=0 && issquare(z2,&z), listput(sols,[x,y,z])))));
  Vec(sols)};

\\ ---------- E4 per-x solver with binary quadratic forms (for validation / timing) ----------
e4x(x,a=-2)={my(A=3*x-1,B=x,C=x^3+a); if(A*B<=0 && C!=0, return("indefinite"));
  if(A<0, A=-A;B=-B;C=-C); if(C<=0, return([])); qfbsolve(Qfb(A,0,B),C,3)};

\\ ---------- exact checkers ----------
chkE(v,c3,c2,c1,c0)= v[2]^2*v[3]+v[2]*v[3]^2 - (((c3*v[1]+c2)*v[1]+c1)*v[1]+c0);
chkE2(v,a0=1)= 2*v[1]^3+3*v[1]*v[2]^2+v[3]^3+v[3]^2+a0;
chkE4(v,a=-2)= (3*v[1]-1)*v[2]^2+v[1]*v[3]^2-v[1]^3-a;
