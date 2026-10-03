#!/usr/bin/env python3
"""Red-team replicator for F03 (PS-L039), written 2026-10-03 without reading work/A2_dual_conjecture_lp/.
Source: Zilberstein-Berker-Li-Martins, arXiv:2604.19851v1, Sec. 5 (eqs. 10-15, Conj. 5.1/5.2), Table 3.
Representation: a ranking is a position vector pos[c] (0 = most preferred).  c >_s W  iff  pos[c] < min_{w in W} pos[w]
(strict: "c is preferred to every member of committee W"; hence never true for c in W).
Parts:
 A  exact (Fraction) primal/dual certificates for the simplified dual (14)-(15) with pairs c notin W (Conj. 5.2 form)
 B  HiGHS (threads=1) solve of (14)-(15): Conj-5.2 pair set and literal pair set (c in C)
 C  exact lower bounds on alpha* = max_x min_W max_{c notin W} P_x(c,W) (paper eq. 1) from explicit profiles,
    compared with u*_k; plus brute-force alpha*(4,2) via all challenger assignments (LP each), certified exactly
 D  primal LP relaxation of Sec. 5.1 as a function of Q (tests the 'independent of Q for large Q' premise)
 E  negative controls
"""
import itertools, math, sys
from fractions import Fraction as F
import numpy as np
import highspy

def rankings(m):
    for perm in itertools.permutations(range(m)):   # perm = order best..worst
        pos = [0]*m
        for i, c in enumerate(perm): pos[c] = i
        yield tuple(pos)

def beats(pos, c, W):
    return all(pos[c] < pos[w] for w in W)

def pairs(m, k, literal=False):
    out = []
    for W in itertools.combinations(range(m), k):
        for c in range(m):
            if literal or c not in W: out.append((W, c))
    return out

def coverage(pos, gamma):
    return sum((g for (W, c), g in gamma.items() if beats(pos, c, W)), F(0))

# ---------------- A: exact certificates ----------------
def part_A(mmax=7):
    print("== A: exact certificates for simplified dual (pairs c notin W) ==")
    nobj = 0
    for m in range(2, mmax+1):
        R = list(rankings(m))
        for k in range(1, m):
            T = tuple(range(k+1))                         # any (k+1)-set
            gamma = {(tuple(x for x in T if x != c), c): F(1, k+1) for c in T}
            assert sum(gamma.values()) == 1
            covs = {coverage(p, gamma) for p in R}
            assert covs == {F(1, k+1)}, (m, k, covs)        # every ranking covers exactly 1/(k+1)
            # concentrated: each W carries a single challenger (paper's Sec. 5.2 'integral behaviour')
            assert len({W for (W, c) in gamma}) == len(gamma)
            # lower bound: uniform x over all m! rankings; every pair (W,c) is covered with prob exactly 1/(k+1)
            P = pairs(m, k)
            for (W, c) in P:
                cnt = sum(1 for p in R if beats(p, c, W))
                assert F(cnt, len(R)) == F(1, k+1), (m, k, W, c, cnt)
            nobj += len(R) + len(P)
            print(f"  m={m} k={k}: u*_k = 1/{k+1} certified ({len(R)} rankings, {len(P)} pairs)")
    print(f"  A objects checked: {nobj}")

# ---------------- B: LP solves ----------------
def solve_simplified(m, k, literal):
    R = list(rankings(m)); P = pairs(m, k, literal)
    h = highspy.Highs(); h.setOptionValue("output_flag", False); h.setOptionValue("threads", 1)
    inf = highspy.kHighsInf
    n = len(P)
    # vars: gamma_0..gamma_{n-1}, u
    for _ in range(n): h.addVar(0, inf)
    h.addVar(-inf, inf)
    h.changeColCost(n, 1.0)
    h.addRow(1, 1, n, np.arange(n, dtype=np.int32), np.ones(n))
    for p in R:   # u - sum_{covered} gamma >= 0
        idx = [i for i, (W, c) in enumerate(P) if beats(p, c, W)]
        h.addRow(0, inf, len(idx)+1, np.array(idx+[n], dtype=np.int32), np.array([-1.0]*len(idx)+[1.0]))
    h.run()
    return h.getInfo().objective_function_value

