#!/bin/bash
# after the m = 8 run (pid 27072): independent scipy-BnB validation of the K5 P3+K2 exhaustive run
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
while kill -0 27072 2>/dev/null; do sleep 5; done
echo "$(date -u +%FT%TZ) start validation"
timeout 900 nice -n 5 python3 validate_k5_p3k2.py ../results/validation_K5_P3+K2_scipyBnB.json
echo "$(date -u +%FT%TZ) end validation (exit $?)"
