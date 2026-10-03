#!/bin/bash
# 2026-10-03 run k2ueab: exhaustive r=6, n=21,22,23 (all shapes), seed 1, 300 random tries, exhaustive tight fallback.
set -x
cd "$(dirname "$0")"
[ -f shapes_upto23.pkl ] || python3 count_shapes.py 23 > shape_counts_upto23.txt
sha256sum shapes_upto23.pkl > pickle_hash_upto23.sha256
python3 search.py 6 21 300 1 1 && python3 search.py 6 22 300 1 1 &
python3 search.py 6 23 300 1 1 &
wait
