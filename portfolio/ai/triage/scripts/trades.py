"""Optional reconstruction of equal-error assignments using integer transport."""
import argparse
from collections import Counter
from pathlib import Path
from itertools import product
from bisect import bisect_right
import json
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from bounds import canonical, expand
from metrics import ceil_div

if not __debug__:
    raise RuntimeError("Run without -O.")
ROOT = Path(__file__).resolve().parents[1]


def find(y):
    k, r = ceil_div(len(y), 5), bisect_right(y, 15)
    a, b = canonical(y, r, k, r)
    residual = Counter(x-t for x, t in zip(y, a+b))
    hist = Counter(y)
    assert y[k-1] < y[k]
    # Change only nonurgent entries. Each off-diagonal flow uses one true slot.
    edges = [(t, x) for t, x in product(hist, repeat=2)
             if x != t and x-t in residual and t > 15 and x > 15]
    A, lo, hi = [], [], []
    for level in hist:
        A.append([int(t == level)-int(x == level) for t, x in edges])
        lo.append(0)
        hi.append(0)
        A.append([int(t == level) for t, x in edges])
        lo.append(0)
        hi.append(hist[level])
    for d in residual:
        if d:
            A.append([int(x-t == d) for t, x in edges])
            lo.append(residual[d])
            hi.append(residual[d])
    result = milp(c=np.zeros(len(edges)), integrality=1, bounds=Bounds(0, len(y)),
                  constraints=LinearConstraint(A, lo, hi))
    assert result.success, result.message
    return [[t, x, round(v)] for (t, x), v in zip(edges, result.x) if round(v) > 0]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path, help="a new witness file for replay.py --trades")
    options = p.parse_args()
    data = json.loads((ROOT / "evidence/distributions.json").read_text(encoding="ascii"))
    output = {name: {"method": "canon", "good_trades": find(expand(v["truth_counts"]))}
              for name, v in data.items()}
    with options.output.open("x", encoding="ascii") as stream:
        json.dump(output, stream, indent=1)
        stream.write("\n")
    print("Generated", len(output), "assignments. Run replay.py --trades with this path.")
