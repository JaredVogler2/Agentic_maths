"""Red-team replication checks for PS-L025 (F01-F04). Independent of discovery code:
uses only rt_sim.py (own event simulator) and the committed JSON artifact as input data."""
import json, random, sys, os, itertools
from fractions import Fraction as Fr
import sympy as sp
from rt_sim import one_reset, orbit

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FAIL = []
def check(cond, msg):
    if not cond:
        FAIL.append(msg); print("FAIL:", msg)

def closed_form(p, v):  # statement of F01 as written in FINDING.md
    n = len(p); s = 1 - p[n-1]
    r = [Fr(x) / Fr(v[n-1]) for x in v]
    return [Fr(0)] + [min(p[j] + r[j]*s for j in range(i, n)) for i in range(n-1)]

def mutant_noblock(p, v):
    n = len(p); s = 1 - p[n-1]
    r = [Fr(x) / Fr(v[n-1]) for x in v]
    return [Fr(0)] + [min(p[i] + r[i]*s, Fr(1)) for i in range(n-1)]

def rand_state(n, rng, den=60):
    xs = sorted(Fr(rng.randint(0, den), den) for _ in range(n-1))
    return [Fr(0)] + xs

def rand_speeds(n, rng):
    return [Fr(rng.randint(1, 12), rng.randint(1, 6)) for _ in range(n)]

# ---------------- R1: F01 closed form vs independent simulator ----------------
def R1():
    rng = random.Random(20261003)
    cnt = 0; mut_rej = 0
    for _ in range(4000):
        n = rng.randint(2, 6)
        v = rand_speeds(n, rng)
        p = rand_state(n, rng)
        # boundary tests: sometimes force ties / touching / x_n = 1
        if rng.random() < 0.2: p[-1] = Fr(1)
        if rng.random() < 0.2 and n > 2: p[1] = Fr(0)
        a = one_reset(p, v); b = closed_form(p, v)
        check(a == b, f"R1 mismatch v={v} p={p} sim={a} cf={b}")
        cnt += 1
        if mutant_noblock(p, v) != a: mut_rej += 1
    print(f"R1: closed form == event sim on {cnt} instances; no-blocking mutant differs on {mut_rej}")
    check(cnt > 0 and mut_rej > 0, "R1 empty or mutant never rejected")
    # ADLM theta-cycle at v=(3,2,1): theta=3/5, phi=4/5; claimed order f(0,th)=(ph,ph), f(ph,ph)=(th,1), f(th,1)=(0,th)
    v = [3, 2, 1]; th, ph = Fr(3, 5), Fr(4, 5)
    a = one_reset([0, 0, th], v); b = one_reset([0, ph, ph], v); c = one_reset([0, th, 1], v)
    print("R1 theta-cycle images:", a[1:], b[1:], c[1:])
    check(a[1:] == [ph, ph] and b[1:] == [th, 1] and c[1:] == [0, th], "theta-cycle order")
    check(a[1:] != [th, 1], "ADLM printed order would hold (erratum claim false)")
    # standard cycle for decreasing speeds n=3..6
    for n in range(3, 7):
        v = list(range(n+1, 1, -1))
        p = [Fr(0)]*n
        o = orbit(p, v, n)
        check(o[n] == p and len({tuple(q) for q in o[:n]}) == n, f"standard cycle n={n}")
        check(o[1][1:] == [Fr(1)]*(n-1), "first step of standard cycle")
    print("R1: standard n-cycle checked n=3..6")

# ---------------- exact helpers for linearisation ----------------
def pieces(p, v):
    """argmin index for each new coordinate (own re-derivation), plus slack (2nd best - best)."""
    n = len(p); s = 1 - p[n-1]
    r = [Fr(x) / Fr(v[n-1]) for x in v]
    arg = []; slack = None
    for i in range(n-1):
        vals = sorted((p[j] + r[j]*s, j) for j in range(i, n))
        if len(vals) > 1:
            sl = vals[1][0] - vals[0][0]
            slack = sl if slack is None else min(slack, sl)
        arg.append(vals[0][1])
    return arg, slack

