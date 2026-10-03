#!/bin/bash
# usage: P3=p batch3.sh n seedlo seedhi iters T0 T1 init tag
n=$1; for s in $(seq $2 $3); do ./sa3 $n $s $4 $5 $6 runs/n${n}_$8_$s.s3 $7 | tail -1 | sed "s/^/n=$n $8 P3=$P3 seed $s: /"; done
