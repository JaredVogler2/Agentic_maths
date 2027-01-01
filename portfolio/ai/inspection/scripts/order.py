"""Construct and test the fixed inspection order of Proposition 1g.

Rational probabilities are encoded by numerators and a common denominator per
bit. No model samples or external code. Every probability calculation uses integers.
"""
from fractions import Fraction
from math import factorial, prod
from random import Random
from functools import lru_cache
from collections import Counter
import json


def envelope(expr, probs, bins):
    pointer = 0
    lost = 0
    def visit(f):
        nonlocal pointer, lost
        if f == 'x':
            p, d = probs[pointer]
            bit = 1<<pointer
            pointer += 1
            return d, [{0:(0,0,0)}, {(d-p)*bins//d:(d-p,p,bit)}]
        op, v, w = f
        u, a = visit(v)
        t, b = visit(w)
        d = u*t
        new = [{} for _ in range(len(a)+len(b)-1)]
        for i, left in enumerate(a):
            for j, right in enumerate(b):
                row = new[i+j]
                for q0,q1,Q in left.values():
                    for r0,r1,R in right.values():
                        if op=='A':
                            z, o = d-(u-q0)*(t-r0), q1*r1
                        else:
                            z, o = q0*r0, d-(u-q1)*(t-r1)
                        h = z*bins//d
                        if h in row and row[h][0] != z: lost += 1
                        if h not in row or (row[h][1],row[h][0]) < (o,z):
                            row[h] = (z,o,Q|R)
        return d, new
    den, result = visit(expr)
    assert pointer == len(probs)
    return den, [min((den-z-o,mask) for z,o,mask in row.values()) for row in result], lost


def assemble(pool):
    # Cost of using k after i is bounded by k times the unresolved probability at i.
    dist = [(0,None)]
    for k in range(1,len(pool)):
        dist.append(min((dist[i][0]+k*pool[i][0],i) for i in range(k)))
    order = []
    k = len(pool)-1
    while k:
        order.append(k)
        k = dist[k][1]
    selected = []
    seen = 0
    for k in reversed(order):
        new = pool[k][1] & ~seen
        seen |= new
        while new:
            b = new & -new
            selected.append(b)
            new ^= b
    return dist[-1][0], selected


def truth(expr, n):
    # All 2**n truth values via a direct evaluation with no probability calculations.
    def rec(g,a,c):
        if g=='x': return bool(a & (1<<c)), c+1
        left,z = rec(g[1],a,c)
        right,m = rec(g[2],a,z)
        return (left and right if g[0]=='A' else left or right), m
    return [rec(expr,a,0)[0] for a in range(1<<n)]


def direct(expr,probs):
    n = len(probs)
    full=(1<<n)-1
    table=truth(expr,n)
    mass=[prod(p if x&(1<<i) else q-p for i,(p,q) in enumerate(probs)) for x in range(full+1)]
    assert sum(mass)==prod(q for p,q in probs)
    # Monotonicity gives an exact test for unresolved output under a partial assignment.
    risk = [sum(mass[x] for x in range(full+1) if table[x & s] != table[x | (full ^ s)])
            for s in range(full+1)]
    exact = [min(risk[s] for s in range(full+1) if s.bit_count()==k) for k in range(n+1)]
    # Prefix-set order optimization over every fixed permutation.
    dist=[0]*(full+1)
    for s in range(full-1,-1,-1):
        dist[s]=risk[s]+min(dist[s|(1<<i)] for i in range(n) if not s&(1<<i))
    return risk, exact, dist[0]


@lru_cache(maxsize=None)
def trees(n):
    if n==1:return ('x',)
    return tuple((op,L,R) for i in range(1,n) for L in trees(i) for R in trees(n-i) for op in 'AO')


def run():
    count=Counter()
    max_sched=max_actual=max_error=Fraction()
    rand=Random(16012027)
    e_lower=sum(Fraction(1,factorial(k)) for k in range(20))
    for n in range(2,10):
        M=3*n*n
        sample=trees(n) if n<=6 else rand.sample(trees(n),20)
        for expr in sample:
            count['trees']+=1
            for probs in [[(1,2)]*n,[(rand.randrange(1,d),d) for d in rand.choices([31,37,128,17],k=n)],
                          [(rand.choice([1,3,11,1015,1019,1023]),1024) for _ in range(n)]]:
                count['cases']+=1
                den,pool,lost=envelope(expr,probs,M)
                count['bins_merging_distinct_zero_masses']+=lost
                risk, exact, optimum=direct(expr,probs)
                count['prefixes']+=len(risk)
                for k, (r,S) in enumerate(pool):
                    assert S.bit_count()==k and risk[S]==r
                    assert 0 <= (r-exact[k])*M <= (n-1)*den
                    max_error=max(max_error,Fraction(r-exact[k],den))
                    if r>exact[k]: count['strict_loss']+=1
                bound, order = assemble(pool)
                assert sorted(order)==[1<<i for i in range(n)]
                actual=sum(risk[sum(order[:i])] for i in range(n))
                assert optimum <= actual <= bound
                assert bound+den <= e_lower*sum(r for r,s in pool)
                assert bound < e_lower*optimum
                max_sched=max(max_sched,Fraction(bound,optimum))
                max_actual=max(max_actual,Fraction(actual,optimum))
    return dict(counts=dict(count),max_schedule_bound_over_F=float(max_sched),
        max_cost_over_F=float(max_actual),max_additive_probability_error=float(max_error))


if __name__=='__main__':
    assert __debug__
    print(json.dumps(run(),sort_keys=True,indent=2))
