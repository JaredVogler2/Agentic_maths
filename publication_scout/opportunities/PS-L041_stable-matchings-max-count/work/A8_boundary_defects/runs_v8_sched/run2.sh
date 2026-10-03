#!/bin/bash
# batch 2 (2026-10-03): n=11 random starts, 60M moves, T0=0.05 T1=0.001, P3=0.1; total time-boxed to 480 s.
cd "$(dirname "$0")/.."
D=runs_v8_sched
run(){ s=$(date +%s); r=$(P3=0.1 ./sa3 $1 $2 $3 0.05 0.001 $D/n$1_$5_$2.s3 $4 | tail -1); e=$(date +%s)
  echo "n=$1 $5 P3=0.1 seed $2 iters $3 init $4: $r ($((e-s)) s)" | tee -a $D/RUNS.log; }
for s in 440 441 442 443 444 445; do run 11 $s 60000000 - rand60; done
echo DONE2 | tee -a $D/RUNS.log
