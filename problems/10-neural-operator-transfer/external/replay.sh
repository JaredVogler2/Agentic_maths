#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
if test -f SHA256SUMS; then sha256sum -c --quiet SHA256SUMS; fi
case "${1:-}" in ""|--core) ;; *) echo "Use --core or omit the argument" >&2; exit 2;; esac
python3 -c 'import sys; sys.exit("Enable assertions") if not __debug__ else None'
compare() {
    python3 "scripts/$1.py" | diff -u "results/$1.txt" -
    echo "Matched $1"
}
compare three_systems
compare reduced
if [[ ${1:-} == --core ]]; then exit 0; fi
python3 scripts/check_uncertain.py --panel | diff -u results/check_uncertain.txt -
echo 'Matched 1270 optimization checks and 5120 endpoint vectors'
compare polytope_audit
