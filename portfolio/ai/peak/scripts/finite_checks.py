"""All-tick checks of both finite constructions and their integer bounds."""
from collections import Counter
from fractions import Fraction
from math import isqrt
from random import Random

from .finite import clipped, longest, one_drop_example, reserve_choice, survivor_growth
from .model import Job, peak, repair, robust_optimum


def controls():
    # A strict largest-prompt choice can lose a robust job in the next stage.
    jobs = [Job(i,*z) for i,z in enumerate(
            [(16,1,18), (15,2,18), (15,1,2), (15,1,2)])]
    c = 5
    tail = repair(jobs,16,c,2)
    assert peak(jobs,16,2,"nominal") == c < peak(jobs,16,2,"tail")
    assert len(tail) == 3 and jobs[0] not in tail
    assert peak(tail,16,2) == 6 and len(robust_optimum(tail,16,c,2)) == 2
    assert peak([jobs[i] for i in [0,2,3]],16,2) == 4
    assert len(robust_optimum(jobs,16,c,2)) == 3
    try:
        clipped(jobs,16,c,2,2)
    except ValueError:
        pass
    else:
        raise AssertionError("Joint-cap check missing")
    # The direct repair works from nominal feasibility alone with no budget.
    tight = [Job(i,15,1,2) for i in range(2)]
    assert peak(tight,16,2,"tail")==4
    assert peak(longest(tight,16,2,2),16,2)==2
    for B in (1,2,16):
        for delta in (1,2,3*B,5*B+1):
            a = (delta+B-1)//B-1
            if a*B<2:
                continue
            pair = [Job(i,B*a-1,1,1+delta) for i in range(2)]
            assert peak(pair, B, 1, "nominal")==2*a
            assert all(peak([j],B,1)>2*a for j in pair)
    # Survivor growth can be one while returning jobs grow.
    pair = [Job(0,2,2,2), Job(1,15,1,2)]
    assert survivor_growth(pair,16) == 1
    assert peak(pair,16,1,"nominal") == peak(pair,16,1,"tail") == 2
    assert peak(pair,16,1) == 3
    assert len(robust_optimum(pair,16,2,1)) == 1
    for G in range(1,17):
        long = [Job(i,2,2,2) for i in range(G)]
        short = [Job(G+i,15,1,2) for i in range(G)]
        cohort = long+short
        assert survivor_growth(cohort,16) == 1
        assert peak(cohort,16,G,"tail") == peak(cohort,16,G,"nominal") == 2*G
        assert peak(cohort,16,G) == 3*G
        # Identical copies within each type make count enumeration exact.
        best = max(x+y for x in range(G+1) for y in range(G+1)
                   if peak(long[:x]+short[:y],16,G)<=2*G)
        assert 2*G-best == (G+1)//2
    # The large floor example is checked without allocating a million jobs.
    assert 99+10**6//(1+99*100) == 199
    assert isqrt(2*10**6//101)-2 == 138
    # Omitting the +1 in the clipped initial excess would leave all excesses
    # zero. Removing the tie-broken latest job alone would then be unsafe.
    boundary = [Job(0,1,2,2), Job(1,15,2,2), Job(2,15,1,2)]
    out, rejected = clipped(boundary,16,3,1,1)
    assert rejected == [(boundary[2],2)] and out == [boundary[1]]
    assert peak(boundary[1:],16,1) == 4
    # Reject any implementation that scans all integer times.
    big = 10**30
    huge = [Job(0,15,1,big), Job(1,3,big,big)]
    capacity = peak(huge,16,1,"nominal")
    z,_ = clipped(huge,16,capacity,1,1)
    assert peak(z,16,1) <= capacity


def audit(jobs, B, G, stats):
    # This reference uses every tick and original tuples. It does not use
    # the optimizer's endpoint list or maintain top-Gamma heaps.
    p,d,u = zip(*[(j.p,j.d,j.u) for j in jobs])
    m = len(jobs)
    T = range(1,max(u)+1)
    g = {t:[(q+t+B-1)//B for q in p] for t in T}
    c = g[1]
    a = min(c)
    idx = list(range(m))
    order = sorted(idx,key=lambda i:-d[i])
    def total(values):
        return sum(sorted(values,reverse=True)[:G])
    def nominal(t,A):
        return sum(g[t][i] for i in A if t<=d[i])
    N = max(nominal(t,idx) for t in T)
    C = max(N,max(total([g[t][i] for i in idx if t<=u[i]]) for t in T))
    def robust(A):
        return max(nominal(t,A)+total([g[t][i] for i in A if d[i]<t<=u[i]]) for t in T)
    if robust(idx)>C:
        stats["initial conflicts"] += 1
    delta = max(u[i]-d[i] for i in idx)
    r = (delta+B-1)//B
    ratio = max([Fraction(1)]+[Fraction(g[t][i],g[d[j]][i])
                for j in idx for i in idx for t in range(d[j]+1,min(d[i],u[j])+1)])
    assert ratio == survivor_growth(jobs,B)
    eta = 1-1/ratio
    direct = [j.i for j in longest(jobs,B,N,G)]
    k = m-len(direct)
    assert direct == order[k:]
    assert max(sum(g[t][i] for i in direct if t<=u[i]) for t in T)<=N
    assert k <= (m*r+a+r-1)//(a+r)
    assert sum(c[i] for i in order[:k]) >= (m-k)*r
    if k:
        assert sum(c[i] for i in order[:k-1]) < (m-k+1)*r
    pick = reserve_choice(jobs,B,G)
    assert pick>=G and pick%G==0
    if r:
        assert (pick-G)**2*a < m*r*G <= pick**2*a
    for K in range(G,m+1):
        w = K*a//G
        kept, allowed = set(idx), set()
        def score(t):
            return nominal(t,kept)+total([max(0,c[i]-w+1) for i in allowed if d[i]<t<=u[i]])
        actual, rejected = clipped(jobs,B,C,G,K)
        h = 0
        for j in order:
            allowed.add(j)
            violation = next((t for t in range(d[j]+1,u[j]+1) if score(t)>C),None)
            if violation is None:
                continue
            candidate, t = rejected[h]
            assert candidate.i == j and d[j]<t<=u[j] and score(t)>C
            assert c[j]>=w
            h += 1
            assert h*w <= min(eta*C,(m-h)*r)
            allowed.remove(j)
            kept.remove(j)
        assert all(score(t)<=C for t in T)
        assert h == len(rejected) <= min((m*r)//(w+r),eta*C//w)
        expected = [i for i in order if i in kept][K:]
        assert [j.i for j in actual] == expected and robust(expected)<=C
        stats["tests"] += 1
        stats["positive"] += int(h>0)
        stats["several"] += int(h>=2)


def threshold():
    # Every tick of each extremal cap assignment. Each uncertain job may
    # be kept nominal or extended to cap. Intermediate lengths only decrease
    # the active set. There are at most two uncertain jobs in these examples.
    counts = Counter()
    for B in (1,2,3,16):
        for floor in (1,2,15,16,31,250):
            for delta in sorted({1,2,B,B+1,2*B-1,2*B+1}):
                for m in range(1,11):
                    for G in range(1,m+1):
                        jobs,C,wanted = one_drop_example(m,B,G,floor,delta)
                        assert all(j.p>=floor and j.u-j.d<=delta for j in jobs)
                        first = (floor+B)//B
                        r = (delta+B-1)//B
                        assert (wanted<=1) == (G>=m-1 or first>=(m-1)*r)
                        assert (wanted==0) == (G>=m)
                        varying = [j for j in jobs if j.u>j.d]
                        assert len(varying)<=2
                        cases = [set()]
                        cases.extend({j} for j in varying)
                        if G>=2 and len(varying)==2:
                            cases.append(set(varying))
                        failed = set()
                        empty_fails = False
                        for t in range(1,max(j.u for j in jobs)+1):
                            charge = {j:(j.p+t+B-1)//B for j in jobs if j.u>=t}
                            assert sum(sorted(charge.values())[-G:])<=C
                            for ext in cases:
                                live = {j:x for j,x in charge.items() if j.d>=t or j in ext}
                                z = sum(live.values())
                                assert ext or z<=C
                                assert z-sum(live.get(j,0) for j in jobs[:wanted])<=C
                                if z>C:
                                    empty_fails = True
                                    failed.update(j for j in jobs if z-live.get(j,0)>C)
                        assert empty_fails == (wanted>0)
                        assert (len(failed)==m) == (wanted==2)
                        counts[wanted] += 1
    return (f"One-deletion threshold examples checked at every tick {sum(counts.values())}, "
            f"with losses 0/1/2 in {counts[0]}/{counts[1]}/{counts[2]} cases.\n")


def run():
    controls()
    rng = Random(11458)
    stats = Counter()
    for _ in range(1200):
        m = rng.randint(5,22)
        G = rng.randint(1,4)
        B = rng.choice([1,2,4,7,16,32])
        jobs = []
        for i in range(m):
            p = rng.choice([1,2,B,max(1,B-1),3*B+1,5*B-1,rng.randint(1,100)])
            d = rng.randint(1,11)
            u = d+rng.choice([0,1,1,2,3,6,12])
            jobs.append(Job(i,p,d,u))
        audit(jobs,B,G,stats)
    for a in [1,2,3,10,20]:
        for m in [32,64,128,256]:
            for G in [1,2,4]:
                # Generate charges independently, including m < 16 Gamma.
                # The ceiling proof is not needed. Capacity comes from the rows.
                h = max(0,isqrt(2*G*m//(a+1))-2*G)
                profile = [(16*a-1,2,2)] * (m-h)
                for i in range(1,h+1):
                    extra = ((h-i)*(a+1)+G-1)//G
                    profile.append((16*(a+extra)-1,1,2))
                jobs = [Job(i,*row) for i,row in enumerate(profile)]
                audit(jobs,16,G,stats)
    return (threshold()+"Finite controls passed for strict greedy gap, failed joint caps, "
            "survivor-only growth, rounding carry and long horizons.\n"
            "Every tick checked in 1,200 heterogeneous profiles and 60 aligned stress profiles.\n"
            f"Initial conflicts {stats['initial conflicts']}, longest repairs 1260, "
            f"clipped constructions {stats['tests']}, with rejections {stats['positive']}, "
            f"multiple rejections {stats['several']}.\n")
