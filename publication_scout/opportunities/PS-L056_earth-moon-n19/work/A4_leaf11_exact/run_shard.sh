#!/bin/bash
# resumable shard runner: run_shard.sh START END OUT
cd "$(dirname "$0")"
S=$1; E=$2; OUT=$3
touch $OUT
DONE=$(wc -l < $OUT)
python3 solve.py cases.txt --start $((S+DONE)) --end $E >> $OUT
