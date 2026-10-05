#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
cd "$ROOT"
python3 publication_scout/opportunities/PS-L111_subset-atomic-np-complete/verification/check_f03_monotone_1in3.py
python3 publication_scout/opportunities/PS-L111_subset-atomic-np-complete/verification/check_f03_definition_milp.py
python3 publication_scout/opportunities/PS-L111_subset-atomic-np-complete/verification/check_f03_definition_milp.py --negative-control
echo "PS-L111 publication verification PASS"
