"""Independent checks for the cycle formula and extension. Python >= 3.10."""
from itertools import combinations
import json
from collections import Counter

if not __debug__:
    raise RuntimeError("Enable assertions")


def edge(a, b):
    return (min(a,b), max(a,b))

def steps(c):
    return zip(c, c[1:]+c[:1])

def edges(c):
    return {edge(a,b) for a,b in steps(c)}

def graph(faces):
    adj = {}
    sides = {}
    for i,f in enumerate(faces):
        assert len(f) in (5,6) and len(set(f)) == len(f)
        for a,b in steps(f):
            adj.setdefault(a,set()).add(b)
            adj.setdefault(b,set()).add(a)
            sides.setdefault(edge(a,b),[]).append(i)
    assert all(len(d)==3 for d in adj.values())
    assert all(len(d)==2 for d in sides.values())
    return adj, sides

def partitions(adj, left):
    """Partition vertices into edges and simple cycles, once per partition."""
    if not left:
        yield []
        return
    a = min(left)
    for b in sorted(adj[a] & left):
        for rest in partitions(adj, left-{a,b}):
            yield [[a,b]]+rest
    def paths(path, unused):
        if len(path)>=3 and path[-1] in adj[a] and path[-1]>path[1]:
            for rest in partitions(adj, unused):
                yield [path]+rest
        for b in sorted(adj[path[-1]] & unused):
            yield from paths(path+[b],unused-{b})
    yield from paths([a],left-{a})

def odd_count(faces, J):
    # Independent component count by a boundary walk after deleting non-J edges.
    total = 0
    for f in faces:
        cuts = [i for i,(a,b) in enumerate(steps(f)) if edge(a,b) not in J]
        if cuts:
            total += sum(((b-a)%len(f))%2 for a,b in steps(cuts)) if len(cuts)>1 else len(f)%2
        else:
            total += len(f)%2
    return total

def realize(faces, adj, sides, parts):
    selected = set()
    assigned = {}
    for c in parts:
        if len(c)==2:
            a,b = c
            for u in c:
                (assigned[u],) = set(i for i,f in enumerate(faces) if u in f)-set(sides[edge(a,b)])
            continue
        free = []
        for i,v in enumerate(c):
            (f,) = set(sides[edge(c[i-1],v)]) & set(sides[edge(v,c[(i+1)%len(c)])])
            free.append(f)
        split = [i for i,v in enumerate(free) if v!=free[i-1]]
        if not split:
            selected.update(edge(a,b) for a,b in zip(c[::2],c[1::2]))
            if len(c)%2:
                assigned[c[-1]] = free[0]
        else:
            for r,start in enumerate(split):
                stop = split[(r+1)%len(split)]
                length = (stop-start)%len(c)
                for i in range(1,length,2):
                    selected.add(edge(c[(start+i)%len(c)],c[(start+i+1)%len(c)]))
                if length%2:
                    assigned[c[stop]] = free[start]
    assert len(assigned)+2*len(selected)==len(adj)
    return selected,assigned

def check_child(faces, adj, sides, selected, assigned):
    # Reconstruct all 4N child vertices. Pair remaining runs directly.
    free = {(v,-1) for v in adj} | {(v,i) for i,f in enumerate(faces) for v in f}
    child = set()
    for i,f in enumerate(faces):
        for a,b in steps(f):
            child.update([edge((a,i),(b,i)),edge((a,-1),(a,i))])
    def take(c):
        for u,v in steps(c):
            assert edge(u,v) in child
            free.remove(u)
    for a,b in selected:
        x,y = sides[a,b]
        take([(a,-1),(a,x),(b,x),(b,-1),(b,y),(a,y)])
    for a,x in assigned.items():
        take([(a,-1),(a,x)])
    # Complete the boundary matchings and recover their unchosen edges.
    times = Counter({e:2 for e in selected})
    for i,f in enumerate(faces):
        first = next((j for j,v in enumerate(f) if (v,i) not in free),0)
        run = f[first:]+f[:first]
        for j,v in enumerate(run):
            if (v,i) in free:
                w = run[j+1]
                take([(v,i),(w,i)])
                times[edge(v,w)] += 1
    assert not free
    # Recovery need not return the original J. It must give a valid partition.
    J = set(times)
    for v in adj:
        ns = [w for w in adj[v] if edge(v,w) in J]
        if len(ns)==1:
            b = ns[0]
            assert v in assigned and b in assigned
            assert sum(edge(b,w) in J for w in adj[b])==1
        else:
            assert len(ns)==2
    assert odd_count(faces,J)<=len(assigned)

def exhaust(faces):
    adj,sides = graph(faces)
    hist = Counter()
    for parts in partitions(adj,set(adj)):
        J = set.union(*(edges(c) for c in parts))
        q = odd_count(faces,J)
        selected,assigned = realize(faces,adj,sides,parts)
        assert q == len(assigned)
        check_child(faces,adj,sides,selected,assigned)
        hist[q] += 1
    print('dodecahedron, odd components and partitions',sorted(hist.items()))
    assert min(hist)==12

