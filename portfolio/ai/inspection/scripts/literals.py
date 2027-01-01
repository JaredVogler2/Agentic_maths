"""Exact checks of the disjoint-remainder prefix and two-stage bounds."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from math import prod
from random import Random
import json


def bits(x):
    while x:
        yield x & -x
        x -= x & -x


def prefix(terms, R):
    """Return selected variables as an integer mask and all terminal packets."""
    def visit(family, core):
        if core in family:
            return core, []
        hit = 0
        packet = []
        for t in family:
            rem = t & ~core
            if rem & hit:
                continue
            packet.append(rem)
            hit |= rem
            if len(packet) == R:
                return core | hit, [tuple(packet)]
        groups = defaultdict(list)
        for t in family:
            assert t & hit
            groups[next(bits(t & hit))].append(t)
        masks = core
        leaves = []
        for v, g in groups.items():
            m, packets = visit(g, core | v)
            masks |= m
            leaves.extend(packets)
        return masks, leaves
    return visit(terms, 0)


def verify(n, terms, R):
    obs, packets = prefix(terms, R)
    full = (1 << n) - 1
    width = max(t.bit_count() for t in terms)
    assert obs.bit_count() <= (2*R*width)**(width+2)
    out = Counter(formulas=1, packets=len(packets))
    f = [any(t & x == t for t in terms) for x in range(1 << n)]
    for x in range(1 << n):
        ok = f[x & obs] == f[(x & obs) | (full ^ obs)]
        bad = any(all(rem & x != rem for rem in packet) for packet in packets)
        assert ok or bad
        out['inputs'] += 1
        out['unresolved'] += int(not ok)
        out['exceptions'] += int(bad)
    bound = F(0)
    for packet in packets:
        assert len(packet) == R and all(not a & b for a,b in combinations(packet,2))
        bound += prod(1 - F(1, 2**p.bit_count()) for p in packet)
    assert out['exceptions'] <= bound * (1 << n)
    assert bound <= len(packets) * (1 - F(1, 2**width))**R
    return out


def scales():
    # Here n=2^L, L=2^ell, ell even so sqrt(L) and all listed lengths are integral.
    out = Counter()
    for ell in range(64, 194, 2):
        L = 1 << ell
        w = 1 << (ell//2-2)
        assert (w+2)*(1+2+ell+w+ell//2) <= L//4
        h, D, r = L//128, L**6, 20*ell
        assert L//32+r <= L//16
        assert (3*(2*ell)*D*L**2*r*L**3).bit_length() < L//2-h
        # The actual initial threshold is 2^(L/2-h), much larger.
        for j in range(1,2*ell+1):
            unit = (j+1)*ell
            T = (L*(1 << (ell//2)) + unit - 1)//unit
            den = (1<<24)*unit
            Tp = (L**2 + den - 1)//den
            logK, logM = 64*unit, 64*(j+1+ell)*ell
            assert Tp >= T
            assert D.bit_length()+Tp.bit_length() <= logK
            assert logM - (j+ell//2)*r - (r*D).bit_length() > 10*ell
            assert logK - j*r - (r*D).bit_length() > 10*ell
            assert (logM+1+10*ell)*8192*T <= L**2
            assert (logK+1+10*ell)*8192*Tp <= L**2
            out['scale_checks'] += 1
    return out


def run():
    summary = Counter()
    for size in range(1,7):
        for terms in combinations(range(1,16), size):
            if any(a & b in (a,b) for a,b in combinations(terms,2)):
                continue
            for R in (1,2,3,4):
                summary.update(verify(4, terms, R))
    rng = Random(72951)
    for _ in range(400):
        terms = tuple(rng.sample(range(1,512), rng.randint(5,40)))
        n = 9
        summary.update(verify(n, terms, rng.randint(1,5)))
    summary.update(scales())
    return dict(summary)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    print(json.dumps(run(), indent=2, sort_keys=True))
