"""Check the local covers used for frequencies not divisible by three."""

if not __debug__:
    raise RuntimeError("Enable assertions")


def triples(n):
    return {(i, j, n-i-j) for i in range(n+1) for j in range(n+1-i)}


def shift(t, i, step):
    return tuple(v + (step if i == q else 0) for q, v in enumerate(t))


def stripes(k):
    if k % 3 == 1:
        return set(range(2, k-1, 3))
    assert k % 3 == 2
    left = set(range(2, 3*((k-2)//6), 3))
    return left | {k-x for x in left}


def patch(k, variant=0):
    # Return hexagon centers, internal dimers (upward triangle, normal),
    # and outward dimer stubs (upward triangle, side).
    if k == 5:
        centers = {(0,1,4), (0,4,1), (1,2,2)}
        pairs = {((2,1,1),2), ((2,2,0),0)}
        if variant == 0:
            centers.add((3,0,2))
            pairs.update({((1,0,3),2), ((4,0,0),0)})
        else:
            centers.add((2,0,3))
            pairs.update({((3,0,1),0), ((4,0,0),0)})
        return centers, pairs, {((1,3,0),2), ((3,1,0),2)}
    if k == 11:
        centers = {(i,j,h) for i,j,h in triples(11)
                   if (abs(j-h) == 2)
                   or (abs(j-h) == 5 and i <= 4)
                   or (abs(j-h) == 9 and i <= 2)}
        pairs = {((i,(10-i)//2,(10-i)//2),0) for i in (2,4,6,8,10)}
        pairs |= {((i,j,10-i-j),0) for i,j in ((1,1),(1,8),(3,0),(3,7),
                                                 (6,0),(6,4))}
        return centers, pairs, {((0,5,5),0), ((5,0,5),1), ((5,5,0),2)}
    d = stripes(k)
    centers = {(i,j,h) for i,j,h in triples(k) if abs(j-h) in d}
    pairs, stubs = set(), set()
    for t in triples(k-1):
        if not any(shift(t,i,1) in centers for i in range(3)):
            (pairs if t[0] else stubs).add((t,0))
    return centers, pairs, stubs


def check(k, variant=0):
    centers, pairs, stubs = patch(k, variant)
    assert centers <= triples(k) and all(t.count(0) <= 1 for t in centers)
    up, down = triples(k-1), triples(k-2)
    # The keys distinguish every upward and downward triangle by sum.
    counts = dict.fromkeys(up | down, 0)
    for t in up:
        counts[t] += sum(shift(t,i,1) in centers for i in range(3))
    for t in down:
        q = tuple(x+1 for x in t)
        counts[t] += sum(shift(q,i,-1) in centers for i in range(3))
    for t,i in pairs:
        u = shift(t,i,-1)
        assert t in up and u in down
        counts[t] += 1
        counts[u] += 1
    for t,i in stubs:
        assert t in up and t[i] == 0
        counts[t] += 1
    assert set(counts.values()) == {1}
    signatures = []
    for i in range(3):
        j = (i+1)%3
        signatures.append(({t[j] for t in centers if t[i] == 0},
                           {t[j] for t,s in stubs if s == i}))
    for i,(a,b) in enumerate(signatures):
        if k != 5 or i != 1:
            assert {k-x for x in a} == a and {k-1-x for x in b} == b
    if k == 5:
        assert signatures == [({1,4},set()), ({2+variant},set()), (set(),{1,3})]
    else:
        assert signatures[1] == signatures[2]
    twice = sum(2-t.count(0) for t in centers)
    assert twice == (5 if k == 5 else 32 if k == 11 else k*len(stripes(k)))
    assert 5*twice >= k*k
    print(k, variant, twice, len(pairs), len(stubs))


print('frequency variant twice_hexagons internal_dimers outward_stubs')
for k in range(4,65):
    if k%3:
        check(k)
        if k == 5:
            check(k,1)
