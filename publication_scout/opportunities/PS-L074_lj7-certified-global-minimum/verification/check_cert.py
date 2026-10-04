#!/usr/bin/env python3
"""Definition-level checker for PS-L074 eps-certificates (shares no code with work/A1_interval_bnb/ljbb.c).

Claim checked: every configuration of N points in R^3 whose gauge-fixed image (see SPEC.md) lies in the root box has
E_N >= T, where E_N = sum_{i<j} V(r_ij), V(r) = r^-12 - 2 r^-6. Together with SPEC.md §2 (every global minimiser has
a gauge-fixed image in the root box), this gives V*_N >= T.

Input: N, D (positive integer), T, L1 (<= V*_{N-1}), L2 (<= V*_{N-2}) as exact decimal strings, and a certificate file
(preorder byte stream: 0..3N-7 = bisect that coordinate at its exact midpoint, lower child first; 255 = leaf whose
lower bound is >= T; 254 = leaf violating a gauge/diameter constraint; anything else = failure).
Box coordinates are exact rationals (python-flint fmpq). Squared-distance ranges are exact. W(s) = s^-6 - 2 s^-3 is
enclosed in arb balls (160-bit); every comparison must hold for the whole ball.
Prints the number of nodes, leaves of each kind, and PASS/FAIL. Exit code 0 only on PASS.
"""
import sys
from flint import fmpq, arb, ctx

ctx.prec = 160


def parse_q(s):
    s = s.strip()
    if "/" in s:
        p, q = s.split("/")
        return fmpq(int(p), int(q))
    neg = s.startswith("-")
    s = s.lstrip("+-")
    if "." in s:
        ip, fp = s.split(".")
    else:
        ip, fp = s, ""
    v = fmpq(int(ip or "0") * 10 ** len(fp) + int(fp or "0"), 10 ** len(fp))
    return -v if neg else v


def atom_coords(N, lo, hi):
    """Return per-atom list of 3 (lo, hi) pairs from the variable vector (exact)."""
    z = fmpq(0)
    A = [[(z, z)] * 3]
    A.append([(lo[0], hi[0]), (z, z), (z, z)])
    A.append([(lo[1], hi[1]), (lo[2], hi[2]), (z, z)])
    for a in range(3, N):
        v = 3 + 3 * (a - 3)
        A.append([(lo[v + c], hi[v + c]) for c in range(3)])
    return A


def sq_range(P, Q):
    slo = fmpq(0)
    shi = fmpq(0)
    for c in range(3):
        (al, ah), (bl, bh) = P[c], Q[c]
        if al > bh:
            g = al - bh
        elif bl > ah:
            g = bl - ah
        else:
            g = fmpq(0)
        m = max(abs(ah - bl), abs(bh - al))
        slo += g * g
        shi += m * m
    return slo, shi


def W_ball(s):
    x = arb(s)  # s is an exact dyadic or small rational; arb(fmpq) encloses it
    i3 = 1 / (x * x * x)
    return i3 * i3 - 2 * i3


def check_leaf(N, D, T, L1, L2, lo, hi, kind):
    A = atom_coords(N, lo, hi)
    alo = lo[0]
    alo2 = alo * alo
    S = {}
    for i in range(N):
        for j in range(i + 1, N):
            if i == 0 and j == 1:
                S[(i, j)] = (lo[0] * lo[0], hi[0] * hi[0])
            else:
                S[(i, j)] = sq_range(A[i], A[j])
    if kind == 254:
        D2 = fmpq(D * D)
        for (i, j), (slo, shi) in S.items():
            if (i, j) != (0, 1) and shi < alo2:
                return True  # r_ij < r_12 for every point: contradicts (1,2) closest pair
            if slo > D2:
                return True  # diameter exceeded
        for k in range(3, N):
            if S[(0, 2)][0] > S[(0, k)][1]:
                return True  # r_13 > r_1k: contradicts choice of atom 3
        for k in range(3, N - 1):
            if A[k][0][0] > A[k + 1][0][1]:
                return True  # x_k > x_{k+1}: contradicts ordering
        return False
    # kind == 255: lower bound
    m = {}
    one = fmpq(1)
    for (i, j), (slo, shi) in S.items():
        l = slo if (i, j) == (0, 1) else max(slo, alo2)
        if l <= one <= shi:
            v = arb(-1)
        elif shi < one:
            v = W_ball(shi)
        else:
            v = W_ball(l)
        m[(i, j)] = m[(j, i)] = v
    Tb = arb(T)
    tot = sum((m[(i, j)] for i in range(N) for j in range(i + 1, N)), arb(0))
    if tot >= Tb:
        return True
    row = [sum((m[(i, j)] for j in range(N) if j != i), arb(0)) for i in range(N)]
    for i in range(N):
        if arb(L1) + row[i] >= Tb:
            return True
    for i in range(N):
        for j in range(i + 1, N):
            if arb(L2) + row[i] + row[j] - m[(i, j)] >= Tb:
                return True
    return False


def main():
    if len(sys.argv) != 7:
        print("usage: check_cert.py N D T L1 L2 certfile")
        sys.exit(2)
    N = int(sys.argv[1])
    D = int(sys.argv[2])
    T, L1, L2 = (parse_q(x) for x in sys.argv[3:6])
    data = open(sys.argv[6], "rb").read()
    ND = 3 * N - 6
    lo = [fmpq(-D)] * ND
    hi = [fmpq(D)] * ND
    lo[0] = fmpq(0)
    lo[2] = fmpq(0)
    if N >= 4:
        lo[5] = fmpq(0)
    stack = [(lo, hi)]
    nb = ni = ns = 0
    bad = 0
    pos = 0
    half = fmpq(1, 2)
    while stack:
        if pos >= len(data):
            print(f"FAIL: certificate stream ended with {len(stack)} open boxes")
            sys.exit(1)
        c = data[pos]
        pos += 1
        lo, hi = stack.pop()
        if c < ND:
            ns += 1
            mid = (lo[c] + hi[c]) * half
            lo2, hi2 = list(lo), list(hi)
            hi1 = list(hi)
            hi1[c] = mid
            lo2[c] = mid
            stack.append((lo2, hi2))  # upper processed after lower
            stack.append((lo, hi1))
        elif c in (254, 255):
            ok = check_leaf(N, D, T, L1, L2, lo, hi, c)
            if c == 255:
                nb += 1
            else:
                ni += 1
            if not ok:
                bad += 1
                if bad <= 5:
                    print(f"FAIL leaf kind {c} at byte {pos-1}: lo={[str(x) for x in lo]} hi={[str(x) for x in hi]}")
        else:
            print(f"FAIL: byte {c} at {pos-1} is not a split or a closed leaf (unresolved box)")
            sys.exit(1)
    if pos != len(data):
        print(f"FAIL: {len(data)-pos} trailing bytes")
        sys.exit(1)
    total = ns + nb + ni
    print(f"N={N} D={D} T={T} L1={L1} L2={L2}: nodes={total} splits={ns} bound_leaves={nb} infeasible_leaves={ni} failed_leaves={bad}")
    if total == 0 or bad:
        print("FAIL")
        sys.exit(1)
    print("PASS")


if __name__ == "__main__":
    main()
