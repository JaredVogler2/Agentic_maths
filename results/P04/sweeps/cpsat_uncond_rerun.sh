#!/bin/bash
# Unconditional plain-model CP-SAT re-runs for the n whose only CP-SAT lines were conditional
# (--symmetry --exclude-small-lanes with an --assume-unsat-upto ASSUMPTION); see research/P04_CPSAT_VERIFIER_REVIEW.md (D1).
cd "$(dirname "$0")/../../.."
for n in 71 73 74 75 77 78 79; do
  nice -n 10 python3 -m src.p04.cpsat_solver --n $n --min-hits 3 --threads 1 --json
done
