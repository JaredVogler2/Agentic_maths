#!/bin/bash
# Pilot attack on the smallest group with possibly-open instances: R=500, NDD=0.10|R|, K=4, L=8, weighted
# (best single published method solved 9/10). CF-CYCLE + PIEF-CHAIN, HiGHS 1 thread, 200 s per instance.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd "$(dirname "$0")"; mkdir -p runs
for i in 0 1 2 3 4 5 6 7 8 9; do
  f=uk_2019_splitpra_bandxmatch_pra0_pdd_0.10_500_${i}.json
  tag=500_0.10_${i}_K4_L8_w_cf
  [ -s runs/$tag.json ] && continue
  timeout 900 python3 ../A1_cf_pief_highs/kep_solve.py /tmp/kep/inst/$f 4 8 w --cycle cf --time 200 --out runs/$tag.json > runs/$tag.stdout 2>runs/$tag.err
done
