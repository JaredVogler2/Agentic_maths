#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../" && pwd)"
REL="publication_scout/opportunities/PS-L046_site-percolation-lower-bound"
cd "$ROOT"
python3 "$REL/verification/check_boxes_exact.py" | tee /tmp/ps-l046-boxes.log
grep -Fq "CERTIFIED: p_c^site(Z^2) >= 139197/250000 = 0.556788" /tmp/ps-l046-boxes.log
grep -Fq "negative controls behaving as expected: 4 of 4" /tmp/ps-l046-boxes.log
grep -Fq "OVERALL: ALL CHECKS PASSED" /tmp/ps-l046-boxes.log
python3 "$REL/verification/check_histories_bruteforce.py" | tee /tmp/ps-l046-histories.log
echo PS_L046_PUBLICATION_VERIFY_PASS
