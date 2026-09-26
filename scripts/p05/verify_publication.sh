#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

echo "P05 publication verification"
echo "repository: $ROOT"
python3 --version

echo "[1/5] Verify frozen finite bases + SHA-256 manifest"
python3 results/P05/verification/verify_bases.py

echo "[2/5] Run negative controls"
python3 results/P05/verification/negative_controls.py

echo "[3/5] Audit structural lemmas"
python3 tests/p05/audit_lemmas.py

echo "[4/5] Audit induction thresholds"
python3 tests/p05/audit_thresholds.py

echo "[5/5] Audit hidden assumptions"
python3 tests/p05/audit_hidden.py

echo "P05_PUBLICATION_VERIFY_PASS"
