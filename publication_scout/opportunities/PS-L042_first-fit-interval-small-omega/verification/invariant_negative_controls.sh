#!/bin/bash
# Negative controls for verification/check_invariant.c (PS-L042, 2026-10-03).
# usage: invariant_negative_controls.sh CHKINV_BINARY STATES_w3k8.txt STATES_w4k12.txt WORKDIR
# Each control below MUST print FAIL / BAD (non-zero exit); the last line repeats the genuine check (must be OK).
CHK=$1; S3=$2; S4=$3; D=$4
set -u
run() { echo "--- $1"; shift; "$@" | tail -1; echo "exit=${PIPESTATUS[0]}"; }
# C1: delete one state (seeded choice) from the w3k8 invariant -> closure must break
n=$(wc -l < "$S3"); for i in 1 2 3 1000 7057; do sed "${i}d" "$S3" > "$D/c1_$i.txt"; run "C1 delete line $i of $n (w=3,k=8)" "$CHK" 3 8 "$D/c1_$i.txt"; done
# C2: add an accepting state (flag 1, colour 1 with complete empty mask)  -> (III) must fail
cp "$S3" "$D/c2.txt"; echo "1 1:0" >> "$D/c2.txt"; run "C2 add accepting state" "$CHK" 3 8 "$D/c2.txt"
# C3: the w3k8 invariant claimed for k=7 (false claim: FF(3) >= 7 is true) -> must fail
run "C3 w3k8 file checked as w=3,k=7" "$CHK" 3 7 "$S3"
# C4: the w3k8 invariant claimed for w=4,k=8 -> must fail
run "C4 w3k8 file checked as w=4,k=8" "$CHK" 4 8 "$S3"
# C5: empty file -> must not pass
: > "$D/c5.txt"; run "C5 empty invariant" "$CHK" 3 8 "$D/c5.txt"
# C6: delete one random-ish line from the w4k12 invariant
sed '2437001d' "$S4" > "$D/c6.txt"; run "C6 delete line 2437001 (w=4,k=12)" "$CHK" 4 12 "$D/c6.txt"
# C7: w4k12 invariant checked as w=4,k=11 (false claim; FF(4) >= 11 is certified) -> must fail
run "C7 w4k12 file checked as w=4,k=11" "$CHK" 4 11 "$S4"
echo "--- genuine w=3,k=8"; "$CHK" 3 8 "$S3" | tail -1
