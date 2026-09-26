#!/usr/bin/env python3
"""R2 prototype: Bettinelli-type tail-swap moves on 3-row F1 states, and quick tests of the
natural sorting-network compositions (Python reference semantics for the C search engine)."""
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import f1  # noqa: E402


def bf(R, i, j, delta=1, tau=0, sP=-1, sQ=-2, end=0):
    """Forward tail swap on positions i<j: P = R[i] (upper), Q = R[j] (lower).
    First conflict k = min{t in [1, min(p, q-1)] : Q_{t+1} > P_t + delta} (1-based).
      X = Q_1..Q_k, P_k + tau, Q_{k+1}+sQ, ...      (new R[i])
      Y = P_1..P_{k-1}, P_{k+1}+sP, ...             (new R[j])
    No conflict: end rule 0 = Bettinelli (k = q if P_q < P_{q+1}, else X = Q, P_p + 1; Y = P_1..P_{p-1})
                 end rule 1 = always virtual k = q
    Returns the new state (tuple of rows)."""
    P, Q = R[i], R[j]
    p, q = len(P), len(Q)
    k = None
    for t in range(1, min(p, q - 1) + 1):
        if Q[t] > P[t - 1] + delta:
            k = t
            break
    if k is None:
        if end == 0 and not (P[q - 1] < P[q]):
            X = Q + (P[p - 1] + 1,)
            Y = P[:p - 1]
            R = list(R); R[i] = X; R[j] = Y
            return tuple(R)
        k = q
    X = Q[:k] + (P[k - 1] + tau,) + tuple(v + sQ for v in Q[k:])
    Y = P[:k - 1] + tuple(v + sP for v in P[k:])
    R = list(R); R[i] = X; R[j] = Y
    return tuple(R)


def run(prog, R):
    for op in prog:
        R = bf(R, *op)
    return R


def test(prog, nmin=3, nmax=6, verbose=True):
    res = []
    for n in range(nmin, nmax + 1):
        M = list(f1.gen_f1(n, 3, 'M'))
        imgs = []
        bad = 0
        for X in M:
            try:
                Y = run(prog, X)
            except Exception:
                bad += 1
                continue
            if f1.is_gog_f1(Y, n, 3):
                imgs.append(Y)
            else:
                bad += 1
        distinct = len(set(imgs))
        res.append((n, len(M), len(imgs), distinct))
        if verbose:
            print(f"  n={n}: |M|={len(M)} valid={len(imgs)} distinct valid={distinct}")
    return res


if __name__ == "__main__":
    # k = 2 sanity: bf(0,1) with Bettinelli parameters == Bettinelli
    for n in range(3, 8):
        for X in f1.gen_f1(n, 2, 'M'):
            x, y, _ = f1.bett_phi_f1(X[0], X[1])
            assert bf(X, 0, 1) == (x, y)
    print("bf(0,1) == Bettinelli on (n,2), n<=7")
    B01 = (0, 1)
    B12 = (1, 2)
    for name, prog in [("B01", [B01]), ("B12", [B12]), ("B01 B12 B01", [B01, B12, B01]),
                       ("B12 B01 B12", [B12, B01, B12]), ("B12 B01", [B12, B01]), ("B01 B12", [B01, B12])]:
        print(name)
        test(prog, 4, 6)
