#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$(dirname "$0")"
timeout 400 python3 outer2.py 6 1 11 360 1
timeout 400 python3 outer2.py 8 1 12 360 1
timeout 400 python3 outer2.py 6 1 13 360 0
timeout 400 python3 outer2.py 8 1 14 360 0
timeout 400 python3 outer2.py 8 0 15 300 0
timeout 400 python3 outer2.py 10 1 16 360 0
timeout 400 python3 outer2.py 10 1 17 360 1
timeout 400 python3 outer2.py 12 0 18 300 0
