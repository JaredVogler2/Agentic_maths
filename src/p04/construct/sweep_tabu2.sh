#!/bin/bash
# usage: sweep_tabu2.sh BIN LOG SECS "seeds" "n1 n2 ..." [extra tabu args]
# One tabu run per (n, seed), moduli 2,3 excluded, target -T given in extra args (default 0).
# Every improving COVER / XCOVER (maximal extension) line and the FINAL line are appended to LOG.
BIN=$1; LOG=$2; SECS=$3; SEEDS=$4; NS=$5; shift 5
for n in $NS; do for s in $SEEDS; do
  $BIN -n $n -x 2,3 -time $SECS -seed $((1000*s+n)) "$@" | grep -E "^(COVER|XCOVER|FINAL)" | sed "s/^/seed=$s /" >> $LOG
done; done
