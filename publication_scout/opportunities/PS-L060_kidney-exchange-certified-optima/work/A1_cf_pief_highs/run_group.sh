#!/bin/bash
# run_group.sh SIZE NDD K L w|u CYCLEMODEL TIME : solve all 10 instances of a group, write runs/<tag>.json
S=$1; N=$2; K=$3; L=$4; W=$5; M=$6; T=$7
cd "$(dirname "$0")"; mkdir -p runs
for i in 0 1 2 3 4 5 6 7 8 9; do
  f=uk_2019_splitpra_bandxmatch_pra0_pdd_${N}_${S}_${i}.json
  tag=${S}_${N}_${i}_K${K}_L${L}_${W}_${M}
  [ -s runs/$tag.json ] && continue
  timeout $((T+600)) python3 kep_solve.py /tmp/kep/inst/$f $K $L $W --cycle $M --time $T --out runs/$tag.json > /dev/null 2>runs/$tag.err
done
