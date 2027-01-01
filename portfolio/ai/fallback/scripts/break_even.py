"""Sharp retail distances under three sets of fixed margins.

Uses the failure masks in evidence/panel.csv or a path passed on the command line.
"""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
from collections import Counter
import csv
import sys


SCORES = Path(__file__).resolve().parents[1]/"evidence/panel.csv"


def check(path=SCORES):
    with path.open(encoding="ascii", newline="") as fp:
        rows = [r for r in csv.DictReader(fp) if r["domain"] == "retail"]
    cells = list(product(range(4), repeat=3))
    # R = 2 W - D, so a value of zero means half-value break-even.
    R = [sum(int(r["C"][i])*int(r["G"][j])*(1-2*int(r["O"][k])) for r in rows)
         for i,j,k in cells]
    D = [sum(int(r["C"][i])*int(r["G"][j]) for r in rows) for i,j,k in cells]
    assert len(rows) == 114 and sum(R) == -12 and min(D) > 0
    # A schedule above half-value in all three regimes, from quickcheck.py.
    upper = [16*int(int("0123103232102301"[4*i+j]) == k) for i,j,k in cells]
    assert sum(upper) == 256 and sum(w*v for w,v in zip(upper,R)) > 0
    # A table matching specified margins has constant expectation for its potential.
    # For a given comparison only the range of R minus this potential can matter.
    # The moves below are expressed in units of 1/256. Cell numbers use
    # lexicographic order 16*i + 4*j + k.
    U = [0,1,0,0], [1,0,0,2], [-5,-6,-4,-3]
    B = [3,-11,0,-3, 6,2,3,2, 0,-2,0,0, 3,-1,-4,3], [-12,-16,-8,-4]
    P = ([-1,-5,-2,-1, 0,-2,-1,0, 0,-4,0,0, 0,-4,-5,0],
         [-2,0,0,0, 0,-2,4,4, -2,0,2,0, -2,-2,0,2],
         [0,0,0,0, 4,0,-2,0, 0,0,0,-2, 3,1,-3,1])
    checks = [
        ("U", ((0,), (1,), (2,)),
         [U[0][i]+U[1][j]+U[2][k] for i,j,k in cells],
         [(4,10,4), (58,52,4)], F(1,32)),
        ("B", ((0,1), (2,)),
         [F(B[0][4*i+j]+B[1][k],3) for i,j,k in cells],
         [(8,9,3), (37,38,3), (54,52,3)], F(9,256)),
        ("P", ((0,1), (1,2), (0,2)),
         [P[0][4*i+j]+P[1][4*j+k]+P[2][4*i+k] for i,j,k in cells],
         [(34,50,4), (36,52,4), (47,63,4), (51,35,4), (54,38,4), (60,44,4)], F(3,32))]
    def uniform(weights, margin):
        totals = Counter()
        for x,w in zip(cells,weights):
            totals[tuple(x[j] for j in margin)] += w
        return set(totals.values()) == {sum(weights)//4**len(margin)}

    answers = []
    for name, margins, potential, moves, expected in checks:
        adjusted = [v-z for v,z in zip(R,potential)]
        # Any feasible law changing the expectation to zero must move at
        # least this much probability by the oscillation inequality.
        lower = F(-sum(R),64)/(max(adjusted)-min(adjusted))
        weights = [4]*64
        for u,v,t in moves:
            weights[u] -= t
            weights[v] += t
        assert min(weights) >= 0 and sum(weights) == 256
        for margin in margins:
            assert uniform(weights,margin) and uniform(upper,margin)
        assert sum(w*v for w,v in zip(weights,R)) == 0
        assert sum(w*z for w,z in zip(weights,potential)) == 4*sum(potential)
        assert uniform(weights,(0,1)) == (name != "U")
        assert all(uniform(weights,g) for g in ((0,2),(1,2))) == (name == "P")
        tv = F(sum(abs(w-4) for w in weights),512)
        assert lower == tv == expected
        # An arbitrarily small move toward the upper schedule makes value positive.
        mix = [999*w+u for w,u in zip(weights,upper)]
        assert all(uniform(mix,margin) for margin in margins)
        assert sum(w*v for w,v in zip(mix,R)) > 0
        assert tv < F(sum(abs(w-4000) for w in mix),512000) <= tv+F(1,1000)
        spread = max(adjusted)-min(adjusted)
        answers.append((tv,spread))
        print(name, "residual oscillation",spread,"sharp TV to half-value break-even",tv)
    assert answers == [(F(1,32),6),(F(9,256),F(16,3)),(F(3,32),2)]
    print("PASS. All three margin classes have matching distance bounds and witnesses.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    check(Path(sys.argv[1]) if len(sys.argv)>1 else SCORES)
