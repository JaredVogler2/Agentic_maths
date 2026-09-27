# Pilot: open-shop normality threshold eta(3) (lead O-04)

Exploratory feasibility pilot, 2026-09-27. Not a result.

* `normal.py`: exact normality test for integer O3||Cmax instances (CP-SAT feasibility of makespan Lmax; interval
  variables with no-overlap per machine and per job). Integer start times are without loss of generality for integer
  data. Reproduces Sevastyanov's bad instance: one job (K,K,K) plus three fillers of length K-1 per machine is
  non-normal (ratio 1 + 3(K-1)/K -> 4); with four fillers per machine it is normal.
* `pilot_search.py`: structured search over 1-3 "big" jobs plus uniform fillers (K = 12). Output (10.4 s, 5,588
  exact checks): best non-normal ratio 3.75 = 1 + 3·11/12, i.e. only the known construction. No evidence either way
  about eta(3) > 4; the family is too narrow.

Conclusion for triage: the exact oracle is cheap (about 2 ms per small instance), so a much broader, structured search
and certificate generation are feasible. Whether eta(3) > 4 is unknown.

## Pilot 2 (hill climbing, 600 s per seed) and pilot 3 (Sviridenko gap), 2026-09-27

* `pilot_hill.py K SEED BUDGET`: random cores of 1–4 multi-operation jobs + per-machine fillers, climbing L while
  CP-SAT certifies abnormality. Seeds 1 (K = 24) and 2 (K = 30): best abnormal ratios 3.708 and 3.500, below the
  known construction at the same granularity (1 + 3·23/24 = 3.875). The random sampler is too weak; logs
  `hill_s1.log`, `hill_s2.log`.
* `pilot_svir.py m SEED BUDGET` with `opt.py` (exact CP-SAT makespan): hill-climbs (OPT − LB)/omax over instances with
  <= 9 jobs, K = 6. Best found 0.5 for m = 3 and m = 4 (a violation of Sviridenko's conjecture needs > 1); logs
  `svir_m3.log`, `svir_m4.log`.
* Hand analysis (orchestrator): with unit "big" jobs and fillers of length 1 − δ, a big job's operations must occupy
  slot indices at distance >= 2 unless another big job precedes it on the later machine; several full unit jobs can
  interleave cyclic staircases (e.g. 3 full jobs + 2 fillers per machine is normal at L = 5 − 2δ). So beating 4 needs
  a different rigidity mechanism than the known construction.
