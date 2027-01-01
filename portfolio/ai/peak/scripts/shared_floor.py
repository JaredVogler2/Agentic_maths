"""Check the shared prompt-floor examples with weighted path unions.

Paths are tuples of (branch, page count). Compressing a common path keeps
the total number of pages and exact sharing of each run.
"""
from collections import Counter, namedtuple
from itertools import product
import json
from math import comb
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "evidence/sharing/floors.json"
Job = namedtuple("Job", "path z d")


def allocation_vectors(cards, need):
    """Distinct omission counts with the exact number of labeled subsets."""
    def visit(i, n, weight):
        if n == 0:
            yield tuple(a), weight
        elif i < len(cards):
            for take in range(min(cards[i], n)+1):
                a[i] = take
                yield from visit(i+1, n-take, weight*comb(cards[i], take))
            a[i] = 0
    a = [0]*len(cards)
    yield from visit(0, need, 1)


def verify(jobs, drop, C, P, D, q, B):
    """Price paths from scratch for each timing and each cardinality vector."""
    m = len(jobs)
    k = len(drop)
    assert all(0 <= job.z < B and sum(v for a, v in job.path) >= P for job in jobs)
    assert all(v > 0 for job in jobs for a, v in job.path)
    members = Counter()
    for job in jobs:
        members.update(job.path[:r+1] for r in range(len(job.path)))
    assert max(members.values(), default=1) <= D
    freqs = Counter(jobs)
    types, cards = zip(*freqs.items())
    paths = [tuple(job.path[:r+1] for r in range(len(job.path))) for job in types]
    def private(i, t):
        return q-1+(types[i].z+t+B-1)//B
    def charge(live, t):
        used = set()
        subtotal = 0
        for i, count in enumerate(live):
            if count:
                used.update(paths[i])
                subtotal += count * private(i, t)
        return subtotal + sum(key[-1][1] for key in used)
    for i, job in enumerate(types):
        assert private(i, job.d+1)+sum(v for key, v in job.path) <= C
    nominal = []
    for t in sorted(set(job.d for job in types)):
        nominal.append(charge([n if j.d >= t else 0 for j, n in zip(types, cards)], t))
    assert max(nominal) <= C
    def overflow(omitted):
        kept = [n-r for n, r in zip(cards, omitted)]
        for i, job in enumerate(types):
            if kept[i]:
                t = job.d+1
                live = [n if j.d >= t else 0 for j, n in zip(types, kept)]
                live[i] = 1
                if charge(live, t) > C:
                    return True
        return False
    omissions = Counter(jobs[i] for i in drop)
    assert not overflow([omissions[j] for j in types])
    count = represented = 0
    for vector, weight in allocation_vectors(cards, k-1):
        assert overflow(vector), (m, k, P, D, q, B, vector, cards)
        count += 1
        represented += weight
    assert represented == comb(m, k-1)
    return dict(m=m, q=q, B=B, P=P, D=D, capacity=C, loss=k,
                omitting_one_fewer_classes=count,
                omitting_one_fewer_labeled_subsets=represented,
                nominal_endpoints=nominal)


