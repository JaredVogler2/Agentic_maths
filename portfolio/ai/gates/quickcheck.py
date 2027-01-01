"""Two resource levels already attain the largest possible interpolation gap."""
from fractions import Fraction as F
from itertools import product

if not __debug__:
    raise RuntimeError("Run without -O.")


def main():
    # A has successful tasks (0, low), (1, high).
    # B has successful tasks (1, low), (0, high). All four attempts succeed.
    # Direct enumeration over probabilities 0, 1/2, 1 gives a witness at each breakpoint.
    values = []
    for eta2 in (0, 1, 2):
        best = 0
        for levels in product(range(3), repeat=4):
            low, high = levels[:2], levels[2:]
            if any(l < h for l, h in zip(low, high)):
                continue
            if any(max(v)-min(v) > eta2 for v in [low, high]):
                continue
            best = max(best, low[0]+high[1]-low[1]-high[0])
        # A same-task match leaves one unit. Two cross-task matches cost 2*eta.
        assert F(best, 2) == min(1, eta2)
        values.append(F(best, 2))
    gap = values[1]-(values[0]+values[2])/2
    print("Largest A advantage on two tasks at eta 0, 1/2, 1", *map(str, values))
    assert gap == F(1, 2)
    print("PASS. Midpoint gap", gap, "equals one quarter of two A successes.")


if __name__ == "__main__":
    main()
