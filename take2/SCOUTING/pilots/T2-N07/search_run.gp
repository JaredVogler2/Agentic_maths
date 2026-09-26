\\ usage: SIZES="[10^4,10^5]" ; gp -q -s 512000000 search_run.gp ; appends to search_results.txt
read("cubic5_lib.gp");
out="search_results.txt";
run(lbl,code)={my(t0=getabstime(), r=eval(code)); write(out, lbl, " : ", r, "  ms=", getabstime()-t0); print(lbl," ms=",getabstime()-t0)};
SIZES=eval(getenv("SIZES"));
{foreach(SIZES,X,
  run(Str("E1 x-first |x|<=",X," [sols,#x tested]"), Str("yzsearch(1,1,3,-1,",X,")"));
  run(Str("E3 x-first |x|<=",X," [sols,#x tested]"), Str("yzsearch(3,1,1,-1,",X,")"));
  run(Str("E5 x-first |x|<=",X," [sols,#x tested]"), Str("yzsearch(6,1,0,1,",X,")"));
  run(Str("E2 z-first |z|<=",X," sols"), Str("e2search(",X,",1)"));
  run(Str("E4 y-first 0<=y<=",X," sols"), Str("e4ysearch(",X,",-2)")));}
quit
