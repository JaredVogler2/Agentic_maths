#!/usr/bin/env python3
"""Computational checks supporting research/P04_PROOF_ATTEMPT.md.

Independent of the production solver: own class generator, own CP-SAT model
(num_workers = 1), own plain verifier.  Every function documents which claim of
P04_PROOF_ATTEMPT.md it tests.

A cover of length n: pairs (a, m), 1 <= a <= m, distinct m >= 2, whose classes
S(a, m) = {a, a+m, ...} ∩ [1, n] partition [1, n]; H-cover: every |S| >= H.
"""
from __future__ import annotations

import itertools
import sys
import time
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from ortools.sat.python import cp_model


def cls(a: int, m: int, n: int) -> Tuple[int, ...]:
    return tuple(range(a, n + 1, m))


def candidates(n: int, H: int, moduli: Optional[Iterable[int]] = None):
    out = []
    ms = range(2, n + 1) if moduli is None else moduli
    for m in ms:
        for a in range(1, m + 1):
            S = cls(a, m, n)
            if len(S) >= H:
                out.append((a, m, S))
    return out


def verify(n: int, classes: Sequence[Tuple[int, int]], H: int) -> bool:
    """Plain definition-level verifier."""
    ms = [m for _, m in classes]
    if len(set(ms)) != len(ms) or min(ms) < 2:
        return False
    cnt = [0] * (n + 1)
    for a, m in classes:
        hit = [x for x in range(1, n + 1) if (x - a) % m == 0]
        if len(hit) < H:
            return False
        for x in hit:
            cnt[x] += 1
    return all(cnt[x] == 1 for x in range(1, n + 1))


def build(n: int, H: int, extra=None, moduli=None):
    cands = candidates(n, H, moduli)
    md = cp_model.CpModel()
    y = [md.NewBoolVar(f"y{a}_{m}") for a, m, _ in cands]
    cover: Dict[int, list] = {x: [] for x in range(1, n + 1)}
    bymod: Dict[int, list] = {}
    for i, (a, m, S) in enumerate(cands):
        for x in S:
            cover[x].append(i)
        bymod.setdefault(m, []).append(i)
    for x in range(1, n + 1):
        md.AddExactlyOne([y[i] for i in cover[x]])
    for m, idx in bymod.items():
        md.AddAtMostOne([y[i] for i in idx])
    if extra is not None:
        extra(md, y, cands)
    return md, y, cands


def solve(md, time_limit=240.0):
    s = cp_model.CpSolver()
    s.parameters.num_workers = 1
    s.parameters.max_time_in_seconds = time_limit
    st = s.Solve(md)
    return s, st


def min_short_classes(n: int, time_limit=240.0):
    """Minimum number of 2-hit classes over all H=2 covers of length n."""
    md, y, cands = build(n, 2)
    md.Minimize(sum(y[i] for i, (a, m, S) in enumerate(cands) if len(S) == 2))
    s, st = solve(md, time_limit)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None, s.StatusName(st), []
    sol = [(a, m) for i, (a, m, S) in enumerate(cands) if s.Value(y[i])]
    assert verify(n, sol, 2)
    return int(s.ObjectiveValue()), s.StatusName(st), sol


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "minshort":
        for n in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
            t = time.time()
            v, st, sol = min_short_classes(n, float(sys.argv[4]) if len(sys.argv) > 4 else 240)
            short = [(a, m, cls(a, m, n)) for a, m in sol if len(cls(a, m, n)) == 2]
            print(n, v, st, f"{time.time()-t:.1f}s", "short:", short, flush=True)
            print("   cover:", sorted(sol, key=lambda c: c[1]), flush=True)
