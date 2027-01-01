"""Exhaustive tests for the inspection prefix and the top-down comparison.

The adaptive Bellman recurrence uses only the remaining feasible routes.
Fixed permutations use a separate recurrence on all observed edge sets.
Costs and probabilities use integer counts and exact rational arithmetic.
Lengths use floating point solely to decide which prefix to test.
"""
import json
import math
from functools import lru_cache
from fractions import Fraction as F
from collections import Counter

D = 256
BITS = {1 << i: i for i in range(20)}


def positions(mask):
    while mask:
        bit = mask & -mask
        yield BITS[bit]
        mask -= bit


@lru_cache(None)
def shapes(n):
    # Canonical nested tuples. n counts edges and the empty tuple is a leaf.
    if not n:
        return ((),)
    acc = set()
    for budget in range(1, n + 1):
        for child in shapes(budget - 1):
            for rest in shapes(n - budget):
                acc.add(tuple(sorted((child,) + rest)))
    return tuple(sorted(acc))


def parents(shape):
    out = []
    def traverse(t, parent):
        for u in t:
            out.append(parent)
            traverse(u, len(out))
    traverse(shape, 0)
    return tuple(out)


def process(par, nums, counts):
    n = len(par)
    assert len(nums) == n and all(0 < a < D for a in nums)
    allbits = (1 << n) - 1
    mass = D**n
    children = [[] for _ in range(n + 1)]
    path = [0]
    for e, p in enumerate(par):
        children[p].append(e)
        path.append(path[p] | (1 << e))
    routes = tuple(sorted(path[i] for i, b in enumerate(children) if not b))
    degree = [len(c) for c in children]
    counts['supercritical'] += int(any(sum(nums[e] for e in c) > D for c in children))
    counts['high_degree'] += int(max(degree) > 2)
    counts['trees_and_laws'] += 1
    counts['assignments'] += 1 << n

    @lru_cache(None)
    def policy(routes):
        if not routes or not routes[0]:
            return (0, None)
        live = 0
        for r in routes:
            live |= r
        values = []
        for j in positions(live):
            bit = 1 << j
            passing = tuple(sorted(r & ~bit for r in routes))
            failing = tuple(r for r in routes if not r & bit)
            times = nums[j] * policy(passing)[0] + (D - nums[j]) * policy(failing)[0]
            assert times % D == 0
            values.append((mass + times // D, j))
        return min(values)

    def decide(passed, failed):
        return (any(r & passed == r for r in routes)
                or all(r & failed for r in routes))

    def survival(mask):
        return any(r & mask == r for r in routes)

    @lru_cache(None)
    def unresolved(prefix):
        if not prefix:
            return mass
        ans = 0
        bits = tuple(positions(prefix))
        passed = prefix
        while True:
            if not decide(passed, prefix ^ passed):
                weight = D**(n - len(bits))
                for j in bits:
                    weight *= nums[j] if (passed >> j) & 1 else D - nums[j]
                ans += weight
            if not passed:
                break
            passed = (passed - 1) & prefix
        return ans

    @lru_cache(None)
    def optimal(prefix):
        if not unresolved(prefix):
            return 0
        return unresolved(prefix) + min(optimal(prefix | (1 << j))
                                        for j in positions(allbits ^ prefix))

    adaptive = policy(routes)[0]
    fixed = optimal(0)
    assert mass <= adaptive <= fixed <= n * mass
    counts['adaptive_states'] += policy.cache_info().currsize
    counts['fixed_states'] += optimal.cache_info().currsize

    s = [F(1)] * (n + 1)
    effort = [0.] * n
    intensity = [F(0)] * (n + 1)
    for v in range(n, -1, -1):
        if children[v]:
            hits = [F(nums[j], D) * s[j+1] for j in children[v]]
            s[v] = 1 - math.prod(1-t for t in hits)
            intensity[v] = sum(hits)
            for j, t in zip(children[v], hits):
                effort[j] = math.log(intensity[v] / t)
    length = [0.]
    for j, p in enumerate(par):
        length.append(length[p] + effort[j])


    inputs = []
    total = trial_cost = failures = 0
    visits = [0]*n
    passed_visits = [0]*n
    for row in range(1 << n):
        success = survival(row)
        w = math.prod(nums[j] if (row >> j) & 1 else D-nums[j] for j in range(n))
        cur = routes
        paid = simulated = known = 0
        while cur and cur[0]:
            j = policy(cur)[1]
            bit = 1 << j
            paid += 1
            known |= bit
            if row & bit:
                cur = tuple(sorted(r & ~bit for r in cur))
            else:
                cur = tuple(r for r in cur if not r & bit)
            for k in positions(path[j+1]):
                b = 1 << k
                if not simulated & b:
                    simulated |= b
                    trial_cost += w*(D-nums[k])
                    visits[k] += w
                    if any(r & b and not (r & ~path[par[k]]) & ~row
                           for r in routes):
                        passed_visits[k] += w
                if not row & b:
                    break
        assert bool(cur) == success
        assert decide(simulated & row, simulated & ~row)
        witness = next((r for r in routes if r & ~(row & known) == 0), 0)
        assert not witness & ~simulated and bool(witness) == success
        # Q_e from (S1) using the original policy's actual tests.
        branch_mask = 0
        for j in positions(known):
            branch_mask |= path[j+1]
        touched = sum(1 << j for j in positions(branch_mask)
                      if not path[par[j]] & ~row)
        assert touched == simulated
        assert (touched & ~row).bit_count() <= paid
        inputs.append((row, success, w, witness))
        total += paid*w
        if not success:
            failures += w

    assert total == adaptive and trial_cost <= D*adaptive
    assert 1 - F(failures, mass) == s[0]
    for j in range(n):
        assert D*passed_visits[j] == visits[j]*nums[j]*s[j+1]
        counts['exposure_independence'] += 1

    @lru_cache(None)
    def append_cost(start, block):
        cost = 0
        for j in positions(block):
            cost += unresolved(start)
            start |= 1 << j
        return cost

    def failure_prefix(m, limit):
        forced = sum(1 << j for j in range(n) if (D-nums[j])*2*m < D)
        # Contract paths and discard descendants of contracted leaves.
        remain = {r & ~forced for r in routes}
        minimal = [r for r in remain if not any(q != r and not q & ~r for q in remain)]
        kept = 0
        for r in minimal:
            kept |= r
        counts['forced_cases'] += int(bool(forced))
        counts['always_true_cases'] += int(0 in minimal)
        parent = {}
        graph = {-1:[]}
        for j in positions(kept):
            k = (path[par[j]] & kept).bit_length()-1
            parent[j] = k
            graph[k].append(j)
            graph[j] = []

        # Recursion on the contracted tree. All arithmetic is exact.
        z = F(m, m+1)
        tilted = {}
        edge_prob = {}
        for v in reversed(list(graph)):
            tilted[v] = int(bool(graph[v]))
            for j in graph[v]:
                a = F(nums[j], D)
                branch = (1-a)*z + a*tilted[j]
                edge_prob[j] = a*tilted[j]/branch
                assert 0 <= edge_prob[j] <= a
                tilted[v] *= branch
            assert tilted[v] <= z
        reach = {-1:F(1)}
        for j, v in parent.items():
            reach[j] = reach[v]*edge_prob[j]

        # Direct comparison over the full, uncontracted probability space.
        # Multiply the weighted mass by (m+1)^n to keep integer weights.
        den = (m+1)**n
        H = truncated = Z = moment = 0
        arrived = {v:0 for v in graph}
        for row, success, w, _ in inputs:
            if success or survival(row | forced):
                continue
            H += w
            visited = [-1] + [j for j in parent if not (path[j+1] & kept) & ~row]
            B = sum(1 for v in visited for j in graph[v] if not row & (1 << j))
            assert B >= 1
            truncated += min(B, m)*w
            weight = m**B*(m+1)**(n-B)*w
            moment += weight*B
            Z += weight
            for v in visited:
                arrived[v] += weight
        assert (failures-H)*2*m <= adaptive
        assert truncated <= 2*adaptive
        assert moment <= den*truncated
        assert m*(den*H-Z) <= den*truncated
        assert Z == tilted[-1]*mass*den
        assert all(arrived[j] == Z*reach[j] for j in graph)
        assert moment == sum(arrived[v]*(1-edge_prob[j]) for j,v in parent.items())
        counts['weighted_contexts'] += len(graph)
        prefix = sum(1 << j for j,v in parent.items()
                     if arrived[v] >= mass*den*math.exp(-limit))
        assert prefix.bit_count()*mass <= 4*m*adaptive*math.exp(limit)
        return prefix, forced, parent, arrived, den

    # Test the asymptotic cutoff and three different finite cutoffs.
    min_cost = None
    for T in (math.log(n)/3, 1.4, 2.5, 4.7):
        m = max(1, math.ceil(T*T))
        first, forced, parent, arrived, den = failure_prefix(m,T)
        last = sum(1 << j for j in range(n) if
                   length[j+1] <= T and path[j+1].bit_count() <= m)
        crossing = [j for j in range(n) if not (1 << j) & last
                    and not path[par[j]] & ~last]
        prefix = first | last
        assert last.bit_count() <= m*math.exp(T)
        below = [sum(1 << k for k in range(n) if path[k+1] & (1 << j))
                 for j in crossing]
        blocks = tuple(b & ~prefix for b in below)
        assert sum(b.bit_count() for b in below) + last.bit_count() == n
        assert sum(blocks) + prefix == allbits
        counts['prefixes'] += 1
        counts['orders_averaged'] += math.factorial(len(blocks))

        @lru_cache(None)
        def total_over_orders(used, todo):
            if not todo:
                return 0
            mult = math.factorial(len(todo)-1)
            return sum(mult * append_cost(used, b)
                       + total_over_orders(used | b, todo[:j]+todo[j+1:])
                       for j, b in enumerate(todo))
        avg = F(total_over_orders(prefix, blocks), math.factorial(len(blocks)))
        expected = append_cost(0, prefix) + avg
        assert expected >= fixed
        weighted_term = failed_mass = 0
        for row, success, w, witness in inputs:
            if decide(prefix & row, prefix & ~row):
                continue
            if success:
                K = sum(any(r & (1 << j) and r & ~row == 0 for r in routes)
                        for j in crossing)
                assert 1 <= K <= len(blocks)
                assert sum(bool(witness & (1 << j)) for j in crossing) == 1
                weighted_term += F(w, K)
                counts['still_open_successes'] += 1
            else:
                failed_mass += w
                if not survival(row | forced):
                    # There must be an untested cut edge whose parent was
                    # reached but has small weighted reach mass.
                    assert any(not (row & (1 << j)) and
                               not (path[par[j]] & ~(row | forced)) and
                               not ((1 << j) & first) and
                               0 < arrived[v] < mass*den*math.exp(-T)
                               for j,v in parent.items())
                    counts['weighted_witnesses'] += 1
                counts['still_open_failures'] += 1
        assert avg <= n*(failed_mass + weighted_term)
        assert unresolved(prefix) >= failed_mass + weighted_term
        if min_cost is None or expected < min_cost:
            min_cost = expected
        total_over_orders.cache_clear()

    answer = dict(adaptive=str(F(adaptive, mass)), fixed=str(F(fixed, mass)),
                  weighted_charge=str(F(trial_cost, D*mass)), best_tested=str(min_cost / mass))
    policy.cache_clear()
    unresolved.cache_clear()
    optimal.cache_clear()
    append_cost.cache_clear()
    return answer


def audit():
    counts = Counter()
    samples = []
    bases = [(128,), (16, 48, 112, 128, 64, 96, 32),
             (255, 254, 5, 1, 239, 252, 101), (211, 247, 157, 253, 43, 203, 251)]
    for n in range(1,8):
        assert len(shapes(n)) == (0,1,2,4,9,20,48,115)[n]
        for tree in shapes(n):
            par = parents(tree)
            counts['shapes'] += 1
            for b in bases:
                process(par, tuple(b[i%len(b)] for i in range(n)), counts)
    extra = Counter()
    for par in ((0,0,0,1,1,1,2,2,2,3,3,3), (0,0,0,0,4,4,6,6,6,9)):
        for base in bases:
            nums = tuple(base[i % len(base)] for i in range(len(par)))
            result = process(par, nums, extra)
            samples.append(dict(parent=list(par), probabilities_over_256=list(nums), **result))
    return dict(enumeration=dict(counts), larger=dict(extra), samples=samples)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Use assertions for this verification.")
    print(json.dumps(audit(), sort_keys=True, indent=2))
