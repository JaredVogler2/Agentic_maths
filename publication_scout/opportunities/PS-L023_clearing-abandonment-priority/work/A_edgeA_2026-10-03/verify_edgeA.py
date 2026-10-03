#!/usr/bin/env python3
"""PS-L023 edge A (n1 = 1, gamma1 = gamma2 = 1) for all n: checks for PROOF_EDGE_A.md.

Notation (a = mu1/gamma, b = mu2/gamma, F = b(a-b)/a, c0 = b/a, c1 = (b+1)/(a+1), kappa_j = (a-1) j + a b):
  L(n) = n (L(n-1) + b/(b+n-1)) / (n+a),  L(0) = 0
  U(n) = ((n-1) U(n-1) + b L(n-1)) / (n+b), U(1) = 0
  X(n) = (b+1)(L(n) - U(n)),  Qt(n) = (b+n) L(n)/n,  D(n) = Qt(n) - c0,  Z(n) = X(n) - c0.

Sections
  sym   : sympy proofs of every algebraic step, with n, L(n-1), U(n-1), ... as free symbols (valid for all n).
  exact : Fraction arithmetic on random rational (a,b) for n = 1..NMAX (default 500): every lemma identity and
          every inequality of the proof, plus the closed-form sum for Z.
  dp    : Delta(1,n) from an exact DP (red team's solve_fast, imported read-only) vs w2 (r - X(n))/(b+1), and
          Delta(1,n) >= 0 under (C) incl. (C)-boundary points.
  neg   : negative controls (perturbed recursions / perturbed invariants must FAIL).
Usage: python3 verify_edgeA.py [sym|exact|dp|neg|all] [NMAX] [NSETS]
"""
import os
import random
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
RT = os.path.join(HERE, "..", "..", "red_team", "redteam_2026-10-03")