def part_B(mmax=6):
    print("== B: HiGHS solves of (14)-(15) ==")
    for m in range(3, mmax+1):
        for k in range(1, m):
            v = solve_simplified(m, k, False)
            vl = solve_simplified(m, k, True) if m <= 5 else float('nan')
            ok = abs(v - 1/(k+1)) < 1e-9
            print(f"  m={m} k={k}: c notin W -> {v:.9f} (1/(k+1)={1/(k+1):.9f}, match={ok});  literal c in C -> {vl:.3g}")
            assert ok

# ---------------- C: alpha* lower bounds ----------------
def alpha_of_profile(m, k, prof):  # prof: dict pos-vector -> Fraction weight
    best = None
    for W in itertools.combinations(range(m), k):
        mx = max(sum((w for p, w in prof.items() if beats(p, c, W)), F(0)) for c in range(m) if c not in W)
        best = mx if best is None else min(best, mx)
    return best

def cyclic_profile(m):
    prof = {}
    for s in range(m):
        order = [(s+i) % m for i in range(m)]
        pos = [0]*m
        for i, c in enumerate(order): pos[c] = i
        prof[tuple(pos)] = prof.get(tuple(pos), 0) + F(1, m)
    return prof

def alpha_star_bruteforce(m, k):
    """alpha*(m,k) = max over challenger maps y: W -> c of LP max{a : P_x(y(W),W) >= a}; float LP, then exact recheck."""
    R = list(rankings(m)); Ws = list(itertools.combinations(range(m), k))
    chal = [[c for c in range(m) if c not in W] for W in Ws]
    best = (-1, None)
    inf = highspy.kHighsInf
    for choice in itertools.product(*chal):
        h = highspy.Highs(); h.setOptionValue("output_flag", False); h.setOptionValue("threads", 1)
        n = len(R)
        for _ in range(n): h.addVar(0, inf)
        h.addVar(0, inf); h.changeColCost(n, -1.0)
        h.addRow(1, 1, n, np.arange(n, dtype=np.int32), np.ones(n))
        for W, c in zip(Ws, choice):
            idx = [i for i, p in enumerate(R) if beats(p, c, W)]
            h.addRow(0, inf, len(idx)+1, np.array(idx+[n], dtype=np.int32), np.array([1.0]*len(idx)+[-1.0]))
        h.run()
        v = -h.getInfo().objective_function_value
        if v > best[0] + 1e-12:
            best = (v, list(h.getSolution().col_value[:n]))
    v, x = best
    # exact recheck of the witness profile: rationalize, renormalize, compute alpha exactly from definition
    xr = {R[i]: F(xi).limit_denominator(10**6) for i, xi in enumerate(x) if xi > 1e-12}
    tot = sum(xr.values()); xr = {p: w/tot for p, w in xr.items()}
    return v, alpha_of_profile(m, k, xr), len(xr)

def part_C():
    print("== C: alpha* lower bounds vs u*_k (paper eq. 1; exact) ==")
    a = alpha_of_profile(3, 1, cyclic_profile(3))
    print(f"  3-cycle, k=1: alpha >= {a}  vs u*_1 = 1/2  -> u* < alpha: {a > F(1,2)}")
    for m in range(4, 10):
        for k in (2, 3):
            if k < m:
                a = alpha_of_profile(m, k, cyclic_profile(m))
                print(f"  cyclic m={m}, k={k}: alpha >= {a} = {float(a):.4f}   u*_{k} = 1/{k+1};  alpha > u*: {a > F(1,k+1)}")
    v, aex, supp = alpha_star_bruteforce(4, 2)
    print(f"  brute force alpha*(4,2): LP value {v:.6f}; exact recheck of witness (support {supp}): {aex} = {float(aex):.6f}"
          f"  (paper Table 3: 0.400); > u*_2=1/3: {aex > F(1,3)}")

