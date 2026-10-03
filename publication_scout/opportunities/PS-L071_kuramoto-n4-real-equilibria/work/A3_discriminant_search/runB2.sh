cd "$(dirname "$0")"
python3 a3.py cma posP 22 240 runs/cma_posP_s22 > runs/cma_posP_s22.out
python3 a3.py sobol posP 23 90 runs/sobol_posP_s23 > runs/sobol_posP_s23.out
