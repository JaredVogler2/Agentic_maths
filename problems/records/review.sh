#!/usr/bin/env bash
# Offline checks for the 2026-12-28 snapshot. Run with Bash, assertions enabled.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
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
python3 scripts/refinement_tiles.py | diff -u results/refinement_tiles.txt -
python3 scripts/rings.py | diff -u results/rings.txt -
echo '12 passed for triangular templates and 100 capped tubes'
cd "$root/11-crystal-grid"
python3 scripts/local_packing.py | diff -u results/local_packing.txt -
python3 scripts/verify_tubes.py results/tubes.json | diff -u results/tubes.txt -
python3 scripts/check_tubes.py | diff -u results/tubes_check.txt -
python3 scripts/ewald2.py | diff -u results/ewald2.txt -
echo '11 passed for one unbounded period and both numerical checks'
cd "$root/01-platelet-inventory"
python3 scripts/check_batches.py < results/new_batches.csv | diff -u results/batch_check.txt -
echo '01 passed for aggregation of 216 archived comparisons'

cd "$root/03-faers-counting-units"
python3 scripts/li_zhao.py | diff -u results/li_zhao.txt -
python3 scripts/check_labelled.py | diff -u results/check_labelled.txt -
python3 scripts/three_stats.py | diff -u <(head -n 1 results/three_stats.txt) -
echo '03 passed for the labelled study, direct cross-check and synthetic inversion'
cd "$root/12-fullerene-clar-bound"
python3 scripts/chiral.py | diff -u results/chiral.txt -
echo '12 passed for chiral array and seam checks'
cd "$root/11-crystal-grid"
python3 scripts/verify_planes.py results/planes.json | diff -u results/planes.txt -
python3 scripts/check_planes.py results/planes.json | diff -u results/planes_check.txt -
echo '11 passed for two unbounded periods and the numerical cross-checks'
cd "$root/08-six-state-phylogenies"
bash submission/replay.sh
echo '08 passed for all three computational checks in the journal packet'

cd "$root/09-five-stage-designs"
python3 scripts/mixture.py | diff -u results/mixture.txt -
g++ -O3 -std=c++17 scripts/mixture_scan.cpp -o "$d/mix"
python3 scripts/mixture.py --scan | "$d/mix" | diff -u results/mixture_scan.txt -
echo '09 passed for four randomized optima and the second exhaustive scan'
cd "$root/07-battery-terminal-value"
python3 scripts/reserve_envelope.py | diff -u results/reserve_envelope.txt -
python3 scripts/check_reserves.py | diff -u results/reserve_checks.txt -
echo '07 passed for the five-product reserve envelopes and LP and MILP tests'
cd "$root/10-neural-operator-transfer"
python3 scripts/three_systems.py | diff -u results/three_systems.txt -
echo '10 passed for the 512 corners and two defeating tables'
python3 scripts/reduced.py | diff -u results/reduced.txt -
echo '10 passed for 17 panel games, exact examples and 1200 synthetic checks'
cd "$root/09-five-stage-designs"
python3 scripts/calendar_checks.py | diff -u results/calendar_checks.txt -
echo '09 passed for calendar re-evaluation and four stability ranges'
cd "$root/12-fullerene-clar-bound"
for test in run_strips run_expectation; do
    python3 "scripts/$test.py" | diff -u "results/$test.txt" -
done
echo '12 passed for strip changes and face-color completions'
cd "$root/11-crystal-grid"
python3 scripts/check_slabs.py
python3 scripts/verify_slabs.py results/slabs.json | diff -u results/slabs.txt -
python3 scripts/verify_leakage.py results/slabs.json results/planes.json | diff -u results/leakage.txt -
python3 scripts/check_slabs.py results/slabs.json | diff -u results/slabs_check.txt -
echo '11 passed for the five planes, full cube and 12478 frequencies'
for test in primitive blocks; do
    python3 "scripts/$test.py" | diff -u "results/$test.txt" -
done
echo '11 passed for direct primitive corrections and local perturbation counts'
cd "$root/12-fullerene-clar-bound"
for test in family_audit chiral21_metric chiral21 chiral31 frequency2; do
    python3 "scripts/$test.py" | diff -u "results/$test.txt" -
done
echo '12 passed for chiral joins, transfer constructions and midpoint and tube checks'
