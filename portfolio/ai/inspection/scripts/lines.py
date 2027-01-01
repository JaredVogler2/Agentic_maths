"""Verify the parallel-lines bounds and the shared-control example."""
from fractions import Fraction as F
from math import comb
from .small import optima, indices, probabilities, per_order


def partitions(n, lo=1):
    if not n:
        yield ()
    for k in range(lo,n+1):
        for rest in partitions(n-k,k):
            yield (k,)+rest


def paths_of(lengths):
    paths = []
    for length in lengths:
        start = sum(row.bit_count() for row in paths)
        paths.append(((1<<length)-1)<<start)
    return paths


def ranked_lines(paths,probs,cost):
    def line_index(line):
        chance, expected = F(1), F(0)
        for j in line:
            expected += cost[j]*chance
            chance *= F(probs[j],4)
        return expected/chance
    lines = [sorted(indices(z),key=lambda j:F(cost[j],4-probs[j])) for z in paths]
    return sorted(lines,key=line_index)


def adaptive(lines,state,cost,k):
    amount,full_short = 0,0
    for line in lines:
        if len(line) < k:
            full_short += sum(cost[j] for j in line)
        for i in line:
            amount += cost[i]
            if not (state & (1<<i)):
                break
        else:
            break
    return amount,full_short


def deadline_order(lines,cost,k):
    short = 0
    jobs = []
    for line in lines:
        length = 0
        for i in line:
            if len(line)>=k:
                length += cost[i]
                jobs.append((length,i))
            else:
                short += cost[i]
                jobs.append((F(short,2**k),i))
    return [i for _,i in sorted(jobs)]


def line_check(lengths,unit):
    paths = paths_of(lengths)
    n = sum(lengths)
    if unit:
        cost = [1]*n
        probs = [1+i%3 for i in range(n)]
    else:
        cost = [2**((5*i+1)%7) for i in range(n)]
        probs = [2]*n
    a,f = optima(paths,probs,cost)
    lines = ranked_lines(paths,probs,cost)
    k = max(2,(n.bit_length()-1)//2)
    long_count = sum(len(z)>=k for z in lines)
    order = deadline_order(lines,cost,k)
    if unit:
        keys = [(i+j,x) for i,z in enumerate(lines) for j,x in enumerate(z)]
        order = [x for _,x in sorted(keys)]
    A,S,H = 0,0,0
    for state,w in enumerate(probabilities(probs)[2]):
        t,s = adaptive(lines,state,cost,k)
        h = per_order(order,paths,cost,state)
        if unit:
            assert h <= min(n,t*(t+1)//2)
        else:
            assert h <= (long_count+2**k)*max(t,F(s,2**k))
        A += t*w
        S += s*w
        H += h*w
    assert F(A,4**n) == a and F(H,4**n) >= f
    if not unit:
        assert S <= (2**(k-1))*A
        assert 2*H <= 3*(long_count+2**k)*A
    return 2**n


def shared_controls():
    # Count the assignments for which a particular payload bit is required.
    total = 0
    for k in range(1,9):
        M = comb(2*k,k)
        counts = {}
        for state in range(1<<(2*k)):
            total += 1
            if state.bit_count() == k:
                key = tuple(indices(state))
                counts[key] = counts.get(key,0)+1
        assert len(counts) == M and set(counts.values()) == {1}
        q = F(M,4**k)
        lower = q*(M+1)/2
        adaptive_upper = q+F(2*k,(M+2*k)**2)
        assert lower/adaptive_upper >= F(M,4)
    return total


def audit():
    configs = assignments = 0
    for n in range(1,9):
        for lengths in partitions(n):
            for unit in (False,True):
                assignments += line_check(lengths,unit)
                configs += 1
    return {"models":configs,"assignments":assignments,"selector_states":shared_controls()}
