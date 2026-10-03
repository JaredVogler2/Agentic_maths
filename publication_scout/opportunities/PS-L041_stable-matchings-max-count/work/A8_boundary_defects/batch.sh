#!/bin/bash
# usage: batch.sh n seedlo seedhi iters T0 T1 init tag
n=$1; for s in $(seq $2 $3); do ./sa $n $s $4 $5 $6 runs/n${n}_$8_$s.sch $7 | tail -1 | sed "s/^/n=$n $8 seed $s: /"; done
