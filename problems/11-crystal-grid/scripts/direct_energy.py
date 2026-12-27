"""SrTiO3 energy cross-check by spherical image sums and structure factors.

Python 3.10+ standard library. No symmetry-orbit or certificate inputs.
Pass an optional path to result_SrTiO3_2_G195_g8.json to check all sites.
"""
from collections import Counter
from itertools import product
from math import ceil, erfc, exp, fsum, pi, sqrt
import json
import sys

K = 14.399645351950543
Q = {'Sr': 2, 'Ti': 4, 'O': -2}
R = {'O': 1.35, 'Ti': .42, 'Sr': 1.18}
# Only O-containing pairs have a Buckingham term and distance exclusion.
BUCK = {'O': (1388.77, .36262, 175.0),
        'Sr': (1952.39, .33685, 19.22),
        'Ti': (4590.7279, .261, 0.)}
MOTIF = [('Sr', (0, 0, 0)), ('Ti', (1, 1, 1)),
         ('O', (1, 1, 0)), ('O', (1, 0, 1)), ('O', (0, 1, 1))]
SPACING = 1.95  # half of the primitive cell length


def sites(n):
    return [(s, tuple(2*a+b for a, b in zip(v, basis)))
            for v in product(range(n), repeat=3) for s, basis in MOTIF]


def sphere(radius):
    # All integer triples in a sphere including its boundary.
    m = ceil(radius)
    for a, b, c in product(range(-m, m+1), repeat=3):
        t = a*a + b*b + c*c
        if t <= radius**2:
            yield a, b, c, t


def real_pairs(n, ions, max_radius):
    # Accumulate directed pairs including images of the same atom.
    period = 2*n
    pairs = Counter()
    for a, (x, y, z) in ions:
        for b, (u, v, w) in ions:
            pairs[a, b, u-x, v-y, w-z] += 1
    weights, buck = Counter(), []
    for i, j, k, _ in sphere(sqrt(3)*(max_radius/(period*SPACING)+1)):
        for (a, b, x, y, z), multiplicity in pairs.items():
            t = (x+period*i)**2 + (y+period*j)**2 + (z+period*k)**2
            if t == 0 or SPACING**2*t > max_radius**2:
                continue
            weights[t] += multiplicity*Q[a]*Q[b]
            if 'O' in (a, b) and 39**2*t <= 200**2:
                r = SPACING*sqrt(t)
                assert r >= .75*(R[a]+R[b])
                A, rho, C = BUCK[b if a == 'O' else a]
                buck.append(multiplicity*(A*exp(-r/rho) - C/r**6))
    return weights, .5*fsum(buck)


def structure_factors(n, ions, max_k):
    # Indices modulo 2 or 4 give phases that are exact fourth roots of unity.
    period = 2*n
    phase = (1, 1j, -1, -1j)
    spectrum = Counter()
    L = period*SPACING
    for h, k, l, t in sphere(max_k*L/(2*pi)):
        if t == 0:
            continue
        f = sum(Q[s]*phase[((h*x+k*y+l*z)*(4//period)) % 4]
                for s, (x, y, z) in ions)
        spectrum[t] += f.real**2 + f.imag**2
    return [(t*(2*pi/L)**2, v) for t, v in spectrum.items() if v]


def compare(n, archive):
    ions = sites(n)
    assert sum(Q[s] for s, _ in ions) == 0
    if n == 2 and archive:
        assert archive['g'] == 8 and archive['L'] == 7.8
        indices = {s: sorted(128*x+16*y+2*z for a, (x, y, z) in ions if a == s)
                   for s in Q}
        assert indices == archive['atoms']
    volume = (2*n*SPACING)**3
    repeat = (2//n)**3
    pairs, buck = real_pairs(n, ions, 18)
    spectrum = structure_factors(n, ions, 17)
    for alpha in (.50, .72, 1.0):
        for radius, max_k in [(14, 14), (18, 17)]:
            direct = .5*fsum(w*erfc(alpha*r)/r
                              for t, w in pairs.items()
                              if (r := SPACING*sqrt(t)) <= radius)
            recip = 2*pi/volume*fsum(w*exp(-k2/(4*alpha**2))/k2
                                     for k2, w in spectrum if k2 <= max_k**2)
            self_term = -alpha/sqrt(pi)*sum(Q[s]**2 for s, _ in ions)
            coul = repeat*K*fsum([direct, recip, self_term])
            total = coul + repeat*buck
            assert abs(total+1267.357329666755) < 1e-9
            if archive:
                assert abs(total-archive['objective']) < 1e-9
            print(f'{len(ions):2d} {alpha:.2f} {radius} {max_k} '
                  f'{coul:.11f} {repeat*buck:.11f} {total:.11f}')
            yield total


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    archive = None
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            archive = json.load(f)
    print('ions alpha radius kmax Coulomb_eV Buckingham_eV total_eV (8 formula units)')
    values = list(compare(1, archive)) + list(compare(2, archive))
    assert max(values)-min(values) < 1e-9
    print('All 12 totals agree within 1e-9 eV.')
    if archive:
        print('Archived 40 sites and numerical objective agree.')
