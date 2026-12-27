"""Exploratory evaluation on ten new paired streams, policies held fixed.
Path generation and cost conventions from inventory_m8. No retraining.
"""
import itertools
import numpy as np
from inventory_m8 import MULT, cumulative_probs, order_rule, replay

print("setup,expiry,multiplier,mean_paired_change,path_se,lower_batches")
for setup, expiry, mult in itertools.product([10, 100], [5, 20, 80], MULT):
    cdf = cumulative_probs(mult)
    rules = [order_rule(cdf, setup, expiry, frozen) for frozen in (True, False)]
    deltas = []
    for seed in range(100, 120, 2):
        x, y = [replay(rule, cdf, setup, expiry, seed, seed+1) for rule in rules]
        deltas.append(y-x)
    delta = np.array(deltas)
    assert delta.shape == (10, 100)
    se = delta.std(ddof=1) / np.sqrt(delta.size)
    print(f"{setup},{expiry},{mult},{delta.mean():.6f},{se:.6f},{(delta.mean(axis=1) < 0).sum()}")
