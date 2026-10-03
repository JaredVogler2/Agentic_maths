#!/bin/bash
# resumable: run_cegar.sh OUT  (all 299 cases, descending order, skipping cases already in OUT)
cd "$(dirname "$0")"
OUT=$1; touch $OUT
python3 leaf11_cegar_verify.py ../work/A4_leaf11_exact/cases.txt 0 299 desc $OUT >> $OUT
