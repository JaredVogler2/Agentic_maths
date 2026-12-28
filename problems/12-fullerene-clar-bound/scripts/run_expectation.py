"""Exhaust partial neighbor colors for the random-completion estimate."""
from itertools import product

if not __debug__:
    raise RuntimeError("Enable assertions")

print("dots configurations maximum_bad_assignments completions undotted_triangles")
for d in range(4):
    cases = peak = 0
    for colors in product("01.", repeat=6):
        if colors.count(".") != d:
            continue
        # The central vertex is 0. Every incident triangle needs a 1.
        if any("1" not in (colors[i-1], colors[i]) for i in range(6)):
            continue
        cases += 1
        bad = 0
        for fill in product("01", repeat=d):
            it = iter(fill)
            t = [next(it) if x == "." else x for x in colors]
            bad += any(t[i] == t[i+3] == "0" for i in range(3))
        peak = max(peak,bad)
        assert 6*bad <= (6-2*d)*2**d
    print(d, cases, peak, 2**d, 6-2*d)


def array_cost(k, bc, ca):
    """Expected number of opposite pairs at new points of one array."""
    import chiral
    from fractions import Fraction

    points, triangles = chiral.array(k)
    color = {p: chiral.marks(k,p,'-') for p in points}
    color.update(dict(A='M', B='M', C='D'))
    for side, other in enumerate([0,bc,ca]):
        p = chiral.row(k,side)
        q = [(side,i,'other') for i in range(k)]
        for t,v in zip(q, chiral.row(k,other)):
            z = chiral.marks(k,v,'-')
            if side == other and side:
                z = z.translate(str.maketrans('MD','DM'))
            color[t] = z
        triangles.extend(chiral.strip('ABC'[side], 'BCA'[side], p, q))

    bad = Fraction(0)
    for t in points:
        if color[t] == '.':
            continue
        edges = [set(tri)-{t} for tri in triangles if t in tri]
        assert len(edges) == 6
        # Reconstruct the cyclic link from the six incident triangles.
        ring = [next(iter(edges[0]))]
        while len(ring) < 6:
            choices = [next(iter(e-{ring[-1]})) for e in edges
                       if ring[-1] in e and not e.issubset(ring)]
            assert len(choices) == (2 if len(ring) == 1 else 1)
            ring.append(choices[0])
        assert {ring[0],ring[-1]} in edges
        d = sum(color[v] == '.' for v in ring)
        for fill in product('MD', repeat=d):
            it = iter(fill)
            raw = [color[v] if color[v] != '.' else next(it) for v in ring]
            if any(raw[i] == raw[i+3] == color[t] for i in range(3)):
                bad += Fraction(1,2**d)
    return bad


print("k BC/BC+CA/BC BC/BC+CA/CA BC/CA+CA/BC BC/CA+CA/CA")
for k in (3,5,6,9):
    costs = [array_cost(k, i, j) for i,j in product([1,2], repeat=2)]
    if k in (3,6,9):
        import chiral
        corners = ((0,0), (k-1,0), (0,k-1))
        assert [chiral.marks(k,p,'-') for p in corners] == ['.','D','M']
        assert max(costs) == 0
    else:
        assert max(costs)*2 <= 1
    print(k, *costs)
