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
compare calendar_checks
compare referee
if [[ ${1:-} == --core ]]; then exit 0; fi
compare mixture
compare referee_cross
d=$(mktemp -d)
trap 'rm -rf -- "$d"' EXIT
g++ -O3 -std=c++17 scripts/mixture_scan.cpp -o "$d/scan"
python3 scripts/mixture.py --scan | "$d/scan" | diff -u results/mixture_scan.txt -
python3 scripts/tilt_scan.py "$d/scan" | diff -u results/tilt_scan.txt -
echo 'Matched original and 12 modified objectives in the unpruned scans'
