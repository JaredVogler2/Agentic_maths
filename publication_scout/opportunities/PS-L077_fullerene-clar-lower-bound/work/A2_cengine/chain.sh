#!/bin/bash
cd "$(dirname "$0")"
while pgrep -f run_range.sh > /dev/null; do sleep 20; done
./run_witness.sh $(seq 20 2 110 | grep -v '^22$') > out/witness.log 2>&1
./run_witness.sh 112 114 116 118 120 >> out/witness.log 2>&1
