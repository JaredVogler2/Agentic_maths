"""Direct sum over demand and one-day arrivals at the initial empty state.
The finite expectation is evaluated in floating point without simulation.
"""
from math import comb, fsum
import itertools
import numpy as np
from inventory_m8 import Q, SIZES, PROB, MULT, cumulative_probs, order_rule


def demand_probabilities():
    r, p = SIZES[0], PROB[0]
    mass = [p**r]
    for k in range(1, 20):
        mass.append(mass[-1] * (k-1+r) * (1-p) / k)
    mass.append(1-fsum(mass))
    assert min(mass) > 0
    return mass


def expected(q, a, setup, expiry):
    # a is the probability that one arriving unit expires today.
    n = int(q)
    law = [comb(n, x) * a**x * (1-a)**(n-x) for x in range(n+1)]
    assert abs(fsum(law)-1) < 1e-12
    return fsum(pd * px * (setup*(n > 0) + max(n-d, 0) + 20*max(d-n, 0)
                            + expiry * max(x-d, 0))
                for d, pd in enumerate(demand_probabilities())
                for x, px in enumerate(law))


if __name__ == '__main__':
    print('setup,expiry,mult,best_q,best_cost,frozen_q,repaired_q,frozen_regret,repaired_regret')
    for setup, expiry, mult in itertools.product([10, 100], [5, 20, 80], MULT):
        cdf = cumulative_probs(mult)
        costs = [expected(q, cdf[q, 0], setup, expiry) for q in Q]
        best = int(np.argmin(costs))
        both = [int(order_rule(cdf, setup, expiry, bool(x))[0, 0, 0]) for x in (1, 0)]
        regrets = [costs[q] - costs[best] for q in both]
        print(setup, expiry, mult, best, f'{costs[best]:.8f}', *both,
              *(f'{g:.8f}' for g in regrets), sep=',')
