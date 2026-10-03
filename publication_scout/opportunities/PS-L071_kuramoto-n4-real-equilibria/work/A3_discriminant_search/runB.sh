cd "$(dirname "$0")"
python3 a3.py cma posP 21 240 runs/cma_posP_fromF04 init_F04.json > runs/cma_posP_fromF04.out
python3 a3.py cma posP 22 420 runs/cma_posP_s22 > runs/cma_posP_s22.out
python3 a3.py sobol posP 23 150 runs/sobol_posP_s23 > runs/sobol_posP_s23.out
python3 a3.py walk posP 24 120 runs/walk_posP_s24 > runs/walk_posP_s24.out
python3 a3.py cma posP0 25 120 runs/cma_posP0_s25 > runs/cma_posP0_s25.out
