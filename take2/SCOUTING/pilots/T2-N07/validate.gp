read("cubic5_lib.gp");
\\ V1: yzsearch on modified equations with solutions, vs exported list for python brute force
for(c0=0,3, my(r=yzsearch(1,1,3,c0,300,0)); write("validate_yz_c0_"c0".txt", r[1]); print("V1 c0=",c0," #sols |x|<=300: ",#r[1]));
\\ V1b: the filter must not lose solutions: compare filtered vs unfiltered on c0=1..3
for(c0=1,3, my(a=yzsearch(1,1,3,c0,3000,0)[1], b=yzsearch(1,1,3,c0,3000,1)[1]); print("V1b c0=",c0," unfiltered=",#a," filtered=",#b," same=",Set(a)==Set(b)));
\\ V2: E2-type with a0 in {-1,2,3}: z-first vs python brute force list
for(a0=-1,3, if(a0==1,next); my(r=e2search(300,a0)); write("validate_e2_a"a0".txt", r); print("V2 a0=",a0," #sols |z|<=300: ",#r));
\\ V3: E4-type y-first, a in {3,-3,5}: vs python brute force
foreach([3,-3,5,-5],a, my(r=e4ysearch(400,a)); write("validate_e4_a"a".txt", r); print("V3 a=",a," #sols 0<=y<=400: ",#r));
\\ V4: published solution of the previous smallest open cubic (x+1)y^2-xz^2=x^3+2x+2 (Eugene Go + ChatGPT, 2026)
my(x=-252123662,y=432516060,z=351431075); print("V4 exact residual: ", (x+1)*y^2-x*z^2-(x^3+2*x+2));
my(x=-252123662, t0=getabstime(), S=qfbsolve(Qfb(x+1,0,-x),x^3+2*x+2,3)); print("V4 qfbsolve at x: ",S," ms=",getabstime()-t0);
\\ V5: published large solutions (verify exactly): Ezhov 2024 and Grechuk 2024 (MO 466803), Go 2026 (arXiv:2404.08518v6)
print("V5a 1+3x^3+xy^2+6yz^2 at Ezhov: ", my(x=-1017461719,y=95574914,z=2350866170); 1+3*x^3+x*y^2+6*y*z^2);
print("V5b y^2+7xyz+3x^3-2: ", my(x=47699434725285831080938680589289,y=80298610335148427555,z=-12143437727264755796194424115079504569776282); y^2+7*x*y*z+3*x^3-2);
print("V5c 1-x+x^3+x^2y^2+z+z^2: ", my(x=-1398651019,y=153,z=52307072551909); 1-x+x^3+x^2*y^2+z+z^2);
quit
