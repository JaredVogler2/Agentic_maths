"""One-token upper certificates for bounded fanout, including arbitrary deadlines.

The planner uses release rows and static path differences. Its decisions are
checked against a separate incidence representation. All arithmetic in the
planner is integer or rational.
"""
from collections import Counter, defaultdict, namedtuple
from fractions import Fraction
from itertools import combinations
import json
from math import isqrt
from pathlib import Path
from random import Random

OUTPUT = Path(__file__).resolve().parents[1] / "evidence/sharing/sparse.json"
Job = namedtuple("Job", "path z d extend", defaults=[True])


class Trial:
    def __init__(self, jobs, B, q, D, P, reserve=0):
        self.jobs, self.B, self.q = jobs, B, q
        self.D, self.P, self.m = D, P, len(jobs)
        self.paths = [tuple(job.path[:j+1] for j in range(len(job.path))) for job in jobs]
        self.weight = {e: e[-1][1] for path in self.paths for e in path}
        groups = defaultdict(list)
        for i, path in enumerate(self.paths):
            groups[path[0] if path else i].append(i)
            assert sum(self.weight[e] for e in path) >= P
        self.groups = list(groups.values())
        assert max(map(len, self.groups)) <= D and all(v > 0 for v in self.weight.values())
        self.fam = {i: a for a, indices in enumerate(self.groups) for i in indices}
        by_day = defaultdict(list)
        for i, job in enumerate(jobs):
            by_day[job.d].append(i)
        self.days = sorted(by_day)
        self.by_day = by_day
        self.C = reserve+max(max(self.nominal(t) for t in self.days),
                             max(self.h(i, j.d+j.extend)+sum(self.weight[e] for e in path)
                                 for i, (j, path) in enumerate(zip(jobs, self.paths))))
        self.rows = {}
        self.x = [0]*self.m
        for d in self.days[:-1]:
            self.rows[d] = self.prepare(d)

    def h(self, i, t):
        return self.q + (self.jobs[i].z+t-1)//self.B

    def nominal(self, t):
        live = [i for i, j in enumerate(self.jobs) if j.d >= t]
        pages = {e for i in live for e in self.paths[i]}
        return sum(self.h(i, t) for i in live)+sum(self.weight[e] for e in pages)

    def prepare(self, d):
        early = self.by_day[d]
        late = [i for i, j in enumerate(self.jobs) if j.d > d]
        rise = {i for i in late if self.h(i, d+1) > self.h(i, d)}
        live = {e for i in late for e in self.paths[i]}
        old = {e for i in early for e in self.paths[i]}-live
        W = sum(self.h(i, d) for i in early)+sum(self.weight[e] for e in old)
        slack = self.C-self.nominal(d+1)
        assert 0 <= W <= len(rise)+slack
        u = {}
        largest = Counter()
        for i in early:
            f = sum(self.weight[e] for e in self.paths[i] if e not in live)
            u[i] = f+self.h(i, d+1) if self.jobs[i].extend else 0
            assert u[i] <= W-self.q*(len(early)-1)+1
            if self.jobs[i].extend:
                self.x[i] = max(0, f-slack)
                largest[self.fam[i]] = max(largest[self.fam[i]], self.x[i])
            assert u[i]-slack <= min(self.m, self.h(i, d+1)+self.x[i])
        assert sum(largest.values()) <= len(rise)
        fam = defaultdict(list)
        for i in late:
            fam[self.fam[i]].append(i)
        blocks = sorted(fam.values(), key=lambda f: -Fraction(len(rise.intersection(f)), len(f)))
        order = [i for f in blocks for i in sorted(f, key=lambda i: i not in rise)]
        gains = [0]
        for r, i in enumerate(order, 1):
            gains.append(gains[-1]+int(i in rise))
            assert gains[-1]*len(late) >= len(rise)*r
        first = sorted(early, key=lambda i: -u[i])
        limit = isqrt((2*self.D**2*self.m)//((self.q+1)*self.D+self.P))+1+2*self.D
        for k in range(min(len(early), len(late), limit)+1):
            for a in range(k+1):
                b = k-a
                recovery = self.q*b+gains[b]+self.P*max(0, b//self.D-1)
                if a == len(early) or b == len(late) or u[first[a]] <= slack+recovery:
                    return set(first[:a]+order[:b])
        raise AssertionError("No single-row certificate found")

    def plan(self, J, counts):
        drop = set()
        for phase in (1, 2):
            high = {}
            for i, x in enumerate(self.x):
                if i not in drop and x*J**phase > self.m:
                    family = self.fam[i]
                    high[family] = max(high.get(family, 0), self.jobs[i].d)
            chosen = sorted(high, key=high.get, reverse=True)
            counts[f"pass{phase}_selected"] += int(bool(chosen))
            for family in chosen[:J]:
                drop.update(self.groups[family])
            if len(chosen) > J:
                d = high[chosen[J-1]]
                counts[f"pass{phase}_cutoff"] += 1
                ties = [f for f in chosen[J:] if high[f] == d]
                counts[f"pass{phase}_ties"] += int(bool(ties))
                if phase == 1:
                    assert len(ties) <= J
                    for f in ties:
                        drop.update(self.groups[f])
                else:
                    drop.update(self.rows[d])
                    counts["nonempty_boundary_solution"] += int(bool(self.rows[d]))
        # Consider the two fallback rules separately. Either must work.
        remaining = [i for i in range(self.m) if i not in drop]
        latest = sorted(remaining, key=lambda i: -self.jobs[i].d)
        def want(unit):
            return (self.m-1)//(J*J*unit)+3
        options = [drop.union(latest[:want(self.q)])]
        if self.P:
            order = list(dict.fromkeys(self.fam[i] for i in latest))
            extra = set(i for f in order[:want(self.P)] for i in self.groups[f])
            options.append(drop.union(extra))
            counts["groups_better"] += int(len(options[1]) < len(options[0]))
            counts["jobs_better"] += int(len(options[1]) > len(options[0]))
        counts["nontrivial_survival"] += int(min(map(len, options)) < self.m)
        return options


def direct_audit(trial, drop, day=None):
    """Count a compressed run once when its active incidence is nonempty."""
    B, q, jobs, C = trial.B, trial.q, trial.jobs, trial.C
    covers = defaultdict(set)
    for i, j in enumerate(jobs):
        for p in range(1, len(j.path)+1):
            covers[j.path[:p]].add(i)
    days = sorted({j.d for j in jobs}) if day is None else [day]
    for d in days:
        live = {i for i, j in enumerate(jobs) if i not in drop and j.d > d}
        extra = {i for i, j in enumerate(jobs) if i not in drop and j.d == d and j.extend}
        if not extra:
            continue
        def pages(i):
            return q-1+(jobs[i].z+d+B)//B
        cost = sum(map(pages, live))
        delta = {i: pages(i) for i in extra}
        for edge, ids in covers.items():
            if not ids.isdisjoint(live):
                cost += edge[-1][1]
            else:
                for i in extra.intersection(ids):
                    delta[i] += edge[-1][1]
        assert cost+max(delta.values()) <= C, (d, cost, C, max(delta.values()))

def repeated(m, B, q, D, P, multiplicities):
    """Tight sawtooth profiles. All late jobs gain at every release."""
    jobs = []
    number = 0
    for r, slots in enumerate(multiplicities):
        e = slots*D
        b = m-len(jobs)-e
        released = b-(q+r)*e
        assert released >= slots*max(P, 1)
        for j in range(slots):
            weight = released//slots + int(j < released%slots)
            number += 1
            jobs.extend([Job(((number, weight),), B-1, 1+B*r)]*D)
    while len(jobs) < m:
        number += 1
        edge = ((number, P),) if P else ()
        jobs.extend([Job(edge, B-1, 2+B*(len(multiplicities)-1))]*min(D, m-len(jobs)))
    return Trial(jobs, B, q, D, P)


def randomized(rng, i):
    m = rng.randrange(2, 25)
    q = rng.randrange(1, 5)
    D = rng.randint(1, min(m, 8))
    B = rng.randrange(2, 14)
    P = rng.choice([0, 0, 1, 3, 16, 64])
    jobs = []
    while len(jobs) < m:
        count = rng.randint(1, min(m-len(jobs), D))
        group = len(jobs)
        H = P+rng.randrange(4)
        for j in range(count):
            root = ((group, H),) if H else ()
            side = tuple((rng.randrange(2), 1+depth) for depth in range(rng.randrange(4))) if H else ()
            z = rng.randrange(B) if H else rng.randrange(1, B)
            d = rng.choice((1, 2)) if i%4 == 0 else rng.randrange(1, 3*B+2)
            jobs.append(Job(root+side, z, d, rng.randrange(6) > 0))
    return Trial(jobs, B, q, D, P, rng.randrange(3))


def abstract_two(rng, ncases):
    """Allow unrelated private costs and share pages across both deadlines."""
    hist = Counter()
    for j in range(ncases):
        m = rng.randrange(2, 10)
        q = rng.randrange(1, 5)
        jobs = range(m)
        stop = rng.randrange(1, m)
        private = []
        branches = []
        for i in jobs:
            h = q+(rng.randrange(4) if j%3 else 0)
            private.append((h, h+rng.randrange(2)))
            labels = tuple(rng.randrange(2) for _ in range(rng.randrange(5)))
            branches.append({labels[:r] for r in range(1, len(labels)+1)})
        D = max(Counter(e for s in branches for e in s).values(), default=1)
        def cost(live, t):
            return len(set().union(*(branches[i] for i in live))) + sum(private[i][t] for i in live)
        C = max(cost(jobs, 0), cost(range(stop, m), 1), max(cost([i], 1) for i in jobs))
        def robust(cut):
            kept = [i for i in range(stop, m) if i not in cut]
            return all(cost(kept+[i], 1) <= C for i in range(stop) if i not in cut)
        k = next(r for r in range(m) if any(robust(s) for s in combinations(jobs, r)))
        required = 0 if k == 0 else 2
        if k >= 2:
            required = (q+1)*k + sum(max(0, (q+1)*r-q) for r in range(k-1, -1, -D))
        assert required <= m
        hist[k] += 1
    return {str(k): hist[k] for k in sorted(hist)}


def run():
    counts = Counter()
    rng = Random(122510)
    def check(t, options):
        counts["schedules"] += 1
        for d, subset in t.rows.items():
            direct_audit(t, subset, d)
            counts["mixed_rows"] += 1
            counts["positive_row_deletions"] += int(bool(subset))
        counts["positive_x_jobs"] += sum(x > 0 for x in t.x)
        for J in sorted(set(options)):
            for drop in t.plan(J, counts):
                direct_audit(t, drop)
                counts["plans"] += 1
        # Verify the latest-group rule whenever the stated floor applies.
        if t.q+t.P >= t.m-1:
            i = max(range(t.m), key=lambda i: t.jobs[i].d)
            direct_audit(t, set(t.groups[t.fam[i]]))
            counts["high_floor"] += 1
    for i in range(600):
        t = randomized(rng, i)
        check(t, [2, 3])
    for D in (1, 2, 4):
        for q, P in ((1, 0), (1, 7), (3, 1), (2, 30)):
            for seq in ([1]*8, [3], [5], [8], [3, 3, 1], [1, 1, 1, 4, 4], [5, 1, 4]):
                t = repeated(768, 3, q, D, P, seq)
                J = 2
                while J**3*((q+1)*D+P) < t.m:
                    J += 1
                check(t, [2, 3, J])
                counts["aligned_schedules"] += 1
    for name in ("pass1_cutoff", "pass2_cutoff", "pass2_ties", "nonempty_boundary_solution",
                 "jobs_better", "groups_better", "nontrivial_survival"):
        assert counts[name] > 0, name
    return dict(audits=dict(counts), general_private_losses=abstract_two(rng, 1000))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    assert run() == json.loads(OUTPUT.read_text())
    print("PASS bounded-fanout certificate, release rows and two-pass procedure")
