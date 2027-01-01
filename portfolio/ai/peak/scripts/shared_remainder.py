"""Stress the exceptional-row comparison with integer lower envelopes.

Generated schedules use compressed late groups. Their labels and measurements
are synthetic. No inference runtime, model weights or external data are used.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
import json
from math import ceil
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "evidence/sharing/remainder.json"
Y = 64


def envelopes():
    """How little mass could make all splits fail? Round the required
    ordinates down, keep only the smallest nonincreasing envelope, and
    compare it with the mass budget. Test even a smaller value of L.
    """
    trials = 0
    minimum = None
    for K, A in product((128, 130, 189, 256, 511, 1024, 2048, 4096, 10000),
                        (2, 3, 17, 128, 1000, 10000000)):
        # floor(log2(x))/2 <= log(x) for x >= 1.
        L = 128+64*(min(K, A+1).bit_length()-1)
        for delta in (Fraction(0), Fraction(1, 2*A+2), Fraction(1, A+1),
                      Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
            alpha = min(Fraction(1), (A+1)*delta)
            rho = 1/(1-delta)  # highest possible rho at this mass
            for n in (0, 1, (K-1)//32):
                T = n*Y
                u = K-n
                height = total = 0
                floor_credit = int(T/rho)
                for j in range(u, 31, -1):
                    den = j*alpha.denominator
                    floor_value = u-j+L-(8*K*alpha.numerator+den-1)//den
                    assert floor_value > 0
                    height = max(height, floor_value + floor_credit)
                    total += height
                total += 32*height
                avail = (1-delta)*K*K/2
                assert total > avail
                diff = int(total-avail)
                if minimum is None or minimum[0] > diff:
                    minimum = (diff, K, A, str(delta), n)
                trials += 1
    return dict(cases=trials, least_excess=list(minimum))


def schedule(K, g, D, q, P, stages, wide, counts):
    """A sequence of aligned release spikes ending at an exceptional row.

    Every group in a release cohort has D users. The standing final jobs
    are stored by count. All cohorts have a common private remainder B-1,
    with release ticks 2, 2+B, ... where every survivor gains a page.
    """
    c = g*((q+1)*D+P)
    m = K*K*c//2
    h = (K+3)//4
    lengths = [2]*stages + [g*h*(2 if wide else 1)]
    heights, populations = [], []
    live = m
    for i, count in enumerate(lengths):
        e = D*count
        b = live-e
        lost = b-(q+i)*e
        high, r = divmod(lost, count)
        row = [high+1]*r+[high]*(count-r)
        assert row[-1] >= P
        heights.append(row)
        populations.append(e)
        live = b
    final = live
    def clusters(n):
        return (n+D-1)//D
    C = q*m+sum(map(sum, heights))+P*clusters(final)
    active, remaining = m, sum(map(sum, heights))+P*clusters(final)
    for i, (e, row) in enumerate(zip(populations, heights)):
        assert active*(q+i)+remaining == C
        active -= e
        remaining -= sum(row)
        assert active*(q+i+1)+remaining == C
        # At every mixed row any g jobs have private charge q+i+1
        # per job and no more static pages than the preceding full set.
        assert g*(q+i+1)+remaining+sum(row) <= C
    assert g*(q+len(lengths))+P*min(g, clusters(final)) <= C
    def blocks(i):
        row = heights[i]
        return [sum(v-P for v in row[j:j+g]) for j in range(0, len(row), g)]
    i = stages
    price = blocks(i)
    assert 4*sum(v > Y*c for v in price) >= K
    At = Fraction((q+i+1)*D+P, D)
    rho = At*D*g/c
    y = [Fraction(v, c*rho) for v in price]+[Fraction(0)]*(K+1)
    alpha = min(Fraction(1), Fraction(sum(m-sum(populations[:j+1])
                                      for j in range(i)), 2*m))
    if y[h] <= Fraction(K, 4):
        j = h
        counts["small_tail"] += 1
    else:
        def objective(j):
            return j+y[j]+8*alpha*K/j
        j = min(range(32, K+1), key=objective)
        # A tighter numerical check for these particular profiles.
        assert objective(j) <= K+64
        counts["large_tail"] += 1
    remove = [0]*len(heights)
    remove[i] = min(j*g, len(heights[i]))
    credit = sum(price[:j])
    late = ceil((g*(q+i+1)+(2*g+1)*P+c*rho*y[j])/At)
    assert late <= final
    for i in range(stages-1, -1, -1):
        values = blocks(i)
        large = [v for v in values if v > Y*c+credit]
        remove[i] = min(len(heights[i]), len(large)*g)
        counts["earlier_large_blocks"] += len(large)
        credit += sum(large)
    # Terminal latest jobs can be chosen from the final standing groups,
    # overlapping the earlier prescription that was set aside.
    omit_final = max(late, (3*Y+3)*g*D)
    assert omit_final <= final
    kept = [row[j:] for row, j in zip(heights, remove)]
    # Price actual shared-page unions. Each active group costs its full
    # height and each extending job can restore at most one absent branch.
    for i, row in enumerate(kept):
        later = kept[i+1:]
        tail = final-omit_final
        n = tail + D*sum(map(len, later))
        static = P*clusters(tail)+sum(map(sum, later))
        spikes = sum(row[:g])
        cost = static+spikes+(n+min(g, D*len(row)))*(q+i+1)
        assert cost <= C
    counts["aligned_cohorts"] += 1
    counts["jobs_represented"] += m
    counts["more_than_one_extension"] += int(g > 1)
    counts["terminal_group_rule"] += int(P >= D*q)
    return dict(m=m, K=K, budget=g, D=D, q=q, P=P, stages=stages,
                first_removed_blocks=j, omitted=omit_final+D*sum(remove),
                nominal_peak=C)


def run():
    counts = Counter()
    examples = []
    for K, g, D, q, stages, wide in product((128, 256, 512), (1, 2, 5),
                                            (1, 3), (1, 3), (0, 1, 3), (False, True)):
        for P in (0, 2*D*q):
            test = schedule(K, g, D, q, P, stages, wide, counts)
            if K == 256 and g == 2 and D == 3 and q == 1 and stages == 3:
                examples.append(test)
    assert counts["small_tail"] and counts["large_tail"] and counts["earlier_large_blocks"]
    return dict(envelopes=envelopes(), compressed_profiles=dict(counts), examples=examples)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    assert run() == json.loads(OUTPUT.read_text())
    print("PASS bounded remainder, integer envelopes and compressed release spikes")
