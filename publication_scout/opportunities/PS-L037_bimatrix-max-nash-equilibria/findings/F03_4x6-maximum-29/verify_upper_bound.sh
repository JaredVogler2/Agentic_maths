#!/usr/bin/env bash
# Reproduce the computational step of F03: every simple 4-polytope with 10 facets has stable-set bound <= 30.
# Downloads Firsching's data (github.com/mo271/polytope-data, release v1.0), checks its hash, then runs
# hulls.py (facets, exact check), stableset.py (CP-SAT, implementation 1), indep_sat_check.py (CaDiCaL, impl. 2).
# Uses 2 cores; about 10 minutes.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; W="$HERE/../../work/A2_stable_set_4x6"; D="${DATA_DIR:-/tmp/ps-l037-data}"
mkdir -p "$D"; cd "$D"
[ -f p10_4.txt ] || { curl -sSL -o p10_4.txt.xz https://github.com/mo271/polytope-data/releases/download/v1.0/polytopalsimplicialspheres10_4.txt.xz; xz -dkf p10_4.txt.xz; }
echo "9a770e1534d987931cef533e3728d79e41d235ab42ad0e8d5e01254607c7442a  p10_4.txt" | sha256sum -c -
cd "$W"
python3 hulls.py "$D/p10_4.txt" "$D/big_facets.txt"
python3 stableset.py "$D/big_facets.txt" "$D/ssb_10facets.txt" 2
python3 indep_sat_check.py "$D/big_facets.txt" 16
python3 indep_sat_check.py "$D/big_facets.txt" 15 i190611,i202437,i242395