def layer(k, even, odd):
    holes = {2*i for i in even} | {2*i+1 for i in odd}
    uncovered = set(range(2*k))-holes
    S = set()
    start = min(holes)+1 if holes else 0
    for i in range(start,start+2*k):
        a,b = i%(2*k),(i+1)%(2*k)
        if a in uncovered:
            S.add(edge(a,b))
            uncovered.remove(a)
            uncovered.remove(b)
    assert not uncovered
    return S

def insert(k,I):
    # One upward move or downward move per two rings, then copy and reverse.
    x = sorted(I)
    goal = list(range(0,2*len(x),2))
    transition = []
    for order,sign in [(range(len(x)),-1),(reversed(range(len(x))),1)]:
        for a in order:
            if sign*(goal[a]-x[a])<=0:
                continue
            y = x[:]
            y[a] = goal[a]
            z = y if sign>0 else x
            assert len(set(z))==len(x)
            transition += [(set(x),set(z)),(set(y),set(z))]
            x = y
    assert x==goal
    return transition + [(set(x),set(x))]*4 + transition[::-1]

def check_rings():
    tests = links = 0
    for k in range(3,16):
        for p in range(k//3+1):
            for I in combinations(range(k),p):
                rows = insert(k,I)
                m = (len(rows)-4)//2
                assert m<=2*p and rows[0][0]==set(I)==rows[-1][0]
                inside = [layer(k,*r) for r in rows]
                for r in range(1,len(rows)):
                    z = r%2
                    assert rows[r-1][z]==rows[r][z]
                    for i in range(k):
                        a = 2*i+z
                        b,c = (a+1)%(2*k),(a+2)%(2*k)
                        bits = [edge(a,b) in inside[r-1],edge(b,c) in inside[r-1],
                                (i+1)%k in rows[r][z],
                                edge(c,b) in inside[r],edge(b,a) in inside[r],
                                i in rows[r][z]]
                        assert not any(x and y for x,y in steps(bits))
                        if m<r<m+4:
                            assert not any(bits[i] and bits[i+3] for i in range(3))
                        links += 1
                tests += 1
    print('interface subsets',tests,'strip hexagons',links)

def tube(k,last):
    # Both caps have k pentagons around a k-gonal pole.
    m = 2*k
    faces = []
    for parity,ring in [(1,0),(0,last)]:
        pole = [m*(last+1)+k*parity+i for i in range(k)]
        faces.append(pole)
        for i in range(k):
            arc = [ring*m+(2*i+parity+j)%m for j in range(3)]
            faces.append(arc+[pole[(i+1)%k],pole[i]])
    for r in range(last):
        for i in range(k):
            arc = [r*m+(2*i+r%2+j)%m for j in range(3)]
            faces.append(arc+[a+m for a in arc[::-1]])
    return faces

def complete_tubes():
    def match(adj,left):
        if not left:
            yield set()
            return
        a = min(left)
        for b in adj[a] & left:
            for rest in match(adj,left-{a,b}):
                yield rest|{edge(a,b)}
    def count(faces,M):
        return sum(1 for f in faces if len(f)==6 and
                   any(edge(f[i],f[i+1]) in M and edge(f[i+3],f[(i+4)%6]) in M
                       for i in range(3)))
    for k in (5,6):
        seed = tube(k,0)
        old,side = graph(seed)
        m = 2*k
        tests = zeros = total = 0
        for M in match(old,set(old)):
            blocked = {a for a,b in M if a<m<=b}
            X,Z = ({a//2 for a in blocked if a%2==q} for q in (0,1))
            assert len(X)==len(Z)
            if 2*len(X)>k:
                continue
            rows = insert(k,X)
            last = len(rows)+2
            faces = tube(k,last)
            adj,sides = graph(faces)
            new = set()
            for a,b in M:
                if b<m:
                    for r in (0,last-1,last):
                        new.add((a+r*m,b+r*m))
                elif a<m:
                    new.add((a if a%2 else a+last*m,b+last*m))
                else:
                    new.add((a+last*m,b+last*m))
            for r,Q in enumerate(rows,1):
                for a,b in layer(k,*Q):
                    new.add((a+r*m,b+r*m))
            for r,Q in enumerate(rows+[(X,Z),(X,Z)]):
                for i in Q[r%2]:
                    a = r*m+2*i+r%2
                    new.add((a,a+m))
            assert new<=set(sides)
            assert Counter(v for e in new for v in e)==Counter({v:1 for v in adj})
            o = count(faces,new)
            assert o<=count(seed,M)+(4*len(X)+3)*k
            J = set(sides)-new
            assert odd_count(faces,J)==12+2*o
            parts = []
            left = set(adj)
            while left:
                ring = []
                a = min(left)
                while a in left:
                    left.remove(a)
                    ring.append(a)
                    a = min(v for v in adj[a] if edge(a,v) in J and
                            (len(ring)==1 or v!=ring[-2]))
                assert a==ring[0]
                parts.append(ring)
            selected,assigned = realize(faces,adj,sides,parts)
            assert len(selected)==len(adj)//2-6-o
            check_child(faces,adj,sides,selected,assigned)
            tests += 1
            zeros += o==0
            total += 4*len(adj)
        print('seed',4*k,'extensions',tests,'zero opposites',zeros,'child vertices',total)

if __name__=='__main__':
    assert __debug__
    with open('results/flip_inputs.json') as f:
        data = json.load(f)
    exhaust(data[0]['faces'])
    check_rings()
    complete_tubes()