def pair_witness(m, q, P, B):
    """Every m >= q+2. The first job is early and all others form the tail."""
    n = m+P
    H = (q+n)*(m-1)-q*m
    v = 1+n*B
    jobs = []
    for i in range(m):
        group = (i+1)//2 if m%2 else i//2
        path = ((group, P),) if P and (i or not m%2) else ()
        if i == 0:
            path += ((-1, H),)
        jobs.append(Job(path, B-1, 1 if i == 0 else v+int(i>1)))
    C = P*(m//2)+(q+n)*(m-1)
    return verify(jobs, {0, 1}, C, P, 2, q, B)


def high_witness(m, D, q, B, many):
    """Balanced groups. The third and fourth deadlines appear only if needed."""
    s = (m+D-1)//D
    R, h = divmod(m, s)
    assert s >= (3+many)*(q+1)
    P = m*m if many else m-q-1
    delayed = many and h > 0
    k = R + int(delayed)
    if k == 1:
        jobs = [Job(((i, P),), B-1, 1+(i != 0)) for i in range(m)]
        C = max(m*(q+P), (m-1)*(q+P+1))
        return verify(jobs, {0}, C, P, D, q, B)
    H = (q+1)*(k-1)-q
    sizes = [R+int(j<h) for j in range(s)]
    mix = {0: 1, 1: k-1}
    if delayed and h == 1:
        mix = {1: 2, 2: 2, 3: R-3}
    u = 0
    if delayed:
        big_late = sum(sizes[j]-mix.get(j, 0) for j in range(h))
        n = m + ((s-h)*P+(q+1)*(m-k)+big_late-1)//big_late
        u = (q+n)*big_late-(q+1)*(m-k)-(s-h)*P
        assert u >= 0
        v = 1+n*B
    first = True
    jobs, small, early = [], [], []
    for j, size in enumerate(sizes):
        for i in range(size):
            path = ((j, P+u*int(j == h)),)
            if j == h:
                small.append(len(jobs))
            if i < mix.get(j, 0):
                early.append(len(jobs))
                path += ((s+j, H),)
                d = 1
            elif delayed and j < h:
                d = v + int(not first)
                first = False
            else:
                d = 2
            jobs.append(Job(path, B-1, d))
    C = P*s+u+(q+1)*(m-k)
    drop = set(small+[max(range(m), key=lambda i: jobs[i].d)]) if delayed else set(early)
    assert len(drop) == k
    return verify(jobs, drop, C, P, D, q, B)

def finite_threshold(k, D, q, P):
    r = range(k-1, -1, -D)
    return (q+1)*k+sum(max(P, (q+1)*a+P*((a+D-1)//D)-q) for a in r)


def block_lower(k, D, q, P, B):
    m = finite_threshold(k, D, q, P)
    jobs = []
    for i in range(m):
        if i < k:
            g = i//D
            r = k-1-g*D
            height = max(P, (q+1)*r+P*((r+D-1)//D)-q)
        else:
            g = k+(i-k)//D
            height = P
        jobs.append(Job(((g, height),) if height else (), B-1, 1+int(i>=k)))
    C = (q+1)*(m-k)+P*((m-k+D-1)//D)
    return verify(jobs, set(range(k)), C, P, D, q, B)


def run():
    stats = {}
    def summarize(key, sequence):
        record = Counter()
        for case in sequence:
            record["cases"] += 1
            record["vectors_checked"] += case["omitting_one_fewer_classes"]
            record["labeled_subsets"] += case["omitting_one_fewer_labeled_subsets"]
        stats[key] = dict(record)
    summarize("pairs", (pair_witness(m, q, P, B) for m in range(3, 26)
                       for q in {1, m-2} for B in (2, 16) for P in (0, 1, 30, 10000)))
    summarize("two_deadlines", (high_witness(m, D, q, 2, False)
                      for q, D in product((1, 2), (1, 2, 3, 4))
                      for m in range(3*D*(q+1), 3*D*(q+1)+4)))
    summarize("arbitrary_deadlines", (high_witness(m, D, q, 16, True)
                      for q, D in product((1, 2), (1, 2, 3, 4))
                      for m in range(4*D*(q+1), 4*D*(q+1)+4)))
    summarize("single_row_lower", (block_lower(k, D, q, P, 3)
                      for k in range(1, 5) for D in (1, 2, 4, 5)
                      for q in (1, 2) for P in (0, 1, 3)))
    for k, D, q, P in product(range(1, 240), (1, 2, 5, 7, 31),
                              (1, 2, 10, 101), (0, 1, 4, 33, 1000)):
        C0 = (q+1)*D+P
        assert 2*D*D*finite_threshold(k, D, q, P) <= C0*(k+3*D)**2
    examples = [pair_witness(3, 1, 30, 2), pair_witness(32, 1, 30, 16),
                high_witness(32, 3, 1, 16, False), high_witness(32, 3, 1, 16, True),
                high_witness(64, 9, 1, 16, True), high_witness(57, 8, 1, 16, True)]
    counter = []
    for B in (2, 3, 16, 4096):
        jobs = [Job(((0, 1),), B-1, 1), Job((), B-1, B+1)] + [Job((), B-1, B+2)]*2
        counter.append(verify(jobs, {0, 1}, 6, 0, 1, 1, B))
    return dict(summaries=stats, examples=examples, four_job_counterexamples=counter,
                triangular_bound_checks=239*5*4*5)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    assert run() == json.loads(OUTPUT.read_text())
    print("PASS long-floor plateaus, nested group witnesses and paired requests")
