"""Realize every eligible sequence with one resource and the fewest task labels.

Each task has one slot per arm. Missing successes are filled by failures.
Positive matching increments are prescribed in nondecreasing order.
"""
from fractions import Fraction as F
from itertools import combinations, permutations
from spectrum import costs, links


def min_tasks(n, m, m1, increments, dimension):
    """Sharp task count with one trial on each side for each task."""
    k = len(increments)
    extra = (n == m == m1 and sum(increments) == k and k > 0
             and (dimension == 1 or k == 1))
    return max(n,m)+int(extra)


def construct(n, m, m1, increments):
    ds = list(increments)
    assert 0 <= m1 <= min(n,m) and sorted(ds) == ds
    assert all(type(d) is int and d >= 1 for d in ds)
    assert sum(ds) <= m1
    k = len(ds)
    m0 = m1-k
    single = ds.count(1)
    special = int(k > 0 and n == m == m1 and single == k)
    # Store triples (level, side, task), with B coded 0 to win ties in the final sort.
    records = []
    task = 0
    for _ in range(m1-sum(ds)):
        records.extend([(F(0),1,task), (F(0),0,task)])
        task += 1
    # Internal equal-task pairs of each d>=2 block have positive slack 1/(d-1).
    for d in ds[single:]:
        for i in range(1,d):
            records.extend([(F(i,d-1),1,task), (F(i-1,d-1),0,task)])
            task += 1
    assert task == m0
    # Give equal labels to as many residual A and B records as possible,
    # always with A at a strictly smaller level so the pair cannot form an edge.
    middle = [F(i,single+1) for i in range(1,single+1)]
    a = [F(-1)]*(n-m1) + [F(0)]*(k-single) + middle
    b = middle + [F(1)]*(k-single) + [F(2)]*(m-m1)
    overlap = min(len(a),len(b))-special
    for i in range(overlap):
        j = len(b)-overlap+i
        assert a[i] < b[j]
        records.extend([(a[i],1,task), (b[j],0,task)])
        task += 1
    for level in a[overlap:]:
        records.append((level,1,task))
        task += 1
    for level in b[:len(b)-overlap]:
        records.append((level,0,task))
        task += 1
    assert task == min_tasks(n,m,m1,ds,1)
    sides = [[],[]]
    # Distinct ranks preserve exactly the original B <= A test.
    for rank,(_,is_A,t) in enumerate(sorted(records),1):
        sides[1-is_A].append((t,(rank,)))
    assert list(map(len,sides)) == [n,m]
    assert len({t for side in sides for t,r in side}) == task
    assert sorted(r[0] for side in sides for t,r in side) == list(range(1,n+m+1))
    assert all(len({t for t,x in side}) == len(side) for side in sides)
    return sides


def partitions(n,lo=1):
    if n==0:
        yield ()
    for a in range(lo,n+1):
        for z in partitions(n-a,a):
            yield (a,)+z


def two_coordinates(k, m):
    """A perfect matching with k unit increments and exactly m tasks."""
    assert 2 <= k <= m
    a = [(i,(2*i+1,2*(m-i)+1)) for i in range(m)]
    b = [((i+1)%k if i<k else i,(2*i,2*(m-i))) for i in range(m)]
    return a,b


def subset_costs(left, right):
    """Independent exact costs using sets of used B records. One-dimensional only."""
    # The order of each side is the task label, one appearance per task.
    dp = {0:0}
    for i, x in enumerate(left):
        nxt = dp.copy()
        for used, price in dp.items():
            for j, y in enumerate(right):
                if y <= x and not (used >> j) & 1:
                    state = used | (1 << j)
                    val = price + int(i != j)
                    if val < nxt.get(state, len(left)+1):
                        nxt[state] = val
        dp = nxt
    out = [len(left)+1]*(len(left)+1)
    for state, price in dp.items():
        k = state.bit_count()
        out[k] = min(out[k],price)
    return [w for w in out if w <= len(left)]


def exhaustive():
    # All rank orders, each task represented exactly once per arm.
    # Relabeling lets the A ranks increase with task label without loss.
    count = 0
    for m in range(1,6):
        realized = set()
        for left in combinations(range(2*m),m):
            choices = sorted(set(range(2*m))-set(left))
            for right in permutations(choices):
                seq = subset_costs(left,right)
                count += 1
                if len(seq) == m+1:
                    realized.add(tuple(v-u for u,v in zip(seq,seq[1:]) if v > u))
        expected = {spec for s in range(m+1) for spec in partitions(s)
                    if min_tasks(m,m,m,spec,1) == m}
        assert realized == expected
    assert count == 32054
    print("One-dimensional orders and labelings checked by subset DP",count)


def tests():
    limit = 12
    count = 0
    for m1 in range(limit+1):
        for s in range(m1+1):
            for z in partitions(s):
                for p in range(3):
                    for q in range(3):
                        n,m = m1+p,m1+q
                        a,b = construct(n,m,m1,z)
                        seq = costs(links(a,b,(0,)),m)
                        expected = [0]*(m1-len(z)+1)+[sum(z[:j]) for j in range(1,len(z)+1)]
                        assert seq == expected,(n,m,m1,z,seq,expected)
                        count += 1
    assert count == 8010
    print("One-coordinate constructions through matching size",limit,"cases",count)
    count = 0
    for m in range(2,31):
        for k in range(2,m+1):
            a,b = two_coordinates(k,m)
            assert {t for t,r in a} == {t for t,r in b} == set(range(m))
            assert min_tasks(m,m,m,[1]*k,1) == m+1
            assert min_tasks(m,m,m,[1]*k,2) == m
            seq = costs(links(a,b,(0,1)),m)
            assert seq == [0]*(m-k+1)+list(range(1,k+1))
            count += 1
    assert count == 435
    print("Two-coordinate examples saving one task through matching size 30",count)
    exhaustive()
    print("PASS. Inverse constructions and one-slot task counts agree.")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    tests()
