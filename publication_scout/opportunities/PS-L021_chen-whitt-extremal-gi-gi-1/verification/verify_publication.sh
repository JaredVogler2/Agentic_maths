#!/usr/bin/env bash
# PS-L021 one-command verification gate. Exit 0 iff every check passes.
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c manifest.sha256
python3 verify_transient.py
python3 smoothing_bound.py | tee /dev/stderr | grep -q "SMOOTHED VERSIONS ALSO VIOLATE (e = d = 1e-5): True"
python3 ss_spitzer_check.py > /dev/null
python3 verify_steady_state.py 8000 6000
echo "PS-L021 verification: ALL PASSED"
