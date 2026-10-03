#!/bin/bash
# 2026-10-03 follow-up runs (1 core, sequential, <= ~20 min). T0=0.05 T1=0.001 as in FINDING F09 example.
cd "$(dirname "$0")/.."
D=runs_v8_sched
run(){ # n seed iters init tag
  s=$(date +%s); r=$(P3=0.1 ./sa3 $1 $2 $3 0.05 0.001 $D/n$1_$5_$2.s3 $4 | tail -1); e=$(date +%s)
  echo "n=$1 $5 P3=0.1 seed $2 iters $3 init $4: $r (${s}->${e}, $((e-s)) s)" | tee -a $D/RUNS.log; }
for s in 400 401 402 403; do run 11 $s 30000000 - rand; done
for s in 410 411; do run 11 $s 30000000 runs/n11_best1855.s3 from1855; done
for s in 420 421; do run 13 $s 40000000 runs/n13_best9936.s3 from9936; done
run 13 430 40000000 - rand
echo DONE | tee -a $D/RUNS.log
