"""Adversarial checks of finite two-deadline thresholds with a joint budget."""
from collections import Counter
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
from random import Random

OUTPUT = Path(__file__).resolve().parents[1] / "evidence/sharing/group_budget.json"


def threshold(k, D, q, g):
    if k <= g:
        return max(k+g, (q+1)*(k-1)+1)
    return (q+1)*k+sum((q+1)*r-q for r in range(k-g, 0, -g*D))


def witness(k, D, q, g, counts):
    """Independent oracle. Enumerate all lost jobs among the early users,
    count symmetric late omissions and test actual shared-edge unions.
    """
    m = threshold(k, D, q, g)
    b = m-k
    C = max(q*m, (q+1)*b)
    def T(i):
        return max(0, (q+1)*(k-g-i*D)-q)
    weights = [sum(T(r)-T(r+1) for r in range(i, k, g))
               for i in range((k+D-1)//D)]
    assert q*m+sum(weights) <= C and b >= max(k, g)
    assert weights == sorted(weights, reverse=True)
    jobs = list(range(k))
    max_joint = 0
    nearest = None
    for n in range(1, k+1):
        l = n-1  # total loss k-1, of which k-n are early
        for kept in combinations(jobs, n):
            largest = 0
            for ext in combinations(kept, min(n, g)):
                static = sum(weights[i] for i in {j//D for j in ext})
                max_joint = max(max_joint, static+g*(q+1))
                largest = max(largest, static+len(ext)*(q+1))
                counts["extension_sets"] += 1
            extra = (b-l)*(q+1)+largest-C
            assert extra > 0, (k, g, D, q, weights, kept)
            nearest = extra if nearest is None else min(nearest, extra)
            live_counts = Counter(i//D for i in kept)
            if k%D and (k-1)//D not in live_counts and weights[-1]:
                counts["positive_short_group_removed"] += 1
            counts["early_subsets"] += 1
    assert max_joint <= C
    counts["threshold_examples"] += 1
    return weights, nearest


def random_audit(rng, cases):
    """Heterogeneous private charges and shared pages crossing the two types."""
    hist = Counter()
    for r in range(cases):
        m = rng.randrange(2, 10)
        q = rng.randrange(1, 4)
        g = rng.randrange(1, m+1)
        a = rng.randrange(1, m)
        user = range(m)
        full = (1<<m)-1
        early = (1<<a)-1
        late = full ^ early
        paths = [tuple(rng.randrange(3) for _ in range(rng.randrange(6))) for i in user]
        pages = [{p[:j+1] for j in range(len(p))} for p in paths]
        D = max(Counter(e for s in pages for e in s).values(), default=1)
        prev = [q+(rng.randrange(4) if r%3 else 0) for i in user]
        now = [h+int(r%2 == 0 or rng.randrange(2)) for h in prev]
        last = [v+rng.randrange(2) for v in now]
        def at(mask, private):
            owners = [i for i in user if (mask >> i)&1]
            return sum(private[i] for i in owners)+len(set().union(*(pages[i] for i in owners)))
        C = max(at(full, prev), at(late, now))
        for joint in combinations(user, g):
            subset = sum(1<<i for i in joint)
            C = max(C, at(subset, now), at(subset & late, last))
        def safe(omit):
            keep = full ^ sum(1<<i for i in omit)
            possible = [i for i in range(a) if keep>>i & 1]
            for take in combinations(possible, min(g, len(possible))):
                if at((keep & late)+sum(1<<i for i in take), now) > C:
                    return False
            return True
        k = next(j for j in range(m+1) if any(safe(omit) for omit in combinations(user, j)))
        assert not k or m >= threshold(k, D, q, g)
        hist[k] += 1
    return {str(k): hist[k] for k in sorted(hist)}


def floor_cases():
    """Check the sufficient population in (G3) with explicit early sets
    and a separate subset-count optimization of late static savings.
    """
    stats = Counter()
    for k, D, q, P, g in product((1, 2, 3, 4), (1, 2, 3), (1, 2), (0, 1, 7), (1, 2, 3, 4)):
        c = D*(q+1)+P
        groups = (k+D-1)//D+g-1
        e = groups*D
        weights = [P+(c*(groups-i)+g-1)//g for i in range(groups)]
        m = (q+1)*e + sum(weights)
        b = m-e
        late_sizes = [min(D, b-i) for i in range(0, b, D)]
        C = (q+1)*b+P*len(late_sizes)
        assert q*m+sum(weights)+P*len(late_sizes) <= C
        assert (q+1)*g+sum(weights)+P*len(late_sizes) <= C
        assert 2*g*D*D*m <= c*(k+4*g*D)**2
        release = [0]*k
        for size in late_sizes:
            for w in range(k-1, size-1, -1):
                release[w] = max(release[w], P+release[w-size])
        for j in range(k):
            l = k-1-j
            for omit in combinations(range(e), j):
                usable = [i for i in range(e) if i not in omit]
                best = max(sum(weights[i] for i in {a//D for a in ext})
                           for ext in combinations(usable, min(g, len(usable))))
                assert best+(q+1)*g > (q+1)*l+release[l]
                stats["omission_profiles"] += 1
                stats["represented_subsets"] += comb(b, l)
        stats["constructions"] += 1
    return dict(stats)


def run():
    counts = Counter()
    for k in range(1, 10):
        for D, q, g in product((1, 2, 3, 4, 7, 12), (1, 2, 5), range(1, 9)):
            witness(k, D, q, g, counts)
    table = []
    for g in (1, 2, 3, 4, 8, 16, 20):
        row = [max(k for k in range(1, 33) if threshold(k, D, 1, g) <= 32)
               for D in (1, 2, 3, 4, 5, 32)]
        table.append([g]+row)
    return dict(exact_certificates=dict(counts), sample_m32_q1=table,
                abstract_losses=random_audit(Random(121717), 1400),
                floor_checks=floor_cases())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    assert run() == json.loads(OUTPUT.read_text())
    print("PASS bounded-fanout thresholds under simultaneous one-tick overruns")
