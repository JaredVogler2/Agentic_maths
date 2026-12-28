"""A standalone exact certificate for a three-system subpanel. No dependencies."""
from fractions import Fraction as F
from itertools import product

if not __debug__:
    raise SystemExit("Enable assertions")

# Scores multiplied by 10,000. Columns are DPOT-L-FT, DPOT-S-FT and U-Net.
# Rows are Cylinder, Foil and FSI, all after real fine-tuning.
table = [[394, 440, 632], [109, 109, 94], [97, 99, 84]]
lo = [[x*F(197, 200) for x in row] for row in table]
hi = [[x*F(203, 200) for x in row] for row in table]


def payoffs(X):
    for x, l, u in zip(X, lo, hi):
        assert all(a <= v <= b for v, a, b in zip(x, l, u))
    Y = [[v/min(row) for v in row] for row in X]
    comparator = min(max(col) for col in zip(*Y))
    return [[comparator - v for v in row] for row in Y]


def guarantee(X, p):
    return min(sum(y*w for y, w in zip(row, p)) for row in payoffs(X))


# A strictly positive lower bound on all 512 endpoint tables.
p = [F(81, 100), F(0), F(19, 100)]
gains = []
for bits in product([0, 1], repeat=9):
    X = [[(lo, hi)[bits[3*s+j]][s][j] for j in range(3)] for s in range(3)]
    gains.append(guarantee(X, p))
assert len(gains) == 512 and min(gains) > 0
print("Minimum over 512 corners at 81/0/19 percent", min(gains),
      "or %.9f pp" % (100*min(gains)))

# For the full box two actual tables suffice to rule out every lottery.
A = [[l[0], u[1], u[2]] for l, u in zip(lo, hi)]
B = [[u[0], l[1], u[2]] for l, u in zip(lo, hi)]
B[1][2] = lo[1][1]*hi[2][2]/lo[2][1]
assert lo[1][2] < B[1][2] < hi[1][2]
print("Interior Foil U-Net score times 10000", B[1][2])
q = F(194045, 903537)
upper = [q*x+(1-q)*y for x, y in zip(payoffs(A)[0], payoffs(B)[1])]
assert max(upper) == -F(2549291, 5747097678)
print("Combined upper bounds per model", *upper)
print("Every lottery fails on A or B by at least %.9f pp" % (-100*max(upper)))
