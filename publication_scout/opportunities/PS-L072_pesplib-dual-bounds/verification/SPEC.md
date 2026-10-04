# PS-L072 verification spec

## Objects
* Instance (PESPlib, period T = 60): activities a = (O_a, H_a, l_a, u_a, w_a). Feasible timetable: event potential
  pi, tension x_a in [l_a, u_a] with x_a = pi_H - pi_O (mod 60). Objective: weighted slack sum_a w_a (x_a - l_a).
* Solution file: `N; D` lines (duration x_a).
* Lower-bound certificate: list of (signed simple cycle C, multiplier y_C >= 0).

## Checkers
1. `check_solution.py INSTANCE SOL [CLAIMED] [--complete-zero-weight]`: integer arithmetic; checks bounds, periodicity
   via BFS potentials over all activities, and the objective. With `--complete-zero-weight`, omitted activities are
   allowed only if they have weight 0 and the listed activities connect all events; each omitted activity then gets
   the unique duration l + ((pi_H - pi_O - l) mod 60), which must be <= u. Prints the number of activities checked.
   Second implementation: the official `data/verification.cpp` (Goerigk; Kruskal tree + fundamental-cycle tension
   check; compiled with `g++ -std=c++98`), outputs in `work/A0_official_verifier/`.
2. `check_lb_certificate.py INSTANCE CERT [CLAIMED_LB]`: exact rationals (`fractions.Fraction` of the stored floats).
   Re-derives each r_C from the instance; rejects open walks, repeated arcs, unknown activities, negative y, r_C = 0.
3. `test_lb_verifier.py [INSTANCE CERT]`: soundness against brute-force optima (60 feasible random 4-event instances,
   all 216,000 potentials enumerated) and 5 mutation negative controls on a real certificate.

## Validity argument for the cycle inequality (written proof)
Let C be a simple cycle (closed walk using each activity at most once) with forward set C+ and backward set C-. For any
feasible timetable, sum_{C+} x_a - sum_{C-} x_a = 60 z for an integer z (periodicity summed around C). With s = x - l:
N(s) := sum_{C+} s_a - sum_{C-} s_a = 60 z - (sum_{C+} l_a - sum_{C-} l_a) == r (mod 60), where
r = (-(sum_{C+} l - sum_{C-} l)) mod 60 in {0..59}. Suppose r != 0. Then N(s) != r - 60 + k for 0 < k < 60, i.e. either
N(s) >= r or N(s) <= r - 60.
* If N(s) >= r: sum_{C+} s >= r + sum_{C-} s >= r, so (60-r) sum_{C+} s >= r(60-r).
* If N(s) <= r - 60: sum_{C-} s >= 60 - r + sum_{C+} s >= 60 - r, so r sum_{C-} s >= r(60-r).
Both terms are nonnegative (s >= 0), hence (60-r) sum_{C+} s + r sum_{C-} s >= r (60-r) in both cases.

Aggregation: with y_C >= 0, colsum_a = sum_C y_C coef_{C,a}, mu_a = max(0, colsum_a - w_a), and 0 <= s_a <= u_a - l_a:
w.s >= sum_a (colsum_a - mu_a) s_a >= sum_C y_C r_C (60 - r_C) - sum_a mu_a (u_a - l_a). Alternatively, scaling all y
by lambda = min(1, min_a w_a / colsum_a) gives lambda * sum_C y_C r_C (60 - r_C). The objective is an integer, so the
ceiling of the larger value is a valid integer lower bound.

This is the classical cycle inequality family (Odijk 1994 type), weaker than flip / split inequalities (Lindner and
Masing, arXiv:2306.02746), so it cannot exceed the split-closure bound; it is used here as an independently checkable
baseline.
