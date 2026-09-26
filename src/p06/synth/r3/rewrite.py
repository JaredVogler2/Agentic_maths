#!/usr/bin/env python3
"""R3: local rewriting systems on the W-frame (k = 2).

For k = 1, Krattenthaler's kappa read in the W-frame is the confluent "bubbling" system
    (x, y) -> (y - 1, x)   whenever y >= x + 2        (adjacent entries of one row)
(verified in bubble tests: m <= 2, n <= 10).  This module simulates candidate two-row systems:
a system is a list of named moves; each move maps (state, i) to a new state or None.
Policies: 'left' (leftmost position, then move order), 'right', 'rand'.
"""
from __future__ import annotations

import random
from typing import Callable, List, Optional, Sequence, Tuple

State = Tuple[Tuple[int, ...], Tuple[int, ...]]


def in_W(S: State) -> bool:
    A, B = S
    n = len(A)
    if A[0] != 1 or B[0] != 1:
        return False
    for i in range(n):
        if not (1 <= A[i] <= i + 1):
            return False
    for i in range(n - 1):
        if not (1 <= B[i] <= i + 1):
            return False
        if A[i] > B[i] or A[i + 1] > B[i] + 1:
            return False
    return True


def is_mo(S: State) -> bool:
    A, B = S
    return in_W(S) and all(A[i + 1] <= A[i] + 1 for i in range(len(A) - 1)) and \
        all(B[i + 1] <= B[i] + 1 for i in range(len(B) - 1))


def is_gog(S: State) -> bool:
    A, B = S
    return in_W(S) and all(A[i + 1] >= A[i] for i in range(len(A) - 1)) and \
        all(B[i + 1] >= B[i] for i in range(len(B) - 1))


def st(S: State):
    A, B = S
    return (sum(1 for i, v in enumerate(B) if v == i + 1), sum(1 for v in A if v == 1))


def run(S: State, moves: List[Tuple[str, Callable]], policy='left', rng=None, maxsteps=100000,
        trace=None):
    n = len(S[0])
    steps = 0
    while True:
        cands = []
        for i in range(n - 1):
            for name, mv in moves:
                T = mv(S, i)
                if T is not None:
                    cands.append((i, name, T))
                    if policy == 'left':
                        break
            if policy == 'left' and cands:
                break
        if not cands:
            return S
        if policy == 'left':
            i, name, T = cands[0]
        elif policy == 'right':
            i, name, T = max(cands, key=lambda z: z[0])
        else:
            i, name, T = rng.choice(cands)
        if trace is not None:
            trace.append((i, name))
        S = T
        steps += 1
        if steps > maxsteps:
            raise RuntimeError("no termination")


# ---------------------------------------------------------------- single-row moves

def FA(S, i, keepW=True):
    A, B = S
    if i + 1 < len(A) and A[i + 1] >= A[i] + 2:
        A2 = list(A)
        A2[i], A2[i + 1] = A[i + 1] - 1, A[i]
        T = (tuple(A2), B)
        if not keepW or in_W(T):
            return T
    return None


def FB(S, i, keepW=True):
    A, B = S
    if i + 1 < len(B) and B[i + 1] >= B[i] + 2:
        B2 = list(B)
        B2[i], B2[i + 1] = B[i + 1] - 1, B[i]
        T = (A, tuple(B2))
        if not keepW or in_W(T):
            return T
    return None
