cd "$(dirname "$0")"
python3 a3.py cma signedP 11 300 runs/cma_signedP_fromF02 init_F02.json > runs/cma_signedP_fromF02.out
python3 a3.py cma signedP 12 420 runs/cma_signedP_s12 > runs/cma_signedP_s12.out
python3 a3.py sobol signedP 13 150 runs/sobol_signedP_s13 > runs/sobol_signedP_s13.out
python3 a3.py walk signedP 14 180 runs/walk_signedP_s14 > runs/walk_signedP_s14.out
