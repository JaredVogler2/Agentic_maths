#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
OPP="$ROOT/publication_scout/opportunities/PS-L046_site-percolation-lower-bound"

cd "$OPP"
echo "[PS-L046] exact finite certificate"
python3 verification/check_boxes_exact.py

echo "[PS-L046] required publication artifacts"
test -s findings/F01_full-history-bound-0556788/PROOF_reduction.md
test -s red_team/HOSTILE_REFEREE_REDUCTION_2026-10-04.md
test -s literature/NOVELTY_AUDIT_2026-10-04.md
test -s manuscript/NOTE_draft.md
grep -q "Lemma 4.2 (ω is Bernoulli(q)" findings/F01_full-history-bound-0556788/PROOF_reduction.md
grep -q "SURVIVES_WITH_FIXES" red_team/HOSTILE_REFEREE_REDUCTION_2026-10-04.md

echo "[PS-L046] publication verification gate PASS"
