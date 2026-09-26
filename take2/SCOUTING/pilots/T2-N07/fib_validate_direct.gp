read("cubic5_lib.gp");
foreach([1,3],c0, write("fib_validate_direct.txt","yz c0=",c0," : ",yzsearch(1,1,3,c0,10^4,0)[1]));
write("fib_validate_direct.txt","e2 a0=2 : ",e2search(2*10^4,2));
quit
