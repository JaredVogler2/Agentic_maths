"""Negative controls for checker.py: for a valid schedule of W(3), W(4), W(5), force every conflicting pair
(same machine or same job) to overlap by setting the later op's start to the earlier op's start; every mutant
must be rejected. Also: missing op, negative start, wrong makespan, and a valid schedule must be accepted."""
import cpsat_solver, checker
from reproduce import W
tot = rej = 0
for m in (3, 4, 5):
    P = W(m)
    st, C, S = cpsat_solver.solve(P)
    checker.check(P, S, C)  # valid accepted
    ops = list(S)
    for a in ops:
        for b in ops:
            if a != b and (a[0] == b[0] or a[1] == b[1]):
                bad = dict(S); bad[b] = S[a]
                tot += 1
                try:
                    checker.check(P, bad, max(bad[k] + P[k[0]][k[1]] for k in bad))
                except AssertionError:
                    rej += 1
    for mut in ("missing", "negative", "makespan"):
        bad = dict(S); k = ops[0]
        if mut == "missing": del bad[k]
        if mut == "negative": bad[k] = -1
        tot += 1
        try:
            checker.check(P, bad, C - 1 if mut == "makespan" else C)
        except AssertionError:
            rej += 1
print(f"negative controls: {rej} rejected of {tot} mutants")
assert rej == tot
