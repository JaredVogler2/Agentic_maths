# A1: Friedland–Peled Theorem 6.6 transfer-matrix bounds (certified)

* `torus_rho.c` — certified interval for β~(a,b), the spectral radius of FP's dimer transfer matrix on the a×b torus
  cross-section. Build: `gcc -O2 -frounding-math -fopenmp -o torus_rho torus_rho.c -lm`; run:
  `OMP_NUM_THREADS=2 ./torus_rho a b [iters] [tol]`. Memory 2·8·2^(ab) bytes (28 sites ≈ 4.3 GB).
* `runs/t_a_b.out` — RESULT lines (hex-exact lower/upper bounds; `checked_states` = 2^(ab)); `.err` = progress.
* `fp_bound.py` — assembles FP Thm 6.6 lower/upper bounds in arb from the intervals (`fp_bound_n24.out`: sizes ≤ 24;
  `fp_bound_n27.out`: + (5,5),(2,13),(3,9); `fp_bound_final.out`: + (4,7)).
* `extrapolate.py` — NON-rigorous family-limit / ansatz analysis (F03), output `extrapolate.out`.
