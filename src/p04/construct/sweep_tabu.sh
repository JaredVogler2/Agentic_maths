#!/bin/bash
# usage: sweep_tabu.sh BIN OUTFILE SECS "n1 n2 ..." [extra tabu args]
# runs the tabu search (soft short-class penalty, moduli 2,3 excluded unless overridden) once per n,
# appending the best cover line ("COVER ...", fewest 2-hit classes) and the FINAL line to OUTFILE.
BIN=$1; OUT=$2; SECS=$3; NS=$4; shift 4
for n in $NS; do
  $BIN -n $n -T 0 -x 2,3 -time $SECS -seed $n "$@" | grep -E "^(COVER|FINAL)" | tail -2 >> $OUT
done
