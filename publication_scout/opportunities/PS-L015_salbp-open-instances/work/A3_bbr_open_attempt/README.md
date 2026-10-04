# A3: one 20-minute BBR attempt on an Otto-1000 instance

    cd work && ./fetch_data.sh
    python3 A3_bbr_open_attempt/renumber.py "data/very large data set_n=1000/very large data set_n=1000/instance_n=1000_26.alb" /tmp/topo_1000_26.alb
    timeout 1300 <salb_bt> -b 1 -t 1200 /tmp/topo_1000_26.alb > bbr_bt_1000_26_1200s.out   # build: ../A2_bbr_crosscheck/BUILD.md

Output: `bbr_bt_1000_26_1200s.out` (instance echo line removed). bbr_results_log.out is the code's own append log.
