#!/usr/bin/env python3
"""Cross-check the search DP (work/A1_exact_dp/clearing_dp.py: competing-exponentials recursion, gmpy2.mpq) against the
independent verifier (verify_independent.py: SP1 policy evaluation with the inclusion-exclusion transition law,
fractions.Fraction) on seeded random rational parameter points.

For each point and a box B = [0..n]x[0..n]:
  * if the DP finds no negative Delta on B, the verifier must report box_optimal on B, and Delta(m) == D(m) exactly
    for every m in B (both equal the optimal index when SP1 is optimal on B);
  * otherwise, at the DP's first violating state m* (minimal n1+n2, then lexicographic) the verifier must give
    D(m*) < 0 and D(m*) == Delta(m*) exactly (SP1 is optimal on every state below m*'s level).
Usage: python3 cross_check.py [n_points] [box] [seed]
"""
import os, random, sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "work", "A1_exact_dp"))
from clearing_dp import solve_exact  # noqa: E402
from verify_independent import SP1Evaluator  # noqa: E402


def rnd_q(rng):
    return Q(rng.randint(1, 12), rng.randint(1, 6))


def main():
    npts = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    box = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 20261003
    rng = random.Random(seed)
    n_states = n_opt = n_viol = 0
    for k in range(npts):
        p = [rnd_q(rng) for _ in range(6)]
        mode = k % 4  # force a common parameter on 3/4 of the points
        if mode == 1:
            p[3] = p[2]  # g1 = g2
        elif mode == 2:
            p[5] = p[4]  # w1 = w2
        elif mode == 3:
            p[1] = p[0]  # mu1 = mu2
        dp = solve_exact(tuple("%d/%d" % (x.numerator, x.denominator) for x in p), box, box)["Delta"]
        ev = SP1Evaluator(*p)
        neg = sorted((m for m, d in dp.items() if d < 0), key=lambda m: (m[0] + m[1], m))
        if not neg:
            n_opt += 1
            for m, d in dp.items():
                dv = ev.D(m)
                n_states += 1
                assert Q(int(d.numerator), int(d.denominator)) == dv, ("mismatch", p, m)
                assert dv >= 0
        else:
            n_viol += 1
            m = neg[0]
            dv = ev.D(m)
            n_states += 1
            assert dv < 0, ("verifier does not confirm violation", p, m)
            d = dp[m]
            assert Q(int(d.numerator), int(d.denominator)) == dv, ("value mismatch at first violation", p, m)
    print("cross-check: %d parameter points (seed %d, box %d): %d SP1-optimal on box (all Delta == D exactly), "
          "%d with violations (first violation confirmed exactly); %d state comparisons; 0 mismatches"
          % (npts, seed, box, n_opt, n_viol, n_states))
    assert n_states > 0


if __name__ == "__main__":
    main()
