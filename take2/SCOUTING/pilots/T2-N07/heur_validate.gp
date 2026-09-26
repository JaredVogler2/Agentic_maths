read("cubic5_lib.gp");
{foreach([1,2,3,5,7,-3,-5,-7,9,-9],c0, write("heur_validate_direct.txt", c0, " : ", yzsearch(1,1,3,c0,10^4,0)[1]))}
quit
