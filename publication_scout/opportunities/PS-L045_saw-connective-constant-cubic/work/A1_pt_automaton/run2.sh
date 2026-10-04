for k in 16 18 20 22; do s=$(date +%s); ./build 2 $k out/d2k$k 2>out/d2k$k.log | tee -a results_d2.txt; echo "d=2 k=$k wall $(( $(date +%s)-s )) s" | tee -a results_d2.txt; done
