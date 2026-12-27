#!/usr/bin/env bash
# Run from problem 12. Supply buckygen 1.1 source directory then optional orders.
set -euo pipefail
src=$(realpath "$1")
shift
scripts=$(realpath scripts)
(cd "$src" && sha256sum --check --status <<'SUMS'
e379e7939686f93129274f3bb87dab5a72f63eae137b0878a98b74d2b1f7aa2b  buckygen.c
b023a97cb9d6c17011a80bcd8b8697f24192c570a4a66c526f0bf4e0281ebfcc  splay.c
fa0d202c67861e9da37e1fafcd71627823355507e4bc26501c76fce8b27a5d8e  buckygen-guide.txt
SUMS
)
(cd "$scripts" && sha256sum --check --status <<'SUMS'
802a6f1e42bba0535500e4d30ca9d817b13af50140399c70c0fccf916fea0775  emit.cpp
a98db9b5af11156c77a8f19ea73ae078797811bbf1df64ba3b08e5ab79eb1447  check_cover.cpp
c7a97329a38496c1616117b3df423529f69a01defa07ac2e7b0b4650e9acdbe0  clar_sweep.cpp
SUMS
)
d=$(mktemp -d)
echo "Temporary streams in $d" >&2
gcc -O3 "$src/buckygen.c" -o "$d/generate"
cd "$d"
if (($# == 0)); then set -- 128 130; fi
for n in "$@"; do
    python3 "$scripts/wide.py" "$scripts" . "$n"
    g++ -std=c++17 -O3 emit.cpp -o emit
    g++ -std=c++17 -O3 check_cover.cpp -o check
    count=$(awk -v n="$n" '$1==n && $3=="|" {print $4}' "$src/buckygen-guide.txt")
    ./generate -d "${n}d" > graphs.pc
    ./emit "$n" < graphs.pc > witnesses.bin
    ./check "$n" "$count" graphs.pc witnesses.bin
    sha256sum graphs.pc witnesses.bin
done
