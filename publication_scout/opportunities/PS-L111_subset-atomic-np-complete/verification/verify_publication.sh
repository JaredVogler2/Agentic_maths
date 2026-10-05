#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
cd "$ROOT"
python3 publication_scout/opportunities/PS-L111_subset-atomic-np-complete/verification/make_manifest.py --check
python3 publication_scout/opportunities/PS-L111_subset-atomic-np-complete/verification/check_f04_monotone_equivalence.py
python3 publication_scout/opportunities/PS-L111_subset-atomic-np-complete/verification/check_f04_arbitrary_delta_milp.py
python3 publication_scout/opportunities/PS-L111_subset-atomic-np-complete/verification/check_f04_arbitrary_delta_milp.py --negative-control
echo "PS-L111 / F04 publication verification PASS"
