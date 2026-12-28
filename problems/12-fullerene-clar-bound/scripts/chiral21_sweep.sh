#!/usr/bin/env bash
# Verify the sufficient N/20 parent condition for 46 through 80.
# From the study folder, pass the pinned buckygen 1.1 source directory.
set -euo pipefail
d=$(mktemp -d)
(
  cd "$1"
  sha256sum -c --status <<'SUMS'
e379e7939686f93129274f3bb87dab5a72f63eae137b0878a98b74d2b1f7aa2b  buckygen.c
b023a97cb9d6c17011a80bcd8b8697f24192c570a4a66c526f0bf4e0281ebfcc  splay.c
SUMS
  gcc -O3 buckygen.c -o "$d/gen"
)
sed 's/target = (n - 20 + 9) \/ 10;/target = (n + 19) \/ 20;/' scripts/clar_sweep.cpp > "$d/search.cpp"
grep -Fq 'target = (n + 19) / 20;' "$d/search.cpp"
g++ -std=c++17 -O3 "$d/search.cpp" -o "$d/check"
echo 'parent_order threshold records max_calls'
for n in $(seq 46 2 80); do
  "$d/gen" -d "${n}d" | "$d/check" "$n"
done
