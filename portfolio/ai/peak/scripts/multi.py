"""Sharp finite thresholds in the band Gamma >= k-1.

Pure Python. Jobs are (prompt, nominal deadline, cap) triples. Each construction
is compressed by identical job types. Small retests below expand every job.
"""
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import comb, gcd
from random import Random
import json


def floor_tokens(m, B, delta, G, k):
    """Minimum positive prompt floor guaranteeing k omissions suffice."""
    assert 2 <= k < m and min(B, delta) >= 1 and G >= k-1
    if G >= m-k:
        return 1
    assert G > k or (G == k and m >= k*k) or m >= 2*k*k
    r = (delta+B-1)//B
    quotient, rem = divmod((m-k)*r, k)
    if G == k-1 and rem == 1:
        if delta-(r-1)*B == 1:
            return max(1, B*(quotient-1))
        return max(1, B*quotient-1)
    return max(1, B*(quotient-(rem == 0)))


def hard(m, B, delta, G, k, p0):
    """Return capacity, job types with certified repair counts, and case name.

    Each row records (multiplicity, (p,d,u), number deleted in the repair).
    The repair has size k+1. Tests below try every possible k-deletion count.
    """
    assert 1 <= p0 < floor_tokens(m, B, delta, G, k)
    a = (p0+B)//B
    r = (delta+B-1)//B
    L, T = a+r, 1+delta
    S = m*r-k*L
    assert S > 0
    p = B*a-1
    if G > k:
        return max(m*a, (m-k-1)*L), [
            (k+1, (p, 1, T), k+1),
            (m-k-1, (p, T, T), 0)], "uniform"
    if G == k:
        C = (m-1)*L
        U = B*L-p
        W = U+delta
        h = C//(L+r)
        return C, [
            (1, (B*(k*L+1-r)-1, 1, T), 1),
            (h, (p, W, W), 0),
            (k, (p, U, W), k),
            (m-1-h-k, (p, T, T), 0)], "two"
    if S == 1:
        assert p0 <= B*a-2 and delta-(r-1)*B >= 2
        low, high = B*a-2, B*a-1
        jobs = [(1, (B*(k*L+1-r)-1, 1, T), 1)]
        if r == 1:
            n = m-k
            H = (k-1)*L
            Q = L
            C = (m-1)*L
        else:
            n = m-k-1
            H = n-k
            q = (k*L-H+n-1)//n
            Q = L+q
            C = n*Q+H
            f = C-(m-1)*L
            assert f >= 0
            jobs.append((1, (low+B*f, T, T), 0))
        V = B*Q-low
        d2 = V-((r-1)*B+1)
        U = B*(C//k)-low
        W = U+1
        assert T <= d2 < V <= U
        jobs.extend([
            (k-1, (high, d2, V), k-1),
            (H, (high, V, V), 0),
            (n-H-k, (low, V, V), 0),
            (k-1, (low, W, W), 0),
            (1, (low, U, W), 1)])
        return C, jobs, "three_B1" if r == 1 else "three_B2"
    L = (m*r-2)//k
    p = B*(L-r)-1
    n = m-k-1
    q = (k*L+n)//n
    Q = L+q
    C = n*Q
    f = C-((m-1)*L+1)
    U = B*Q-p
    W = U+delta
    V = T+B*q
    h = C//(Q+r)
    assert T <= V-delta < V <= U and f >= 0
    return C, [
        (1, (B*(k*L+2-r)-1, 1, T), 1),
        (1, (p+B*f, T, T), 0),
        (1, (p+B, V-delta, V), 1),
        (k-2, (p, V-delta, V), 0),
        (h, (p, W, W), 0),
        (k-1, (p, U, W), k-1),
        (n-h-k+1, (p, V, V), 0)], "three_A"


def removals(counts, total, start=0):
    """All k-deletion allocations over identical job types."""
    if start+1 == len(counts):
        if total <= counts[start]:
            yield (total,)
        return
    for n in range(min(counts[start], total)+1):
        for rest in removals(counts, total-n, start+1):
            yield (n,)+rest


def check_types(data, m, B, delta, G, k, p0):
    """Check endpoint rows by grouped counts, treating each allocation once."""
    C, rows, kind = data
    counts, jobs, repair = zip(*rows)
    assert sum(counts) == m and sum(repair) == k+1
    assert all(0 <= x <= n for x, n in zip(repair, counts))
    assert all(p >= p0 and 1 <= d <= u <= d+delta for p, d, u in jobs)
    constraints = []
    for t in sorted(set(z for _, d, u in jobs for z in (d, u))):
        active = [(1+(p+t-1)//B, i) for i, (p, d, _) in enumerate(jobs) if d >= t]
        extra = [(1+(p+t-1)//B, i) for i, (p, d, u) in enumerate(jobs) if d < t <= u]
        assert sum(w*counts[i] for w, i in active) <= C, (m, B, delta, G, k, p0, t, C, active, rows)
        left, tail = G, 0
        for w, i in sorted(active+extra, reverse=True):
            add = min(left, counts[i])
            left -= add
            tail += w*add
        assert tail <= C
        if extra:
            constraints.append((active, sorted(extra, reverse=True)))

    def passes(gone):
        for active, extra in constraints:
            load = sum(w*(counts[i]-gone[i]) for w, i in active)
            left = G
            for w, i in extra:
                add = min(left, counts[i]-gone[i])
                left -= add
                load += add*w
            if load > C:
                return False
        return True

    assert passes(repair)
    types = pairs = 0
    for gone in removals(counts, k):
        assert not passes(gone), (kind, m, B, delta, G, k, gone)
        types += 1
        multiplicity = 1
        for n, y in zip(counts, gone):
            multiplicity *= comb(n, y)
        pairs += multiplicity
    assert pairs == comb(m, k)
    return types, pairs


def check_literal(data, m, B, delta, G, k, p0):
    """Independent all-tick retest. Enumerate labeled extensions and deletions.

    Every chosen overrun reaches its cap. Any shorter duration only decreases
    the loads. Zero entries below are jobs absent on that tick.
    """
    C, blocks, _ = data
    jobs, repair = [], []
    for n, job, y in blocks:
        repair.extend(range(len(jobs), len(jobs)+y))
        jobs.extend([job]*n)
    ext = [i for i, (_, d, u) in enumerate(jobs) if u>d]
    assert min(p for p, _, _ in jobs) >= p0 and min(u-d for _,d,u in jobs) >= 0
    assert max(u-d for _,d,u in jobs) <= delta
    assert len(jobs) == m and len(repair) == k+1
    ticks = range(1, max(u for _, _, u in jobs)+1)
    for t in ticks:
        caps = sorted(((p+t+B-1)//B for p, _, u in jobs if u>=t), reverse=True)
        assert sum(caps[:G]) <= C
    rows = set()
    trials = 0
    for e in range(min(len(ext), G)+1):
        for longer in combinations(ext, e):
            for t in ticks:
                costs = tuple((p+t+B-1)//B if t <= (u if i in longer else d) else 0
                              for i, (p,d,u) in enumerate(jobs))
                trials += 1
                load = sum(costs)
                if not longer:
                    assert load <= C
                assert load-sum(costs[i] for i in repair) <= C
                if load > C:
                    rows.add((load-C, costs))
    attempts = 0
    for omitted in combinations(range(m), k):
        assert any(sum(cost[i] for i in omitted) < excess for excess, cost in rows)
        attempts += 1
    assert attempts == comb(m, k)
    return attempts, trials


def membership(jobs, C, B, G, deleted, tick_scan=False):
    """All jobs participating in at least one over-capacity return set."""
    active = [i for i in range(len(jobs)) if i not in deleted]
    eligible = set()
    ticks = sorted(set(t for _, d, u in jobs for t in (d, u)))
    if tick_scan:
        ticks = range(1, ticks[-1]+1)
    for t in ticks:
        nominal = sum((jobs[i][0]+t+B-1)//B for i in active if t<=jobs[i][1])
        extra = {i: (jobs[i][0]+t+B-1)//B for i in active if jobs[i][1]<t<=jobs[i][2]}
        if tick_scan:
            for e in range(1, min(G, len(extra))+1):
                for S in combinations(extra, e):
                    if nominal+sum(extra[i] for i in S) > C:
                        eligible.update(S)
        else:
            for i, w in extra.items():
                rest = sorted((v for j, v in extra.items() if i != j), reverse=True)
                if nominal+w+sum(rest[:G-1]) > C:
                    eligible.add(i)
    return eligible


def exception_repair(jobs, C, B, k, retest=True):
    """Boundary repair when S=1, G=k-1 and the exceptional guarantee applies."""
    def threats(deleted):
        bad = membership(jobs, C, B, k-1, deleted)
        if retest:
            assert bad == membership(jobs, C, B, k-1, deleted, True)
        return bad
    late = sorted(range(len(jobs)), key=lambda i:-jobs[i][1])
    G = set(late[:k-1])
    b = min(G, key=lambda i: jobs[i][0])
    first = threats(G)
    if not first:
        return "reserve", G
    j = next(i for i in late if i in first and jobs[i][0] > jobs[b][0])
    gone = G | {j}
    if not threats(gone):
        return "additional", gone
    H = next(i for i in late if i not in gone)
    assert jobs[H][0] > jobs[b][0]
    gone = gone-{b} | {H}
    assert not threats(gone)
    return "exchange", gone


def exception_controls(log):
    """Trigger each stage, including an essential exchange after tied deadlines."""
    for k in range(2, 7):
        m = 2*k*k+1
        for r, B, offset in product((1, k+1), (2, 3, 8), (0, 1)):
            delta = (r-1)*B+1
            T = 1+delta
            a = ((m-k)*r-1)//k
            p = a*B-1
            L = a+r
            # Each job omitted by the exchange has an aligned high prompt.
            jobs = [(p-1, T+offset, T+offset)] + [(p, T, T)]*(m-k-1)
            jobs += [(p, 1, T)]*k
            assert floor_tokens(m, B, delta, k-1, k) <= p-1
            tests = [
                (jobs, m*a, "exchange"),
                ([(p,T,T)]*(m-k+1)+[(p+B,1,T)]+[(p,1,T)]*(k-2),
                 (m-k+1)*L, "additional"),
                ([(p,T,T)]*m, m*L, "reserve")]
            for jobs, C, expected in tests:
                for t in range(1, max(u for _, _, u in jobs)+1):
                    cost = [(x+t+B-1)//B for x, _, u in jobs if u>=t]
                    assert sum(sorted(cost, reverse=True)[:k-1]) <= C
                    assert sum((x+t+B-1)//B for x, d, _ in jobs if d>=t) <= C
                branch, gone = exception_repair(jobs, C, B, k)
                assert branch == expected and len(gone) <= k
                log["boundary_"+branch] += 1
    rng = Random(81213)
    for _ in range(400):
        k = rng.randint(2, 4)
        B = rng.randint(2, 7)
        r = rng.choice([1, 1+k])
        delta = (r-1)*B+rng.randint(1, B)
        m = 2*k*k+1
        p0 = floor_tokens(m, B, delta, k-1, k)
        assert m*r-k*((p0+B)//B+r) == 1
        jobs = []
        for i in range(m):
            p = p0+rng.randint(0, 3*k*B)
            d = rng.randint(1, 2*B+1)
            u = d+rng.randint(0, delta)
            jobs.append((p,d,u))
        C = 0
        for t in range(1, max(u for _, _, u in jobs)+1):
            nom = sum((p+t+B-1)//B for p, d, _ in jobs if d>=t)
            cap = sorted(((p+t+B-1)//B for p, _, u in jobs if u>=t), reverse=True)
            C = max(C, nom, sum(cap[:k-1]))
        branch, gone = exception_repair(jobs, C, B, k)
        assert len(gone) <= k
        log["random_"+branch] += 1


def tied_cases(log):
    # Exhaust all type multisets on these finite alphabets. The two label
    # orders reverse the tie break at every simultaneous nominal departure.
    trials = [
        (2, 9, 2, 1, [(p,d,d+1) for p in (4,5,9) for d in (1,2)]),
        (2, 9, 2, 2, [(p,d,d+2) for p in (5,6,8) for d in (1,2)]),
        (3,19, 2, 1, [(8,2,3),(9,1,2),(9,2,3),(12,1,2),(25,1,2)])]
    for k,m,B,delta,types in trials:
        p0 = floor_tokens(m, B, delta, k-1, k)
        r = (delta+B-1)//B
        assert m*r-k*((p0+B)//B+r) == 1 and min(j[0] for j in types) >= p0
        for jobs in combinations_with_replacement(types, m):
            C = 0
            for t in range(1,max(u for _, _, u in jobs)+1):
                nom = sum((p+t+B-1)//B for p, d, _ in jobs if d>=t)
                cap = sorted(((p+t+B-1)//B for p, _, u in jobs if u>=t), reverse=True)
                C = max(C, nom, sum(cap[:k-1]))
            for ordered in (jobs, jobs[::-1]):
                branch, gone = exception_repair(ordered, C, B, k)
                assert len(gone) <= k
                log['multiset_'+branch] += 1
            log['multiset_examples'] += 1
    for k in range(2, 13):
        # Dropping the latest k can still fail when the guarantee is true.
        m, B, delta = 2*k*k+1, 16, 1
        a = ((m-k)-1)//k
        L = a+1
        jobs = [(B*a-1,2,2)]*(m-1)+[(B*k*L-1,1,2)]
        C = (m-1)*L
        assert sum((p+B)//B for p, _, _ in jobs) == C
        assert membership(jobs, C, B, k-1, set(range(k)))
        branch, gone = exception_repair(jobs, C, B, k)
        assert branch == 'additional' and m-1 in gone
        log['latest_k_counterexamples'] += 1


def run():
    log = Counter()
    seen = set()
    def sample(m, B, delta, G, k, direct=False):
        key = m, B, delta, G, k
        if key in seen:
            return
        seen.add(key)
        floor = floor_tokens(*key)
        r = (delta+B-1)//B
        for p0 in (1, floor-1, floor, floor+1):
            if p0 < 1:
                continue
            a = (p0+B)//B
            S = m*r-k*(a+r)
            ok = G >= m-k or S <= 0 or (S == 1 and G == k-1
                    and (delta == 1+B*(r-1) or p0 == B*a-1))
            assert ok == (p0 >= floor)
            log["numerical_rules"] += 1
        if floor <= 1:
            return
        case = hard(*key, floor-1)
        types, pairs = check_types(case, *key, floor-1)
        log["type_allocations"] += types
        log["examples_"+case[2]] += 1
        log["lower_examples"] += 1
        if direct:
            attempts, trials = check_literal(case, *key, floor-1)
            assert attempts == pairs
            log["literal_examples"] += 1
            log["labeled_deletion_sets"] += attempts
            log["ticks_across_extension_sets"] += trials

    sample(32, 16, 1, 1, 2, True)
    assert floor_tokens(32, 16, 1, 1, 2) == 224
    assert floor_tokens(9, 16, 2, 1, 2) == 47
    for m, B in product(range(5, 18), (1, 2, 3, 5, 16)):
        for delta in sorted({1, 2, B, B+1, 2*B, 2*B+1}):
            for G in sorted({1, 2, 3, m-3, m-2}):
                if G == 1 and m < 8:
                    continue
                sample(m, B, delta, G, 2, True)
    for m, B, delta, G in product((18, 19, 20), (2, 5), (1,2,3), (2,3,4)):
        sample(m, B, delta, G, 3, True)
    for k in range(3, 11):
        for m in (2*k*k, 2*k*k+1, 2*k*k+k-1, 3*k*k+2):
            for B in (1,2,16):
                for delta in sorted({1, 2, B+1, 2*B, 3*B+1, 11*B+2}):
                    for G in (k-1, k, k+1, m-k-1, m-k):
                        sample(m, B, delta, G, k)
        for B in (1, 2, 3):
            for delta in (1, 2, 3*B):
                sample(k*k, B, delta, k, k)
                sample(2*k+2, B, delta, k+1, k)
    # Force the exceptional residue through both within-page constructions.
    for k in range(2, 12):
        for r in [*range(1,k+4), 2*k+1, 10*k+1]:
            if gcd(k, r) != 1:
                continue
            m = 2*k*k+pow(r, -1, k)
            for B in (2, 3, 5, 16):
                for d in sorted({1, 2, B-1, B}):
                    sample(m, B, B*(r-1)+d, k-1, k, k <= 3 and B <= 5 and r < 7)
    # Large parameter controls still use exact integer endpoint arithmetic.
    for k in (2, 5, 10, 17, 24):
        sample(2*k*k+1, 10**25, 2, k-1, k)
        sample(2*k*k+1, 16, 1+16*k*10**20, k-1, k)
    exception_controls(log)
    tied_cases(log)
    return dict(sorted(log.items()))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
