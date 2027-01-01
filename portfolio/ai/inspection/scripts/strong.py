"""Independent finite checks for STRONG.md. Python standard library only."""
from collections import Counter
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations
from math import comb
from pathlib import Path
import json, sys

DATA = Path(__file__).resolve().parents[1] / "evidence"


def triples(values, target):
    """Unrestricted search for consecutive triples by fixing a smallest value."""
    @lru_cache(None)
    def search(t):
        if not t:
            return True
        return any(t[0]+t[i]+t[j] == target and search(t[1:i]+t[i+1:j]+t[j+1:])
                   for i, j in combinations(range(1, len(t)), 2))
    return search(values)


def pairs(values, targets):
    """Independent unordered matching by choosing the least unused value."""
    @lru_cache(None)
    def search(t, q):
        if not t:
            return not q
        u = bisect_left(t, (q[0]+1)//2)
        if u == len(t) or t[0]+t[u] > q[0]:
            return False
        if bisect_right(t,q[0]-t[u]) < bisect_right(q,q[0]):
            return False
        for j in range(1, len(t)):
            if j > 1 and t[j] == t[j-1]:
                continue
            z = t[0]+t[j]
            if z > q[-1]:
                break
            if z in q:
                i = q.index(z)
                if search(t[1:j]+t[j+1:], q[:i]+q[i+1:]):
                    return True
        return False
    return search(tuple(sorted(values)), tuple(sorted(targets)))


def test_padding():
    stats = Counter()
    for m in (2, 3):
        for b in range(9, 26):
            for t in combinations_with_replacement(range(b//4+1, (b+1)//2), 3*m):
                if sum(t) != m*b:
                    continue
                z = 4*(b+1)
                src = tuple(z+i for i in range(b) for _ in range(m))
                inc = tuple(3*z+i for i in t + (0,)*(m*b-len(t)))
                targets = tuple(4*z+i+1 for i in range(b) for _ in range(m))
                assert sum(src+inc) == sum(targets)
                yes = triples(t, b)
                assert pairs(src+inc, targets) == yes
                stats["yes" if yes else "no"] += 1
    return dict(stats)


def schedule(signed):
    """Exact Bellman recursion over counts. No restriction on positions."""
    count = Counter(signed)
    jobs = sorted(count)
    @lru_cache(None)
    def best(state):
        if not any(state):
            return 0
        gain = sum(x*z for x, z in zip(jobs, state))**2
        return gain + min(best(state[:i]+(v-1,)+state[i+1:])
                          for i, v in enumerate(state) if v)
    answer = best(tuple(count[j] for j in jobs))
    return answer, best.cache_info().currsize


def test_cycles():
    stats = Counter()
    for r in (1, 2, 3, 4):
        for v in combinations_with_replacement(range(1, 4), 2*r):
            for c in combinations_with_replacement(range(2, 7), r):
                if sum(c) != sum(v):
                    continue
                k = max(v)
                s = r*(2*k+1)
                T = 10*(s*k*2*sum(c))**2
                jobs = [T]*(2*k*r-len(v))+[T+i for i in v]+[-2*k*T-i for i in c]
                assert len(jobs) == s and sum(jobs) == 0
                optimum, states = schedule(jobs)
                threshold = (r*2*T*T*sum(i*i for i in range(1, k+1))
                             + 2*T*k*sum(v) + sum(i*i for i in v))
                yes = pairs(v, c)
                assert optimum >= threshold
                assert (optimum == threshold) == yes
                stats["yes" if yes else "no"] += 1
                stats["states"] += states
                stats["max_jobs"] = max(stats["max_jobs"], s)
    return dict(stats)


def mass_intervals(N, center, first, last, scale):
    """b_N(t)/b_N(center). Round every multiplicative step outwards."""
    out = {}
    for sign in (1, -1):
        lo = hi = scale
        j = center
        while (j <= max(last) if sign > 0 else j >= min(first)):
            if j in first or j in last:
                out[j] = (lo, hi)
            a, d = (N-j, j+1) if sign > 0 else (j, N-j+1)
            lo, hi = (lo*a)//d, (hi*a+d-1)//d
            j += sign
    assert first | last <= out.keys()
    return out


def formal(x):
    """Use the full formal N at short job lists, by exact endpoint differences.

    Compare with twice the lower fair band [a-L-1,a-1] under the N fair
    trials. This common offset cancels from all probability differences.
    """
    s, W = len(x), sum(map(abs, x))
    assert sum(x) == 0
    h0 = 100*s*W*W
    L = s*h0
    h = 1000*(L+s+2)*h0
    N = h*h
    n = N+s+L
    a = n//2-h
    size = 10**6 * N**6
    theta = F(1,N*N)
    kappa = F(3*L,2*N)
    rho = F(1,10*N)
    prices = [1-rho]+[1+kappa*theta**2*j**2 for j in x]+[1+rho]
    assert all((z*size).denominator == 1 for z in prices)
    assert max(prices)/min(prices) <= 1+F(1,n)
    assert all(abs(i)*theta <= F(1,n) for i in x)

    G = N**10
    mass = mass_intervals(N, N//2-h, set(range(a-L-s, a-L-1)),
                          set(range(a-s+1, a)), G)

    def lower_band(j, y):
        extra = range(a-(L+s-j)-y, a-L-1)
        less = range(a-y, a)
        return tuple(sum(mass[t][b] for t in extra)-sum(mass[t][1-b] for t in less)
                     for b in (0, 1))

    @lru_cache(None)
    def prob(subset):
        # Exact success-count convolution, then condition on observed count.
        weights = [1]
        for v in subset:
            weights = [(N*N-v)*a+(N*N+v)*b for a,b in
                       zip(weights+[0], [0]+weights)]
        den = G*(2*N*N)**len(subset)
        j = len(subset)
        assert sum(weights)*G == den
        bands = [lower_band(j,y) for y in range(j+1)]
        return tuple(F(sum(w*(bands[y][b]+bands[j-y][b])
                           for y,w in enumerate(weights)),den) for b in (0,1))

    base = [prob((0,)*j) for j in range(s)]
    max_error = F(0)
    orders = sorted(set(permutations(x)))
    for order in orders:
        ref = sum(sum(order[:j])**2 for j in range(1, s))
        out = [0,0]
        for j, v in enumerate(order):
            actual = prob(tuple(sorted(order[:j])))
            for b in (0, 1):
                out[b] += (actual[b]-base[j][1-b]+kappa*theta**2*v*v *
                           (actual[b]-base[-1][1-b]))
        lo,hi = [y*N/(3*L*theta**2) for y in out]
        assert lo <= hi
        max_error = max(max_error, abs(lo-ref), abs(hi-ref))
    assert max_error < F(1,4)
    return {"jobs":list(x), "orders":len(orders), "formal_n":n, "tail":L,
            "max_error_bound_trillionths": -(-max_error*10**12//1)}


def small_full(x, N, L, h):
    """Smaller nonformal parameters, arbitrary interleavings via Bellman."""
    s, W = len(x), sum(map(abs, x))
    n = N+s+L
    a = n//2-h
    th = F(1,N*N)
    kap = F(3*L,2*N)
    rho = F(1,10*N)
    assert 0 < a <= n-a < n
    assert th*W <= rho/10 and kap*th**2*W*W <= rho/10
    assert L+s < 2*h
    price = [1+kap*th**2*v**2 for v in x]
    @lru_cache(None)
    def counts(mask):
        if mask == 0:
            return (1,)
        i = (mask & -mask).bit_length()-1
        prev = counts(mask ^ (1<<i))
        return tuple((N*N-x[i])*w+(N*N+x[i])*v for w,v in
                     zip(prev+(0,), (0,)+prev))

    @lru_cache(None)
    def tail(t, b):
        if b < 0:
            return 0
        if b >= t:
            return 1<<t
        return sum(comb(t,j) for j in range(b+1))

    @lru_cache(None)
    def unresolved(t, mask):
        rem = n-t-mask.bit_count()
        if rem == 0:
            return F(0)
        # Event by count feasibility, including possible overlap of bands.
        lo, hi = a-rem, n-a
        midlo, midhi = a, n-a-rem
        res = 0
        for j, val in enumerate(counts(mask)):
            weight = tail(t,hi-j)-tail(t,lo-1-j)
            if midhi >= midlo:
                weight -= tail(t,midhi-j)-tail(t,midlo-1-j)
            res += weight * val
        return F(res,(1<<t)*(2*N*N)**mask.bit_count())

    full = (1<<s)-1
    @lru_cache(None)
    def optimal(i,j,mask):
        r = unresolved(i+j,mask)
        if r == 0:
            return 0
        choices = []
        if i < N:
            choices.append(r*(1-rho)+optimal(i+1,j,mask))
        if j < L:
            choices.append(r*(1+rho)+optimal(i,j+1,mask))
        for t,p in enumerate(price):
            if not mask>>t&1:
                choices.append(r*p+optimal(i,j,mask|1<<t))
        return min(choices)

    front = sum(unresolved(i,0)*(1-rho) for i in range(N))
    back = sum(unresolved(N+i,full)*(1+rho) for i in range(L))
    groups = []
    for order in permutations(range(s)):
        groups.append(front+back+sum(price[t] *
            unresolved(N,sum(1<<v for v in order[:j])) for j,t in enumerate(order)))
    assert optimal(0,0,0) == min(groups)
    return {"n":n, "jobs":s, "states":optimal.cache_info().currsize,
            "candidate_orders":len(groups)}


def run():
    sys.setrecursionlimit(5000)
    examples = [(1,2,-3), (1,1,1,-3), (1,2,-1,-2), (2,-3,2,-2,1),
                (1,2,3,-1,-2,-3)]
    return {"padding":test_padding(), "cycles":test_cycles(),
            "formal": [formal(x) for x in examples],
            "interleavings": [small_full(x, 100*sum(map(abs,x)),3,8)
                              for x in examples[:3]]}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    result = run()
    data = json.dumps(result,sort_keys=True,indent=2)+"\n"
    path = DATA / "strong.json"
    assert data == path.read_text(), "Evidence differs"
    print(data, end="")
