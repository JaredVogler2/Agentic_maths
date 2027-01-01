"""Independent checks of the page-cycle recurrence and budget extension.

Run with Python 3.9+ and assertions enabled. No network access or dependencies.
"""
from collections import Counter, namedtuple
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
import json
from math import ceil, comb
from pathlib import Path
from random import Random

OUTPUT = Path(__file__).resolve().parents[1] / "evidence/sharing/cycle.json"
Job = namedtuple("Job", "pages z d optional", defaults=[True])


@lru_cache(maxsize=None)
def bound(m, q, g):
    if m < 2:
        return 0
    n = (m + q) // (q + 1)
    v = min(n, g)
    if v == n:
        return v
    for e in range(1, 1 + m // (q + 1)):
        right = n - max(0, e - g)
        if right <= v:
            break
        v = max(v, min(right, e + bound(m-e, q+1, g)))
    return v


def price(m, q, g):
    return min(bound(m, q, g), max(0, m-g))


@lru_cache(maxsize=None)
def first_size(k, q, g):
    """Invert by building the smallest population that can lose k jobs."""
    if k <= g:
        return max(g + k, (q + 1)*(k - 1) + 1)
    return min(max(g+k,
                   e + first_size(k-e, q+1, g),
                   (q+1)*(k-1+max(e-g, 0))+1)
               for e in range(1, k))


def compare_formulas():
    counts = Counter()
    for q in range(1, 15):
        # Trap the infinite series exactly with a geometric upper tail.
        term = Fraction(1)
        lower = 0
        for r in range(q, q+65):
            term *= Fraction(r+1, 2*r+1)
            lower += term
        upper = lower + 2*term
        for m in range(2, 181):
            k = bound(m, q, 1)
            assert m*(1-1/upper) <= k <= m*(1-1/lower)+2
            counts["series_brackets"] += 1
            n = (m+q)//(q+1)
            for g in (1, 2, 3, 4, 5, 8, 16, 30, 70):
                v = bound(m, q, g)
                assert k <= v <= k + g-1 and v <= n
                assert v == n or (2*q+1)*v >= m + (q+1)*g-1
                assert bound(m-1, q, g) <= v <= bound(m-1, q, g)+1
                w = price(m, q, g)
                assert w == 0 or first_size(w, q, g) <= m
                assert first_size(w+1, q, g) > m
                counts["finite_bounds"] += 1
                counts["nontrivial_exchange_inequalities"] += int(v < n)
        bound.cache_clear()
        first_size.cache_clear()
    return dict(counts)


def private(job, t, q, B):
    return q-1 + (job.z+t+B-1)//B


def cost(jobs, live, t, q, B):
    static = set()
    n = 0
    for j in live:
        static.update(jobs[j].pages)
        n += private(jobs[j], t, q, B)
    return n + len(static)


def literal_constraints(jobs, q, B, g):
    """Unroll all ticks and every maximal extension set in a small launch.

    Cache the cost of each (tick, active mask) once. Keep all over-capacity
    masks for each scenario. A candidate omission set is tested by deleting
    its bits from those active masks and pricing the resulting union.
    """
    m = len(jobs)
    all_jobs = range(m)
    times = range(1, max(j.d + j.optional for j in jobs)+1)
    eligible = [i for i, j in enumerate(jobs) if j.optional]
    options = [sum(1 << i for i in s) for s in combinations(eligible, min(g, len(eligible)))]
    caps = [sum(1 << i for i in s) for s in combinations(all_jobs, min(g, m))]
    values = {}
    nominal = {}
    active = {}
    extra = {}
    def at(t, mask):
        key = t, mask
        if key not in values:
            values[key] = cost(jobs, (i for i in all_jobs if mask >> i & 1), t, q, B)
        return values[key]
    C = 0
    for t in times:
        nominal[t] = sum(1 << i for i, j in enumerate(jobs) if j.d >= t)
        active[t] = sum(1 << i for i, j in enumerate(jobs) if j.d + j.optional >= t)
        extra[t] = active[t] ^ nominal[t]
        C = max(C, at(t, nominal[t]), max(at(t, z & active[t]) for z in caps))
    failures = set()
    for option in options:
        for t in times:
            v = nominal[t] | (extra[t] & option)
            if at(t, v) > C:
                failures.add((t, v))
    def safe(drop):
        mask = sum(1 << i for i in drop)
        return all(at(t, v & ~mask) <= C for t, v in failures)
    k = next(r for r in range(m+1) if any(safe(s) for s in combinations(all_jobs, r)))
    return C, k, safe, len(times)*len(options)


def exchange(jobs, q, B, g, C, counts):
    """Execute the upper proof independently of literal_constraints."""
    def choose(order, offset, charge):
        m = len(order)
        if m <= g:
            return set()
        order = sorted(order, key=lambda i: (-jobs[i].d, i))
        k = bound(m, charge, g)
        n = (m+charge)//(charge+1)
        if m-g < k:
            counts["joint_only"] += 1
            return set(order[:m-g])
        if k == n:
            counts["latest_rule"] += 1
            return set(order[:k])
        tail = [i for i in order if jobs[i].d >= offset+B+1]
        if len(tail) == m:
            counts["empty_initial_cycle"] += 1
            return set(order[:(m+charge+1)//(charge+2)])
        S = choose(tail, offset+B, charge+1)
        pad = [i for i in order if i not in S][:k-len(S)]
        initial = S | set(pad)
        assert len(initial) == k
        for t in sorted({jobs[i].d+1 for i in order if jobs[i].d <= offset+B}):
            E = [i for i in order if jobs[i].d == t-1]
            choices = [i for i in E if jobs[i].optional and i not in initial]
            live = [i for i in order if jobs[i].d >= t and i not in initial]
            if not live:
                continue  # these rows already pass the joint-cap check
            for ext in combinations(choices, min(g, len(choices))):
                if cost(jobs, live+list(ext), t, q, B) <= C:
                    continue
                marks = [i for i in live if private(jobs[i], t, q, B)
                         > private(jobs[i], t-1, q, B)]
                assert len(marks) >= charge*(k+len(E))-(charge+1)*g+1
                assert not initial.intersection(E)
                assert len(pad) >= len(E) and k+len(E)-len(ext) < n
                result = S | set(pad[:-len(E)]) | set(E)
                assert len(result) == k and not result.intersection(marks)
                counts["exchange"] += 1
                counts["exchange_inside_tail"] += int(offset > 0)
                counts["exchange_with_protected_tail"] += int(bool(S))
                return result
        counts["padding_sufficient"] += 1
        return initial
    return choose(range(len(jobs)), 0, q)


def small_checks():
    counts = Counter()
    losses = Counter()
    def evaluate(jobs, q, B, g):
        C, k, safe, calls = literal_constraints(jobs, q, B, g)
        m = len(jobs)
        drop = exchange(jobs, q, B, g, C, counts)
        assert k <= price(m, q, g) and safe(drop)
        assert len(drop) <= price(m, q, g)
        counts["scenario_ticks"] += calls
        losses[k] += 1

    # Six kinds include crossing static user sets, singletons, delayed rises
    # and a survivor beyond a full cycle. The theorem permits crossings above.
    kinds = [Job((0, 1), 1, 1), Job((0, 2), 0, 1), Job((1, 2), 1, 2),
             Job((), 1, 3), Job((2,), 1, 4), Job((3,), 0, 6, False)]
    for m in range(2, 7):
        for jobs in combinations_with_replacement(kinds, m):
            for q, g in ((1, 1), (1, 2), (2, 1), (2, 3)):
                evaluate(jobs, q, 2, g)
                counts["census"] += 1
    rng = Random(121209)
    for j in range(1250):
        m = rng.randrange(2, 11)
        B = rng.randrange(2, 6)
        q = rng.randrange(1, 5)
        g = rng.randrange(1, min(m, 4)+1)
        jobs = []
        for i in range(m):
            pages = tuple(h for h in range(8) if rng.randrange(4) == 0)
            z = rng.randrange(B) if pages else rng.randrange(1, B)
            d = rng.randrange(1, B*3+2)
            jobs.append(Job(pages, z, d, rng.randrange(5) > 0))
        evaluate(jobs, q, B, g)
        counts["random"] += 1
    # A chain of deadline-specific additions is generated separately below.
    for m in range(2, 11):
        for q, B, g in product((1, 2, 4), (2, 3), range(1, m+1)):
            rows, C = chain(m, q, B, g)
            jobs = [Job(tuple(range(depth)), B-1, d) for count, depth, d in rows
                    for i in range(count)]
            cap, k, unused, calls = literal_constraints(jobs, q, B, g)
            assert cap <= C
            # In the zero-loss range the minimum joint cap may be below C.
            assert price(m, q, g) == k
            evaluate(jobs, q, B, g)
            counts["small_constructions"] += 1
    return dict(counts), {str(k): losses[k] for k in sorted(losses)}

def chain(m, q, B, g, common=0):
    """Build a chain witness, aiming for exactly the price at the root."""
    target = price(m, q, g)
    def grow(n, a, goal, tick):
        N = (n+a)//(a+1)
        if goal <= min(g, N):
            pop = [(N, 0, tick), (n-N, 0, tick+1)]
            return pop, max(n*a, min(g, n)*(a+1))
        # Favor larger cohorts to make direct symmetric enumeration practical.
        candidates = [e for e in range(1, min(goal, n//(a+1)+1))
                      if n-e >= 2 and (n-e)*(a+1) >= (a+2)*g
                      and goal <= N - max(0, e-g)
                      and goal-e <= bound(n-e, a+1, g)]
        e = max(candidates)
        suffix, C = grow(n-e, a+1, goal-e, tick+B)
        depth = suffix[0][1] + n - (a+1)*e
        assert depth+n*a == C
        return [(e, depth, tick)] + suffix, C
    rows, C = grow(m, q, target, 1)
    return [(n, v+common, d) for n, v, d in rows], C+common


def direct_chain(m, q, B, g, common=0):
    """All independent cohort counts, priced by union of nested paths.

    At each nominal deadline test the exact nominal and joint cap costs.
    A completion cohort retained in part may extend any eligible number
    through its next tick. Check every such number, including zero.
    """
    rows, C = chain(m, q, B, g, common)
    k = price(m, q, g)
    fanout = sum(n for n, depth, d in rows if depth)
    assert g != 1 or common or fanout <= max(0, k-1)
    def h(t):
        return q-1+(B-1+t+B-1)//B
    all_counts = [range(n+1) for n, v, d in rows]
    nominal_peak = 0
    joint_peak = 0
    for t in {tick for n, v, d in rows for tick in (d, d+1)}:
        for cap in (False, True):
            live = [(n, v) for n, v, d in rows if d+int(cap) >= t]
            total = sum(n for n, v in live)
            cost_at_t = max((v for n, v in live), default=0)
            cost_at_t += h(t) * (min(total, g) if cap else total)
            assert cost_at_t <= C
            if cap:
                joint_peak = max(joint_peak, cost_at_t)
            else:
                nominal_peak = max(nominal_peak, cost_at_t)
    best = [None]*(m+1)
    count = 0
    represented = 0
    for kept in product(*all_counts):
        count += 1
        weight = 1
        for (n, v, d), c in zip(rows, kept):
            weight *= comb(n, c)
        represented += weight
        peak = 0
        for j, (n, depth, d) in enumerate(rows):
            after = sum(kept[j+1:])
            later = max((rows[i][1] for i in range(j+1, len(rows)) if kept[i]), default=0)
            for extra in range(min(g, kept[j])+1):
                static = max(later, depth if extra else 0)
                peak = max(peak, static+h(d+1)*(after+extra))
        r = m-sum(kept)
        excess = max(0, peak-C)
        if best[r] is None or best[r] > excess:
            best[r] = excess
    assert represented == 2**m
    assert best.index(0) == k
    out = dict(m=m, q=q, B=B, budget=g, common_pages=common, C=C, loss=k,
               fanout=fanout, counts_checked=count, subsets_represented=represented,
               nominal_peak=nominal_peak, joint_peak=joint_peak,
               groups=[list(row) for row in rows], minimum_excess=best[:k+1])
    return out


def forced_exchanges():
    """Independent generated challenges where padding fails at the first row."""
    counts = Counter()
    for m in (17, 22, 31, 32, 45, 61, 84):
        for q, g in product((1, 2, 3), (1, 2, 3, 4)):
            k = bound(m, q, g)
            N = (m+q)//(q+1)
            if k == N:
                continue
            for e in {1, g, N+g-1-k}:
                B = 5
                depth = m-(q+1)*e
                # e can extend at tick 2. Some later jobs first gain at
                # tick 3. The tail has all equal deadlines B+1.
                width = depth+(q+1)*(min(e, g)-k)
                assert width > 0
                for lag in sorted({0, min(width-1, m//5)}):
                    jobs = ([Job(tuple(range(depth)), B-1, 1)]*e
                            + [Job((), B-2, B+1)]*lag
                            + [Job((), B-1, B+1)]*(m-e-lag))
                    cap = m*q+depth
                    assert g*(q+1)+depth <= cap
                    before = counts['exchange']
                    removed = exchange(jobs, q, B, g, cap, counts)
                    assert counts['exchange'] > before and len(removed) == k
                    assert set(range(e)).issubset(removed)
                    # Every retained job now has the same deadline. Check
                    # its exact load at every tick, including joint return.
                    keep = sorted(set(range(m))-removed)
                    for t in range(1, B+2):
                        assert cost(jobs, keep, t, q, B) <= cap
                        assert cost(jobs, [i for i, job in enumerate(jobs)
                                           if job.d >= t], t, q, B) <= cap
                    assert g*(q+2) <= cap
                    counts['cases'] += 1
                    counts['several_overruns'] += int(g > 1)
                    counts['staggered_rises'] += int(lag > 0)
    return dict(counts)


def run():
    formulas = compare_formulas()
    small, losses = small_checks()
    examples = [direct_chain(32, 1, 16, g) for g in (1, 2, 3, 4, 8, 12, 16, 17, 25)]
    examples.append(direct_chain(32, 1, 16, 1, 30))
    extra = Counter()
    for m in range(2, 18):
        for q in (1, 2, 3, 5):
            for g in range(1, m+1):
                check = direct_chain(m, q, 2, g)
                extra["instances"] += 1
                extra["counts_checked"] += check["counts_checked"]
                extra["subsets_represented"] += check["subsets_represented"]
    paths = Counter()
    for m in range(12, 105):
        for q in (1, 2, 3):
            rows, C = chain(m, q, 3, 1)
            jobs = [Job(tuple(range(v)), 2, d) for n, v, d in rows for i in range(n)]
            drop = exchange(jobs, q, 3, 1, C, paths)
            assert len(drop) == price(m, q, 1)
            for i, job in enumerate(jobs):
                if i in drop:
                    continue
                live = [j for j, other in enumerate(jobs)
                        if j not in drop and (j == i or other.d > job.d)]
                assert cost(jobs, live, job.d+1, q, 3) <= C
            paths["completed_instances"] += 1
    assert paths["exchange_with_protected_tail"] > 0
    assert paths["exchange_inside_tail"] > 0
    return dict(formulas=formulas, small=small, exact_loss_distribution=losses,
                symmetric_constructions=dict(extra), recursive_swaps=dict(paths),
                examples=examples, forced_swaps=forced_exchanges())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    result = run()
    assert result == json.loads(OUTPUT.read_text())
    print("PASS page-cycle recurrence, exact witnesses and simultaneous budgets")
