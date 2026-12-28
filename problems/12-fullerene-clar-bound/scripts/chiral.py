"""Exhaust the local cover checks from CHIRAL.md. Python 3, no dependencies."""

from itertools import product

if not __debug__:
    raise RuntimeError("Enable assertions")


def array(k):
    """All points and elementary interior triangles, in (x,y) coordinates."""
    points, triangles = [], []
    for y in range(k):
        for x in range(k-y):
            points.append((x, y))
            if x+y+1 < k:
                triangles.append(((x, y), (x+1, y), (x, y+1)))
            if x+y+2 < k:
                triangles.append(((x+1, y), (x, y+1), (x+1, y+1)))
    assert len(points) == k*(k+1)//2 and len(triangles) == (k-1)**2
    return points, triangles


def marks(k, point, change):
    """M and D fixed in one array. For k=1 mod 3 use membership in X."""
    x, y = point
    z = k-1-x-y
    t = x-z
    if k % 3 == 1:
        return int(t % 3 == 2)
    if change == 'B' and x == k-1 or change == 'C' and y == k-1:
        return '.'
    if t == 0 or k % 3 == 2 and y == 0 and t == 1:
        return 'M'
    if k % 3 == 0:
        word = 'MD.' if t < 0 else '.MD'
    else:
        word = '.DM' if t < 0 else 'M.D'
    return word[abs(t) % 3]


def row(k, s):
    last = k-1
    return [[(i, 0), (last-i, i), (0, last-i)][s] for i in range(k)]


def strip(a, b, p, q):
    """Read the strip from a to b. Consecutive triples in an interleaved path."""
    walk = [a]
    for left, right in zip(p, reversed(q)):
        walk.extend((left, right))
    walk.append(b)
    return list(zip(walk, walk[1:], walk[2:]))


def allowed(k, i, j, left, right):
    for s, t, change in ((i, j, left), (j, i, right)):
        if change == 'C':
            if k == 2 and s == 1 and t != 2:
                return False
            if k == 3 and s == 2 and t != 1:
                return False
    if left == right == 'B' and i == 0:
        return False
    if left == right == 'C' and (k == 2 or i != j):
        return False
    return True


def verify(k):
    kind = k % 3
    points, triangles = array(k)
    changes = {2: '-BC', 3: '-C'}.get(k, '-')
    tested = violations = 0

    def test(triple):
        nonlocal tested, violations
        tested += 1
        if kind == 1:
            ok = sum(triple) == 1
        else:
            ok = 'M' in triple and 'D' in triple
        violations += int(not ok)
        assert ok, (k, triple)

    labels = {}
    for change in changes:
        data = {p: marks(k, p, change) for p in points}
        labels[change] = data
        for triangle in triangles:
            test(tuple(data[p] for p in triangle))
        if kind != 1:
            m = k//3
            expected = m*(3*m-1)//2 if kind == 0 else m*(3*m+1)//2+k//2-int(k % 2 == 0)
            assert list(data.values()).count('.') == expected + int(change != '-')
            if k >= 4:
                assert 10*expected >= k*k+k+1

    cases = 0
    # Reconstruct allowed pairs by matching old endpoint colors in reverse order.
    for i, j in product(range(3), repeat=2):
        for palette in (['11'] if kind == 1 else ['MD', 'DM']):
            old, opposite = ('111', '111') if kind == 1 else ('MMD', palette[0]*2+palette[1])
            a, b = old[i], old[(i+1) % 3]
            if (b, a) != (opposite[j], opposite[(j+1) % 3]):
                continue
            if kind == 1:
                a = b = 1
            for left, right in product(changes, repeat=2):
                if not allowed(k, i, j, left, right):
                    continue
                cases += 1
                p = [labels[left][pt] for pt in row(k, i)]
                q = [labels[right][pt] for pt in row(k, j)]
                if palette == 'DM':
                    q = [dict(M='D', D='M').get(x, x) for x in q]
                for triangle in strip(a, b, p, q):
                    test(triangle)

    if k >= 4:
        assert cases == (9 if kind == 1 else 5)
    dots = '-' if kind == 1 else list(labels['-'].values()).count('.')
    print(k, k*k+k+1, dots, cases, tested, violations)


if __name__ == '__main__':
    print('k order_factor base_dots strip_cases triangles violations')
    for k in range(2, 65):
        verify(k)
