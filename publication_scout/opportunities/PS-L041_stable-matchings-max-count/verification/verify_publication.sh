#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
cd "$ROOT"
P="publication_scout/opportunities/PS-L041_stable-matchings-max-count/verification"
python3 "$P/check_fidelity.py"
python3 "$P/verify_all.py"
python3 "$P/check_f09.py" --no-brute
python3 "$P/check_f09_realisation.py" 40
python3 "$P/check_helix_proof_lemmas.py" 12 --quick
echo "PS-L041 publication verification PASS"
