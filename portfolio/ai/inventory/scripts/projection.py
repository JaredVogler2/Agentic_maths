"""Independent exact demand-tree replay of Theorem 4 projection targets, Python 3.10+."""
from collections import Counter
from fractions import Fraction as F
import json

law = ((1, 1), (2, 1), (66, 38))
mu, cap = F(2511, 40), F(73, 36)


def conditional(initial, old, pipe):
    # Advance both policies on identical demand realizations, then aggregate.
    weights = Counter({(initial, old): 1})
    for q in pipe:
        branch = Counter()
        for (j, b), count in weights.items():
            for d, w in law:
                branch[max(0, j+q-d), max(0, b+2-d)] += count*w
        weights = branch
    den = 40**len(pipe)
    assert sum(weights.values()) == den
    return [(j, b, F(w, den)) for (j, b), w in weights.items()]


def replay(lead, horizon=10):
    m0 = sum(w*b for j, b, w in conditional(0, 0, (2,)*lead))
    target = 2+m0
    # The initial constant inventory is varied to stress the old-stock estimates.
    states = {(0, b, (0,)*lead) for b in (0, 1, 3, 64, 65, 130)}
    signs = Counter()
    max_up_weight = 0
    for _ in range(horizon):
        nxt = set()
        for j, b, pipe in states:
            joint = conditional(j, b, pipe)
            jbar = sum(w*x for x, y, w in joint)
            bbar = sum(w*y for x, y, w in joint)
            q = target-jbar
            assert 0 <= q <= target <= cap
            up, down = max(0, q-2), max(0, 2-q)
            signs["above" if up else "below" if down else "equal"] += 1
            assert sum(w*abs(q+x-2-y) for x, y, w in joint) >= bbar-m0 >= 0
            assert up <= sum(w*max(y-x, 0) for x, y, w in joint)
            if up:
                vbar = sum(w*(x+66-mu)/(mu-target) for x, y, w in joint)
                max_up_weight = max(max_up_weight, vbar)
                assert jbar < F(1, 36) and vbar < F(54, 1000)
            if down:
                excess = 0 if b <= 2*lead else 2*b*F(3, 50)**lead*F(11, 10)**b/37
                assert down*(1+bbar)/37 <= down*F(9, 296)+excess
            for d, _w in law:
                nxt.add((max(0, j+pipe[0]-d), max(0, b+2-d), pipe[1:]+(q,)))
        states = nxt
    assert min(signs["above"], signs["below"]) > 0
    return dict(lead=lead, periods=horizon, target=str(target),
                number_of_order_decisions=sum(signs.values()), signs=signs,
                max_upper_amplification=float(max_up_weight))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    print(json.dumps([replay(lead) for lead in range(1, 5)], indent=2, sort_keys=True))
