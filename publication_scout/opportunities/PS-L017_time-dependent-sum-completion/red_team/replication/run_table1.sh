#!/bin/sh
# usage: run_table1.sh lo out   (Ntot = 6..17 coefficients incl. a_0; seed fixed per size)
lo=$1; out=$2; : > $out
for N in 6 7 8 9 10 11 12 13 14 15 16 17; do
  if [ $N -le 12 ]; then I=200000; elif [ $N -le 14 ]; then I=50000; else I=15000; fi
  /tmp/claude-0/rt table1 $N $lo 99 $I $((20261004 + N)) >> $out
done
