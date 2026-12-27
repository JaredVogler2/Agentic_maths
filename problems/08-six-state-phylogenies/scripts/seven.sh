#!/usr/bin/env bash
# Supply an empty working directory, then optional orders 22 through 33.
set -euo pipefail
d=${1:?provide a working directory}
shift
mkdir -p "$d"
g++ -O3 -std=c++17 scripts/seven_generate.cpp -lgmpxx -lgmp -o "$d/gen"
g++ -O3 -std=c++17 scripts/seven_verify.cpp -lgmpxx -lgmp -o "$d/check"
if (($# == 0)); then set -- {22..33}; fi
for n in "$@"; do
    "$d/gen" "$n" > "$d/seven$n.txt" 2> "$d/generate$n.log"
    cat "$d/generate$n.log"
    (cd "$d" && sha256sum "seven$n.txt")
    "$d/check" "$n" "$d/seven$n.txt"
done
