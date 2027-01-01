"""Verify the observation and exposure polygon using exact integers.

Enumerate deterministic stationary policies, including larger orders.
Compute the invariant weights on each closed class by principal minors
of the Markov chain Laplacian. Use Python 3.10+ with assertions enabled.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
import json
from pathlib import Path


def det(matrix):
    """Fraction-free determinant."""
    if not matrix:
        return 1
    a = [row.copy() for row in matrix]
    sign, prev = 1, 1
    for j in range(len(a)-1):
        if not a[j][j]:
            i = next((k for k in range(j+1, len(a)) if a[k][j]), None)
            if i is None:
                return 0
            a[i], a[j] = a[j], a[i]
            sign = -sign
        for i in range(j+1, len(a)):
            for k in range(j+1, len(a)):
                v = a[i][k]*a[j][j]-a[i][j]*a[j][k]
                assert v % prev == 0
                a[i][k] = v//prev
        prev = a[j][j]
    return sign*a[-1][-1]


def classes(edges):
    """Closed classes via transitive closure."""
    n = len(edges)
    reach = [(1<<i)|(1<<u)|(1<<v) for i, (u,v) in enumerate(edges)]
    for k in range(n):
        bit = 1<<k
        for i in range(n):
            if reach[i]&bit:
                reach[i] |= reach[k]
    for mask in sorted(set(reach)):
        members = [i for i in range(n) if mask & (1<<i)]
        if all(reach[i]==mask for i in members):
            yield members


def hull(points):
    def half(seq):
        z = []
        for u in seq:
            while len(z)>=2:
                a,b = z[-2:]
                if (b[0]-a[0])*(u[1]-a[1])>(b[1]-a[1])*(u[0]-a[0]):
                    break
                z.pop()
            z.append(u)
        return z[:-1]
    v = sorted(set(points))
    return half(v)+half(reversed(v))


def inventory_states(g, L):
    if L == 0:
        yield ()
    else:
        for s in range(g+1):
            for z in inventory_states(g-s, L-1):
                yield (s,)+z


def evaluate(g, L, alpha):
    st = list(inventory_states(g, L))
    index = {z:i for i,z in enumerate(st)}
    options = []
    for state in st:
        targets = []
        for q in range(g-sum(state)+1):
            v = state[1:]+(q,)
            targets.append((index[(state[0]+v[0],)+v[1:]], index[v]))
        options.append(targets)
    a,b = alpha.numerator,alpha.denominator
    beta = 1/(1+alpha*L)
    @lru_cache(None)
    def point(data):
        n = len(data)
        lookup = {j:i for i,(j,_,_) in enumerate(data)}
        mat = [[0]*n for _ in data]
        for i,(j,q,targets) in enumerate(data):
            mat[i][i] = b
            mat[i][lookup[targets[0]]] -= b-a
            mat[i][lookup[targets[1]]] -= a
        masses = []
        for i in range(n):
            sub = [row[:i]+row[i+1:] for k,row in enumerate(mat) if k!=i]
            masses.append(det(sub))
        assert min(masses)>0
        assert all(sum(w*row[k] for w,row in zip(masses,mat))==0 for k in range(n))
        total = sum(masses)
        c = Q(sum(w for w,(j,_,_) in zip(masses,data) if st[j][0]), total)
        z = Q(sum(w*st[j][0] for w,(j,_,_) in zip(masses,data)),total*g)/beta
        assert total*g*z == sum(w*(sum(st[j])+q) for w,(j,q,_) in zip(masses,data))
        assert 0 <= z <= 1 and c/g <= beta*z <= c
        for k in range(1,g+3):
            assert 1-c>= alpha*(1-alpha)**k*max(0, 1-g*(1-z)/k)/k
        return c,z

    # Enumerate all permitted orders at every feasible state.
    count = 0
    pairs, greedy = set(), set()
    for rule in product(*(range(len(t)) for t in options)):
        edges = [opts[q] for opts,q in zip(options,rule)]
        one = set()
        for inside in classes(edges):
            one.add(point(tuple((j,rule[j],edges[j]) for j in inside)))
        assert one
        pairs.update(one)
        if all(q==int(sum(z)<g) for q,z in zip(rule,st)):
            greedy.update(one)
        count += 1
    assert (0,0) in pairs and (beta,1) in pairs
    C = max(c for c,z in pairs)
    assert len(greedy)==1
    Cg = min(greedy)[0]
    short = 1/(1+alpha*(1-alpha)**(g-1))
    assert C==short if L==1 else C<short
    if g==1:
        assert C==beta
    if (g,L)==(2,2):
        wait = 1/(1+2*alpha-3*alpha**2+2*alpha**3)
        early = (1+alpha**2)/(1+2*alpha-alpha**2+alpha**3)
        assert C==max(wait,early) and Cg==early
        assert (C>Cg)==(alpha<Q(1,2))
    row = dict(g=g,L=L,alpha=str(alpha),states=len(st),rules=count,
               classes=point.cache_info().currsize,C=str(C),greedy=str(Cg),
               polygon=[[str(c),str(z)] for c,z in hull(pairs)])
    point.cache_clear()
    return row


def bellman(g,a):
    t = 1-a
    C = 1/(1+a*t**(g-1))
    f = [Q(0)]+[(1-C)/a+C*(1-t**(g-w)) for w in range(1,g+1)]
    n = 0
    for w in range(g+1):
        for k in range(g-w+1):
            d = C+f[w]-int(w>0)-a*f[k]-t*f[w+k]
            assert d>=0 and (d==0)==(k==int(w<g))
            n += 1
    return n


def run():
    alphas = [Q(1,20),Q(1,5),Q(1,3),Q(1,2),Q(2,3),Q(4,5),Q(19,20)]
    jobs = [(g,L) for L in range(1,7)
            for g in range(1,(5 if L==1 else 3 if L==2 else 2)+1)]
    rows = [evaluate(g,L,a) for g,L in jobs for a in alphas]
    return dict(models=len(rows),rules=sum(v["rules"] for v in rows),
                classes=sum(v["classes"] for v in rows),
                slack_tests=sum((v["g"]+2)*v["classes"] for v in rows),
                bellman=sum(bellman(g,a) for a in alphas for g in range(1,21)),
                records=rows)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    base = Path(__file__).resolve().parents[1] / "evidence"
    assert run()==json.loads((base/"feedback.json").read_text())
    print("PASS exact observation polygon by all deterministic stationary rules")
