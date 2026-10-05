"""Independent (pdef-only, exact Fraction) re-check of conjecture P4 in the regime not covered by Lemma L1:
every optimal schedule has the two largest of a_1..a_n at positions 1 and n. Instances: a = b/D, small rates, n > c_1+3.
Negative control: the same test applied to the 3rd/4th largest instead must fail on some instance.
Usage: check_P4.py seed count Nmax"""
import random, sys
from fractions import Fraction
from pdef import total_completion, v_shapes
seed, count, Nmax = map(int, sys.argv[1:4])
rng = random.Random(seed)
chk = viol = unproven = 0; ctrl_fail = False
for _ in range(count):
    N = rng.randint(6, Nmax); D = rng.choice([20, 100, 1000])
    hi = rng.choice([int(1.1 * D), int(1.6 * D), 3 * D])
    if hi - D < N: hi = D + N + 3
    a = [Fraction(b, D) for b in rng.sample(range(D + 1, hi + 1), N)]
    mx = max(a); rest = sorted([x for x in a if x != mx], reverse=True); n = len(rest)
    unproven += n > rest[0] + 3
    best, opts = None, []
    for s in v_shapes(rest):
        v = total_completion([mx] + s)
        if best is None or v < best: best, opts = v, [s]
        elif v == best: opts.append(s)
    for s in opts:
        chk += 1
        if {s[0], s[-1]} != {rest[0], rest[1]}:
            viol += 1; print('VIOLATION', [mx] + s)
        if n >= 4 and {s[0], s[-1]} != {rest[2], rest[3]}:
            ctrl_fail = True
print(f"seed={seed} optima_checked={chk} instances={count} unproven_regime={unproven} violations={viol} negative_control_detects={ctrl_fail}")
