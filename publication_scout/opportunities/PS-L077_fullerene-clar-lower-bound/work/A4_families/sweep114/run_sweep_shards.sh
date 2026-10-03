#!/bin/bash
# Sharded, resumable version of work/A2_cengine/run_witness.sh (A4 copy; writes only under this folder).
# usage: run_sweep_shards.sh MOD v1 v2 ...   Each shard res/MOD: clarbound cap T+1 with witnesses, independent checker
# (check_witness_shard.py = verification/check_witness_stream.py + res/mod argument), sha256, delete witness, mark .ok
cd "$(dirname "$0")"
W=../..
B=$W/buckygen/buckygen-1.1/buckygen
CB=$W/A2_cengine/clarbound
CL=$W/../verification/claims_violators.json
MOD=$1; shift
mkdir -p wit ok out
for v in "$@"; do
 T=$(( (v - 20 + 9) / 10 ))
 for ((r=0; r<MOD; r++)); do
  tag=v${v}_${r}of${MOD}
  [ -f ok/$tag.ok ] && continue
  start=$(date +%s)
  $B -d ${v}d $r/$MOD 2>/dev/null | $CB $((T+1)) $T -w wit/$tag.bin > out/$tag.txt 2> out/$tag.err || { echo "ENGINE FAILED $tag"; exit 1; }
  python3 check_witness_shard.py $v wit/$tag.bin $CL $r/$MOD > out/$tag.chk 2>&1 || echo "CHECK FAILED $tag (see out/$tag.chk)"
  sha256sum wit/$tag.bin | cut -c1-64 >> out/$tag.chk
  rm -f wit/$tag.bin
  echo "$tag T=$T $(cat out/$tag.err) total_sec=$(( $(date +%s) - start ))" >> out/$tag.chk
  grep -q CHECKED out/$tag.chk && mv out/$tag.chk ok/$tag.ok
 done
done
