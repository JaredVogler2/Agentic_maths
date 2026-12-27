#!/usr/bin/env bash
# From this problem folder. Argument 1 is buckygen-1.1 source directory.
# Remaining arguments are even orders, default all 82 through 126.
set -euo pipefail
src=$(realpath "$1")
shift
cd "$src"
sha256sum --check --status <<'SUMS'
e379e7939686f93129274f3bb87dab5a72f63eae137b0878a98b74d2b1f7aa2b  buckygen.c
b023a97cb9d6c17011a80bcd8b8697f24192c570a4a66c526f0bf4e0281ebfcc  splay.c
fa0d202c67861e9da37e1fafcd71627823355507e4bc26501c76fce8b27a5d8e  buckygen-guide.txt
SUMS
cd - >/dev/null
tmp=$(mktemp -d)
gcc -O3 "$src/buckygen.c" -o "$tmp/generate"
g++ -O3 -std=c++17 scripts/emit.cpp -o "$tmp/emit"
g++ -O3 -std=c++17 scripts/check_cover.cpp -o "$tmp/check"
cd "$tmp"
if (( $#==0 )); then set -- $(seq 82 2 126); fi
for n in "$@"; do
    count=$(awk -v n="$n" '$1==n && $3=="|" {print $4}' "$src/buckygen-guide.txt")
    ./generate -d "${n}d" > graphs.pc
    ./emit "$n" < graphs.pc > witnesses.bin
    ./check "$n" "$count" graphs.pc witnesses.bin
    sha256sum graphs.pc witnesses.bin
done
