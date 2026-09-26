\\ second stage of the direct searches (sizes 10^6; E2 at 3*10^5); appends to search_results.txt
read("cubic5_lib.gp");
out="search_results.txt";
run(lbl,code)={my(t0=getabstime(), r=eval(code)); write(out, lbl, " : ", r, "  ms=", getabstime()-t0); print(lbl," ms=",getabstime()-t0)};
run("E1 x-first |x|<=1000000 [sols,#x tested]", "yzsearch(1,1,3,-1,10^6)");
run("E3 x-first |x|<=1000000 [sols,#x tested]", "yzsearch(3,1,1,-1,10^6)");
run("E5 x-first |x|<=1000000 [sols,#x tested]", "yzsearch(6,1,0,1,10^6)");
run("E4 y-first 0<=y<=1000000 sols", "e4ysearch(10^6,-2)");
run("E2 z-first |z|<=300000 sols", "e2search(3*10^5,1)");
quit
