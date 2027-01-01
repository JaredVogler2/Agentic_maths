"""Independent linked-panel certificate check. Python standard library only.

Run with the directory containing linked.json and distributions.json.
No native source records, optimizer, third-party packages or project imports.
"""
from collections import Counter
from functools import lru_cache
from math import isqrt
from pathlib import Path
import json
import sys


NAMES = ("cnn_lstm_dualattn", "functional_mlp", "lgbm", "lstm", "transformer")
R = 10**24
D = 20_000                        # half-ticks per cycle
UNIT = R//(D*D)
ERR = 1                           # half-tick uncertainty
SLACK = 200                       # 200 half-ticks = .01 cycles or mean loss


def up(x,y):
    return -(-x//y)


@lru_cache(None)
def exp1(a,early,upper):
    """Bound R*(exp(a/(D*scale))-1). Reduce by 64, then square six times."""
    if a == 0:
        return 0
    b = D*(13 if early else 10)*64
    assert 0 < a <= b//2
    # Tail factor through degree 24 is between 1 and 2.
    z = R*(1+int(upper))
    if upper:
        for j in range(24,0,-1):
            z = R+up(a*z,b*j)
        for _ in range(6):
            z = up(z*z,R)
    else:
        for j in range(24,0,-1):
            z = R+(a*z)//(b*j)
        for _ in range(6):
            z = (z*z)//R
    return z-R


def edge(x,y,upper):
    e = x-D*y
    a = abs(e)
    if upper:
        t = a+ERR
    else:
        t = max(0,a-ERR)
    # When e=0, the more costly of the endpoints is positive.
    return UNIT*t*t,exp1(t,e<0,upper)


def bounds(b,n,slack):
    """Minkowski for RMSE, multiplicative bound on one plus mean A."""
    # q/n is mean squared error in half-tick units.
    q = 4*b["squared"]
    assert q>n and slack>=0
    root = isqrt(n*q)+1
    s = slack+1
    lower_q = UNIT*(q-2*root+n)
    upper_q = UNIT*(q+2*s*root+n*s*s)
    factor = R+exp1(1,False,True)
    a,c = (x*(R//10**22) for x in b["common"])
    lower_a = ((a+n*R)*R)//factor-n*R
    upper_a = up((c+n*R)*factor,R)-n*R+n*slack*(R//D)
    return (lower_q,lower_a),(upper_q,upper_a)


def setup(src,cert,slack):
    counts = dict(src['truth_counts'])
    n = sum(counts.values())
    rows = [[] for _ in range(n)]
    cells = [[] for _ in range(n)]
    miss = [0]*n
    bins,lower,caps = [],[],[]
    gaps = []
    assert cert['ranks'][0]==list(range(n)) and len(cert['ranks'])==5
    for k,name in enumerate(NAMES):
        run = src["runs"][name]
        x = [2*t for t in run["forecast_ticks"]]
        assert len(x)==n and all(u<v for u,v in zip(x,x[1:]))
        cuts = [up(n,5)]+[up(n*j,4) for j in range(1,4)]
        gaps.extend(x[j]-x[j-1] for j in cuts)
        assert sorted(cert['ranks'][k])==list(range(n))
        for i,t in enumerate(cert['ranks'][k]):
            rows[i].append(x[t])
            cells[i].append(4*k+sum(t>=cut for cut in cuts[1:]))
            miss[i]+=int(t>=cuts[0])
        bins.extend(dict(bin) for bin in run["quartile_truth_counts"])
        lo,hi = bounds(run["score_budget"],n,slack)
        lower.append(lo)
        caps.append(hi)
    assert min(gaps)>2*ERR
    assert all(len(z)==5 for z in rows)
    return counts,rows,cells,miss,bins,lower,caps,min(gaps)


def primal(cert,counts,rows,cells,miss,bins,lower):
    choices = [set() for _ in range(3)]
    margins = [[],[]]
    tests = 0
    for ell,d in enumerate(cert["assignments"]):
        for k,z in d.items():
            assert Counter(z)==counts
            score = sum(w for y,w in zip(z,miss) if y<=15)
            assert score==int(k)
            bins_now = [Counter() for _ in bins]
            for y,cell in zip(z,cells):
                for ix in cell:
                    bins_now[ix][y]+=1
            if ell>0:
                for a,b in zip(bins_now,bins):
                    assert sum(c for y,c in a.items() if y<=15)==sum(c for y,c in b.items() if y<=15)
                    if ell==2:
                        assert a==b
            for f,lo in zip(zip(*rows),lower):
                scores = [edge(x,y,True) for x,y in zip(f,z)]
                for j,c in enumerate(zip(*scores)):
                    gap = lo[j]-sum(c)
                    assert gap>0
                    margins[j].append(gap)
                    tests+=1
            for t in range(ell+1):
                choices[t].add(score)
    return choices,dict(passed=tests,min_total_gaps_scaled=[min(v) for v in margins])


def histogram_limits(cert,counts,cells,miss,bins):
    # Ignore supplied prices if they can be optimized out explicitly.
    n = len(miss)
    r = sum(c for y,c in counts.items() if y<=15)
    m = len(counts)
    lower = sum(sorted(miss)[:r])
    def optimized(ell,sgn):
        prices = cert['prices'][ell][int(sgn>0)]
        assert all(type(v) is int for v in prices.values())
        get = lambda j: prices.get(str(j),0)
        if ell==1:
            constant = sum(get(n+m+j)*v for j,h in enumerate(bins)
                           for y,v in h.items() if y<=15)
            candidates = [sgn*w-sum(get(n+m+j) for j in c)
                          for w,c in zip(miss,cells)]
            return constant+sum(sorted(candidates,reverse=True)[:r])
        constant = sum(get(i) for i in range(n))
        # The best label price for each y is the maximum residual over its rows.
        for p,y in enumerate(sorted(counts)):
            rent = [get(n+m+j*m+p) for j in range(20)]
            constant += sum(v*h.get(y,0) for v,h in zip(rent,bins))
            val = max(sgn*miss[i]*int(y<=15)-get(i)-sum(rent[j] for j in cell)
                      for i,cell in enumerate(cells))
            constant += counts[y]*val
        return constant
    return [lower,None],[-optimized(1,-1),optimized(1,1)],[-optimized(2,-1),optimized(2,1)]

def inequalities(cert,counts,rows,caps):
    """Project every supplied score price onto an inequality on urgent subsets."""
    values = sorted(counts)
    split = sum(y<=15 for y in values)
    ceilings = tuple(t for block in zip(*caps) for t in block)
    assert 0<split<len(values)
    planes = []
    for weights,rent in [cert['bound']]+cert['refine']:
        assert len(weights)==10 and all(type(w) is int and w>=0 for w in weights)
        assert len(rent)==len(values) and all(type(w) is int for w in rent)
        active = [(j,w) for j,w in enumerate(weights) if w]
        budget = sum(w*ceilings[j] for j,w in active)
        budget += sum(p*counts[y]*R for p,y in zip(rent,values))
        planes.append([active,[p*R for p in rent],budget,[]])
    for row in rows:
        table=[]
        for y in values:
            costs = [edge(x,y,False) for x in row]
            table.append(tuple(t for block in zip(*costs) for t in block))
        for plane in planes:
            active,rent,budget,values_i = plane
            choices = [k+sum(c[j]*w for j,w in active) for c,k in zip(table,rent)]
            base = min(choices[split:])
            plane[2] -= base
            values_i.append(min(choices[:split])-base)
    exp1.cache_clear()
    return [(p[2],p[3]) for p in planes]


def by_groups(miss, r, target, cuts, rows, counts, caps):
    # Classify urgent subsets by how many services omit each chosen row.
    # No aggregate objective multiplier and no state by row, count or score.
    cap,cost = cuts[0]
    groups = [sorted((i for i,m in enumerate(miss) if m==j),key=cost.__getitem__)
              for j in range(6)]
    prefix = []
    for group in groups:
        p = [0]
        for i in group:
            p.append(p[-1]+cost[i])
        prefix.append(p)
    profiles = 0
    viable = 0
    survivors = Counter()
    killed = Counter()
    minimum_margin = None
    sorted_exclusions = Counter()
    positive_gaps = []
    urgent = [y for y in sorted(counts) for _ in range(counts[y]) if y<=15]
    other = [y for y in sorted(counts) for _ in range(counts[y]) if y>15]
    def single_list_test():
        # The interval minimum of either loss is convex as a function of the
        # centered error. At fixed urgency, sort within each of the two classes.
        comp = set(range(len(rows)))-set(selected)
        for j,col in enumerate(zip(*rows)):
            x = sorted(col[i] for i in selected)+sorted(col[i] for i in comp)
            table = [edge(z,y,False) for z,y in zip(x,urgent+other)]
            for k,vals in enumerate(zip(*table)):
                excess = sum(vals)-caps[j][k]
                if excess>0:
                    sorted_exclusions[NAMES[j]+("_square" if k==0 else "_A")]+=1
                    positive_gaps.append(excess)
                    return True
        return False
    selected = []
    profile = []
    def choices(block,start,need,extra,total):
        # Enumerate sorted selections with deviation from group minima <= extra.
        nonlocal minimum_margin
        if block==6:
            assert len(selected)==r and sum(miss[i] for i in selected)==total
            assert sum(cost[i] for i in selected)<=cap
            survivors[total]+=1
            margins = [sum(delta[i] for i in selected)-rhs for rhs,delta in cuts[1:]]
            if not margins or max(margins)<=0:
                assert single_list_test(), (total,selected,margins)
                return
            best = max(margins)
            killed[margins.index(best)]+=1
            minimum_margin = best if minimum_margin is None else min(best,minimum_margin)
            return
        if not need:
            choices(block+1,0,profile[block+1] if block<5 else 0,extra,total)
            return
        group = groups[block]
        p = prefix[block]
        anchor = p[start+need]-p[start]
        for first in range(start,len(group)-need+1):
            penalty = p[first+need]-p[first]-anchor
            assert penalty>=0
            if penalty>extra:
                break
            selected.append(group[first])
            choices(block,first+1,need-1,extra-penalty,total)
            selected.pop()
    def profiles_from(g,left,total,cheap):
        nonlocal profiles,viable
        if g==6:
            if left==0 and total>target:
                profiles+=1
                if cheap<=cap:
                    viable+=1
                    choices(0,0,profile[0],cap-cheap,total)
            return
        # Taking k in this group leaves at most 5*(left-k) further misses.
        rest = sum(len(a) for a in groups[g+1:])
        for k in range(max(0,left-rest),min(left,len(groups[g]))+1):
            if total+g*k+5*(left-k)<=target:
                break
            profile.append(k)
            profiles_from(g+1,left-k,total+g*k,cheap+prefix[g][k])
            profile.pop()
    profiles_from(0,r,0,0)
    assert sum(survivors.values())==sum(killed.values())+sum(sorted_exclusions.values())
    return dict(group_sizes=list(map(len,groups)),possible_profiles=profiles,viable_profiles=viable,
                surviving_subsets={str(k):v for k,v in sorted(survivors.items())},
                extra_rejections=sum(killed.values()),weakest_margin=minimum_margin,
                sorted_exclusions=dict(sorted_exclusions),sorted_min_gap=min(positive_gaps,default=None))


def run(root,slack=SLACK):
    data = json.loads((root/"distributions.json").read_text())
    panel = json.loads((root/"linked.json").read_text())
    assert set(data)==set(panel)=={f"FD00{k}" for k in range(1,5)}
    coverage = [1,1,1]
    report = {}
    for cohort in sorted(data):
        c = panel[cohort]
        counts,rows,cells,miss,bins,lower,caps,gap = setup(data[cohort],c,slack)
        r = sum(q for y,q in counts.items() if y<=15)
        witnesses,audit = primal(c,counts,rows,cells,miss,bins,lower)
        limits = histogram_limits(c,counts,cells,miss,bins)
        cuts = inequalities(c,counts,rows,caps)
        peak = max(witnesses[0])
        info = by_groups(miss,r,peak,cuts,rows,counts,caps)
        limits[0][1] = peak
        assert all([min(q),max(q)]==v for q,v in zip(witnesses,limits))
        # Boolean product of count polynomials via bit shifts.
        for ell,subset in enumerate(witnesses):
            v=0
            for j in subset:
                v |= coverage[ell]<<j
            coverage[ell]=v
        report[cohort] = dict(n=len(rows),r=r,smallest_boundary_gap=gap,
                              witnesses=audit,extrema=list(limits),groups=info)
    totals = []
    for bits in coverage:
        a,b = (bits&-bits).bit_length()-1,bits.bit_length()-1
        assert bits==((1<<(b+1))-(1<<a))
        totals.append([a,b])
    assert totals==[[11,401],[27,101],[27,99]]
    return dict(allowed_increase_half_ticks=slack,totals=totals,cohorts=report)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    root = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/"evidence"
    print(json.dumps(run(root),indent=2))
