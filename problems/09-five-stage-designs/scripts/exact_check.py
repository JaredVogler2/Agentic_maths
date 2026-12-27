"""Exact lower bounds on terminal N and feasible EN upper bounds for PS-L066.
Python 3 standard library. The verifier is independent of find_witnesses.cpp.
"""
from fractions import Fraction
from math import comb


def boundary_envelope(null, n, pivot):
    """At fixed N, bound every cumulative futility cutoff by the loss budget.
    null is 20*p0, alternative = 20*p1. Both error budgets equal 1/10.
    All intermediate masses are integers, with total T=20**n per hypothesis.
    """
    alt = null + 3
    total = 20 ** n

    def weight(k, p):
        return p**k * (20-p)**(n-k)

    # For any path x, score(x) = D * w1(x) - L * w0(x).
    # For a feasible rejection event, its sum is at least (9D-L)T/10.
    D, L = weight(pivot, null), weight(pivot, alt)
    positive = [max(0, D*weight(x, alt) - L*weight(x, null)) for x in range(n+1)]
    available = sum(comb(n, x)*positive[x] for x in range(n+1))
    budget = available - (9*D-L)*total//10
    if budget < 0:
        # Even arbitrary rejection events fail, including those ignoring
        # any trailing observations. Hence all smaller horizons fail too.
        return None

    cap = []
    survivors = [1]
    for j in range(1, n+1):
        # A cutoff at j disallows every rejecting path with prefix <= cutoff.
        # Its excluded positive score cannot exceed the budget. Excluded
        # alternative mass also cannot exceed 10 percent.
        spent = alt_excluded = 0
        r = -1
        for k in range(j+1):
            for suffix in range(n-j+1):
                multiplicity = comb(j, k) * comb(n-j, suffix)
                spent += multiplicity * positive[k+suffix]
                alt_excluded += multiplicity * weight(k+suffix, alt)
            if spent > budget or 10*alt_excluded > total:
                break
            r = k
        cap.append(r)
        survivors = [a+b for a, b in zip([0]+survivors, survivors+[0])]
        survivors[:r+1] = [0]*(r+1)
    reject_null = sum(num * weight(x, null) for x, num in enumerate(survivors))
    return cap, Fraction(reject_null, total)


def evaluate(design, p):
    # Count surviving ordered binary histories directly. A path stops
    # when its cumulative successes do not exceed that stage's cutoff.
    alive = [1]
    n = 0
    en, reach = Fraction(0), Fraction(1)
    old = 0
    for r, end in design:
        assert end > n and 0 <= r-old <= end-n
        en += (end-n)*reach
        while n < end:
            alive = [x+y for x, y in zip([0]+alive, alive+[0])]
            n += 1
        alive[:r+1] = [0]*(r+1)
        old = r
        reach = Fraction(sum(u*p**j*(20-p)**(n-j) for j, u in enumerate(alive)), 20**n)
    return reach, en


def check(label, p, text):
    design = [tuple(map(int, pair.split('/'))) for pair in text.split()]
    assert len(design) == 5
    alpha, en = evaluate(design, p)
    power, _ = evaluate(design, p+3)
    assert alpha <= Fraction(1, 10) and power >= Fraction(9, 10)
    print(f'{label:<10} {text}  N={design[-1][1]}  alpha={float(alpha):.10f}  '
          f'power={float(power):.10f}  EN0={float(en):.10f}')
    print(f'  exact alpha={alpha}\n  exact power={power}\n  exact EN0={en}')
    return design[-1][1], en


def backward_check(p, n, pivot, caps, bound):
    """Alternative computation without prefix/suffix binomial coefficients.
    Propagate positive scores and alternative weights backward on the tree,
    then compute hitting probabilities directly under the null.
    """
    total = 20**n
    u, v = p, p+3
    ratio = Fraction(v, u)**pivot * Fraction(20-v, 20-u)**(n-pivot)
    masses = [v**i*(20-v)**(n-i) for i in range(n+1)]
    scores = [max(0, w-ratio*u**i*(20-u)**(n-i)) for i, w in enumerate(masses)]
    layers = []
    for j in range(n, 0, -1):
        layers.append((scores, masses))
        scores = [a+b for a, b in zip(scores, scores[1:])]
        masses = [a+b for a, b in zip(masses, masses[1:])]
    assert masses == [total]
    # For each j, accumulate across all length-j prefixes in increasing
    # success-count order. Pascal recursion gives the prefix multiplicities.
    ways = [1]
    for j, (scores_at_j, masses_at_j) in enumerate(reversed(layers), 1):
        ways = [a+b for a, b in zip(ways+[0], [0]+ways)]
        score_left, mass_left = scores[0], total
        for count, mult in enumerate(ways):
            score_left -= mult*scores_at_j[count]
            mass_left -= mult*masses_at_j[count]
            allowed = 10*score_left >= (9-ratio)*total and 10*mass_left >= 9*total
            assert allowed == (count <= caps[j-1])
    reject = [1]*(n+1)
    for cutoff in reversed(caps):
        reject[:cutoff+1] = [0]*(cutoff+1)
        reject = [(20-u)*a+u*b for a, b in zip(reject, reject[1:])]
    assert Fraction(reject[0], total) == bound


if __name__ == '__main__':
    # Fixed likelihood-ratio thresholds suffice for these exclusions.
    for p, n, pivot, previous in [(6, 68, 25, 25), (10, 71, 41, 40)]:
        assert boundary_envelope(p, n-1, previous) is None
        print(f'p0={p/20:.2f}, N<={n-1} excluded by negative budget at pivot {previous}')
        caps, bound = boundary_envelope(p, n, pivot)
        backward_check(p, n, pivot, caps, bound)
        assert 10*bound > 1
        print(f'N={n}, pivot={pivot}, maximum cutoffs in increasing time order (-1 = no stop)')
        print(caps)
        print(f'null rejection lower bound={float(bound):.12f} = {bound}')
    # The published references are from the PS-L066 transcription of Table S2.
    cases = [
        (6, 'minimax', '9/34 14/48 17/54 20/61 25/69', '6/27 10/37 15/50 19/59 25/69'),
        (10, 'minimax', '17/37 18/40 27/54 36/67 41/72', '10/26 17/38 26/52 33/63 41/72'),
        (8, 'EN0', '6/19 14/36 20/48 29/67 41/91', '6/20 11/30 18/44 27/62 39/86'),
        (10, 'EN0', '9/21 16/33 25/48 37/68 49/89', '8/19 16/33 27/52 37/68 48/87')]
    for p, objective, old, new in cases:
        print(f'\np0={p/20:.2f}, objective={objective}')
        n0, e0 = check('Table S2', p, old)
        n1, e1 = check('Witness', p, new)
        assert e1 < e0 and n1 <= n0
        print(f'EN0 reduction={float(e0-e1):.10f}')
