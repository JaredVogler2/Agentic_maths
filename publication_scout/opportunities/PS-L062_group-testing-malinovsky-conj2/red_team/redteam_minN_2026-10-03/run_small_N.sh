#!/bin/bash
# N <= 6 exhaustive searches (exact int128). Two chains, each one process (CPU budget: 2).
cd "$(dirname "$0")"
vals() { python3 -c "
import sys; exec(open('gen.py').read().split('mode = sys.argv')[0])
M=int(sys.argv[1]); st=int(sys.argv[2]); ex=[int(x) for x in sys.argv[3].split(',') if x]
print(*sorted(set([k for k in grid(M) if k%st==0]+ex)))" "$@"; }
chainA() {
  ./gscan 0 grid 40000 6 $(vals 40000 100 11716,15278) > out/N6_full_M40000_step100_bdry.txt
  ./gscan 0 grid 500 6 $(vals 500 1 "") > out/N6_full_M500.txt
  python3 gen.py twothree 2000 6 1 2 | ./gscan 0 | python3 summarize.py out/N6_two_M2000.viol > out/N6_two_M2000.summary
  python3 gen.py random 100000 6 1000000 61 | ./gscan 0 | python3 summarize.py out/N6_rand.viol > out/N6_rand_M100000.summary
}
chainB() {
  ./gscan 0 grid 1000 5 $(vals 1000 1 "") > out/N5_full_M1000.txt
  ./gscan 0 grid 2000 4 $(vals 2000 1 "") > out/N4_full_M2000.txt
  ./gscan 0 grid 4000 3 $(vals 4000 1 "") > out/N3_full_M4000.txt
  ./gscan 0 grid 100000 2 $(vals 100000 1 "") > out/N2_full_M100000.txt
  python3 gen.py random 100000 5 1000000 51 | ./gscan 0 | python3 summarize.py out/N5_rand.viol > out/N5_rand_M100000.summary
  python3 gen.py random 100000 4 1000000 41 | ./gscan 0 | python3 summarize.py out/N4_rand.viol > out/N4_rand_M100000.summary
  python3 gen.py random 100000 3 1000000 31 | ./gscan 0 | python3 summarize.py out/N3_rand.viol > out/N3_rand_M100000.summary
  python3 gen.py twothree 2000 6 1 3 | ./gscan 0 | python3 summarize.py out/N6_three_M2000.viol > out/N6_three_M2000.summary
}
chainA > out/chainA.log 2>&1 &
chainB > out/chainB.log 2>&1 &
wait
echo ALLDONE > out/small_N.done
