#!/bin/bash
# RED TEAM negative controls on verification/check_energy.py: run an unmodified copy of the checker against a
# sandbox in which result_g4.json is mutated. Each mutation must give ALL_PASS=False.
R=/home/user/Agentic_maths/publication_scout/opportunities/PS-L081_certified-crystal-structure-prediction
for m in M0_unmutated M1_Emin_plus_1e-5 M2_O_moved M3_second_level_off M4_Ti_O_swapped; do
  S=$R/work/RT_negctl/sandbox_$m; rm -rf $S; mkdir -p $S/verification $S/work/A1_exhaustive_P1_g4
  ln -s $R/work/ipcsp_src $S/work/ipcsp_src
  cp $R/verification/check_energy.py $S/verification/
  python3 - "$m" $R/work/A1_exhaustive_P1_g4/result_g4.json $S/work/A1_exhaustive_P1_g4/result_g4.json <<'PY'
import json, sys
m, src, dst = sys.argv[1:]
r = json.load(open(src))
if m.startswith('M1'): r['Emin'] += 1e-5
if m.startswith('M2'): r['best_frac']['O'][0] = [0.0, 0.5, 0.25]
if m.startswith('M3'): r['second_level'] += 0.01
if m.startswith('M4'): r['best_frac']['Ti'], r['best_frac']['O'][0] = r['best_frac']['O'][0], r['best_frac']['Ti']
json.dump(r, open(dst, 'w'))
PY
  (cd $S/verification && python3 check_energy.py > out.txt 2>&1); echo "$m: $(grep -o 'ALL_PASS=[A-Za-z]*' $S/verification/out.txt) | $(grep '^V1' $S/verification/out.txt | cut -c1-120)"
done
