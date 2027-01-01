"""Slot-capacity checks by finite dynamic programs, using rational arithmetic."""
from fractions import Fraction as F
from functools import lru_cache
from math import comb
import json


def serial_example(t):
    """Exact optimal total cost in slot t for the two-user example.

    Here each state records the ordered ages, each mass an integer with
    denominator 2**t. The independent check uses a tail sum over slot windows.
    """
    law = {(1, 1): 1}
    for _ in range(t):
        nxt = {}
        for (a, b), mass in law.items():
            for state in [(a + 1, b + 1), (1, a + 1)]:
                nxt[state] = nxt.get(state, 0) + mass
        law = nxt
    assert sum(law.values()) == 2**t
    direct = sum(mass * sum(F(2**h, (h + 2) * (h + 3)) for h in state)
                 for state, mass in law.items()) / 2**t
    formula = F(1, 3) + sum(F(h - 1, (h + 2) * (h + 3)) for h in range(2, t + 2))
    assert direct == formula
    return formula


def serial_checks():
    """Compare the serial formula with optimization including the idle action."""
    total_states = horizons = 0
    for n in (2, 3, 4):
        for q in (F(1, 2), F(1, 4)):
            p = 1 - q

            @lru_cache(None)
            def cost(h):
                return q**(-h) / ((h + 2) * (h + 3))

            @lru_cache(None)
            def optimum(ages, left):
                if not left:
                    return F(0)
                slot = sum(cost(h) for h in ages)
                missed = tuple(h + 1 for h in ages)
                no_reset = optimum(missed, left - 1)
                choices = [no_reset]
                for i in range(n):
                    reset = (1,) + missed[:i] + missed[i + 1:]
                    choices.append(q * no_reset + p * optimum(reset, left - 1))
                assert choices[-1] == min(choices)
                return slot + min(choices)

            cumulative = F(0)
            for t in range(11):
                exact = n * cost(1)
                for h in range(2, t + 2):
                    left = sum((n - k) * comb(h - 1, k) * p**k * q**(h - 1 - k)
                               for k in range(min(h, n)))
                    exact += (cost(h) - cost(h - 1)) * left
                if n == 2 and q == F(1, 2):
                    assert exact == serial_example(t)
                cumulative += exact
                assert optimum((1,) * n, t + 1) == cumulative
                horizons += 1
            total_states += optimum.cache_info().currsize
    return {"horizons": horizons, "states_including_terminal": total_states,
            "two_user_slot_25": str(serial_example(25))}


def capacity_checks(horizon=16):
    """Test the two-high-score suffix bound against all reachable histories.

    Four labelled users, two attempts. Log scores and failure rates use base two
    here, so the trial rates are 1 and 2. The threshold is a score of 14.
    Each state carries the smallest rate sum on its final uninterrupted run
    of high attempts. Histories sharing a state can be merged by minima because
    both the increment and the decision to reset this sum depend on state alone.
    The second minimum counts only one fast user's own high attempts since reset.
    """
    q = (F(1, 2), F(1, 4))
    rates = (1, 1, 2, 2)
    table = []
    for k in range(2):
        p = 1 - q[k]
        # Recursion on consecutive score differences, independently of the
        # geometric means and full partial sums used in the six-user test.
        prior = F(0)
        scores = [F(0)]
        for h in range(1, horizon + 2):
            b = p * q[k]**(-h) / (h + 2)
            following = p * q[k]**(-h - 1) / (h + 3)
            prior += (1 + (h - 1) * p) * (following - b)
            scores.append(prior)
        first = next(h for h, w in enumerate(scores) if w >= 14)
        for h in range(first, horizon + 1):
            # Consecutive log scores differ by at most 3/2 times the rate.
            assert scores[h + 1]**2 <= scores[h]**2 / q[k]**3
        table.append(scores)
    entry = max(next(w for w in row if w >= 14) for row in table)
    rank = {w: i for i, w in enumerate(sorted(set(table[0] + table[1])))}
    labels = [[rank[w] for w in row] for row in table]
    values = {rank[w]: w for row in table for w in row}
    # The largest valid length is the hardest comparison. For x equal to
    # log2(second score), require x > log2(entry) + 6 * length.
    demands = {}
    for key, w in values.items():
        ratio = w / entry
        if ratio > 2**3:
            bound = 0
            while 2**(3 * bound) < ratio**4:
                bound += 1
            demands[key] = (ratio > 2**6, bound - 4)
    solo = []
    for w in table[1]:
        r = 0
        while 2**(3 * r) < (w / entry)**2:
            r += 1
        solo.append(r)
    states = {(1, 1, 1, 1): (0, 0)}
    checks = seen = switches = too_small = transitions = 0
    beyond = 0
    for t in range(horizon + 1):
        nxt = {}
        for ages, (suffix, one_user) in states.items():
            seen += 1
            keys = (labels[0][ages[0]], labels[0][ages[1]],
                    labels[1][ages[2]], labels[1][ages[3]])
            # Stable sorting gives class 1 precedence and then smaller label.
            i, j = sorted(range(4), key=keys.__getitem__, reverse=True)[:2]
            if keys[j] in demands:
                large, required = demands[keys[j]]
                assert suffix >= required
                checks += 1
                beyond += int(large)
            too_small += int(one_user < solo[ages[2]])
            if t == horizon:
                continue
            if 2 not in (i, j) and table[1][ages[2]] >= 14 and min(i, j) < 2:
                switches += 1
            load = sum(rates[u] for u in (i, j) if values[keys[u]] >= 14)
            new_suffix = suffix + load if load else 0
            new_solo = one_user + 2 * int(2 in (i, j) and table[1][ages[2]] >= 14)
            for resets in ((), (i,), (j,), (i, j)):
                transitions += 1
                end = tuple(1 if u in resets else a + 1 for u, a in enumerate(ages))
                local = 0 if 2 in resets else new_solo
                if end in nxt:
                    prior, old = nxt[end]
                    nxt[end] = min(prior, new_suffix), min(old, local)
                else:
                    nxt[end] = new_suffix, local
        states = nxt
    assert checks and beyond == 34994 and switches and too_small
    return {"horizon": horizon, "state_dates": seen, "outcome_transitions": transitions,
            "suffix_checks": checks, "over_six_above_entry": beyond,
            "high_fast_tag_idle_with_slow_attempt": switches,
            "own_high_attempts_insufficient_for_tag_growth": too_small}


def controls():
    return {"one_attempt": serial_checks(), "two_attempts": capacity_checks()}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    print(json.dumps(controls(), indent=2))
