#!/usr/bin/env bash
# PS-L037 publication-facing verification gate.
# Runs the exact lower-bound witness, the primary finite upper-bound computation, and the independent GMP red team.
set -euo pipefail
VER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OPP="$(dirname "$VER")"
ROOT="$(cd "$OPP/../../.." && pwd)"
cd "$ROOT"
REL="publication_scout/opportunities/PS-L037_bimatrix-max-nash-equilibria"
EV="${PS_L037_EVIDENCE_DIR:-$VER/evidence}"
REDTEAM_DATA="${PS_L037_REDTEAM_DATA_DIR:-/tmp/ps-l037-redteam-data}"
mkdir -p "$EV" "$REDTEAM_DATA"; rm -f "$EV"/*.log "$EV"/PASS.txt

echo "PS-L037 publication verification"
python3 "$REL/findings/F03_4x6-maximum-29/verify_game.py" | tee "$EV/lower_bound.log"
grep -Fq "PASS: 29 Nash equilibria, nondegenerate" "$EV/lower_bound.log"

DATA_DIR="${PS_L037_DATA_DIR:-/tmp/ps-l037-data}"   bash "$REL/findings/F03_4x6-maximum-29/verify_upper_bound.sh" | tee "$EV/upper_bound.log"
grep -Fq "max stable-set bound: 30" "$EV/upper_bound.log"
grep -Fq "K=16:" "$EV/upper_bound.log"
grep -Fq "SAT (two disjoint stable sets of size 16 exist) for 0:" "$EV/upper_bound.log"
grep -Fq "SAT (two disjoint stable sets of size 15 exist) for 3:" "$EV/upper_bound.log"

DATA_DIR="${PS_L037_REDTEAM_DATA_DIR:-/tmp/ps-l037-redteam-data}"   bash "$REL/red_team/run_red_team.sh" | tee "$EV/red_team.log"
# run_red_team.sh is fail-fast; retain a simple textual evidence marker after all stages return 0.

python3 - "$REL/work/A2_stable_set_4x6/data_manifest.sha256" "$EV/manifest_snapshot.txt" <<'PY'
import pathlib, sys
src=pathlib.Path(sys.argv[1]).read_text()
assert "9a770e1534d987931cef533e3728d79e41d235ab42ad0e8d5e01254607c7442a  p10_4.txt" in src
pathlib.Path(sys.argv[2]).write_text(src)
PY
printf '%s\n' PS_L037_PUBLICATION_VERIFY_PASS | tee "$EV/PASS.txt"
