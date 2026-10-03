#!/usr/bin/env bash
# Re-verify every committed solution with the exact checker, then run negative controls.
set -u; cd "$(dirname "$0")/.."; ok=0; bad=0
for f in work/data/solutions_iolab_mankowska/*.json; do n=$(basename $f .json | sed -E 's/^sol-//; s/-[0-9]+$//')
  if python3 verification/check_solution.py work/data/instances_mankowska/$n.json $f >/dev/null; then ok=$((ok+1)); else bad=$((bad+1)); echo "FAIL $f"; fi; done
for f in work/A1_cpsat_compact/sols/*.json; do n=$(basename $f .json)
  if python3 verification/check_solution.py work/data/instances_mankowska/$n.json $f >/dev/null; then ok=$((ok+1)); else bad=$((bad+1)); echo "FAIL $f"; fi; done
echo "solutions checked: $((ok+bad)); feasible: $ok; failed: $bad"
python3 verification/mutation_test.py
[ $bad -eq 0 ] && [ $ok -gt 0 ]
