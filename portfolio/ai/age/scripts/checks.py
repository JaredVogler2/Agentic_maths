"""Independent exact checks of the cut, fluid, and noisy one-step statements."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import comb
from .model import (K, Model, Cut, tail, pad, allocation_from_tails, audit_step)


def initial(gamma, mode):
    if mode == 0:
        return [[x] for x in gamma]
    if mode == 1:
        return [[F(0)] * 6 + [gamma[0]], [gamma[1]]]
    return [[x/5, F(0), 2*x/5, F(0), 2*x/5] if k == 0 else
            [F(0), x/7, F(0), 4*x/7, F(0), 2*x/7] for k, x in enumerate(gamma)]


def fluid_checks():
    result = Counter()
    p = [F(1,4), F(1,2), F(3,4), F(9,10)]
    probs = [(x,x) for x in p] + [(p[i],p[j]) for i,j in [(0,2),(2,0),(1,2),(3,2),(2,3)]]
    costs = [((1, 1), (1, 1)), ((11, 5), (1, 1)), ((1, 4), (2, 1)), ((9, 1), (1, 2))]
    for mass, prob, frac, cost in product((F(1,4), F(2,5), F(2,3)), probs,
                                          (F(1,5), F(2,5), F(3,5), F(5,6)), costs):
        model = Model((mass, 1-mass), prob, frac, *cost)
        cut = Cut(model)
        result["models"] += 1
        result["all_unequal"] += int(prob[0] != prob[1])
        result["all_interior"] += int(cut.interior)
        result["short_condition" if cut.ok else "outside_short_condition"] += 1
        if cut.ok and prob[0] != prob[1]:
            result["short_heterogeneous"] += 1
        if cut.ok and cut.interior:
            result["short_interior"] += 1
        if cut.ok:
            result["max_short_horizon"] = max(result["max_short_horizon"], cut.L)
        for k in K:
            old = None
            for n in range(1, cut.L+6):
                cut.bellman_check(k, n)
                # Independently obtain W by equating successive renewal lines.
                def cycle(h):
                    active = model.expected(k, h)/model.p[k]
                    cost = sum(model.f(k, i) for i in range(1, h)) + active
                    length = h-1 + 1/model.p[k]
                    return cost/length, 1/(length*model.p[k])
                c1, r1 = cycle(n)
                c2, r2 = cycle(n+1)
                score = model.score(k, n)[0]
                assert (c2-c1)/(r1-r2) == score
                assert old is None or old < score
                old = score
                result["bellman_and_renewal_pairs"] += 1
        for mode in range(3):
            hist, D = initial(model.gamma, mode), F(0)
            pair = cut.envelope([pad(tail(z), cut.L) for z in hist], D)
            for block in range(2):
                start = (*pair, D)
                for elapsed in range(cut.L):
                    hist, D, pair = audit_step(cut, hist, D, start, elapsed)
                    result["allocation_steps"] += 1
                    if cut.ok:
                        result["short_steps"] += 1
                if cut.ok:
                    result["short_blocks"] += 1
    return dict(result)


def finite_checks():
    result = Counter()
    small = list(combinations_with_replacement(range(1,5), 2))
    probs = [(F(1,2), F(1,2)), (F(4,5), F(3,4))]
    for prob, slots, weight in product(probs, (1, 2, 3), ((1,1), (11,5))):
        model = Model((F(1,2), F(1,2)), prob, F(slots,4), weight)
        cut = Cut(model)
        assert cut.ok
        for a0, a1 in product(small, repeat=2):
            # Four individually labelled users give a separate transition engine.
            ages = a0 + a1
            def tails_of(values):
                return [[F(sum(x > j for x in row),4) for j in range(max(cut.L, max(values))+1)]
                        for row in (values[:2], values[2:])]
            def order(i):
                k, n = i//2, ages[i]
                return weight[k] * n * (1 + prob[k]*(n-1)/2), -k
            active = sorted(range(4), key=order, reverse=True)[:slots]
            flow = tuple(F(sum(i//2 == k for i in active),4) for k in K)
            origin = tails_of(ages)
            assert flow == allocation_from_tails(model, origin)
            D = flow[0] - cut.mu[0]
            low, high = cut.envelope(origin, F(0))
            assert cut.P*low <= D <= cut.P*high
            probability = F(0)
            mean = [[F(0)]*cut.L for k in K]
            result["states"] += 1
            for bits in product((0,1), repeat=slots):
                wins = {i for i,b in zip(active, bits) if b}
                pr = F(1)
                for i in active:
                    p = prob[i//2]
                    pr *= p if i in wins else 1-p
                nxt = tails_of(tuple(1 if i in wins else n+1 for i,n in enumerate(ages)))
                probability += pr
                noise = F(0)
                for k in K:
                    for j in range(cut.L):
                        x = origin[k][j]
                        y = x - prob[k]*min(x, flow[k])
                        innovation = nxt[k][j+1] - y
                        noise = max(noise, abs(innovation)/prob[k])
                        mean[k][j] += pr*innovation
                m, M = cut.envelope(nxt, D)
                assert low-noise <= m <= M <= high+noise
                if cut.L == 1:
                    assert cut.P*low-noise <= m <= M <= cut.P*high+noise
                result["labelled_outcomes"] += 1
            assert probability == 1 and not any(sum(mean, []))
    return dict(result)


def boundary_checks():
    # Transition law at the singular cut is binomial regardless of the age vector.
    m = Model((F(1,2), F(1,2)), (F(1,2), F(1,2)), F(2,3), (1, F(6,5)))
    c = Cut(m)
    assert c.H == (1,1) and not c.interior
    price = F(3,2)
    dual = []
    gaps = []
    for k in K:
        g = (m.f(k,1) + 2*m.expected(k,2) + 2*price)/3
        dual.append(g)
        gaps.extend([g-m.expected(k,2), m.expected(k,3)-g])
    assert min(gaps) == F(1,5)
    assert sum(dual)/2 - m.alpha*price == F(77,30)
    rows = []
    for N in (6, 12, 24, 48, 96, 192, 384, 768, 1536):
        n = N*2//3
        expected = F((n//2)*comb(n,n//2), 2**n)
        # Re-expand the binomial directly using a recurrence over all outcomes.
        count, total = 1, 0
        for j in range(n+1):
            total += abs(j-n//2)*count
            count = count*(n-j)//(j+1)
        assert F(total, 2**n) == expected
        lower = expected * min(gaps) / N
        # Separate interior example in the paper. This bounds the probability
        # of a nonzero action loss in one slot, not the expected loss itself.
        upper = F(sum(comb(N//2,j) for j in range(N//6)), 2**(N//2))
        rows.append({"N": N, "boundary_cost_lower_bound": f"{float(lower):.9e}",
                     "interior_error_probability_bound": f"{float(upper):.9e}"})
    return rows


def audit():
    return {"fluid": fluid_checks(), "finite": finite_checks(), "bounds": boundary_checks()}
