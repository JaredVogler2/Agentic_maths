#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
if test -f SHA256SUMS; then sha256sum -c --quiet SHA256SUMS; fi
case "${1:-}" in ""|--core) ;; *) echo "Use --core or omit the argument" >&2; exit 2;; esac
python3 -c 'import sys; sys.exit("Enable assertions") if not __debug__ else None'
compare() {
  local name=$1
  shift
  "$@" | diff -u "results/$name.txt" -
  echo "Matched $name"
}
for name in cluster_audit local_packing primitive blocks; do
  compare "$name" python3 "scripts/$name.py"
done
compare contacts python3 scripts/check_slabs.py
if [[ ${1:-} == --core ]]; then
  echo "Core only. Continuous frequency verification still required."
  exit 0
fi
d=$(mktemp -d)
trap 'rm -f -- "$d/boxes"; rmdir -- "$d"' EXIT
g++ -O3 -std=c++17 scripts/global_boxes.cpp -o "$d/boxes" -lgmpxx -lgmp
compare planes python3 scripts/verify_planes.py results/planes.json
compare global python3 scripts/verify_global.py results/global.json "$d/boxes" "${JOBS:-1}"
compare field_audit python3 scripts/field_audit.py results/global.json
echo "All archived comparisons passed."
