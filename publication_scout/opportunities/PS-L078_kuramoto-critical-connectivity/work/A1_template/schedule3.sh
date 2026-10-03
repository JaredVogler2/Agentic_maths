#!/bin/bash
# sequential, one core, each job time-capped
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$(dirname "$0")"
timeout 330 python3 outer3.py 6 1 21 300 0.69 rand        # calibration: can random search find S7-like templates?
timeout 330 python3 outer3.py 6 1 22 300 0.6916 s7
timeout 330 python3 outer3.py 8 1 23 300 0.6916 s7
timeout 330 python3 outer3.py 8 1 24 300 0.6916 cluster4
timeout 330 python3 outer3.py 10 1 25 300 0.6916 cluster4
timeout 330 python3 outer3.py 10 1 26 300 0.6916 s7
timeout 330 python3 outer3.py 12 0 27 300 0.6916 cluster4
timeout 330 python3 outer3.py 8 1 28 300 0.6916 rand
