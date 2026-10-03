#!/bin/bash
cd /home/user/Agentic_maths/publication_scout/opportunities/PS-L033_wang-cheng-l-order/work/A1_infinitesimal_search
until grep -q DONE run_all.log; do sleep 5; done
./run_bal.sh
timeout 900 python3 cluster_scan.py 14 > cluster_scan.log 2>&1
cd ../A2_global_pairs
for n in 6 7 8; do python3 global_scan.py $n 31 100 >> global_scan.log 2>&1; done
echo CHAIN_DONE >> global_scan.log
