cd "$(dirname "$0")"
python3 a3.py cma signedP 12 240 runs/cma_signedP_s12 > runs/cma_signedP_s12.out
python3 a3.py sobol signedP 13 90 runs/sobol_signedP_s13 > runs/sobol_signedP_s13.out
