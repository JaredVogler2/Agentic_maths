"""Integer contact counts and an independent numerical Ewald comparison."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import sys


def contacts():
    def orbit(v):
        return tuple(sorted(map(abs, v)))

    def diff(a, b):
        return tuple(x-y for x, y in zip(a, b))

    shell = list(product((-2, 0, 2), repeat=3))
    A = [d for d in shell if orbit(d) == (0, 0, 2)]
    C = [d for d in shell if orbit(d) == (2, 2, 2)]
    assert len(A) == 6 and len(C) == 8
    for t, c in product(range(7), range(9)):
        assert 8*t+c <= 8+4*t*(t-1)+t*c
    print("PASS 63 axial and corner count pairs")
    for label, pairs, expected in [
        ("AA", product(A, A), {(0, 0, 4): 1, (0, 2, 2): 2}),
        ("AC", product(A, C), {(0, 2, 2): 4, (2, 2, 4): 2})]:
        counts = Counter(diff(a, b) for a, b in pairs if a != b)
        if label == "AC":
            counts.update(diff(c, a) for c, a in product(C, A))
        assert {orbit(d) for d in counts} == set(expected)
        assert all(counts[d] == expected[orbit(d)] for d in counts)
        print("PASS", label, sorted(expected.items()))


def numerical(path):
    import numpy as np
    import ewald2
    V = ewald2.corrected_weights(json.loads(Path(path).read_text()))
    for shape in [(8, 20, 28), (20, 20, 20)]:
        q = 2*np.pi*np.array(list(product(*(np.fft.fftfreq(n) for n in shape))))[1:]
        values = []
        for x in np.array_split(q, 1+len(q)//100):
            flags = np.zeros(len(x), dtype=bool)
            H = ewald2.symbol(x, flags)
            M = H-ewald2.symmetric(ewald2.orbit_means(x, flags)@V)
            values.extend(np.linalg.eigvalsh(M))
        lam = np.array(values)
        kernel = np.max(abs(np.sin(2*q)), axis=1) < 1e-8
        planes = np.min(abs(np.sin(4*q)), axis=1) < 1e-8
        assert kernel.sum() == 63 and np.max(abs(lam[kernel, 0])) < 1e-9
        assert np.min(lam[kernel, 1:]) > .019
        assert np.min(lam[planes & ~kernel]) > 0 and np.min(lam) > -1
        if shape[0] == 8:
            assert planes.all()
        else:
            assert np.min(lam[~planes]) < -.9
        print("PASS", *shape, "nonzero", len(q), "in planes", planes.sum(),
              "min nonprimitive in planes %.7f eV" % np.min(lam[planes & ~kernel]),
              "overall min %.7f eV" % np.min(lam))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    contacts()
    if len(sys.argv) > 1:
        numerical(sys.argv[1])
