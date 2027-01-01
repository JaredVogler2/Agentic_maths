"""Small finite checks of the proof for fewer positive terms than labels.

Run with Python >= 3.10. All probability comparisons use integer counts.
These controls check finite proof ingredients.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from random import Random
import json


def bits(mask):
    while mask:
        b = mask & -mask
        yield b
        mask -= b


def union(terms):
    mask = 0
    for term in terms:
        mask |= term
    return mask


def value(terms, x):
    return any(x & t == t for t in terms)


def path_mask(terms, x):
    # A deterministic adaptive tree. Pick a most frequent remaining label
    # among terms which could still succeed. Ties use the highest index.
    mask = 0
    while True:
        live = [t & ~mask for t in terms if not t & mask & ~x]
        if not live or 0 in live:
            return mask
        b = max(bits(union(live)), key=lambda bit: (sum(bool(t & bit) for t in live), bit))
        mask |= b


def four_label_examples():
    live = list(range(1, 16))
    for size in range(1, 7):
        for terms in combinations(live, size):
            if not any(t & u in (t, u) for t, u in combinations(terms, 2)):
                yield terms


def labels(t):
    # Deliberately use a fixed order different from the adaptive tie break.
    return tuple(bits(t))


def check(n, terms, cases):
    m = len(terms)
    full = (1 << n) - 1
    size = 1 << n
    f = [value(terms, x) for x in range(size)]
    path = [path_mask(terms, x) for x in range(size)]
    cost = sum(p.bit_count() for p in path)
    assert all(f[x & t] == f[x | (full ^ t)] for x, t in enumerate(path))
    out = Counter(formulas=1)
    levels = [union(g[k] for g in map(labels, terms) if k < len(g)) for k in range(n)]
    for seed, D, W, r in cases:
        H = seed
        while True:
            remaining = [t for t in terms if (t & H).bit_count() < W]
            q = next((b for b in bits(full ^ H) if sum(bool(t & b) for t in remaining) > D), 0)
            if not q:
                break
            H |= q
        assert (H ^ seed).bit_count() * (D+1) <= m * W
        deg = Counter(q for t in remaining for q in bits(t & ~H))
        assert max(deg.values(), default=0) <= D
        info = [(t, t & H, t & ~H, sum(labels(t & ~H)[:r])) for t in remaining]
        start = H | union(row[3] for row in info)
        assert (start ^ H).bit_count() <= m*r
        saturated = [t & H for t in terms if (t & H).bit_count() >= W]
        counts = Counter()
        control_groups = {}
        unresolved = [0] * (n+1)
        residual = 0
        for x in range(size):
            passed = big = False
            y = x & H
            sat = value(saturated, y)
            counts['sat'] += sat
            if not f[x]:
                live = [tup for tup in info if tup[1] & y == tup[1]]
                g = len(live)
                assert g <= D * path[x].bit_count()
                passed = any(ls.bit_count() == r and ls & x == ls for t,c,data,ls in live)
                counts['false_pass'] += passed
                counts['false_live'] += g
                group = control_groups.setdefault(y, [0,0])
                group[0] += passed
                group[1] += g
            else:
                big = any(data.bit_count() > r and t & x == t and path[x] & data
                          for t,c,data,ls in info)
                counts['large_touch'] += big
            tested = start
            for k in range(n+1):
                if f[x & tested] == f[x | (full ^ tested)]:
                    break
                assert k < n
                assert any(t.bit_count() > k and t & ~tested and not t & tested & ~x
                           for t in terms)
                if k == 0:
                    assert sat or (passed if not f[x] else big)
                unresolved[k] += 1
                residual += (levels[k] & ~tested).bit_count()
                tested |= levels[k]
        for hits, live_count in control_groups.values():
            assert (hits << r) <= live_count
        assert counts['false_live'] <= D * cost
        assert (counts['false_pass'] << r) <= counts['false_live']
        assert (counts['large_touch'] << r) <= D * cost
        assert (counts['sat'] << W) <= m * size
        for k, u in enumerate(unresolved):
            assert (u << k) <= m * size
        assert (residual << W) <= (m * W * unresolved[0] << W) + 2 * m * m * size
        out.update(parameter_cases=1, assignments=size, unresolved_after_lists=unresolved[0],
                   false_live_passing_lists=counts['false_pass'], successful_large_touches=counts['large_touch'],
                   control_cells=len(control_groups), remaining_round_queries=residual,
                   saturation_cases=bool(saturated), greedy_addition_cases=H != seed)
    return out


def optima(terms,n):
    """Return exact expectations multiplied by 2^n for both order classes."""
    full=(1<<n)-1
    truth=[value(terms,x) for x in range(full+1)]

    def unresolved(observed,ones):
        return truth[ones] != truth[ones | (full ^ observed)]

    # Every completion of an observed state is equally likely. A next test
    # charges one unit for each completion and then splits the completions.
    @lru_cache(None)
    def adaptive(observed,ones):
        if not unresolved(observed,ones):
            return 0
        left=full ^ observed
        return (1<<left.bit_count())+min(
            adaptive(observed|v,ones)+adaptive(observed|v,ones|v)
            for v in bits(left))

    # A fixed order pays the unconditional mass still unresolved at this
    # set. Add one variable without using its outcome in the choice.
    @lru_cache(None)
    def fixed(observed):
        if observed==full:
            return 0
        live=sum(unresolved(observed,x & observed) for x in range(full+1))
        return live+min(fixed(observed|v) for v in bits(full ^ observed))

    ans=fixed(0),adaptive(0,0)
    fixed.cache_clear()
    adaptive.cache_clear()
    return ans


def padding():
    out=Counter()
    for terms in four_label_examples():
        f,a=optima(terms,4)
        assert f>=a>=16
        for extra in (1,2,3):
            t=(1<<extra)-1
            augmented=terms+(t<<4,)
            F,A=optima(augmented,4+extra)
            assert F>=A and A>=16<<extra
            # F >= (1-2^-extra) f and A <= a + 2*(1-2^-extra).
            assert F>=t*f
            assert A<=(a<<extra)+32*t
            out.update(cases=1,adaptive_savings=A<(a<<extra),
                       fixed_savings=F<(f<<extra))
    return dict(out)


def main():
    result = Counter()
    for terms in four_label_examples():
        cases = product(range(16), (1,2), (1,2), (1,2))
        result.update(check(4, terms, cases))
    assert result['formulas'] == 166
    small = dict(result)
    rng = Random(16371)
    stress = Counter()
    for i in range(48):
        n = rng.randint(7,11)
        size = 1 << n
        # Include redundant terms, repeated terms and very long terms.
        terms = [rng.randrange(1,size) for j in range(rng.randint(2,3*n))] + [size-1]
        cases = [(rng.randrange(1 << rng.randint(0,n)), rng.randint(1,8),
                  rng.randint(1,n), rng.randint(1,n//2)) for j in range(6)]
        stress.update(check(n, terms, cases))
    return dict(exhaustive_four_label=small, overlapping=stress, padding=padding())


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O')
    print(json.dumps(main(), sort_keys=True, indent=2))
