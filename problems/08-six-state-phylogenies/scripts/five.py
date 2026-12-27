"""Check the local templates and special paths in FIVE.md. No inputs."""
from collections import Counter
from itertools import combinations

# Core edges, edge colors, onward vertices for both directions per core edge.
templates = [
    ('01 12', '2034412', [2,3,6,5]),
    ('01 12 23', '303411242', [2,4,7,6,8,1]),
    ('01 02 03', '023134342', [4,2,6,1,8,1]),
    ('01 02 03 34', '01342343120', [5,2,7,1,4,1,10,9]),
]


def check(core, digits, onward):
    edges = [tuple(map(int, token)) for token in core.split()]
    h = len(edges) + 1
    step = dict(zip([d for a,b in edges for d in ((a,b),(b,a))], onward, strict=True))
    stub = h
    for x in range(h):
        while sum(x in e for e in edges) < 3:
            edges.append((x,stub))
            stub += 1
    assert set(digits) == set('01234')
    links = {(x,y):c for (a,b),c in zip(edges,digits,strict=True)
             for x,y in ((a,b),(b,a))}
    overlaps = []
    for v in range(h):
        incident = {b:c for (a,b),c in links.items() if a == v}
        assert len(set(incident.values())) == len(incident) == 3
        rays = {}
        for z in incident:
            x,y = v,z
            ray,visited = set(),{v}
            while True:
                assert y not in visited
                visited.add(y)
                ray.add(links[x,y])
                if y >= h:
                    break
                x,y = y,step[x,y]
            assert ray.isdisjoint(incident[t] for t in incident if t != z)
            rays[z] = ray
        for z in incident:
            if z >= h:
                r,s = (rays[t] for t in incident if t != z)
                if r & s:
                    overlaps.append((v,incident[z],sorted(r & s)))
    assert overlaps == ([(3,'1',['2'])] if h == 5 else [])
    print(core, digits, 'loads', sorted(Counter(digits).values()), 'overlaps', overlaps)


if not __debug__:
    raise RuntimeError('Run with assertions enabled')
for row in templates:
    check(*row)
for n in range(24,29):
    for extra,path in [('', '03030424214121'), ('024', '03034214121')]:
        path = path[:n-14-len(extra)]
        assert path[0] not in '21' and (not extra or path[-1] != extra[0])
        assert all(a != b for a,b in zip(path,path[1:]))
        all_colors = templates[-1][1] + path + extra
        assert len(all_colors) == n-3 and max(Counter(all_colors).values()) <= 5
    print('Special paths verified for',n,'leaves.')
# Both size-three clusters can use disjoint doubled palettes. The last
# size-three cluster chooses two of the other three colors.
# The usual small clusters have size 1 or 2, contributing 3 or 5 edges.
for start,h in [([0]*5,0),([1,1,1,2,2],3),([1,2,2,2,2],4),
                ([1,1,2,2,3],4),([2,3,3,3,3],6)]:
    def profiles(count,loads):
        marked = sum(loads)
        if marked <= 16:
            for a in range(5):
                for allowed in combinations(set(range(5))-{a},3):
                    assert sum(5-loads[i] for i in allowed) > 7-loads[a]
        for size in (1,2):
            if count+size > 6 or (start == [1,1,2,2,3] and size == 2):
                continue
            nxt = [c + (i < 2*size+1) for i,c in enumerate(sorted(loads))]
            profiles(count+size,nxt)
    profiles(h,start)
print('Ordinary load inequalities passed.')
