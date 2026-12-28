"""Direct ternary enumeration of the 15-site oxygen/titanium inequality."""
from collections import Counter
from itertools import product

if not __debug__:
    raise SystemExit("Enable assertions")

# Center, cube vertices, axial sites.
S = [(0, 0, 0)] + list(product((-1, 1), repeat=3))
S += [tuple(d*int(j == k) for j in range(3)) for k in range(3) for d in (-2, 2)]
assert len(set(S)) == 15
blank, O, T = range(3)
# Four entries OO, OT, TO, TT in site order, indexed by squared norms
# of the two sites and their squared separation.
coeff = {
    (0, 3, 3): (0, -2, 0, 6),
    (0, 4, 4): (0, -6, 0, 0),
    (3, 3, 4): (0, -2, -2, 4),
    (3, 3, 12): (0, 0, 0, -6),
    (3, 4, 3): (0, -3, -2, 6),
    (3, 4, 11): (5, 4, 1, -4),
    (4, 4, 8): (0, 2, 2, 4),
    (4, 4, 16): (0, -6, -6, 0),
}


def norm(u):
    return sum(x*x for x in u)


terms = [[[] for _ in S] for _ in range(3)]
fold = Counter()
for j, y in enumerate(S):
    for i, x in enumerate(S[:j]):
        d = tuple(sorted(abs(a-b) for a, b in zip(x, y)))
        pair = coeff.get((norm(x), norm(y), norm(d)), (0, 0, 0, 0))
        assert norm(d) >= 2
        for label, cost in zip(["OO", "OT", "OT", "TT"], pair):
            if cost:
                fold[label, d] += cost
        for b in (O, T):
            oxygen = None if b == O and norm(d) < 5 else pair[b-1]
            terms[b][j].append((0, oxygen, pair[b+1]))


def insert(row, species):
    if species == blank:
        return 0
    value = 6 if row and species == T else 0
    for site, costs in zip(row, terms[species][len(row)]):
        extra = costs[site]
        if extra is None:
            return None
        value += extra
    return value


counts = Counter()


def visit(row, total):
    if len(row) == 15:
        if total < 0:
            raise AssertionError((row, total))
        counts[total] += 1
        return
    for species in (blank, O, T):
        inc = insert(row, species)
        if inc is not None:
            visit(row+(species,), total+inc)


visit((), 0)
print("admissible", sum(counts.values()), "minimum", min(counts),
      "equalities", counts[0], "maximum", max(counts))
print("summed local coefficients before normalization")
for key in sorted(fold):
    print(*key, fold[key])

# All translations of the reference pattern must saturate the local inequality.
for shift in product(range(4), repeat=3):
    row, total = (), 0
    for site in S:
        d = sorted((a+b) % 4 for a, b in zip(site, shift))
        species = T if d == [2, 2, 2] else O if d == [0, 2, 2] else blank
        total += insert(row, species)
        row += (species,)
    assert total == 0
print("all 64 reference centers attain equality")
