"""Generate candidate bias tables by finite policy iteration. The proof uses only tandem_check.py."""

from pathlib import Path
import json
import numpy as np
from scipy.sparse import coo_matrix, hstack
from scipy.sparse.linalg import spsolve


def fit(k, forced=None):
    states = [(x, n - x) for n in range(k + 1) for x in range(n + 1)]
    lookup = {s: i for i, s in enumerate(states)}
    size = len(states)
    cost = np.array([1.15294 * x + y for x, y in states])

    def build(action):
        rows = []
        cols = []
        values = []
        for i, (x, y) in enumerate(states):

            def term(z, rate):
                if rate:
                    rows.extend([i, i])
                    cols.extend([i, lookup[z]])
                    values.extend([rate, -rate])

            if x + y < k:
                term((x + 1, y), 0.5)
                term((x, y + 1), 0.5)
            if x:
                term((x - 1, y), 0.32 * x)
            if y:
                term((x, y - 1), 0.352 * y)
            if x and (action == 1 or not y):
                term((x - 1, y + 1), 0.25)
                term((x - 1, y), 0.75)
            elif y:
                term((x, y - 1), 1.0)
        return coo_matrix((values, (rows, cols)), shape=(size, size)).tocsc()

    a, b = map(build, [1, 2])
    d = a - b

    def apply(p):
        if forced is not None:
            if type(forced) == int:
                p[:] = forced == 1
            else:
                p[lookup[tuple(forced[:2])]] = forced[2] == 1
        return p

    sel = apply(np.zeros(size, dtype=bool))
    for _ in range(50):
        m = (b + d.multiply(sel[:, None])).tocsc()
        lhs = hstack([np.ones((size, 1)), m[:, 1:]], format="csc")
        z = spsolve(lhs, cost)
        g = z[0]
        z[0] = 0
        diff = d @ z
        move = apply(diff > 0)
        if np.max(np.abs(diff[sel != move]), initial=0) < 1e-10:
            break
        sel = move
    else:
        raise ValueError("No convergence")
    return [int(round(float(v) * 10**12)) for v in [g, *z]]


def tables(k):
    return [
        fit(k, a)
        for a in [None, (1, 1, 2), (1, 2, 1), (2, 1, 1), (1, 3, 2), (3, 1, 2), 1, 2]
    ]


if __name__ == "__main__":
    payload = {str(k): tables(k) for k in [25, 29]}
    Path("evidence/tandem_bias.json").write_text(
        json.dumps(payload, separators=(",", ":")) + "\n"
    )
    for key, batch in payload.items():
        print("cutoff", key, "trial gains times 1e12", *[a[0] for a in batch])
