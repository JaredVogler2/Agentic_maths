#!/bin/bash
# T2-N06 bounded background lottery (orchestrator, 2026-09-26): search for an n = 10 word of length 82 containing
# every permutation of [10] as a subsequence (would give A062714 a(10) <= 82). 4 runs x 2700 s on one core.
# Parameters from the verification pilot's best schedule (verify_T2-N06.md): T0 2, T1 0.4, 1e6 iters/round, perturb 5.
cd "$(dirname "$0")/.."
RAD=912345678a9123456789a12345679812345a69781234596a78123495678123a9456781239a456781239
for spec in "0 101" "$RAD 102" "0 103" "$RAD 104"; do
  set -- $spec; seed=$1; rng=$2
  echo "== $(date -u +%FT%TZ) run rng=$rng seed=$( [ "$seed" = 0 ] && echo random || echo radomirovic83 )"
  timeout 2800 ./ssq_sa3 10 82 "$seed" 2700 $rng 2 0.4 1000000 5
  echo "== $(date -u +%FT%TZ) exit=$?"
done
echo "CAMPAIGN DONE $(date -u +%FT%TZ)"
