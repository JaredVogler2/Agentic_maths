#!/bin/bash
# Resumable sweep: for each v, compute min(C(G), T+1) for all fullerenes on v vertices, T = ceil((v-20)/10);
# report graphs with C(G) <= T (exact values).  Output out/v<v>.txt (idx c) and out/v<v>.sum (histogram).
cd "$(dirname "$0")"
B=../buckygen/buckygen-1.1/buckygen
for v in "$@"; do
  [ -f out/v$v.sum ] && continue
  T=$(( (v - 20 + 9) / 10 ))
  start=$(date +%s)
  $B -d ${v}d 2>/dev/null | ./clarbound $((T+1)) $T > out/v$v.tmp 2> out/v$v.err && mv out/v$v.tmp out/v$v.txt && \
    echo "v=$v T=$T $(cat out/v$v.err) sec=$(( $(date +%s) - start ))" > out/v$v.sum
done
