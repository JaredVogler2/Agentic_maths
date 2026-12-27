#!/usr/bin/env bash
# Run from this problem folder. Optional argument is the local source folder.
set -euo pipefail
code=$(realpath scripts/clar_sweep.cpp)
dest=$(mktemp -d)
base=https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/work/buckygen/buckygen-1.1
for file in buckygen.c splay.c buckygen-guide.txt; do
    if [[ $# == 1 ]]; then
        cp "$1/$file" "$dest/$file"
    else
        curl -fsSL "$base/$file" -o "$dest/$file"
    fi
done
cd "$dest"
sha256sum --check --status <<'SUMS'
e379e7939686f93129274f3bb87dab5a72f63eae137b0878a98b74d2b1f7aa2b  buckygen.c
b023a97cb9d6c17011a80bcd8b8697f24192c570a4a66c526f0bf4e0281ebfcc  splay.c
fa0d202c67861e9da37e1fafcd71627823355507e4bc26501c76fce8b27a5d8e  buckygen-guide.txt
SUMS
gcc -O3 buckygen.c -o buckygen
g++ -std=c++17 -O3 "$code" -o sweep
echo 'vertices threshold graphs max_dfs_calls'
for n in $(seq 82 2 114); do
    ./buckygen -d "${n}d" | ./sweep "$n" > row
    expected=$(awk -v n="$n" '$1==n && $3=="|" {print $4}' buckygen-guide.txt)
    [[ $(awk '{print $3}' row) == "$expected" ]]
    cat row
done