# ---------------- D: Sec 5.1 LP relaxation vs Q ----------------
def lp_relax(m, k, Q):
    R = list(rankings(m)); Ws = list(itertools.combinations(range(m), k))
    P = [(W, c) for W in Ws for c in range(m) if c not in W]
    inf = highspy.kHighsInf
    h = highspy.Highs(); h.setOptionValue("output_flag", False); h.setOptionValue("threads", 1)
    nx, ny = len(R), len(P)
    for _ in range(nx): h.addVar(0, inf)
    for _ in range(ny): h.addVar(0, 1)
    h.addVar(0, inf); A = nx+ny; h.changeColCost(A, -1.0)
    h.addRow(1, 1, nx, np.arange(nx, dtype=np.int32), np.ones(nx))
    for W in Ws:
        idx = [nx+j for j, (W2, c) in enumerate(P) if W2 == W]
        h.addRow(1, 1, len(idx), np.array(idx, dtype=np.int32), np.ones(len(idx)))
    for j, (W, c) in enumerate(P):   # sum_cov x - Q y - alpha >= -Q
        idx = [i for i, p in enumerate(R) if beats(p, c, W)]
        h.addRow(-Q, inf, len(idx)+2, np.array(idx+[nx+j, A], dtype=np.int32), np.array([1.0]*len(idx)+[-Q, -1.0]))
    h.run()
    return -h.getInfo().objective_function_value

def part_D():
    print("== D: Sec. 5.1 LP relaxation optimum as Q varies ==")
    for (m, k) in [(3, 2), (4, 2), (5, 2), (5, 3)]:
        vals = [(Q, lp_relax(m, k, Q)) for Q in (1, 2, 5, 10, 100)]
        print(f"  m={m} k={k} (m-k={m-k}): " + ", ".join(f"Q={Q}: {v:.4f}" for Q, v in vals))

# ---------------- E: negative controls ----------------
def part_E():
    print("== E: negative controls ==")
    m, k = 5, 2
    R = list(rankings(m))
    # (i) gamma mixing two different (k+1)-sets: a ranking can cover two pairs -> max coverage > 1/(k+1)
    g = {((1, 2), 0): F(1, 2), ((3, 4), 0): F(1, 2)}
    mx = max(coverage(p, g) for p in R)
    print(f"  (i) gamma on two pairs sharing challenger 0: max coverage {mx} (expect 1 > 1/3): {mx == 1}")
    # (ii) gamma uniform on the pairs whose challenger is 0: the ranking with 0 on top covers all of it -> 1
    P0 = [pc for pc in pairs(m, k) if pc[1] == 0]; g = {pc: F(1, len(P0)) for pc in P0}
    mx = max(coverage(p, g) for p in R)
    print(f"  (ii) gamma uniform on {len(P0)} pairs with challenger 0: max coverage {mx} (expect 1): {mx == 1}")
    # (ii') second, structurally different optimal certificate: uniform gamma over ALL pairs (symmetry) -> exactly 1/3
    P = pairs(m, k); g = {pc: F(1, len(P)) for pc in P}
    covs = {coverage(p, g) for p in R}
    print(f"  (ii') uniform gamma over all {len(P)} pairs: coverage set {covs} (expect {{1/3}}): {covs == {F(1,3)}}")
    # (iii) literal pairs c in W are never covered
    lit = [(W, c) for W, c in pairs(m, k, True) if c in W]
    nc = sum(1 for p in R for (W, c) in lit if beats(p, c, W))
    print(f"  (iii) pairs with c in W covered by any ranking: {nc} (expect 0), checked {len(R)*len(lit)} incidences")
    # (iv) broken checker (non-strict 'c >= W' including c in W) must break the literal-zero result
    nc2 = sum(1 for p in R for (W, c) in lit if all(p[c] <= p[w] for w in W))
    print(f"  (iv) mutant non-strict comparator covers c-in-W pairs {nc2} times (expect > 0): {nc2 > 0}")

if __name__ == "__main__":
    part_A(); part_B(); part_C(); part_D(); part_E()
