#!/bin/bash
# 2026-10-03 continuation run, sequential single core: wider gap box [1e-7, e^8], t in [e^-12, e^8]
cd "$(dirname "$0")"
for n in 6 7 8 10; do python3 search4.py $n 41 200 all 1e-7 8 >> run_wide.log 2>&1; done
for n in 6 8; do python3 search4.py $n 42 200 balanced 1e-7 8 >> run_wide.log 2>&1; done
echo DONE >> run_wide.log
