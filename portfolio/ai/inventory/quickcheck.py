"""Exact price, target, marker and comparator checks for the lead-one instance."""
from fractions import Fraction as F

X = (0, 1, 5)  # demand minus one
P = (F(1, 6), F(1, 2), F(1, 3))
U = F(3, 2)   # projected target minus one
PIL = F(266, 3)


def flow(v, u):
    h = [max(0, v-x) for x in X]
    g = sum(w*y for w, y in zip(P, h))
    next_v = [u + y-g for y in h]
    cost = sum(w*(31*y + 61*max(0, x-v)) for w, y, x in zip(P, h, X))
    return next_v, cost


def potential(v, u, mark):
    return 45*max(0, 1-v) + 12*mark*(v-u)


def verify():
    # With the target fixed, the marker selects one of two invariant intervals.
    for mark, lo, hi in ((0, F(0), U), (1, U, F(3))):
        for v in {lo, hi, *(b for b in (F(0), F(1), F(5)) if lo <= b <= hi)}:
            nxt, cost = flow(v, U)
            assert U <= nxt[0] <= 3 and lo <= nxt[1] <= hi and 0 <= nxt[2] <= U
            loss = cost - potential(v, U, mark)
            loss += sum(w*potential(z, U, j) for w, z, j in zip(P, nxt, (1, mark, 0)))
            assert loss == PIL + (v-U)
    # Stationary positive marker moment s and low-stock deficit d.
    s, d = F(9,46), F(1,23)
    assert s == P[0]*(1-P[1]*d) + P[1]*P[2]*s and d == P[2]*(1-P[2])*s
    assert PIL == 61*F(13,6) - 46 + U/3 + 46*d
    # The increasing root equation brackets the constant-order average cost.
    r = F(38,113)
    assert sum(r**i for i in range(1,5)) > F(1,2)
    cop_upper = 31*r/(1-r) + 61*F(7,6)
    assert cop_upper == F(13031,150) and PIL > F(102,100)*cop_upper
    eps = F(1,200)
    assert PIL-76*eps > F(81,80)*(cop_upper+61*eps)
    return PIL, cop_upper


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    best, top = verify()
    print(f"PASS  Fixed-target cost {best} at target 5/2. Constant-order cost below {top}.")
    print("PASS  Certified gaps above 2% at the atoms and 1.25% with upward noise <= 1/200.")
