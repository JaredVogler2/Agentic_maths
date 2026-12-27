#!/usr/bin/env bash
# Offline checks for the 2026-12-27 snapshot. Run with Bash, assertions enabled.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
export PYTHONDONTWRITEBYTECODE=1
python3 -c 'import flint, sys; sys.exit("Enable assertions") if not __debug__ else None'
python3 "$root/records/verify.py"
d=$(mktemp -d)
trap 'rm -rf -- "$d"' EXIT
cd "$root/08-six-state-phylogenies"
for test in snowflake five six dissymmetry; do
    python3 "scripts/$test.py" | diff -u "results/$test.txt" -
done
g++ -O3 -std=c++17 scripts/census.cpp -o "$d/census"
g++ -O3 -std=c++17 scripts/closure.cpp -o "$d/closure"
"$d/census" 23 >"$d/23" 2>"$d/log"
"$d/closure" 23 "$d/23" | diff -u <(grep -E '^(23 distinct|All state pairs)' results/closure.txt) -
echo '08 passed with all 23-leaf shapes'
cd "$root/11-crystal-grid"
for r in 2 3 4; do
    python3 scripts/independent.py "results/cell$r.json" | diff -u "results/verified$r.txt" -
done
echo '11 passed on three grid sizes'
cd "$root/09-five-stage-designs"
g++ -O3 -std=c++17 scripts/enumerate.cpp -o "$d/search"
python3 scripts/sweep.py "$d/search" results/multipliers.txt | diff -u results/sweep.txt -
for test in tail_en frontier normalize; do
    python3 "scripts/$test.py" | diff -u "results/$test.txt" -
done
echo '09 passed for all four rows, terminal and tail bounds, and cutoff tests'
cd "$root/12-fullerene-clar-bound"
python3 scripts/flip.py | diff -u results/flip.txt -
echo '12 passed for the modified leapfrog examples'
