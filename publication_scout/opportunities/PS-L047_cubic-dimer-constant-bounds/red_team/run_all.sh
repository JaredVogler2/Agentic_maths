#!/bin/bash
# runs every torus 2<=a<=b, ab<=25 with 2 parallel single-threaded jobs
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
list=""
for a in 2 3 4 5; do for b in $(seq $a 12); do if [ $((a*b)) -le 25 ]; then list="$list ${a}_${b}"; fi; done; done
echo $list | tr ' ' '\n' | sort -t_ -k1,1n -k2,2n | awk -F_ '{print $1*$2, $0}' | sort -n | cut -d' ' -f2 | \
  xargs -P 2 -I{} bash -c 't={}; { time python3 rt_beta.py ${t%_*} ${t#*_} ; } > runs/r_$t.out 2>&1'