# ----------------------------------------------------------------------------------------------- symbolic
def sym():
    import sympy as sp
    a, b, n, Lp, Up, Zp, Dp, Z, D = sp.symbols("a b n Lp Up Zp Dp Z D")
    F = b * (a - b) / a
    c0 = b / a
    kap = lambda j: (a - 1) * j + a * b
    checks = 0

    def zero(expr, name):
        nonlocal checks
        r = sp.simplify(sp.together(sp.expand(expr)))
        assert r == 0, (name, r)
        checks += 1
        print("  [sym ok] %s" % name)

    # one step of the (L,U) recursion, symbolic n >= 2, symbolic L(n-1)=Lp, U(n-1)=Up
    Ln = n * (Lp + b / (b + n - 1)) / (n + a)
    Un = ((n - 1) * Up + b * Lp) / (n + b)
    Xn, Xp = (b + 1) * (Ln - Un), (b + 1) * (Lp - Up)
    Qn, Qp = (b + n) * Ln / n, (b + n - 1) * Lp / (n - 1)
    Dn, Dpp = Qn - c0, Qp - c0
    Zn, Zpp = Xn - c0, Xp - c0
    # Lemma 1: D recursion
    zero((n + a) * (b + n - 1) * Dn - (b + n) * (n - 1) * Dpp - F, "Lemma 1: (n+a)(b+n-1)D(n) = (b+n)(n-1)D(n-1) + F")
    # Lemma 1 at n = 1 (D(1) from L(1) = 1/(1+a))
    zero(((b + 1) / (a + 1) - c0) - F / (b * (a + 1)), "Lemma 1 base: D(1) = F/(b(a+1)) = (a-b)/(a(a+1))")
    # Lemma 2: Z recursion
    zero((n + b) * Zn - (n - 1) * Zpp - (b + 1) * (n * Dn - (n - 1) * Dpp),
         "Lemma 2: (n+b)Z(n) = (n-1)Z(n-1) + (b+1)(nD(n) - (n-1)D(n-1))")
    zero(((b + 1) * (1 / (a + 1)) - c0) - (((b + 1) / (a + 1)) - c0), "Lemma 2 base: Z(1) = D(1) (U(1) = 0)")
    # Lemma 4 (fixed point): D(n) - D*(n) = p_n (D(n-1) - D*(n))
    p = (b + n) * (n - 1) / ((n + a) * (b + n - 1))
    Dstar = F / (a * (n + b - 1) + b)
    Dn_rec = p * Dp + F / ((n + a) * (b + n - 1))
    zero(Dn_rec - Dstar - p * (Dp - Dstar), "Lemma 4: D(n)-D*(n) = p_n (D(n-1)-D*(n))")
    zero((n + a) * (b + n - 1) - (b + n) * (n - 1) - (a * (n + b - 1) + b), "Lemma 4: (1-p_n)(n+a)(b+n-1) = a(n+b-1)+b")
    zero((a * (n + b) + b) - (a * (n + b - 1) + b) - a, "Lemma 4: D* denominators increase by a")
    zero(Dstar.subs(n, 2) * (a * (b + 1) + b) - F, "Lemma 4 base: D*(2) = F/(a(b+1)+b)")
    # Lemma 5 (key linear identity): induction step, all n
    Y = lambda Zv, Dv, m: (b + 1 - a) * (b + m) * Zv - (b + 1) * (F - kap(m) * Dv)
    # step identity: Y_n = ((n-1)/(n+b-1)) Y_{n-1} + b(b+1)(...)*R_D-type residual; check via combination
    RD = (n + a) * (b + n - 1) * D - (b + n) * (n - 1) * Dp - F
    RZ = (n + b) * Z - (n - 1) * Zp - (b + 1) * (n * D - (n - 1) * Dp)
    expr = (n + b - 1) * Y(Z, D, n) - (n - 1) * Y(Zp, Dp, n - 1)
    # claim: expr = (b+1-a)(n+b-1) RZ - (b+1) b ... ; solve for the multiplier of RD
    lam = sp.symbols("lam")
    sol = sp.solve(sp.Poly(sp.expand(expr - (b + 1 - a) * (n + b - 1) * RZ - lam * RD), Z, Zp, D, Dp).coeffs(), lam)
    assert sol, "no multiplier"
    print("  Lemma 5 step multiplier of R_D:", sol)
    zero(expr - (b + 1 - a) * (n + b - 1) * RZ - sol[lam] * RD,
         "Lemma 5 step: (n+b-1)Y_n - (n-1)Y_{n-1} = (b+1-a)(n+b-1) R_Z + lam R_D")
    zero(Y(F / (b * (a + 1)), F / (b * (a + 1)), 1), "Lemma 5 base: Y_1 = 0")
    # kappa algebra used in the proof
    zero(kap(n) + (b + 1 - a) * n - b * (n + a), "kappa_n + (b+1-a) n = b(n+a)")
    zero(kap(n - 1) + (n + b - 1) * (b + 1 - a) - b * (n + b), "kappa_{n-1} + (n+b-1)(b+1-a) = b(n+b)")
    # Lemma 6: telescoping numerator
    Nk = (n + a) * (b + n - 1) * kap(n - 1) - (n - 1) * (b + n) * kap(n) - kap(n) * kap(n - 1)
    zero(Nk - a * (b + 1 - a) * (b + n - 1), "Lemma 6: N_n = a(b+1-a)(b+n-1)")
    # Lemma 7 (first-order recursion (*)): polynomial certificate
    E = (b + 1 - a) * (b + n - 1) * ((b + 1) * a * F - (n + a) * (b + n) * kap(n - 1) * Z + (b + n) * (n - 1) * kap(n) * Zp)
    zero(E - ((b + 1) * kap(n) * kap(n - 1) * RD - (n + a) * (b + n - 1) * kap(n - 1) * Y(Z, D, n)
              + (b + n) * (n - 1) * kap(n) * Y(Zp, Dp, n - 1)),
         "Lemma 7 certificate: (b+1-a)(b+n-1)*[(*) residual] = (b+1)k_n k_{n-1} R_D - (n+a)(b+n-1)k_{n-1} Y_n + (b+n)(n-1)k_n Y_{n-1}")
    # (*) at n = 1 from the base values
    zero((1 + a) * (b + 1) * kap(0) * (F / (b * (a + 1))) - a * (b + 1) * F, "Lemma 7 base: (*) at n=1 with Z(0)-term 0")
    # Upper bound recursion with c = D(1)
    c = sp.symbols("c")
    zero(((n + b) * (Z - c) - (n - 1) * (Zp - c) - (b + 1) * (n * D - (n - 1) * Dp - c)) - RZ,
         "Lemma 8: (n+b)(Z(n)-c) = (n-1)(Z(n-1)-c) + (b+1)(nD(n)-(n-1)D(n-1)-c) given R_Z = 0")
    zero(((b + 1) / (a + 1) - c0) - (a - b) / (a * (a + 1)), "c1 - c0 = (a-b)/(a(a+1))")
    print("SYM: %d symbolic identities verified (all n, all a,b)" % checks)
    return checks


