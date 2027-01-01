"""Three-judge boundaries, checked by exact enumeration on small systems."""
from collections import Counter
from itertools import combinations,product
from fractions import Fraction as F
from tickets import deterministic,value,brute


def enumerate_feasible(triples,degrees):
    # The items are attempts. A subfamily indicates the failures.
    incidence={v:[] for v in degrees}
    for i,t in enumerate(triples):
        assert len(t)==3
        for v in t:
            incidence[v].append(i)
    def visit(remaining,include,avail):
        assert all(c>=0 for c in remaining.values())
        if not any(remaining.values()):
            yield tuple(sorted(include))
            return
        pool=set(avail)
        for v,count in remaining.items():
            if count==0:
                pool.difference_update(incidence[v])
        candidates=[]
        for v,c in remaining.items():
            if c:
                eligible=pool.intersection(incidence[v])
                if len(eligible)<c:
                    return
                candidates.append((len(eligible)-c,len(eligible),v,eligible))
        _,_,v,eligible=min(candidates)
        for choice in combinations(sorted(eligible),remaining[v]):
            nxt=remaining.copy()
            for i in choice:
                for u in triples[i]:
                    nxt[u]-=1
            if min(nxt.values())>=0:
                yield from visit(nxt,include+choice,pool.difference(eligible))
    return list(visit(degrees,(),set(range(len(triples)))))


def encode(m,family):
    # Exactly one first-judge positive row. All other first-judge rows
    # have negative verdicts. Each position i is one eligible attempt.
    F0=sorted(family)
    k=len(F0[0])
    assert 0<k<m and all(len(x)==k and tuple(sorted(set(x)))==x for x in F0)
    T=[('A','B'+str(i),'C'+str(i)) for i in range(m)]
    b={'A':k,'Aaux':m-k}
    for j,H in enumerate(F0):
        off=sorted(set(range(m))-set(H))
        for l,i in enumerate(off):
            a='Arow%d_%d'%(j,l)
            u='Bint%d_%d'%(j,l)
            v='Cint%d_%d'%(j,l)
            w='Cint%d_%d'%(j,(l+1)%(m-k))
            T.extend([(a,'B'+str(i),v),(a,u,w),('Aaux',u,'C'+str(i))])
    b.update({v:1 for t in T for v in t if v not in b})
    return T,b


def test_family(m,family):
    T,b=encode(m,family)
    answers=enumerate_feasible(T,b)
    assert sorted(tuple(i for i in x if i<m) for x in answers)==sorted(family)
    return answers


def agreement(triples,n):
    # Each original edge is an all-positive agreement. Add private fallback
    # edges and two cyclic permutations of each original edge's private slots.
    def v(j,i,a):
        return (j,i,a)
    T=[(v(0,i,0),v(1,j,1),v(2,k,2)) for i,j,k in triples]
    for j in range(3):
        for i in range(n):
            T.append(tuple(v(j,i,a) for a in range(3)))
    for t in triples:
        for h in (1,2):
            T.append(tuple(v((a+h)%3,t[(a+h)%3],a) for a in range(3)))
    assert len(T)==len(set(T))
    b={u:1 for t in T for u in t}
    opt=max(sum(i<len(triples) for i in x) for x in enumerate_feasible(T,b))
    expected=max(len(U) for k in range(n+1) for U in combinations(triples,k)
                 if all(len({t[j] for t in U})==k for j in range(3)))
    assert opt==expected
    return opt


def check():
    cases=0
    for m in range(2,5):
        for k in range(1,m):
            labels=list(combinations(range(m),k))
            for t in range(1,len(labels)+1):
                for family in combinations(labels,t):
                    test_family(m,family)
                    cases+=1
    family=[(0,1),(0,2),(1,2),(3,4),(3,5)]
    ans=test_family(6,family)
    H={sum(1<<i for i in pair) for pair in family}
    D,_=deterministic(H,6)
    assert D==[0,0,0,1,1,1,2]
    assert brute(H,6,1,5)==F(2,5)>value(D,1,5)[0]==F(1,5)
    assert len(ans)==5
    all_edges=list(product(range(2),repeat=3))
    for m in range(9):
        for E in combinations(all_edges,m):
            agreement(E,2)
    return cases,256


if __name__=='__main__':
    print('Three-judge families, agreement instances',check())
