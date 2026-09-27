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