# ----------------------------------------------------------------------------------------------- exact numerics
def seqs(a, b, N):
    L = [Fr(0)] * (N + 1)
    U = [Fr(0)] * (N + 1)
    for n in range(1, N + 1):
        L[n] = n * (L[n - 1] + b / (b + n - 1)) / (n + a)
        U[n] = Fr(0) if n == 1 else ((n - 1) * U[n - 1] + b * L[n - 1]) / (n + b)
    return L, U


def rq(rng, hi=40, dhi=12):
    return Fr(rng.randint(1, hi), rng.randint(1, dhi))


def param_sets(nsets, seed=20261003):
    rng = random.Random(seed)
    S = []
    # structured cases: a = b, a = b+1 (degenerate Lemma 5), a < 1 with kappa sign change, extremes
    S += [(Fr(2), Fr(2)), (Fr(3), Fr(2)), (Fr(7, 2), Fr(5, 2)), (Fr(1, 2), Fr(1, 10)), (Fr(1, 3), Fr(1, 20)),
          (Fr(9, 10), Fr(1, 50)), (Fr(1, 10), Fr(5)), (Fr(1, 2), Fr(3)), (Fr(50), Fr(1, 100)), (Fr(1, 100), Fr(50)),
          (Fr(1), Fr(1, 7)), (Fr(1), Fr(7)), (Fr(3), Fr(1))]
    while len(S) < nsets:
        S.append((rq(rng), rq(rng)))
    return S


def exact(NMAX=500, NSETS=60):
    t0 = time.time()
    nchk = 0
    nineq = 0
    out = open(os.path.join(HERE, "exact_output.txt"), "w")
    sets = param_sets(NSETS)
    for idx, (a, b) in enumerate(sets):
        L, U = seqs(a, b, NMAX)
        F = b * (a - b) / a
        c0, c1 = b / a, (b + 1) / (a + 1)
        kap = lambda j: (a - 1) * j + a * b
        D = [None] + [(b + n) * L[n] / n - c0 for n in range(1, NMAX + 1)]
        Z = [None] + [(b + 1) * (L[n] - U[n]) - c0 for n in range(1, NMAX + 1)]
        lo, hi = min(c0, c1), max(c0, c1)
        # closed-form sum for Z (Lemma 7 corollary) needs kappa_j > 0, j <= n
        Ssum = Fr(0)
        prodA = Fr(1)  # prod_{i=k}^{n} (i+a) handled incrementally below
        for n in range(1, NMAX + 1):
            X = Z[n] + c0
            # Lemma 1
            if n == 1:
                assert D[1] == F / (b * (a + 1)); nchk += 1
            else:
                assert (n + a) * (b + n - 1) * D[n] == (b + n) * (n - 1) * D[n - 1] + F; nchk += 1
                assert (n + b) * Z[n] == (n - 1) * Z[n - 1] + (b + 1) * (n * D[n] - (n - 1) * D[n - 1]); nchk += 1
                # Lemma 7 (*)
                assert (n + a) * (b + n) * kap(n - 1) * Z[n] == (b + n) * (n - 1) * kap(n) * Z[n - 1] + a * (b + 1) * F
                nchk += 1
            # Lemma 5
            assert (b + 1 - a) * (b + n) * Z[n] == (b + 1) * (F - kap(n) * D[n]); nchk += 1
            # Lemma 3/4: D between 0 and D(1), monotone, D >= D*(n)
            Dstar = F / (a * (n + b - 1) + b)
            if F > 0:
                assert 0 < Dstar <= D[n] <= D[1] and (n == 1 or D[n] <= D[n - 1])
            elif F < 0:
                assert 0 > Dstar >= D[n] >= D[1] and (n == 1 or D[n] >= D[n - 1])
            else:
                assert D[n] == 0
            nineq += 1
            # Theorem: X between c0 and c1; sign(Z) = sign(F); sign(Z - D(1)) = -sign(F)
            assert lo <= X <= hi; nineq += 1
            if F != 0:
                assert (Z[n] > 0) == (F > 0) and Z[n] != 0
                assert (Z[n] - D[1]) * F <= 0
                nineq += 1
            # closed-form positive sum, when kappa_j > 0 for all j <= n
            if kap(n) > 0:  # kappa is monotone in j and kappa_0 = ab > 0, so kappa_j > 0 for all j <= n
                if n <= 60 or n == NMAX:
                    s = Fr(0)
                    for k in range(1, n + 1):
                        # Gamma(k+a)/Gamma(n+1+a) = 1/prod_{i=k}^{n}(i+a); (n-1)!/(k-1)! = prod_{i=k}^{n-1} i
                        g = Fr(1)
                        for i in range(k, n + 1):
                            g /= (i + a)
                        for i in range(k, n):
                            g *= i
                        s += g / ((b + k) * kap(k - 1) * kap(k))
                    assert Z[n] == a * (b + 1) * F * kap(n) * s
                    nchk += 1
        msg = "set %3d a=%s b=%s n<=%d ok (%.1fs)" % (idx, a, b, NMAX, time.time() - t0)
        print(msg); out.write(msg + "\n"); out.flush()
    msg = "EXACT: %d parameter sets x n<=%d: %d exact identities, %d exact inequality checks, 0 failures (%.1fs)" % (
        len(sets), NMAX, nchk, nineq, time.time() - t0)
    print(msg); out.write(msg + "\n"); out.close()
    return nchk, nineq


