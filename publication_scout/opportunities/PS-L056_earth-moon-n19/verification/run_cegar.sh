#!/bin/bash
# resumable: run_cegar.sh START END OUT  (processes cases START..END-1 of work/A4_leaf11_exact/cases.txt)
cd "$(dirname "$0")"
S=$1; E=$2; OUT=$3; touch $OUT; DONE=$(wc -l < $OUT)
python3 leaf11_cegar_verify.py ../work/A4_leaf11_exact/cases.txt $((S+DONE)) $E >> $OUT
