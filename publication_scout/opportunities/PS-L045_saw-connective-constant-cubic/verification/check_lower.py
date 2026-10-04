#!/usr/bin/env python3
"""Exact checker for a LOWER Collatz–Wielandt certificate (PS-L045).
Claim: V >= 0 integer, V != 0, and Q*(B V)_i >= P*V_i for every row i (Q = 2^30).  Then rho(B) >= P/Q.
Exactness: (BV)_i computed in int64 (asserted < 2^40); the comparison 2^30*BV >= P*V is done with a limb split
(V = Vh*2^17 + Vl) in int64, and every row that is not decided by the safe margins is re-checked with Python ints.
Negative controls: P+1 or larger must be rejected for the tightest row; a row of B zeroed must be rejected.
usage: check_lower.py prefix vecL P
"""
import sys, numpy as np
pre, vf, P = sys.argv[1], sys.argv[2], int(sys.argv[3]); Q = 1 << 30
with open(pre + "_matrix.bin", "rb") as f:
    N, nnz = (int(x) for x in np.frombuffer(f.read(16), dtype=np.uint64))
    rp = np.frombuffer(f.read(8 * (N + 1)), dtype=np.uint64).astype(np.int64)
    col = np.frombuffer(f.read(4 * nnz), dtype=np.uint32).astype(np.int64)
    mu = np.frombuffer(f.read(nnz), dtype=np.uint8).astype(np.int64)
V = np.fromfile(vf, dtype=np.int64); assert len(V) == N and V.min() >= 0 and V.max() > 0 and V.max() < 2**35
assert P < 2**33
rows = np.repeat(np.arange(N), np.diff(rp))
def verify(P, mu, V):
    BV = np.zeros(N, dtype=np.int64); np.add.at(BV, rows, mu * V[col]); assert BV.max() < 2**40
    Vh, Vl = V >> 17, V & ((1 << 17) - 1)
    A = P * Vh; Bl = P * Vl                      # P*V = A*2^17 + Bl, both < 2^50
    D = BV * (1 << 13) - A                       # condition: 2^17 * D >= Bl
    fail = D < 0; undecided = (D >= 0) & (D < (1 << 33))
    nbad = int(fail.sum()); nund = 0
    for i in np.nonzero(undecided)[0]:
        nund += 1
        if Q * int(BV[i]) < P * int(V[i]): nbad += 1
    return nbad, nund, BV
nbad, nund, BV = verify(P, mu, V)
print(f"prefix={pre} rows_checked={N} support={int((V>0).sum())} P={P} Q=2^30 lambda_low={P/Q:.12f} bad_rows={nbad} rows_rechecked_bigint={nund}")
assert N > 0 and nbad == 0
pos = np.nonzero(V > 0)[0]
ratio = BV[pos] / V[pos]; t = int(pos[np.argmin(ratio)])
Ptight = (Q * int(BV[t])) // int(V[t])
nb2, _, _ = verify(Ptight + 1, mu, V); print("NC1 P=tight+1:", "rejected" if nb2 else "ACCEPTED")
mu2 = mu.copy(); mu2[rp[t]:rp[t+1]] = 0
nb3, _, _ = verify(P, mu2, V); print("NC2 zero tightest row of B:", "rejected" if nb3 else "ACCEPTED")
assert nb2 and nb3
print("negative_controls_rejected=2/2"); print(f"RESULT: lower certificate VALID: rho(B) >= {P}/2^30")
