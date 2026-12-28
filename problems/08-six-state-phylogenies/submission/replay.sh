#!/usr/bin/env bash
# Run at the root of the extracted supplement or problem 08.
set -euo pipefail
for r in 4 5
do
    node scripts/equitable.cjs < "examples/equitable_18_r$r.json" | diff -u "results/equitable_18_r$r.json" -
    node scripts/verify_equitable.cjs < "results/equitable_18_r$r.json"
done
node scripts/test_equitable.cjs | diff -u results/equitable.csv -
node scripts/four_fitch.cjs | diff -u results/four_fitch.csv -
node scripts/clade_count.cjs | diff -u results/clade_count.txt -
echo "Figure inputs, split propagation, parsimony and exact counts passed."
