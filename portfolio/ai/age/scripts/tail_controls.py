"""Exact checks for the two noisy classes at the summability boundary.

The tagged-user law is reconstructed in two ways. A direct enumeration deletes
paths that reset the tag. A forced simulation leaves the tag in place and tracks
its idle slots for the likelihood correction. No study model code is imported.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb
import json


N, M = 6, 4
CLASS = (0, 0, 0, 1, 1, 1)
P = (F(1, 2), F(3, 4))
Q = tuple(1 - p for p in P)
G = (F(73, 50), F(3))
PRICE = F(2)
JREL = F(269, 300)
DEN = 4**M


@lru_cache(None)
def cost(k, n):
    return Q[k]**(-n) / ((n + 2) * (n + 3))


@lru_cache(None)
def total(k, n):
    return sum((cost(k, j) for j in range(1, n + 1)), F(0))


@lru_cache(None)
def geometric_mean(k, n):
    return P[k] * Q[k]**(-n) / (n + 2)


@lru_cache(None)
def score(k, n):
    return P[k] * (n * geometric_mean(k, n + 1) - total(k, n))


@lru_cache(None)
def bias(k, n):
    if n <= (3, 1)[k]:
        return (n - 1) * G[k] - total(k, n - 1)
    return (geometric_mean(k, n) + PRICE - G[k]) / P[k]


def loss(k, n, take):
    active = PRICE - P[k] * bias(k, n + 1)
    return max(F(0), active if take else -active)


@lru_cache(50000)
def actions(v):
    # Class 1 first at equal scores, then increasing label.
    return tuple(sorted(range(N), key=lambda j: (-score(CLASS[j], v[j]), j))[:M])


def transitions_direct(v, tag, other):
    chosen = actions(v)
    for flags in product((0, 1), repeat=M):
        nxt = [x + 1 for x in v]
        mass = 1
        for who, ok in zip(chosen, flags):
            num = 4 if who == other else (2 if CLASS[who] == 0 else 1)
            if ok:
                if who in (tag, other):
                    mass = 0
                    break
                nxt[who] = 1
                num = 4 - num
            mass *= num
        if mass:
            yield tuple(nxt), mass


def transitions_forced(v, tag, other):
    chosen = set(actions(v))
    states = {(): 1}
    for who, k in enumerate(CLASS):
        if who not in chosen:
            opts = ((v[who] + 1, 1),)
        elif who in (tag, other):
            opts = ((v[who] + 1, 4),)
        elif k == 0:
            opts = ((v[who] + 1, 2), (1, 2))
        else:
            opts = ((v[who] + 1, 1), (1, 3))
        states = {hist + (x,): mass * w for hist, mass in states.items()
                  for x, w in opts}
    return states


def direct_update(law, tag, other):
    nxt = defaultdict(int)
    for v, p in law.items():
        for w, q in transitions_direct(v, tag, other):
            nxt[w] += p * q
    return nxt


def forced_update(law, tag, other):
    nxt = defaultdict(int)
    for (v, miss), p in law.items():
        idle = int(tag not in actions(v))
        for w, q in transitions_forced(v, tag, other).items():
            nxt[w, miss + idle] += p * q
    return nxt


def check_tag(start, tag, other, horizon, high):
    direct = {start: 1}
    forced = {(start, 0): 1}
    agreements = nonzero = nontrivial = tail_checks = 0
    for t in range(1, horizon + 1):
        direct = direct_update(direct, tag, other)
        forced = forced_update(forced, tag, other)
        norm = DEN**t
        assert sum(forced.values()) == norm
        # Each failure probability is the reciprocal of an integer.
        radix = (2, 4)[CLASS[tag]]
        reconstructed = defaultdict(int)
        truth = 0
        hist = [0] * (t + 1)
        for (v, miss), p in forced.items():
            reconstructed[v] += p * radix**miss
            hist[miss] += p
            if tag not in actions(v):
                truth += p * radix**miss
        assert set(reconstructed) == set(direct)
        for v, p in direct.items():
            assert reconstructed[v] == p * radix**t
            agreements += 1
        assert sum(p for v, p in direct.items()
                   if tag not in actions(v)) * radix**t == truth
        nonzero += bool(truth)
        nontrivial += sum(direct.values()) * radix**t != norm
        if high:
            # Every attempted user on an idle slot starts above age horizon.
            # Such users can succeed at most once on those slots.
            assert score(CLASS[tag], start[tag]) > max(score(k, horizon) for k in (0, 1))
            for m in range(1, t + 1):
                z = m * (M - 1)
                count = sum(comb(z, i) for i in range(min(N, z) + 1))
                if count < 2**z:
                    assert sum(hist[m:]) * 2**z <= norm * count
                    tail_checks += 1
    return agreements, nonzero, nontrivial, tail_checks


def bellman_path(start, horizon):
    law = {start: 1}
    expected_cost = F(0)
    expected_loss = F(0)
    initial = sum(bias(k, n) for k, n in zip(CLASS, start))
    cases = 0
    for t in range(horizon):
        for v, p in law.items():
            pick = actions(v)
            expected_cost += F(p, DEN**t) * sum(cost(k, n) for k, n in zip(CLASS, v))
            expected_loss += F(p, DEN**t) * sum(
                loss(k, n, j in pick) for j, (k, n) in enumerate(zip(CLASS, v)))
            cases += 1
        law = direct_update(law, -1, -1)
        assert sum(law.values()) == DEN**(t + 1)
        end = sum(F(p, DEN**(t + 1)) * sum(bias(k, n) for k, n in zip(CLASS, v))
                  for v, p in law.items())
        assert expected_cost == JREL * N * (t + 1) + expected_loss + initial - end
    return {"states": cases, "steps": horizon,
            "endpoint_bias_per_user": str(end / N),
            "mean_cost_per_user": str(expected_cost / (N * horizon))}


def controls():
    crossings = []
    waits = [0, 0]
    while sum(F(1, 2) / (1 + P[k] * waits[k]) for k in (0, 1)) > F(M, N):
        i = min(range(2), key=lambda k: (score(k, waits[k] + 1), -k))
        if len(crossings) == 3:
            assert waits == [3, 0]
        waits[i] += 1
        crossings.append([i + 1, waits[i], str(score(i, waits[i]))])
    assert waits == [3, 1] and i == 1 and score(i, 1) == PRICE
    mu1 = F(1, 2) / (1 + P[0] * waits[0])
    mu2 = F(M, N) - mu1
    assert (mu1, mu2) == (F(1, 5), F(7, 15))
    assert F(1, 2) / (1 + P[1]) < mu2 < F(1, 2)
    assert JREL == sum(G) / 2 - PRICE * F(M, N)
    count = 0
    for k in range(2):
        for n in range(1, 256):
            b = geometric_mean(k, n)
            assert cost(k, n) < cost(k, n + 1)
            assert b == P[k] * cost(k, n) + Q[k] * geometric_mean(k, n + 1)
            assert 0 < score(k, n) < score(k, n + 1)
            assert n * Q[k] * score(k, n + 1) <= (n + 1) * score(k, n)
            assert bias(k, n) >= 0
            for a in (0, 1):
                lhs = cost(k, n) + PRICE * a + (1 - P[k] * a) * bias(k, n + 1)
                assert lhs == G[k] + bias(k, n) + loss(k, n, a)
                count += 1
    totals = [0] * 4
    count_runs = 0
    starts = [(1,) * 6, (3, 9, 2, 7, 5, 6), (11, 12, 10, 8, 6, 5), (5, 1, 5, 4, 3, 9)]
    for tag, other in [(0, -1), (4, -1), (0, 3), (5, 2), (4, 3), (0, 2)]:
        special = []
        for offset in (0, 7):
            v = [12 + offset] * N
            v[tag] = 10
            special.append(tuple(v))
        for start in starts + special:
            z = check_tag(start, tag, other, 4, start in special)
            totals = [x + y for x, y in zip(totals, z)]
            count_runs += 1
    return {"class_age_price_order": crossings, "one_step_exact_identities": count,
            "score_growth_checks": count // 2,
            "forced_runs": count_runs, "matched_direct_and_weighted_states": totals[0],
            "positive_no_reset_and_idle_dates": totals[1],
            "dates_naive_no_skip_formula_fails": totals[2],
            "nontrivial_skip_binomial_bounds": totals[3],
            "direct_bellman_paths": [bellman_path(v, 4) for v in starts[:2]]}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    print(json.dumps(controls(), indent=2))
