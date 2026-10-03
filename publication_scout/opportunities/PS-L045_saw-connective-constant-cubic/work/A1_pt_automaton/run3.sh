for k in 12 14 16; do s=$(date +%s); ./build 3 $k out/d3k$k 2>out/d3k$k.log | tee -a results_d3.txt; echo "d=3 k=$k wall $(( $(date +%s)-s )) s" | tee -a results_d3.txt; done
