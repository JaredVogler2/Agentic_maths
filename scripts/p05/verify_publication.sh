#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
W="${TMPDIR:-/tmp}/p05_publication_verify"
rm -rf "$W"; mkdir -p "$W"

echo "P05 publication verification"
python3 --version

echo "[1/7] Build C verifier"
cc -O2 -std=c11 -Wall -Wextra -Werror -o "$W/p05_verify_c" verifiers/p05_verify.c

echo "[2/7] Verify exact theorem dependency H (351 SHA-256 entries)"
test "$(wc -l < results/P05/verification/H351_manifest.sha256)" -eq 351
sha256sum -c --quiet results/P05/verification/H351_manifest.sha256

echo "[3/7] Verify all frozen base certificates through C + Python implementations"
python3 results/P05/verification/verify_bases.py "$W/p05_verify_c" "$W/base_results.json"

echo "[4/7] Generate deterministic sweep and negative controls"
# 100000 is the heavier archival reproduction sweep; 17..99999 is sufficient
# for all six deterministic negative-control source certificates.
python3 -m src.p05.construct --range 17 99999 > "$W/sweep.jsonl"
python3 results/P05/verification/index_check.py "$W/sweep.jsonl" 17 99999
python3 results/P05/verification/negative_controls.py "$W/sweep.jsonl" "$W/negative.jsonl"
"$W/p05_verify_c" --stream --quiet --min-modulus 3 --min-hits 2 "$W/negative.jsonl" && { echo "negative controls unexpectedly accepted"; exit 1; } || true

echo "[5/7] Audit structural lemmas"
python3 tests/p05/audit_lemmas.py

echo "[6/7] Audit induction thresholds"
python3 tests/p05/audit_thresholds.py

echo "[7/7] Audit hidden assumptions"
python3 tests/p05/audit_hidden.py

echo "P05_PUBLICATION_VERIFY_PASS"
