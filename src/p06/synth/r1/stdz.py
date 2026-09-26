#!/usr/bin/env python3
"""P06 R1: the Biane-Cheballah standard procedure in diagonal (Z) coordinates, general k.

Z[d][t] = X_{n-t+d, n-t} (d = 0..k-1, t = d..n-1); virtual Z[k][t] := fixed value n-t (Gog).
An inversion on SW-NE diagonal d at step t is Z[d][t] == Z[d+1][t] (t >= d+1).  It covers the
entries Z[d][t'] with d <= t' < t.  Standard procedure: Y[d][t] = Z[d][t] - #{t' > t : inv(d, t')};
the fixed entries become 1.

GT conditions of a right trapezoid in Z coordinates (fixed value phi(t) at d = k):
    Z[d+1][t] <= Z[d][t] <= Z[d][t-1]     for d = 0..k-1, t = d+1..n-1.
"""
from __future__ import annotations


def inv_bits(Z, n, k, t, fixed):
    """Tuple of inversion bits (d = 0..k-1) of the NW-SE diagonal at step t."""
    out = []
    for d in range(k):
        if t < d + 1:
            out.append(0)
            continue
        up = Z[d + 1][t] if d + 1 < k else fixed
        out.append(1 if Z[d][t] == up else 0)
    return tuple(out)


def std_Z(Z, n, k):
    """Global standard procedure on a right Gog trapezoid given by Z (fixed value n-t)."""
    Y = [list(z) for z in Z]
    for d in range(k):
        cnt = 0
        # walk t from n-1 down to d; cnt = inversions at steps > t
        for t in range(n - 1, d - 1, -1):
            Y[d][t] = Z[d][t] - cnt
            up = Z[d + 1][t] if d + 1 < k else n - t
            if t >= d + 1 and Z[d][t] == up:
                cnt += 1
    return Y


def std_inverse_Z(Y, n, k):
    """Inverse of std_Z as a map on arrays (peeling from the left, i.e. t = n-1 first).
    Uses the fixed value 1 (GOGAm side) for the virtual diagonal k."""
    Z = [list(y) for y in Y]
    # for each step t from n-1 down (left to right in the picture) the cumulative counts of
    # inversions at steps > t are known; inversions at step t on diagonal d need Z[d][t], Z[d+1][t].
    cnt = [0] * k
    for t in range(n - 1, -1, -1):
        for d in range(k):
            if t >= d:
                Z[d][t] = Y[d][t] + cnt[d]
        for d in range(k):
            if t >= d + 1:
                up = Z[d + 1][t] if d + 1 < k else n - t
                if Z[d][t] == up:
                    cnt[d] += 1
    return Z


def gt_violations(Y, n, k, fixed_of_t, tmax=None):
    """List of violated GT conditions (type, d, t) of the diagonals Y, restricted to steps
    t <= tmax (the partial triangle of NW-SE diagonals n-tmax..n).  fixed_of_t(t) = value of
    the virtual diagonal k at step t."""
    if tmax is None:
        tmax = n - 1
    out = []
    for d in range(k):
        for t in range(d + 1, tmax + 1):
            lower = Y[d + 1][t] if d + 1 < k else fixed_of_t(t)
            if lower > Y[d][t]:
                out.append(("A", d, t))          # Z[d+1][t] > Z[d][t]  (lower-left neighbour too big)
            if Y[d][t] > Y[d][t - 1]:
                out.append(("B", d, t))          # Z[d][t] > Z[d][t-1]
    return out


def is_gt_Z(Y, n, k, fixed_of_t, tmax=None):
    if tmax is None:
        tmax = n - 1
    for d in range(k):
        for t in range(d + 1, tmax + 1):
            lower = Y[d + 1][t] if d + 1 < k else fixed_of_t(t)
            if lower > Y[d][t] or Y[d][t] > Y[d][t - 1]:
                return False
    return True
