#!/bin/bash
# Re-run work/A1_exhaustive/enum_screen for each class with EVERY certificate printed (mode 0, sample 1; same
# tries = 60 and seed = 1 as the original runs) and pipe the full stream into the independent checker
# verification/stream_check (2 processes per class; classes run one after another).
# Per class writes stream_results/<tag>.{stream.json,hist.txt,U.txt,enum_stderr.txt,status}.
# Usage: bash run_stream_checks.sh "N K num den" ...      (default: all nine A1 classes, small ones first)
set -u
V="$(cd "$(dirname "$0")" && pwd)"
E="$V/../work/A1_exhaustive/enum_screen"
OUT="$V/stream_results"
mkdir -p "$OUT"
if [ $# -eq 0 ]; then
  set -- "4 3 3 1" "7 2 5 2" "5 3 3 1" "9 2 5 2" "6 3 3 1" "5 4 13 4" "7 3 10 3" "5 5 17 5" "6 4 13 4"
fi
for spec in "$@"; do
  set -- $spec
  tag="C_N$1_K$2_r$3-$4"
  start=$(date -u +%FT%TZ); t0=$(date +%s)
  timeout 7000 "$E" "$1" "$2" "$3" "$4" 60 1 0 1 2> "$OUT/$tag.enum_stderr.txt" \
    | "$V/stream_check" "$1" "$2" "$3" "$4" "$OUT/$tag.U.txt" "$OUT/$tag.hist.txt" > "$OUT/$tag.stream.json"
  st=("${PIPESTATUS[@]}")
  t1=$(date +%s)
  echo "{\"tag\": \"$tag\", \"started_utc\": \"$start\", \"wall_sec\": $((t1 - t0)), \"enum_exit\": ${st[0]}, \"check_exit\": ${st[1]}}" > "$OUT/$tag.status"
  cat "$OUT/$tag.status"
done