# ----------------------------------------------------------------------------------------------- DP cross-check
def dp(NSETS=24, N=40):
    sys.path.insert(0, RT)
    from rt_dp import solve_fast
    rng = random.Random(77)
    t0 = time.time()
    nid = nge = 0
    out = open(os.path.join(HERE, "dp_output.txt"), "w")
    for s in range(NSETS):
        a, b = rq(rng, 30, 8), rq(rng, 30, 8)
        c0, c1 = b / a, (b + 1) / (a + 1)
        T = max(c0, c1)
        w2 = rq(rng, 10, 5)
        if s % 3 == 0:
            r = T  # exactly on the (C) boundary
        elif s % 3 == 1:
            r = T * Fr(rng.randint(101, 150), 100)
        else:
            r = T * Fr(rng.randint(60, 99), 100)  # (C) fails: identity holds up to first violation
        w1 = r * w2
        g = Fr(rng.randint(1, 5), rng.randint(1, 3))  # common gamma, rates scaled
        params = (a * g, b * g, g, g, w1, w2)
        R, Delta, C = solve_fast(params, 1, N)
        L, U = seqs(a, b, N)
        for n in range(1, N + 1):
            X = (b + 1) * (L[n] - U[n])
            pred = w2 * (r - X) / (b + 1)
            assert Delta[(1, n)] == pred, (a, b, n)
            nid += 1
            if Delta[(1, n)] < 0:
                break  # identity is only claimed up to the first violation
        if r >= T:
            assert all(Delta[(1, n)] >= 0 for n in range(1, N + 1)); nge += N
        msg = "set %2d a=%s b=%s gamma=%s r/T=%s: identity ok, %s" % (s, a, b, g, r / T,
                                                                      "Delta>=0" if r >= T else "(C) fails")
        print(msg); out.write(msg + "\n")
    msg = "DP: %d sets, %d exact Delta(1,n) identity checks, %d Delta>=0 checks under (C) (%.1fs)" % (
        NSETS, nid, nge, time.time() - t0)
    print(msg); out.write(msg + "\n"); out.close()
    return nid, nge


