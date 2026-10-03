#!/usr/bin/env python3
"""Integer rounding of a float cost vector and exact certification with verify/check3.py (the other two checkers are
run in a separate pass, certify_all.py)."""
import os
import sys
from fractions import Fraction
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'verify'))
import check3  # noqa: E402


def to_instance(g, x, scale):
    cu, _ = g.costs(x)
    opt = cu.min()
    w = [max(1, int(round(float(v) / opt * scale))) for v in x]
    return {'players': [[f'v{s}', f'v{t}'] for s, t in g.pairs],
            'edges': {f'v{a}|v{b}': w[i] for i, (a, b) in enumerate(g.E)}}


def certify(g, x, target, scales=(10 ** 6, 10 ** 7, 10 ** 8), tol=2e-5):
    """returns (instance dict with exact 'PoS', check3 result) for the first scale whose exact PoS is within tol of the
    float target; otherwise the best exact value seen."""
    best = None
    for s in scales:
        J = to_instance(g, x, s)
        r = check3.check(J, want_potential=False)
        J['PoS'] = str(r['PoS'])
        J['scale'] = s
        if best is None or r['PoS'] > best[1]['PoS']:
            best = (J, r)
        if float(r['PoS']) >= target - tol:
            break
    return best
