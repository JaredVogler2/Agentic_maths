"""PS-L064 m=8 initial, zero-continuation policy replay. Requires NumPy.
Reimplementation from INFORMSJoC/2023.0245 b9c4b01, src/m = 8/ADP.py.
For diagnostics only. No policy training or real-world recommendations.
"""
import csv
import itertools
import json
import sys
import numpy as np

M = 8
SIZES = np.array([3.497361, 10.985837, 7.183407, 11.064622, 5.930222, 5.473242, 2.193797])
MEANS = np.array([5.660569, 6.922555, 6.504332, 6.165049, 5.816060, 3.326408, 3.426814])
PROB = SIZES / (SIZES + MEANS)
Q = np.arange(21)
BASE = np.array([0.8, 1.4, 1.9, 2.3, 1.7, 1.2, 0.8])
SLOPE = np.array([-.03, -.04, -.05, -.06, -.07, -.08, -.09])
MULT = [0, 1, 2, 4, 8, 16]


def cumulative_probs(mult):
    # P(age=1) is the residual logit category. CDF indexed from oldest first.
    w = np.exp(BASE + mult * Q[:, None] * SLOPE)
    p = w / (1 + w.sum(axis=1, keepdims=True))
    return np.column_stack((1 - p.sum(axis=1), p)).cumsum(axis=1)


def order_rule(cdf, setup, expiry, frozen):
    # With b=0 only total stock and stock expiring today enter the objective.
    u = np.random.RandomState(2).random((100, 20))
    if frozen:
        u = u[M-1:M]  # Published loop reuses index i = m-1.
    arrivals_expiring = ((u[None, :, :] <= cdf[:, 0, None, None])
                         & (np.arange(20) < Q[:, None, None])).sum(axis=2)
    policy = np.zeros((7, 21, 21), dtype=int)
    for day in range(7):
        d = np.minimum(20, np.random.RandomState(1).negative_binomial(
            SIZES[day], PROB[day], size=100))
        rem = Q[:, None, None] + Q[None, :, None] - d
        common = (100 * setup * (Q > 0) + (rem.clip(min=0) + 20 * (-rem).clip(min=0)).sum(axis=2))
        loss = expiry * (Q[:, None, None] + arrivals_expiring - d).clip(min=0).sum(axis=2)
        # Infeasible actions receive infinite cost. Break ties toward smaller q.
        cost = common[:, None, :] + loss[None, :, :]
        cost = np.where(Q[:, None, None] + Q > 20, np.inf, cost)
        policy[day] = cost.argmin(axis=2)
    return policy


def replay(policy, cdf, setup, expiry, demand_seed=5, supply_seed=6):
    # Common streams for both rules. Each starts empty on day 0.
    rng = np.random.RandomState(demand_seed)
    demands = np.minimum(20, np.array([
        [rng.negative_binomial(SIZES[t % 7], PROB[t % 7]) for t in range(100)]
        for _ in range(100)]))
    u = np.random.RandomState(supply_seed).random((100, 100, 20))
    stock = np.zeros((100, M), dtype=int)  # age 1 through 8
    cost = np.zeros(100)
    for t in range(100):
        d = demands[:, t]
        q = policy[t % 7, stock.sum(axis=1), stock[:, 0]]
        cum = ((u[:, t, :, None] <= cdf[q, None, :])
               & (np.arange(20)[None, :, None] < q[:, None, None])).sum(axis=1)
        cum += stock.cumsum(axis=1)
        assert np.array_equal(cum[:, -1], stock.sum(axis=1) + q)
        assert cum[:, -1].max() <= 20
        rem = cum - d[:, None]
        cost += .95**t * (setup * (q > 0) + rem[:, -1].clip(min=0)
                          + 20 * (-rem[:, -1]).clip(min=0) + expiry * rem[:, 0].clip(min=0))
        stock[:, :-1] = np.diff(rem.clip(min=0), axis=1)
    return cost


if __name__ == "__main__":
    # Optional first argument is the published CSV in data/Figure EC.1/.
    expected = {}
    if len(sys.argv) > 1:
        with open(sys.argv[1], newline="") as source:
            for row in csv.DictReader(source):
                if row["Iteration"] == "0":
                    setup, _, _, expiry = json.loads(row["CS"])
                    mult = round(json.loads(row["Endog."])[7] / SLOPE[0])
                    expected[setup, expiry, mult] = float(row["Cost"])
        assert len(expected) == 36
    changes, shifts, errors = 0, [], []
    print("setup,expiry,multiplier,original_first_action,repaired_first_action,original_mean,repaired_mean")
    for setup, expiry, mult in itertools.product([10, 100], [5, 20, 80], MULT):
        cdf = cumulative_probs(mult)
        rules = [order_rule(cdf, setup, expiry, frozen) for frozen in (True, False)]
        a, b = [rule[0, 0, 0] for rule in rules]
        x, y = [replay(rule, cdf, setup, expiry).mean() for rule in rules]
        print(f"{setup},{expiry},{mult},{a},{b},{x:.6f},{y:.6f}")
        if expected:
            errors.append(abs(expected[setup, expiry, mult] - x))
        changes += int(a != b)
        shifts.append(y - x)
    if errors:
        print(f"Max absolute baseline discrepancy = {max(errors):.3g}", file=sys.stderr)
        assert max(errors) < 1e-9
    print(f"{changes} first actions changed. Lower simulated costs in {sum(s < -1e-9 for s in shifts)}, "
          f"higher in {sum(s > 1e-9 for s in shifts)}, unchanged in {sum(abs(s) <= 1e-9 for s in shifts)}.", file=sys.stderr)
