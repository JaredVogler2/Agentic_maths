"""Finite tests of the last-die reduction in COUPONS.md.

Materialize each rational query on an integer grid. Solve it from scratch by
propagating covered-color sets and never using the answer to the permanent
question in the last-die oracle. No dependencies, source data or floating point.
"""
from collections import Counter
from itertools import permutations, product
from math import prod, factorial
from random import Random
import json


def brute(matrix):
    # Only for the small input matrix, independently of the last-die oracle.
    return sum(all(row[j] for j,row in zip(pi,matrix))
               for pi in permutations(range(len(matrix))))


def cover(rows,last):
    # A repeated color cannot possibly complete a set in exactly d rolls.
    mass={0:1}
    for j,r in enumerate(rows):
        if j==last:
            continue
        nxt=Counter()
        for mask,w in mass.items():
            for k,t in enumerate(r):
                if t and not mask&(1<<k):
                    nxt[mask|(1<<k)]+=t*w
        mass=nxt
    return mass.get((1<<(len(rows)-1))-1,0)


def compare(table,P,k,stats):
    m=len(table)
    d=m+4
    L=prod(map(sum,table))
    M=2*factorial(m)+1
    G=8*M*M*L                  # xi = 1/G
    raw=3*G
    gamma=12*d*L*G             # mixture weight = 1/gamma
    rows=[[t*(raw//sum(r)) for t in r]+[0]*3 for r in table]
    rows.extend([int(i==j)*raw for i in range(d)] for j in range(d-3,d))
    for i,z in zip((m-1,m),(2*P,2*k+1)):
        rows.append([int(i==j)*3*z for j in range(m+1)]+[G-z]*3)
    assert len(rows)==d+1 and all(sum(r)==raw and min(r)>=0 for r in rows)
    adjusted=[[d*(gamma-1)*t+raw for t in row] for row in rows]
    den=raw*d*gamma
    assert all(sum(r)==den and min(r)>0 for r in adjusted)
    old=[cover(rows,j) for j in range(d+1)]
    scores=[cover(adjusted,j) for j in range(d+1)]
    i=max(range(d+1),key=scores.__getitem__)
    assert i in (d-1,d) and scores.count(scores[i])==1
    assert old[i]==max(old)
    for j in range(d+1):
        if j!=i:
            assert 3*G*L*(old[i]-old[j])>=raw**d
            assert 6*G*L*(scores[i]-scores[j])>=den**d
        assert abs(scores[j]-old[j]*(gamma*d)**d)*gamma<=d*den**d
    # On the smallest queries, also enumerate the complete input colors.
    if m==1:
        for j in range(d+1):
            keep=adjusted[:j]+adjusted[j+1:]
            total=0
            for dice in product(range(d),repeat=d):
                if len(set(dice))==d:
                    total+=prod(row[t] for row,t in zip(keep,dice))
            assert total==scores[j]
            stats['outcome_strings']+=d**d
    stats['queries']+=1
    stats['last_positions']+=d+1
    stats['uniform_perturbations']+=d+1
    stats['S_last' if i==d else 'R_last']+=1
    return i==d

def audit(matrix,stats):
    m=len(matrix)
    assert all(r[j] for j,r in enumerate(matrix))
    current=[[int(i==j) for j in range(m)] for i in range(m)]
    P=1
    for h in range(m):
        B=[r[:h]+r[h+1:]+[r[h],v[h]] for r,v in zip(current,matrix)]
        lo,hi=1,factorial(m)
        # Force a trivial comparison on the one-dimensional controls.
        if m==1:
            assert compare(B,P,0,stats)
        while lo<hi:
            k=(lo+hi)//2
            if compare(B,P,k,stats):
                lo=k+1
            else:
                hi=k
        P=lo
        for j,r in enumerate(current):
            r[h]=matrix[j][h]
        assert P==brute(current)
        stats['column_replacements']+=1
    stats['matrices']+=1


def examples():
    # All matrices through size three after permuting a matching to the diagonal.
    for m in (1,2,3):
        for vector in product((0,1),repeat=m*m-m):
            itr=iter(vector)
            yield [[1 if i==j else next(itr) for i in range(m)] for j in range(m)]
    rng=Random(637742)
    for m in (4,5):
        for trial in range(5):
            yield [[int(i==j or trial==0 or rng.randrange(4)<2) for j in range(m)]
                   for i in range(m)]


def run():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result=Counter()
    for a in examples():
        audit(a,result)
    assert result["R_last"] and result["S_last"]
    return dict(result)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
