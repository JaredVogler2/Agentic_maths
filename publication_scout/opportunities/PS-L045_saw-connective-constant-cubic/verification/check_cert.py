#!/usr/bin/env python3
"""Definition-level Collatz–Wielandt certificate checker (PS-L045).
Claim checked: for the nonnegative integer matrix B (CSR, prefix_matrix.bin) and the positive integer vector V
(prefix_vecR.bin or prefix_vec.bin), Q*(B V)_i <= P*V_i for every row i, with all V_i >= 1, all entries of B >= 0.
Then rho(B) <= P/Q (Collatz–Wielandt).  Exact integer arithmetic: numpy int64 with asserted no-overflow bounds,
plus a pure-Python big-integer recheck of every row when N <= 2e6 (else a 200000-row random sample + the rows
with the largest ratio).  Negative controls: (a) P-1 must be rejected when P is tight; (b) bumping one matrix entry
in the tightest row must be rejected; (c) zeroing V at one state must be rejected.
usage: check_cert.py prefix vecfile P [Q]
"""
import sys, numpy as np, random
pre, vecf, P = sys.argv[1], sys.argv[2], int(sys.argv[3]); Q = int(sys.argv[4]) if len(sys.argv) > 4 else 1 << 24
with open(pre + "_matrix.bin", "rb") as f:
    N, nnz = np.frombuffer(f.read(16), dtype=np.uint64).astype(np.int64)
    rp = np.frombuffer(f.read(8 * (N + 1)), dtype=np.uint64).astype(np.int64)
    col = np.frombuffer(f.read(4 * nnz), dtype=np.uint32).astype(np.int64)
    mu = np.frombuffer(f.read(nnz), dtype=np.uint8).astype(np.int64)
V = np.fromfile(vecf, dtype=np.int64)
assert len(V) == N and rp[0] == 0 and rp[-1] == nnz and np.all(np.diff(rp) >= 0)
assert np.all(col >= 0) and np.all(col < N) and np.all(mu >= 1)

def check(P, mu, V, verbose=True):
    if not np.all(V >= 1):
        return False, -1
    rows = np.repeat(np.arange(N), np.diff(rp))
    # overflow guard: mu*V <= 255*max V; sum over row <= deg*255*maxV; times Q
    rowweight = np.bincount(rows, weights=mu, minlength=N)  # sum of entries per row (<= 2d)
    bound_lhs = Q * int(rowweight.max()) * int(V.max()); bound_rhs = P * int(V.max())
    assert bound_lhs < 2**62 and bound_rhs < 2**62, "int64 overflow risk"
    BV = np.bincount(rows, weights=None, minlength=N).astype(np.int64) * 0
    np.add.at(BV, rows, mu * V[col])
    ok = Q * BV <= P * V
    return bool(ok.all()), int(np.argmax(Q * BV * 1.0 / V))

ok, tight = check(P, mu, V)
print(f"prefix={pre} rows_checked={N} nnz={nnz} P={P} Q={Q} lambda~{P/Q:.10f} int64_check={'PASS' if ok else 'FAIL'}")
assert N > 0
# pure Python big-int recheck
idx = range(N) if N <= 2_000_000 else sorted(set(random.Random(1).sample(range(N), 200000)) | {tight})
cnt = 0
for i in idx:
    s = 0
    for j in range(rp[i], rp[i + 1]):
        s += int(mu[j]) * int(V[col[j]])
    assert Q * s <= P * int(V[i]), f"row {i} fails"
    cnt += 1
print(f"bigint_rows_checked={cnt} PASS")
assert ok
# negative controls
nc = 0
okm, _ = check(P - 1, mu, V); print("NC1 P-1:", "rejected" if not okm else "ACCEPTED (P not tight)"); nc += (not okm)
mu2 = mu.copy(); j = rp[tight]; mu2[j] += 1
okm, _ = check(P, mu2, V); print("NC2 bump B entry in tightest row:", "rejected" if not okm else "ACCEPTED"); nc += (not okm)
V2 = V.copy(); V2[tight] = 0
okm, _ = check(P, mu, V2); print("NC3 zero V entry:", "rejected" if not okm else "ACCEPTED"); nc += (not okm)
print(f"negative_controls_rejected={nc}/3")
print("RESULT: certificate VALID: rho(B) <=", f"{P}/{Q}")
