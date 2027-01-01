"""Independent finite checks of adjacent swaps and bounded movement.

No data files, optimizers or third-party dependencies. Costs in the reduction
are checked on a common integer grid. Exponential comparisons are enclosed.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product
from math import lcm
from random import Random
import json


@lru_cache(None)
def score(e,den):
    # Error is e in units of the integer grid. Check exp(e/den)-1.
    assert 0<2*e<den
    scale = 10**40
    lo=scale
    hi=2*scale
    for j in range(35,0,-1):
        lo=scale+(e*lo)//(den*j)
        hi=scale-((-e*hi)//(den*j))
    return lo-scale,hi-scale


def binary():
    # Theorem 6 of LINKED.md. Independently check all omitted sets, including
    # positions in the last three quartiles. Use longer padded examples too.
    def test(a,T,extra):
        m=len(a)
        A=2+sum(a)
        u=[A*3**j+t for j,z in enumerate(a) for t in [0,z]]
        add=[sum(u)+j+3 for j in range(m-2)]
        tilt=T+sum(u[::2])+sum(add)
        B=2*(1+tilt+sum(u))
        p=3*m-1+extra
        n,k,q=20*p,4*p,5*p
        R=4*B+n
        points=[(-B-j,)*2 for j in range(k)]
        points.extend((z,-z) for z in u+[-v for v in add])
        points.append((B+tilt,B-tilt))
        points.extend((3*B+j,)*2 for j in range(n-len(points)))
        x=[tuple(18*R+j for j in col) for col in zip(*points)]
        old=(0,*range(k+2*m,k+3*m-1))
        assert len(old)==m
        for f in x:
            assert 17*R<min(f)<max(f)<19*R and len(set(f))==n
            order=sorted(range(n),key=f.__getitem__)
            assert all(set(order[:t])==set(range(t)) for t in (k,q,2*q,3*q))
            assert len(set(order[:k])&set(old))==1
        # Compute both squared errors directly by substitution in each row.
        inc=[[ (t-15*R)**2-(t-16*R)**2 for t in col] for col in x]
        ca,cb=[sum(u[j] for j in old) for u in inc]
        passed=total=0
        for group in combinations(range(k,n),m):
            total+=1
            if sum(inc[0][t] for t in group)>ca or sum(inc[1][t] for t in group)>cb:
                continue
            assert max(group)<q
            passed+=1
            for f,b in product(x,(10,13)):
                def loss(v,upper):
                    return sum(score(t-(15 if j in v else 16)*R,b*R)[upper]
                               for j,t in enumerate(f))
                assert loss(group,1)<loss(old,0)
        expected=sum(sum(v)==T for v in product(*[(0,z) for z in a]))
        assert passed==expected
        score.cache_clear()
        return dict(instances=1, outside_service_sets=total, subset_solutions=passed,
                    impossible=int(not passed),strict_exponential=4*passed)
    out=Counter()
    for a in [(1,1),(2,3),(2,6),(7,3),(1,1,2),(1,2,5)]:
        for T in range(sum(a)+1):
            out.update(test(a,T,(T%3 if len(a)==2 else 0)))
    assert out['subset_solutions'] and out['impossible']
    return dict(out)


def instance(a,T):
    m,A=len(a),sum(a)
    p=2*m+3
    n,k=20*p,4*p
    R=100000*(A+1)
    H=lcm(R,100*k,100*(15*p+1),2*m+4)
    eta=H//(2*m+4)
    def common(t):
        return (t,t)
    # Row order starts with the first model sorted.
    x=[common(1710*H//100-(k-1-j)*(H//(100*k))) for j in range(k)]
    D=-2*(A-T)*(H//R)
    x.append((1711*H//100+D,1711*H//100-D))
    for i,z in enumerate(a):
        u=1750*H//100+(i+1+2*sum(a[:i]))*(H//R)
        v=u+2*z*(H//R)
        x.extend([(u,v),(v,u)])
    x.extend([common(1880*H//100),common(1881*H//100)])
    x.extend(common(1890*H//100+(i+1)*(H//(100*(15*p+1)))) for i in range(15*p))
    x=list(zip(*x))
    y=[15*H+j*eta for j in range(2*m+5)]
    proposed=[y[1]]*k+[y[0]]+y[2:-1]+[y[-1]]*(15*p)
    observed=proposed.copy()
    observed[k-1],observed[k]=observed[k],observed[k-1]
    q=5*p
    observed[q-1],observed[q-2]=observed[q-2],observed[q-1]
    assert len(proposed)==n and len(x[0])==len(x[1])==n
    orders=[sorted(range(n),key=f.__getitem__) for f in x]
    assert orders[0]==list(range(n))
    for f in x:
        assert 17*H<min(f)<max(f)<19*H and len(set(f))==n
    moved=[abs(i-j) for i,j in enumerate(orders[1])]
    assert max(moved)==1 and sum(moved)==2*m
    for cut in [k,q,2*q,3*q]:
        assert set(orders[0][:cut])==set(orders[1][:cut])
    assert observed[k-1]==15*H and observed.count(15*H)==1

    def square(f,v):
        return sum((b-c)**2 for b,c in zip(f,v))
    def exponential(f,v,b,upper):
        return sum(score(i-j,H*b)[upper] for i,j in zip(f,v))

    Q=[square(f,observed) for f in x]
    E=[[exponential(f,observed,b,0) for b in (10,13)] for f in x]
    expected=sum(1 for t in product(*[(0,z) for z in a]) if sum(t)==T)
    matches=0
    canonical=set()
    for mask in range(2**m):
        z=proposed.copy()
        for i in range(m):
            if mask>>i & 1:
                u=k+1+2*i
                z[u],z[u+1]=z[u+1],z[u]
        canonical.add(tuple(z[k:q]))
        assert Counter(z[:q])==Counter(observed[:q]) and z[q:]==observed[q:]
        assert not any(t<=15*H for t in z[:k])
        T_seen=sum(ai for j,ai in enumerate(a) if not (mask>>j & 1))
        loss=[square(f,z) for f in x]
        assert sum(loss)==sum(Q)
        assert (loss==Q)==(T_seen==T)
        matches+=int(all(t<=r for t,r in zip(loss,Q)))
        for j,f in enumerate(x):
            for i,b in enumerate((10,13)):
                assert exponential(f,z,b,1)<E[j][i]
    assert expected==matches
    total=0
    if m==2:
        # After fixing the service side to its canonical labels, allow every
        # arrangement of the first quartile's unselected portion, including
        # all positions for the urgent value and both compensating labels.
        center=[u+v for u,v in zip(x[0][k:q],x[1][k:q])]
        objective=lambda group:sum(u*v for u,v in zip(center,group))
        optimum=objective(proposed[k:q])
        for group in permutations(proposed[k:q]):
            t=objective(group)
            assert t<=optimum and (t==optimum)==(group in canonical)
            total+=1
    score.cache_clear()
    return dict(instances=1, orientations=len(canonical), complete_outside=total,
                subset_solutions=matches, impossible=int(matches==0),
                strict_exponential=4*len(canonical))


def adjacent():
    counts=Counter()
    # Cover repeated and irregular weights, infeasible targets and endpoints.
    for a in [(1,1),(1,4),(2,3),(2,4),(1,2,3),(2,2,4),(4,1,3,7),
              (1,2,4,8,16),(3,5,7,6,2,1)]:
        for T in range(sum(a)+1):
            counts.update(instance(a,T))
    assert counts['subset_solutions'] and counts['impossible']
    return dict(counts)

def panels():
    rng=Random(590742)
    for n, trials in [(5,7),(6,8),(7,6),(8,6),(9,4)]:
        for j in range(trials):
            k=(2*j+1)%(n-1)+1
            # Positive width, a zero-width control, and arbitrary local moves.
            ranks=[list(range(n))]
            for model in range(1,2+j%3):
                t=list(range(n))
                if j:
                    for i in range((model-1)%2,n-1,2):
                        if rng.randrange(4):
                            t[i],t[i+1]=t[i+1],t[i]
                    if j%3==0:
                        b=rng.randrange(1,n-1)
                        t[b-1],t[b],t[b+1]=t[b+1],t[b-1],t[b]
                ranks.append(t)
            # Ensure exactly these strict orders. Test convex losses on integer errors.
            xs=[[4*z+rng.randrange(4)+3 for z in row] for row in ranks]
            q=2 if j%2 else 4
            bins=[[(q*t)//n for t in row] for row in ranks]
            lives=[13,18]+[rng.randrange(12,19) for _ in range(n-2)]
            rng.shuffle(lives)
            yield ranks,xs,k,q,bins,tuple(lives)


def reductions(ranks,xs,k,q,bins,truth,level):
    n=len(truth)
    width=max(abs(i-t) for row in ranks for i,t in enumerate(row))
    d=set()
    for i,j in combinations(range(n),2):
        if any(R[i]>R[j] for R in ranks):
            d.update([i,j])
    if not level:
        bins=[[0]*n for r in ranks]
        q=1
    common=all(b==bins[0] for b in bins)
    cuts=[k]+[(n*j+q-1)//q for j in range(1,q)]
    # Zero-based row i corresponds to position i+1.
    J={i for c in cuts for i in range(n) if c-width<=i<c+width}
    ordinary=[i for i in range(n) if i not in J]
    assert all(len({b[i] for b in bins})==1 for i in ordinary)
    assert all(len({r[i]<k for r in ranks})==1 for i in ordinary)
    def parts(rows):
        return [[i for i in rows if (i<k)==act and bins[0][i]==j]
                for j in range(q) for act in (False,True)]
    def classes(y):
        if level==2:
            return [[i for i in ordinary if bins[0][i]==j and (y[i]<=15)==flag]
                    for j in range(q) for flag in (False,True)]
        return [[i for i in range(n) if (y[i]<=15)==flag] for flag in (False,True)]
    def quotas(y):
        if not level:
            return None
        if level==1:
            return tuple(sum(y[i]<=15 and b[i]==j for i in range(n))
                         for b in bins for j in range(q))
        return tuple(Counter((v,t) for v,t in zip(b,y)) for b in bins)
    def service(y):
        return tuple(sum(t>=k and z<=15 for t,z in zip(row,y)) for row in ranks)
    def sort_reversible(y,group,binary,exact):
        # Repeatedly remove a certified inversion. Original distances are sufficient.
        pairs=[(i,h) for p,i in enumerate(group) for h in group[p+1:]]
        if exact:
            pairs=[(i,h) for i,h in pairs if all(r[i]<r[h] for r in ranks)]
        else:
            pairs=[(i,h) for i,h in pairs if h-i>2*width]
        while True:
            for i,h in pairs:
                inversion = (y[i]>15>=y[h]) if binary else (y[i]>y[h])
                if inversion:
                    y[i],y[h]=y[h],y[i]
                    break
            else:
                return
    def window(v):
        t=sum(v)
        return all(v[:max(0,t-2*width)]) and not any(v[t+2*width:])
    def windows_ok(y):
        for block in parts(ordinary):
            if not window([y[i]<=15 for i in block]):
                return False
        for C in classes(y):
            for u in sorted({y[i] for i in C})[:-1]:
                if not window([y[i]<=u for i in C]):
                    return False
        return True
    def canon(y):
        z=list(y)
        for block in parts(ordinary):
            sort_reversible(z,block,True,False)
        for group in classes(z):
            sort_reversible(z,group,False,False)
        return tuple(z)
    def rank_canon(y):
        # Separate audit of the disagreement-row argument in Theorem 7.
        z=list(y)
        for block in parts([i for i in range(n) if i not in d]):
            values=sorted(z[i] for i in block)
            for i,v in zip(block,values):
                z[i]=v
        for cell,flag in product(range(q if level==2 else 1),(False,True)):
            C=[i for i in range(n) if (level!=2 or bins[0][i]==cell) and (z[i]<=15)==flag]
            sort_reversible(z,C,False,True)
            assert all(i in d or z[i]==v for i,v in zip(C,sorted(z[i] for i in C)))
        return tuple(z)
    def compare(y,z):
        assert service(y)==service(z) and quotas(y)==quotas(z)
        total=0
        for x in xs:
            # Convex order by sorted partial sums, including all asymmetric convex losses.
            old=sorted((a-b for a,b in zip(x,y)),reverse=True)
            new=sorted((a-b for a,b in zip(x,z)),reverse=True)
            a=b=0
            for i,j in zip(old,new):
                a+=i
                b+=j
                assert b<=a
                total+=1
            assert b==a
        return total
    initial=quotas(truth)
    variants={y for y in set(permutations(truth)) if quotas(y)==initial}
    candidates={y for y in variants if windows_ok(y)}
    assert {service(y) for y in variants}=={service(y) for y in candidates}
    assert candidates and len(candidates)<=(n+1)*(1<<((6*len(set(truth))+2)*q*width))
    totals=Counter(scenarios=1,admissible=len(variants),window_candidates=len(candidates),
                   different_bins=int(not common),different_selections=int(any(
                       (r[i]<k)!=(i<k) for r in ranks for i in range(n))))
    for y in variants:
        z=canon(y)
        assert z in candidates
        if y!=z:
            totals['exchanges']+=1
        totals["prefix_tests"]+=compare(y,z)
        if common:
            z=rank_canon(y)
            totals["ordinary_checks"]+=1
            if y!=z:
                totals["ordinary_changed"]+=1
            totals["ordinary_prefix_tests"]+=compare(y,z)
    return totals


def run():
    out=dict(binary=binary(),adjacent=adjacent())
    for level in range(3):
        counts=Counter()
        for p in panels():
            counts.update(reductions(*p,level))
        assert counts['admissible']>counts['window_candidates']
        if level:
            assert counts['different_bins']>0
        out[("no_bins","urgency","full_histograms")[level]]=dict(counts)
    return out


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    print(json.dumps(run(),indent=2))
