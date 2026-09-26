\\ rank-1 fibres (rank proven =1 by ellrank) whose generator was not found: compute it with ellheegner, then test
\\ n*G+T (|n|<=6, T torsion) for admissible integral points. Driver list: heegner_list.gp (from fib_results.txt).
default(nbthreads,1);
read("heegner_list.gp");
torspts(E)={my(t=elltors(E), G=t[3], S=List([[0]]));
  if(#G>=1, S=List(); for(i=0,t[2][1]-1, my(P=ellmul(E,G[1],i));
     if(#G==2, for(j=0,t[2][2]-1, listput(S, elladd(E,P,ellmul(E,G[2],j)))), listput(S,P))));
  Vec(S)};
CO=Map(); mapput(CO,"E1",[1,1,3,-1]); mapput(CO,"E3",[3,1,1,-1]); mapput(CO,"E5",[6,1,0,1]);
\\ admissible solutions coming from an integral point Q on the fibre curve
admiss(eq,c,A,Q)={my(sols=List());
  if(eq=="E2",
    if(Q[1]%(3*c)==0 && Q[2]%(9*c^2)==0, my(z=-Q[1]/(3*c), y=Q[2]/(9*c^2)); if(2*c^3+3*c*y^2+z^3+z^2+1==0, listput(sols,[c,y,z]))),
    my(q=mapget(CO,eq));
    if(Q[1]%A==0 && Q[2]%A==0,
      my(x=Q[1]/A, Y=Q[2]/A, f=((q[1]*x+q[2])*x+q[3])*x+q[4]);
      if((Y-c^2)%(2*c)==0, my(y=(Y-c^2)/(2*c)); if(y^2*c+y*c^2==f, listput(sols,[x,y,c])));
      if(Y%c==0, my(D=-Y/c); if((D-c)%2==0, my(y=(-c+D)/2, z=(-c-D)/2); if(y^2*z+y*z^2==f, listput(sols,[x,y,z]))))));
  Vec(sols)};
onecurve(eq,c)={my(t0=getabstime(), E, A=0);
  if(eq=="E2", E=ellinit([0,-3*c,0,0,-27*c^3*(1+2*c^3)]),
     my(q=mapget(CO,eq)); A=4*c*q[1]; E=ellinit([0,4*c*q[2],0,16*c^2*q[1]*q[3],16*c^2*q[1]^2*(4*c*q[4]+c^4)]));
  my(G=iferr(alarm(15,ellheegner(E)),err,0));
  if(G===0 || type(G)=="t_ERROR" || #G!=2, write("heegner_results.txt",eq," c=",c," heegner: timeout/fail ms=",getabstime()-t0); return);
  my(hG=ellheight(E,G), nint=0, sols=List(), tors=torspts(E));
  for(n=-6,6, my(P=ellmul(E,G,n)); foreach(tors,T, my(Q=elladd(E,P,T));
     if(#Q==2 && denominator(Q[1])==1, nint++; foreach(admiss(eq,c,A,Q),S, listput(sols,S)))));
  write("heegner_results.txt",eq," c=",c," height(G)=",precision(hG,10)," digits(num x(G))=",#digits(abs(numerator(G[1]))),
        " #integral n*G+T (|n|<=6)=",nint," sols=",Vec(sols)," ms=",getabstime()-t0)};
foreach(HL,h, onecurve(h[1],h[2]));
quit
