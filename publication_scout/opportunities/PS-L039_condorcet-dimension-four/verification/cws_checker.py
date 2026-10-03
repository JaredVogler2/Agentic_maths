#!/usr/bin/env python3
"""Definition-level Condorcet-winning-set checker (exact integer arithmetic).

Definition (Elkind-Lang-Saffidine; Geist 2014; Epoch AI FrontierMath open-problem page):
  S is a Condorcet winning set (CWS) of a profile iff for every y not in S, MORE than half of
  the voters rank some member of S above y.  Equivalently: for every y not in S, the number of
  voters ranking y above every member of S is < n/2 (strictly).  y "overthrows" S iff at least
  half of the voters rank y above every member of S.
  Condorcet dimension = size of a smallest CWS.

Profile input: list of rankings (each a list of candidate labels 0..m-1, best first), with
optional integer weights (multiplicity). Everything is integer arithmetic; no floats.

Usage:  python3 cws_checker.py            (runs the built-in published instance + negative controls)
"""
from itertools import combinations
import sys


def overthrow_count(profile, weights, S, y):
    """number (weighted) of voters ranking y above every member of S"""
    cnt = 0
    for r, w in zip(profile, weights):
        pos = {c: i for i, c in enumerate(r)}
        if all(pos[y] < pos[s] for s in S):
            cnt += w
    return cnt


def is_cws(profile, weights, S, m):
    n = sum(weights)
    for y in range(m):
        if y in S:
            continue
        if 2 * overthrow_count(profile, weights, S, y) >= n:   # y overthrows S
            return False
    return True


def validate(profile, m):
    for r in profile:
        assert sorted(r) == list(range(m)), f"not a strict ranking of 0..{m-1}: {r}"


def condorcet_dimension(profile, weights=None):
    m = len(profile[0])
    validate(profile, m)
    if weights is None:
        weights = [1] * len(profile)
    checked = 0
    for k in range(1, m + 1):
        for S in combinations(range(m), k):
            checked += 1
            if is_cws(profile, weights, S, m):
                return k, S, checked
    raise AssertionError("unreachable: the full set is always a CWS")


def no_cws_of_size(profile, k, weights=None):
    """True iff no k-subset is a CWS (i.e. dimension > k). Returns (bool, #subsets checked)."""
    m = len(profile[0])
    validate(profile, m)
    if weights is None:
        weights = [1] * len(profile)
    n = 0
    for S in combinations(range(m), k):
        n += 1
        if is_cws(profile, weights, S, m):
            return False, n
    return True, n


# Geist (AAMAS 2014 / arXiv:1402.4303v2), Figure 3: a smallest profile of Condorcet dimension 3
GEIST_6x6 = [
    [0, 1, 2, 3, 4, 5],
    [2, 3, 5, 0, 4, 1],
    [5, 4, 0, 1, 2, 3],
    [3, 5, 1, 4, 0, 2],
    [4, 0, 3, 1, 2, 5],
    [1, 2, 4, 3, 5, 0],
]

if __name__ == "__main__":
    d, S, checked = condorcet_dimension(GEIST_6x6)
    print(f"Geist 6x6 profile: Condorcet dimension = {d}, first CWS found {S}, subsets checked = {checked}")
    ok2, n2 = no_cws_of_size(GEIST_6x6, 2)
    print(f"  no CWS of size 2: {ok2} ({n2} pairs checked)")
    assert d == 3 and ok2
    # Condorcet-cycle profile (Geist Fig. 1 / Elkind et al.): dimension 2
    cyc = [[0, 1, 2], [1, 2, 0], [2, 0, 1]]
    d2, _, _ = condorcet_dimension(cyc)
    print(f"3-cycle profile: dimension = {d2}")
    assert d2 == 2
    # Negative controls: mutated versions of the Geist profile must NOT all keep dimension 3
    import random
    rnd = random.Random(0)
    changed = 0
    trials = 200
    for t in range(trials):
        P = [list(r) for r in GEIST_6x6]
        i = rnd.randrange(6)
        a, b = rnd.sample(range(5), 2)
        P[i][a], P[i][b] = P[i][b], P[i][a]
        if condorcet_dimension(P)[0] != 3:
            changed += 1
    print(f"negative controls: {changed}/{trials} random transpositions drop the dimension below 3")
    assert changed > 0
    # tie convention control: duplicate the profile -> still dimension 3 (homogeneity)
    dd, _, _ = condorcet_dimension(GEIST_6x6 + GEIST_6x6)
    assert dd == 3
    # invalid ranking is rejected
    try:
        condorcet_dimension([[0, 0, 1]])
        raise SystemExit("FAIL: invalid ranking accepted")
    except AssertionError:
        print("invalid ranking rejected: OK")
    print("ALL CHECKS PASSED")
