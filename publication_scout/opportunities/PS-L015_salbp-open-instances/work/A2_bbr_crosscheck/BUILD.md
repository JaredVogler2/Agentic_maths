# Building the public BBR code (not committed: no license in the archive)

    curl -sSLO https://assembly-line-balancing.de/wp-content/uploads/2017/01/BBR-for-SALBP1.zip   # 5,361,608 bytes on 2026-10-04
    unzip BBR-for-SALBP1.zip; unzip SALB.zip -d std; unzip SALB-bt.zip -d bt

Standard variant (std/SALB/SALB): in bbr.h set STATE_SPACE 20000000, HASH_SIZE 193877777 (fits 15 GB);
copy *.c to *.cpp; `g++ -O2 -w -fpermissive -o salb *.cpp -lm`. NOTE: stations and LB are `char` in this variant
(best_first_bbr.c lines 11, 194; bfs_bbr.c), so it overflows above 127 stations and segfaults on Otto-1000; it also
has MAX_N_TASKS 500. Use only for n <= 100.

Backtracking variant (bt/SALB-bt/SALB-bt): set MAX_N_TASKS 1001, STATE_SPACE 20000000, HASH_SIZE 193877777, same
build (`-o salb_bt`). Uses int stations, runs on Otto-1000. It prints the initial heuristic assignment rather than the
improved one (F02), so take only its value/verified flag, not its printed solution.

Both variants: the reader does not skip the `<order strength>` section of Otto files and assumes arcs i<j; feed them
`A3_bbr_open_attempt/renumber.py` output (topological renumbering, .map file for mapping back).
