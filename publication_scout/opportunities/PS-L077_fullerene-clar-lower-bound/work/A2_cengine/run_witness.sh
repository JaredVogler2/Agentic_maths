#!/bin/bash
# Witness pass: re-run clarbound with -w, check every witness with the independent Python checker
# (verification/check_witness_stream.py), record the checker output and the witness sha256, delete the witness.
# For v not yet swept, this also produces the sweep output (out/v<v>.txt/.sum).  Resumable via wcheck/v<v>.ok.
# Optional shards: SHARDS=k splits buckygen generation with res/mod (each shard < 30 min).
cd "$(dirname "$0")"
B=../buckygen/buckygen-1.1/buckygen
mkdir -p wit wcheck out
SHARDS=${SHARDS:-1}
for v in "$@"; do
  [ -f wcheck/v$v.ok ] && continue
  T=$(( (v - 20 + 9) / 10 ))
  start=$(date +%s)
  if [ "$SHARDS" = 1 ]; then
    $B -d ${v}d 2>/dev/null | ./clarbound $((T+1)) $T -w wit/w$v.bin > out/v$v.wtxt 2> out/v$v.werr || exit 1
    python3 ../../verification/check_witness_stream.py $v wit/w$v.bin ../../verification/claims_violators.json > wcheck/v$v.log 2>&1 || { echo "CHECK FAILED v=$v"; exit 1; }
    sha256sum wit/w$v.bin | cut -c1-64 >> wcheck/v$v.log
    rm -f wit/w$v.bin
  else
    echo "sharded runs not implemented in this script" ; exit 1
  fi
  [ -f out/v$v.sum ] || { cp out/v$v.wtxt out/v$v.txt; echo "v=$v T=$T $(cat out/v$v.werr) sec=$(( $(date +%s) - start ))" > out/v$v.sum; }
  cmp -s out/v$v.wtxt out/v$v.txt || echo "NOTE v=$v: witness-pass report differs from sweep report" >> wcheck/v$v.log
  echo "v=$v $(cat out/v$v.werr) total_sec=$(( $(date +%s) - start ))" >> wcheck/v$v.log
  mv wcheck/v$v.log wcheck/v$v.ok
done
