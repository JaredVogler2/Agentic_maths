"""Linear constraints for the exact price of a change in conditional recovery."""
from fractions import Fraction as F
from model import law


def distance_problem(W, direction, gain):
    """Minimum positive departure from product, given a scaled recovery change."""
    assert len(W) == 64 and direction in (-1, 1)
    m, n = 4, 64
    A0, b = law(m, 2, "P")
    A = [row + [0] * (2*n+1) for row in A0]
    for j in range(n):
        unit = [int(i == j) for i in range(n)]
        A.append(unit + [-x for x in unit] + unit + [0])
        b.append(F(1, m))
    A.append([direction*w for w in W] + [0] * (2*n) + [-1])
    b.append(direction*F(sum(W), m) + gain)
    objective = [0]*n + [1]*n + [0]*(n+1)
    return A, b, objective
