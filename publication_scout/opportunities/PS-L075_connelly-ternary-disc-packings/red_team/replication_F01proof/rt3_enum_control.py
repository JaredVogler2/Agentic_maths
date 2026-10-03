"""Negative control for the corona enumeration: perturb s (resp. r) by +-1e-8 and +-1e-6; the special (non-hexagonal)
coronas must then be certified NOT to close (only hexagonal coronas survive). Shows the arb test discriminates."""
import itertools, json
from fractions import Fraction
from flint import arb
from rt3_common import *
rad = json.load(open('rt3_radii.json'))
rej = 0; n = 0
for case in ('78', '123'):
    R0 = ball(*[Fraction(x) for x in rad[case]['r_interval']]); S0 = ball(*[Fraction(x) for x in rad[case]['s_interval']])
    for which, eps in (('s', 1e-6), ('s', -1e-8), ('r', 1e-8), ('r', -1e-6)):
        R = R0 + (arb(eps) if which == 'r' else 0); S = S0 + (arb(eps) if which == 's' else 0)
        val = {'1': arb(1), 'r': R, 's': S}
        special = 0
        for cname in '1rs':
            th = [theta(val[cname], val[p[0]], val[p[1]]) for p in PAIRS]
            for tot in range(1, 11):
                for comp in itertools.combinations_with_replacement(range(6), tot):
                    m = [comp.count(i) for i in range(6)]
                    d = sum((m[i] * th[i] for i in range(6)), arb(0)) - 2 * arb.pi()
                    if not (d > 0 or d < 0) and max(m) != 6:
                        special += 1
        n += 1
        ok = special < 6
        rej += ok
        print(f"case {case}: {which} shifted by {eps:+.0e}: non-hexagonal surviving coronas {special} (unperturbed: 6) -> {'REJECTED (good)' if ok else 'NOT REJECTED (BAD)'}")
print(f"controls rejected {rej}/{n}")