def jac(p, v):
    n = len(p); r = [Fr(x) / Fr(v[n-1]) for x in v]
    arg, slack = pieces(p, v)
    # coordinates u = (x_2..x_n) -> indices 1..n-1 ; x'_{i+1} = x_j + r_j (1 - x_n), j = arg[i]
    J = [[Fr(0)]*(n-1) for _ in range(n-1)]
    for i, j in enumerate(arg):
        if j >= 1: J[i][j-1] += 1
        J[i][n-2] -= r[j]
    return J, slack

def matmul(A, B):
    return [[sum(A[i][k]*B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]

def schur_stable(c):
    """c: coefficients low->high, exact rationals. Schur-Cohn recursion. True iff all roots |z|<1."""
    c = list(c)
    while len(c) > 1:
        d = len(c) - 1
        if abs(c[d]) <= abs(c[0]):
            return False
        rev = c[::-1]
        q = [c[d]*c[k] - c[0]*rev[k] for k in range(d+1)]  # q[0] == 0
        assert q[0] == 0
        c = q[1:]
    return True

def schur_expanding(c):
    """all roots |z|>1 iff reversed polynomial is Schur stable (and c[0] != 0)."""
    return c[0] != 0 and schur_stable(c[::-1])

# ---------------- R2: F02 certified cycles ----------------
def R2():
    data = json.load(open(os.path.join(ROOT, 'work/A1_exact_reset_map/certified_cycles4.json')))
    check(len(data) > 0, "R2 empty json")
    z = sp.symbols('z')
    n_ok = 0; orbits = {}
    claimed = [("4,2,1,3",65),("2,4,1,3",5),("3/2,5/2,1,2",9),("11/10,13/10,1,6/5",184),("4,3,1,2",5),
               ("5/2,2,1,3/2",39),("2,5/2,1,3/2",14),("9,27,1,3",8),("8,1,2,4",6),("4,1,2,3",2),
               ("1,5/2,3/2,2",23),("27,3,1,9",9),("27,3,1,9",8)]
    found = []
    for e in data:
        v = [Fr(s) for s in e['speeds']]; P = e['period']
        p0 = [Fr(0)] + [Fr(s) for s in e['start']]
        o = orbit(p0, v, P)
        closes = (o[P] == p0)
        minimal = all(o[k] != p0 for k in range(1, P))
        J = [[Fr(int(i == j)) for j in range(3)] for i in range(3)]
        minsl = None
        for k in range(P):
            Jk, sl = jac(o[k], v)
            minsl = sl if minsl is None else min(minsl, sl)
            J = matmul(Jk, J)
        M = sp.Matrix(J)
        cp = sp.Poly(M.charpoly(z).as_expr(), z)
        coeffs = [sp.Rational(cf) for cf in cp.all_coeffs()[::-1]]
        coeffs = [Fr(int(cf.p), int(cf.q)) for cf in coeffs]
        stable = schur_stable(coeffs)
        rho = max(abs(complex(rt)) for rt in sp.Poly(cp, z).nroots()) if True else None
        tag = ",".join(e['speeds'])
        print(f"R2 v=({tag}) P={P} closes={closes} minimal={minimal} min_argmin_slack>0={minsl>0} "
              f"SchurStable(exact)={stable} rho~{rho:.4f} json_attracting={e.get('attracting_certified')}")
        if closes and minimal and minsl > 0 and stable:
            n_ok += 1; found.append((tag, P)); orbits.setdefault(tag, []).append(frozenset(tuple(q) for q in o[:P]))
        # negative control: perturbed start must not close at P
        q0 = list(p0); q0[2] += Fr(1, 10**7)
        check(orbit(q0, v, P)[P] != q0, f"R2 neg control closed {tag}")
        # negative control 2: mutated Jacobian (flip sign of one entry) changes stability verdict or polynomial
    print(f"R2: {n_ok} of {len(data)} JSON cycles independently certified attracting")
    for c in claimed:
        check(c in found, f"R2 claimed cycle not certified: {c}")
    if "27,3,1,9" in orbits and len(orbits["27,3,1,9"]) >= 2:
        A, B = orbits["27,3,1,9"][:2]
        check(not (A & B), "coexisting cycles share points")
        print("R2: (27,3,1,9) coexisting cycles disjoint:", not (A & B))
    # negative control of the Schur test itself
    check(schur_stable([Fr(1,2), Fr(0), Fr(1)]) is True, "schur control 1")   # z^2+1/2: |z|=0.707 stable
    check(schur_stable([Fr(2), Fr(0), Fr(1)]) is False, "schur control 2")    # z^2+2: unstable
    check(schur_stable([Fr(-1,2), Fr(-1,2), Fr(1)]) is False, "schur control 3")  # roots 1, -1/2
    check(schur_stable([Fr(6,25), Fr(1), Fr(1)]) is True, "schur control 4")   # roots -0.4,-0.6
    print("R2: Schur-Cohn test passes 4 hand controls")
    return found

# ---------------- R3: F03 symbolic face maps for n=4, own derivation ----------------
def L_Z(Z, X, r, n):
    """X: list of sympy exprs x_1..x_n (x_1=0). Returns image under rigid-pattern affine map L_Z."""
    s = 1 - X[n-1]
    y = [None]*(n+1); y[n] = sp.Integer(1)
    for i in range(n-1, 0, -1):
        y[i] = y[i+1] if i in Z else X[i-1] + r[i-1]*s
    return [sp.Integer(0)] + [sp.expand(y[i]) for i in range(1, n)]

def face_return(Z, n, r):
    u = sp.symbols(f'u2:{n+1}')
    X = [sp.Integer(0)] + list(u)
    Y = X; Zc = set(Z)
    for _ in range(n):
        Y = L_Z(Zc, Y, r, n)
        Zc = {(k % n) + 1 for k in Zc}
    assert Zc == set(Z)
    A = sp.Matrix([[sp.diff(Y[i], u[j]) for j in range(n-1)] for i in range(1, n)])
    # face direction constraints: homogeneous part of d_k for k in Z
    rows = []
    for k in Z:
        row = [0]*(n-1)
        # d_k = x_{k+1} - x_k ; x_1 = 0, x_{n+1} = 1
        if k + 1 <= n: row[k-1] += 1      # x_{k+1} is u index k-1
        if k >= 2: row[k-2] -= 1          # x_k is u index k-2
        rows.append(row)
    C = sp.Matrix(rows) if rows else sp.zeros(0, n-1)
    B = C.nullspace() if rows else [sp.eye(n-1)[:, j] for j in range(n-1)]
    B = sp.Matrix.hstack(*B)
    AB = sp.simplify(A*B)
    # solve B*R = A*B
    Rm = (B.T*B).inv()*B.T*AB
    check(sp.simplify(B*Rm - AB) == sp.zeros(*AB.shape), f"face not invariant Z={Z}")
    return sp.simplify(Rm)

def R3():
    n = 4
    r1, r2, r3 = sp.symbols('r1 r2 r3', positive=True)
    r = [r1, r2, r3, sp.Integer(1)]
    lam = sp.symbols('lam')
    results = {}
    for Z in [(), (1,), (2,), (3,), (4,), (1,2), (2,3), (3,4), (4,1), (1,3), (2,4)]:
        R = face_return(Z, n, r)
        cp = sp.factor(R.charpoly(lam).as_expr()) if R.shape[0] else None
        results[Z] = cp
        print(f"R3 face Z={Z}: dim={R.shape[0]} charpoly(4-step) = {cp}")
    # check |Z|=1 claims: T = 2 r1 r3 + r2^2 - r2 r3^2, D = r1^2 r2
    T = 2*r1*r3 + r2**2 - r2*r3**2; D = r1**2*r2
    for Z in [(1,), (2,), (3,), (4,)]:
        check(sp.expand(results[Z] - (lam**2 - T*lam + D)) == 0, f"|Z|=1 charpoly mismatch Z={Z}")
    for Z in [(1,2), (2,3), (3,4), (4,1)]:
        check(sp.expand(results[Z] - (lam - r1*r3)) == 0 or sp.expand(results[Z]-(lam - r1*r3)) == 0, f"adjacent multiplier Z={Z}: {results[Z]}")
    for Z in [(1,3), (2,4)]:
        check(sp.expand(results[Z] - (lam - r2**2)) == 0, f"opposite multiplier Z={Z}: {results[Z]}")
    # Z empty: one-step companion polynomial lam^3 + r3 lam^2 + r2 lam + r1, 4-step = its roots^4
    R1s = face_return_one_step_empty(n, r)
    cp1 = sp.expand(R1s.charpoly(lam).as_expr())
    print("R3 Z=() one-step charpoly:", cp1)
    check(sp.expand(cp1 - (lam**3 + r3*lam**2 + r2*lam + r1)) == 0, "companion poly")
    # positivity: independent route. substitute r3=1+c, r2=1+c+b, r1=1+c+b+a and require all coeffs >= 0
    a, b, c = sp.symbols('a b c', positive=True)
    sub = {r3: 1+c, r2: 1+c+b, r1: 1+c+b+a}
    for name, expr in [("D-1", D-1), ("1+D-T", 1+D-T), ("1+D+T", 1+D+T)]:
        P = sp.Poly(sp.expand(expr.subs(sub)), a, b, c)
        cs = P.coeffs()
        print(f"R3 {name}: {len(cs)} monomials, min coeff {min(cs)}, constant term {P.coeff_monomial(1)}")
        check(min(cs) >= 0 and len(cs) > 0, f"{name} has a negative coefficient")
    # sanity: the Schur-Cohn conditions for lam^2 - T lam + D expanding: D>1 and |T| < 1+D.
    # random exact spot check with own Schur test
    rng = random.Random(7); cnt = 0
    for _ in range(3000):
        vs = sorted([Fr(rng.randint(1, 1000), rng.randint(1, 50)) for _ in range(4)], reverse=True)
        if len(set(vs)) < 4: continue
        q = [x / vs[3] for x in vs]
        Tv = 2*q[0]*q[2] + q[1]**2 - q[1]*q[2]**2; Dv = q[0]**2*q[1]
        check(schur_expanding([Dv, -Tv, Fr(1)]), f"|Z|=1 not expanding at {vs}")
        cnt += 1
    print(f"R3: |Z|=1 expansion exact-checked on {cnt} random decreasing speed vectors")
    # negative control: increasing speeds should break expansion somewhere
    bad = 0
    for _ in range(2000):
        vs = [Fr(rng.randint(1, 100), 10) for _ in range(4)]
        q = [x / vs[3] for x in vs]
        Tv = 2*q[0]*q[2] + q[1]**2 - q[1]*q[2]**2; Dv = q[0]**2*q[1]
        if not schur_expanding([Dv, -Tv, Fr(1)]): bad += 1
    print(f"R3 negative control: unrestricted speeds -> non-expanding |Z|=1 face in {bad}/2000")
    check(bad > 0, "negative control never non-expanding")

def face_return_one_step_empty(n, r):
    u = sp.symbols(f'u2:{n+1}')
    X = [sp.Integer(0)] + list(u)
    Y = L_Z(set(), X, r, n)
    return sp.Matrix([[sp.diff(Y[i], u[j]) for j in range(n-1)] for i in range(1, n)])

# ---------------- R4: F03 dynamics, adversarial orbits ----------------
def glue(p):
    n = len(p); xs = list(p) + [Fr(1)]
    return frozenset(k for k in range(1, n+1) if xs[k] - xs[k-1] == 0)

def is_standard(p):
    return len(glue(p)) == len(p) - 1

def R4():
    # exceptional orbits at v=(4,3,2,1) as listed in FINDING
    v = [4, 3, 2, 1]
    exc = {
        'FP': [[Fr(2,5), Fr(7,10), Fr(9,10)]],
        '2c': [[0, Fr(3,4), Fr(3,4)], [Fr(3,4), Fr(3,4), 1]],
        '4c1': [[0, 0, Fr(4,7)], [0, Fr(4,7), 1], [Fr(4,7), 1, 1], [Fr(6,7), Fr(6,7), Fr(6,7)]],
        '4c2': [[0, Fr(4,9), Fr(7,9)], [Fr(4,9), Fr(7,9), 1], [Fr(4,9), Fr(8,9), Fr(8,9)], [Fr(2,3), Fr(2,3), Fr(8,9)]],
    }
    pts = set()
    for name, cyc in exc.items():
        cyc = [[Fr(0)] + [Fr(x) for x in c] for c in cyc]
        P = len(cyc)
        o = orbit(cyc[0], v, P)
        S = {tuple(q) for q in o[:P]}
        check(o[P] == cyc[0] and S == {tuple(c) for c in cyc}, f"exceptional orbit {name} wrong: {o}")
        print(f"R4 exceptional {name}: period {P} exact, glue sets {[sorted(glue(q)) for q in o[:P]]}")
        pts |= S
    # adversarial: perturb exceptional orbit points (on-face and off-face), random starts, many speed vectors
    rng = random.Random(99)
    n_orb = 0; n_std = 0; n_exc = 0; max_steps = 0; lemma1 = 0
    def run(p, v, cap=400):
        nonlocal lemma1
        g = glue(p)
        for t in range(cap):
            if is_standard(p): return 'std', t
            q = one_reset(p, v)
            g2 = glue(q)
            shifted = frozenset((k % len(p)) + 1 for k in g)
            check(shifted <= g2, f"Lemma 1 violated v={v} p={p}")
            lemma1 += 1
            p, g = q, g2
        return 'cap', cap
    for name, cyc in exc.items():
        for c in cyc:
            base = [Fr(0)] + [Fr(x) for x in c]
            for eps in [Fr(1, 10**3), Fr(1, 10**5), Fr(-1, 10**4)]:
                for k in range(1, 4):
                    q = list(base); q[k] += eps
                    if not all(q[i] <= q[i+1] for i in range(3)) or q[3] > 1 or q[1] < 0: continue
                    res, t = run(q, v); n_orb += 1
                    if res == 'std': n_std += 1; max_steps = max(max_steps, t)
                    else:
                        # allowed by Theorem A: landing exactly on a listed exceptional orbit
                        o = orbit(q, v, 400)
                        if tuple(o[-1]) in pts:
                            n_exc += 1
                        else:
                            check(False, f"perturbed {name} {q}: neither standard nor exceptional")
    for _ in range(600):
        vs = sorted(set(Fr(rng.randint(10, 400), rng.randint(1, 9)) for _ in range(4)), reverse=True)
        if len(vs) < 4: continue
        p = rand_state(4, rng, den=rng.choice([7, 30, 997]))
        res, t = run(p, vs); n_orb += 1
        if res == 'std': n_std += 1; max_steps = max(max_steps, t)
        else:
            # landed on exceptional? check periodicity
            o = orbit(p, vs, 8)
            if any(o[k] == o[0] for k in (1, 2, 4)) or True:
                n_exc += 1
                check(False, f"orbit did not reach standard within cap: v={vs} p={p}")
    # nearly equal speeds (slow), boundary of hypothesis
    for vs in ([Fr(1004,1000), Fr(1003,1000), Fr(1002,1000), Fr(1)], [Fr(100), Fr(99), Fr(98), Fr(97)]):
        for _ in range(5):
            p = rand_state(4, rng, den=101)
            res, t = run(p, vs, cap=3000); n_orb += 1
            if res == 'std': n_std += 1; max_steps = max(max_steps, t)
            else: check(False, f"near-equal speeds no std within cap v={vs}")
    print(f"R4: {n_orb} exact orbits (v1>v2>v3>v4): {n_std} reached standard cycle, {n_exc} landed exactly on a listed exceptional orbit, max steps {max_steps}; "
          f"Lemma 1 checked on {lemma1} exact steps")
    check(n_orb > 0 and lemma1 > 0, "R4 empty")
    # ties (outside the theorem): v = (3,2,2,1), (2,2,1,1) -- report only
    for vs in ([3, 2, 2, 1], [2, 2, 1, 1], [3, 3, 3, 1], [2, 1, 1, 1]):
        outc = {}
        for _ in range(40):
            p = rand_state(4, rng, den=97)
            res, t = run(p, vs, cap=500)
            outc[res] = outc.get(res, 0) + 1
        print(f"R4 tie case v={vs}: {outc}  (outside Theorem A)")
    # negative control: Lemma 1 should fail for non-monotone speeds
    viol = 0
    for _ in range(300):
        vs = [Fr(rng.randint(1, 9)) for _ in range(4)]
        p = rand_state(4, rng, den=5)
        q = one_reset(p, vs)
        if not frozenset((k % 4) + 1 for k in glue(p)) <= glue(q): viol += 1
    print(f"R4 negative control: Lemma 1 inclusion fails in {viol}/300 random non-monotone cases")
    check(viol > 0, "Lemma 1 negative control")

# ---------------- R5: F04 ----------------
def R5():
    import numpy as np
    rng = random.Random(5); agree = 0; tot = 0
    for _ in range(5000):
        v = [rng.uniform(0.05, 2) for _ in range(4)]
        r = [x / v[3] for x in v]
        rho = max(abs(np.roots([1, r[2], r[1], r[0]])))
        jury = v[0] < v[3] and v[0] + v[2] < v[1] + v[3] and v[3]**2 - v[0]**2 > abs(v[0]*v[2] - v[1]*v[3])
        if abs(rho - 1) > 1e-6:
            tot += 1; agree += (jury == (rho < 1))
    print(f"R5: Jury region agrees with numerical spectral radius {agree}/{tot} (float)")
    check(agree == tot and tot > 0, "Jury mismatch")
    # fixed point formula and interior check, exact, n=4
    cnt = 0
    for _ in range(300):
        v = [Fr(rng.randint(1, 20)) for _ in range(4)]
        S = sum(v); xs = [Fr(0), v[0]/S, (v[0]+v[1])/S, (v[0]+v[1]+v[2])/S]
        check(one_reset(xs, v) == xs, "FP formula"); cnt += 1
    print(f"R5: balanced fixed point exact on {cnt} speed vectors")
    # neutral 2-cycle segment at v=(1,2,4,3)
    v = [1, 2, 4, 3]; S = 10; xs = [Fr(0), Fr(1,10), Fr(3,10), Fr(7,10)]
    r = [Fr(x, 3) for x in v]; w = [Fr(0), r[0], r[1] - r[0], Fr(1)]
    ok = 0
    for k in range(-3, 4):
        t = Fr(k, 100)
        p = [xs[i] + t*w[i] for i in range(4)]
        q = one_reset(p, v); q2 = one_reset(q, v)
        if t != 0: check(q != p and q2 == p, f"neutral 2-cycle fails t={t}")
        ok += 1
    t = Fr(1, 10); p = [xs[i] + t*w[i] for i in range(4)]
    print(f"R5: neutral 2-cycle segment exact at {ok} points; at t=1/10 2-periodic? {orbit(p, v, 2)[2] == p}")

if __name__ == '__main__':
    R1(); R2(); R3(); R4(); R5()
    print("FAILURES:", len(FAIL))
    sys.exit(1 if FAIL else 0)