# ----------------------------------------------------------------------------------------------- negative controls
def neg(N=200):
    out = open(os.path.join(HERE, "neg_output.txt"), "w")
    lines = []
    fails = 0
    tests = 0

    def rep(s):
        print(s); lines.append(s)

    sets = param_sets(20, seed=5)
    # NC1: perturb the U recursion (b L(n-1) -> (b+1/10) L(n-1)); key identity (Lemma 5) and betweenness must fail
    def run(pertL=Fr(0), pertU=Fr(0), kshift=Fr(0)):
        bad_id = bad_bt = 0
        for a, b in sets:
            F = b * (a - b) / a
            c0, c1 = b / a, (b + 1) / (a + 1)
            L = [Fr(0)] * (N + 1); U = [Fr(0)] * (N + 1)
            for n in range(1, N + 1):
                L[n] = n * (L[n - 1] + b / (b + n - 1 + pertL)) / (n + a)
                U[n] = Fr(0) if n == 1 else ((n - 1) * U[n - 1] + (b + pertU) * L[n - 1]) / (n + b)
            id_ok = bt_ok = True
            for n in range(1, N + 1):
                D = (b + n) * L[n] / n - c0
                Z = (b + 1) * (L[n] - U[n]) - c0
                k = (a - 1) * n + a * b + kshift
                if (b + 1 - a) * (b + n) * Z != (b + 1) * (F - k * D):
                    id_ok = False
                if not (min(c0, c1) <= Z + c0 <= max(c0, c1)):
                    bt_ok = False
            bad_id += (not id_ok); bad_bt += (not bt_ok)
        return bad_id, bad_bt

    for name, kw in (("NC1 U-recursion b->b+1/10", dict(pertU=Fr(1, 10))),
                     ("NC2 L-forcing b/(b+n-1) -> b/(b+n-1+1/10)", dict(pertL=Fr(1, 10))),
                     ("NC3 kappa_n -> kappa_n + 1/10 (identity only)", dict(kshift=Fr(1, 10))),
                     ("NC0 unperturbed (control)", dict())):
        bi, bb = run(**kw)
        tests += 1
        rep("%s: %d/%d sets violate Lemma 5 identity, %d/%d sets violate betweenness" % (name, bi, len(sets), bb, len(sets)))
        if name.startswith("NC0"):
            assert bi == 0 and bb == 0
        else:
            assert bi > 0, name
            fails += 1
    # NC4: the naive invariant h(n) >= c0 (i.e. E(n) = nD(n) nondecreasing) is FALSE in general -> it cannot replace Lemma 7
    cnt = 0
    for a, b in [(Fr(5), Fr(1, 10)), (Fr(10), Fr(1, 100)), (Fr(2), Fr(1, 5))]:
        L, U = seqs(a, b, 60)
        c0 = b / a
        E = [n * ((b + n) * L[n] / n - c0) for n in range(1, 61)]
        dec = [i + 2 for i in range(59) if E[i + 1] < E[i]]
        cnt += bool(dec)
        rep("NC4 naive invariant nD(n) nondecreasing, a=%s b=%s: first failure at n=%s" % (a, b, dec[0] if dec else None))
    assert cnt == 3
    tests += 1; fails += 1
    # NC5: the pure cone invariant (impulse response of the homogeneous (D,Z) system >= 0) is FALSE
    a, b = Fr(50), Fr(2)
    D = Fr(1); Z = (b + 1) * 2 / (2 + b); worst = Z
    for m in range(3, 30):
        p = (b + m) * (m - 1) / ((m + a) * (b + m - 1))
        Dn = p * D
        Z = ((m - 1) * Z + (b + 1) * (m * Dn - (m - 1) * D)) / (m + b); D = Dn
        worst = min(worst, Z)
    rep("NC5 homogeneous impulse response from k=2, a=50 b=2: min Z = %.4g (<0: cone invariant fails)" % float(worst))
    assert worst < 0
    tests += 1; fails += 1
    # NC6: dropping the a(b+1)F forcing in (*) gives Z(n) of the wrong sign? (forcing is what keeps the sign) - check
    # that with forcing sign flipped the recursion (*) produces sign violations
    a, b = Fr(5), Fr(1)
    F = b * (a - b) / a
    kap = lambda j: (a - 1) * j + a * b
    Zs = F / (b * (a + 1)); viol = None
    for n in range(2, 200):
        Zs = ((b + n) * (n - 1) * kap(n) * Zs - a * (b + 1) * F) / ((n + a) * (b + n) * kap(n - 1))
        if Zs < 0:
            viol = n; break
    rep("NC6 (*) with forcing sign flipped, a=5 b=1: Z first negative at n=%s" % viol)
    assert viol is not None
    tests += 1; fails += 1
    rep("NEG: %d negative-control families run, %d fail as expected (+1 unperturbed control passes)" % (tests, fails))
    out.write("\n".join(lines) + "\n"); out.close()


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    NMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 500
    NSETS = int(sys.argv[3]) if len(sys.argv) > 3 else 60
    if what in ("sym", "all"):
        sym()
    if what in ("neg", "all"):
        neg()
    if what in ("dp", "all"):
        dp()
    if what in ("exact", "all"):
        exact(NMAX, NSETS)
