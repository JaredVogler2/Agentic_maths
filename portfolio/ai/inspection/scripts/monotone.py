"""Deterministic checks of the monotone DNF construction, stdlib Python 3.10+."""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb
import json
import random


def small_instances():
    rng = random.Random(20270101)
    inputs = triples = all_zero = support = models = 0
    for m,n,r,w in ((4,5,2,2), (5,6,3,2), (6,6,2,3)):
        for trial in range(3):
            k = m//2
            designs = {}
            terms = []
            for picked in combinations(range(m), k):
                labels = rng.sample(range(n), r*w)
                rows = [labels[i*w:(i+1)*w] for i in range(r)]
                controls = sum(1 << i for i in picked)
                designs[controls] = [sum(1 << i for i in row) for row in rows]
                for data in product(*rows):
                    terms.append(controls | (sum(1 << i for i in data) << m))
            assert len(set(terms)) == comb(m,k)*w**r
            models += 1
            seen = set()
            for x in range(1 << m):
                eligible = [u for u in designs if u & x == u]
                def evaluate(y):
                    return any(all(y & row for row in designs[u]) for u in eligible)
                for y in range(1 << n):
                    z = x | (y << m)
                    truth = evaluate(y)
                    inputs += 1
                    assert truth == any(z & mask == mask for mask in terms)
                    if truth:
                        for j in range(m+n):
                            if not any((z & ~(1 << j)) & mask == mask for mask in terms):
                                seen.add(j)
                for s in range(1 << n):
                    possible = any(all(s & row for row in designs[u]) for u in eligible)
                    for y in range(1 << n):
                        triples += 1
                        if not possible:
                            assert not evaluate(y & s)
                            if evaluate(y):
                                all_zero += 1
            assert len(seen) == n+m
            support += len(terms)
    return dict(designs=models, expanded_terms=support, complete_inputs=inputs,
                control_data_prefix_triples=triples, unresolved_true=all_zero)


def coverage():
    checks = row_masks = 0
    for n in range(4,17):
        for r,w in product(range(1,5),repeat=2):
            if r*w > n:
                continue
            # Uniform S is equivalent to a uniform sample of labels on fixed rows.
            counts = [0]*(n+1)
            rows = [((1 << w)-1) << (j*w) for j in range(r)]
            for s in range(1 << n):
                row_masks += 1
                if all(s & row for row in rows):
                    counts[s.bit_count()] += 1
            for size, value in enumerate(counts):
                by_ie = sum((-1)**i*comb(r,i)*comb(n-i*w,size) for i in range(r+1))
                assert value == by_ie
                avoid = max(0, 1-F(size, n-r*w+1))
                assert F(value, comb(n,size)) <= (1-avoid**w)**r
                checks += 1
    return dict(mask_checks=row_masks, hypergeometric_bounds=checks)


def scales():
    # Symbolic sizes. D <= 2**log_D_bound, no expansion of the huge formulas.
    assert F(63,64)**80 > F(1,8)
    assert F(3,5)**4 < F(1,4)
    sizes = []
    for j in (80,100,120,160,200,240):
        w = 4*j
        r = 1 << (3*j//4)
        sqrt_m = 1 << (j//2)
        threshold = 1 << (3*j//5)
        log_D_bound = (j+1)*(sqrt_m+1)
        # Either m=2^j exactly or a scale test at that m. The lead estimates
        # use m-log2(n) >= r/2, valid for the paper's m once m <= 2*log2(n).
        assert 2*(5+log_D_bound) < threshold
        assert r//2 > 4+log_D_bound
        assert r*F(63,64)**w >= threshold
        assert r*F(3,5)**w < F(1,2)
        assert r*w < (1 << j)
        sizes.append(j)
    return dict(tested_log2_m=sizes)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    print(json.dumps(dict(toy=small_instances(), coverage=coverage(), scales=scales()),
                     sort_keys=True, indent=2))
