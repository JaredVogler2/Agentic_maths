#!/usr/bin/env bash
# Check decompressed research data without making extra copies.
set -euo pipefail
cd "$(dirname "$0")"
if (( $# == 0 )); then set -- [0-9]*/; fi
for dir in "$@"; do
  (
    cd "$dir"
    while read -r expected file; do
      actual=$(zstd -qdc -- "$file.zst" | sha256sum)
      test "${actual%% *}" = "$expected" || { echo "Failed $dir/$file" >&2; exit 1; }
      echo "Matched ${dir%/}/$file"
    done < SHA256SUMS
  )
done
