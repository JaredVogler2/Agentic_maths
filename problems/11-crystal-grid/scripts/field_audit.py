"""Sample the full cube with the alternative Ewald split and signed lifts."""
from itertools import combinations_with_replacement
from pathlib import Path
import json
import sys
import numpy as np
import ewald2 as direct

if not __debug__:
    raise RuntimeError("Enable assertions")
data = json.loads(Path(sys.argv[1]).read_text())
V = direct.corrected_weights(data, 7)
assert V.shape == (120, 6)
assert np.max(abs(V-np.asarray(data["weights"]))) < 1e-8


def evaluate(q):
    out = []
    for x in np.array_split(q, 1+len(q)//100):
        flags = np.zeros(len(x), bool)
        H = direct.symbol(x, flags)
        M = H-direct.symmetric(direct.orbit_means(x, flags, 7)@V)
        out.extend(M)
    return np.array(out)


# One representative for each signed permutation on a 96^3 period.
grid = np.array(list(combinations_with_replacement(range(49), 3))[1:])
isref = np.all(grid % 24 == 0, axis=1)
w = grid*np.pi/48
M = evaluate(w)
amp = direct.amplitudes(w[isref])
assert np.max(abs(np.einsum("mij,mj->mi", M[isref], amp))) < 1e-9
e = np.linalg.eigvalsh(M)
assert np.min(e[isref, 1]) > 0
assert np.min(e[~isref, 0]) > 0
print("Primitive kernels", int(isref.sum()), "residual < 1e-9")
print("Off primitive", int((~isref).sum()), "minimum eigenvalue %.9f" % np.min(e[~isref, 0]))

special = np.pi*np.array([[.4]*3, [0, .481, .481], [0, 1/3, 2/3], [.25, .25, .75]])
random = np.random.default_rng(71439).uniform(-np.pi, np.pi, (4096, 3))
for label, angles in [("Earlier challenges", special), ("Random frequencies", random)]:
    low = np.linalg.eigvalsh(evaluate(angles))[:, 0]
    assert low.min() > 0
    print(label, len(angles), "minimum eigenvalue %.9f" % low.min())
