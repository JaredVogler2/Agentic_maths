#!/bin/bash
# run_sat.sh n L timeout_seconds [fixfile]  -- encode, solve with CaDiCaL (hard timeout), decode + verify if SAT
S=${SCR:-/tmp}; n=$1; L=$2; T=$3; FIX=$4
python3 "$(dirname $0)/sat_encode.py" $n $L $S/t_$n_$L.cnf $FIX 2> $S/enc.log; enc=$(cat $S/enc.log)
TIMEFORMAT=%R; t=$( { time timeout $T cadical -q $S/t_$n_$L.cnf > $S/t.out 2>/dev/null; } 2>&1 )
st=$(grep "^s " $S/t.out | cut -c3-); [ -z "$st" ] && st="TIMEOUT(${T}s)"
echo "$enc -> $st  wall=${t}s"
if [ "$st" = "SATISFIABLE" ]; then w=$(python3 "$(dirname $0)/sat_decode.py" $n $L $S/t.out); echo "  word=$w"; "$(dirname $0)/ssq_check" $n $w | sed 's/^/  check: /'; fi
rm -f $S/t_$n_$L.cnf
