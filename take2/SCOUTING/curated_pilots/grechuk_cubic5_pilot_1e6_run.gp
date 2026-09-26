default(parisize,"200M");
yz(c3,c2,c1,c0,X)={my(n=0,sols=List());for(x=-X,X,my(N=((c3*x+c2)*x+c1)*x+c0,dv=divisors(abs(N)));
  for(i=1,#dv, my(s=dv[i]); for(sg=0,1, my(t=if(sg,-s,s), D=t^2-4*(N/t)); if(D>=0 && issquare(D), my(d=sqrtint(D)); if((t-d)%2==0, listput(sols,[x,(t+d)/2,(t-d)/2])))))); Vec(sols)};
e2(Z)={my(sols=List());for(z=-Z,Z,my(N=-(z^3+z^2+1),dv=divisors(abs(N)));
  for(i=1,#dv, for(sg=0,1, my(x=if(sg,-dv[i],dv[i]), r=N/x-2*x^2); if(r>=0 && r%3==0 && issquare(r/3), listput(sols,[x,sqrtint(r/3),z])))));Vec(sols)};
e4(X)={my(sols=List());for(x=-X,X,if(x==0,next);my(A=3*x-1,B=x,C=x^3-2);
  if(A<0,A=-A;B=-B;C=-C); if(C<0,next);
  for(y=0,sqrtint(C\A), my(r=C-A*y^2); if(r%B==0 && issquare(r\B), listput(sols,[x,y,sqrtint(r\B)]))));Vec(sols)};
t0=getabstime();
write("gp_out.txt","E1 |x|<=1000000: ",yz(1,1,3,-1,1000000)," ms=",getabstime()-t0);
write("gp_out.txt","E3 |x|<=1000000: ",yz(3,1,1,-1,1000000)," ms=",getabstime()-t0);
write("gp_out.txt","E5 |x|<=1000000: ",yz(6,1,0,1,1000000)," ms=",getabstime()-t0);
write("gp_out.txt","E2 |z|<=1000000: ",e2(1000000)," ms=",getabstime()-t0);
write("gp_out.txt","E4 |x|<=5000: ",e4(5000)," ms=",getabstime()-t0);
quit
