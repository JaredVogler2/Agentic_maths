#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
OPP="$ROOT/publication_scout/opportunities/PS-L056_earth-moon-n19"
V="$OPP/verification"
RT="$OPP/red_team/T12_T15_audit_scripts"
LOG="$V/publication_gate.log"
PASS="$V/PASS.txt"
rm -f "$PASS" "$LOG"
exec > >(tee "$LOG") 2>&1

stage(){ printf '\n=== %s ===\n' "$1"; }

stage "environment"
python --version
git --version
python - <<'PY'
import networkx
assert networkx.__version__ == "3.6.1", networkx.__version__
print("networkx", networkx.__version__)
PY

stage "large frozen artifact digests"
sha256sum "$ROOT/results/P03/leaf16/cores_R_canonical_complements.g6.gz" "$ROOT/results/P03/leaf16/attach_R_all_cores.log.gz"

stage "frozen dependency and branch checker"
python "$V/chain_check.py" | tee "$V/chain_evidence.json"

stage "leaf-11 setup from definitions"
python "$V/check_setup.py"
python "$V/check_orbits.py" "$OPP/work/A4_leaf11_exact/cases.txt"

stage "t12/t15 arithmetic and hostile checks"
(
  cd "$RT"
  python arith.py
  python diamond.py
  python dg.py
  python w2.py
)
python "$V/g4_check.py"

stage "external through-18 dependency at pinned commit"
EXT="$ROOT/.psl056_external/earth_moon_small_order"
rm -rf "$ROOT/.psl056_external"
mkdir -p "$ROOT/.psl056_external"
git clone --quiet https://github.com/EpsilonPhoenix/earth_moon_small_order.git "$EXT"
git -C "$EXT" checkout --quiet 47c8a9b928835365ae28e082f37263451a734805
test "$(git -C "$EXT" rev-parse HEAD)" = "47c8a9b928835365ae28e082f37263451a734805"
(
  cd "$EXT"
  sha256sum -c MANIFEST.sha256
  python check_project.py --require-lean
)
rm -rf "$ROOT/.psl056_external"

stage "index consistency"
python "$ROOT/publication_scout/tools/build_index.py" --check

stage "negative-control marker"
grep -q '"negative_controls": 5' "$LOG"

printf 'PS-L056 PUBLICATION GATE PASS\n' > "$PASS"
cat "$PASS"
