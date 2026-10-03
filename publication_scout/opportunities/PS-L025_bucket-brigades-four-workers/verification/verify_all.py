"""Verifier for PS-L025 findings.  Uses only verification/event_sim.py (event-driven exact
simulation from the ODE definition) plus data files; no code shared with the search.

Checks
 V1  closed-form reset map (re-implemented here from its formula) == event simulation on random
     rational states, n = 2..6 (and a mutated 'no blocking' map is rejected: negative control).
 V2  ADLM 2026 Lemma 2.1 (3-worker formula, cases (1)-(4), transcribed literally) == event sim.
 V3  ADLM Theorem 1.3 cycles: standard 3-cycle and the theta-cycle (with phi), exact.
 V4  certified attracting n=4 cycles (work/A1_exact_reset_map/certified_cycles4.json): exact
     closure and minimal period by event sim; exact Jacobian by difference quotients at two step
     sizes (must agree => locally affine at that scale); ||J^m||_inf < 1 exactly.
     Negative control: perturbed start point does not close exactly.
 V5  decreasing speeds: standard n-cycle (0,..,0)->(1,..,1)->(0,1,..,1)->... is a cycle (n=3..6).
 V6  neutral 2-cycle family on the flip hyperplane v1+v3 = v2+v4 (speeds 1,2,4,3): a segment of
     exact period-2 points through the fixed point.
"""
import json, os, random, sys
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_sim import one_reset

HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(2026)
fails = 0


def check(cond, msg):
    global fails
    if not cond:
        fails += 1
        print("FAIL:", msg)


def closed_form(state, v):
    x = (Fr(0),) + tuple(state)
    n = len(x)
    s = (1 - x[-1]) / v[-1]
    return tuple(min(x[j] + v[j] * s for j in range(i, n)) for i in range(n - 1))


def no_blocking(state, v):  # mutated model (negative control)
    x = (Fr(0),) + tuple(state)
    n = len(x)
    s = (1 - x[-1]) / v[-1]
    return tuple(min(x[i] + v[i] * s, Fr(1)) for i in range(n - 1))


def rand_state(n, den):
    return tuple(sorted(Fr(random.randint(0, den), den) for _ in range(n - 1)))


# V1
cnt = 0
mut_diff = 0
for n in range(2, 7):
    for _ in range(600):
        v = tuple(Fr(random.randint(1, 30), random.randint(1, 10)) for _ in range(n))
        st = rand_state(n, random.choice([5, 12, 97]))
        a = one_reset(st, v)
        b = closed_form(st, v)
        check(a == b, f"V1 closed form != event sim {v} {st} {a} {b}")
        mut_diff += no_blocking(st, v) != a
        cnt += 1
print(f"V1: {cnt} random (speeds,state) pairs, n=2..6, closed form == event sim; "
      f"negative control (no blocking) disagreed on {mut_diff}")
check(cnt > 0 and mut_diff > 0, "V1 empty or negative control not rejected")


# V2  ADLM Lemma 2.1 transcribed (r1=v1/v3, r2=v2/v3; state (x,y) = positions of workers 2,3)
def adlm(x, y, r1, r2):
    if 1 <= min(x + (1 - y) * r2, (1 - y) * r1):
        return (Fr(1), Fr(1))
    if (1 - y) * r1 < 1 <= x + (1 - y) * r2:
        return ((1 - y) * r1, Fr(1))
    if x + (1 - y) * r2 < min(1, (1 - y) * r1):
        return (x + (1 - y) * r2, x + (1 - y) * r2)
    if (1 - y) * r1 <= x + (1 - y) * r2 < 1:
        return ((1 - y) * r1, x + (1 - y) * r2)
    raise AssertionError("no case")


cnt = 0
for _ in range(3000):
    v = tuple(Fr(random.randint(1, 40), 10) for _ in range(3))
    st = rand_state(3, random.choice([7, 20, 101]))
    a = one_reset(st, v)
    b = adlm(st[0], st[1], v[0] / v[2], v[1] / v[2])
    check(a == b, f"V2 {v} {st} {a} {b}")
    cnt += 1
print(f"V2: {cnt} checks of ADLM Lemma 2.1 formula against event sim")
check(cnt > 0, "V2 empty")

# V3
cnt = 0
for v in [(3, 2, 1), (Fr(5, 2), Fr(3, 2), 1), (7, 5, 2), (Fr(9, 4), Fr(7, 4), 1)]:
    v = tuple(Fr(c) for c in v)
    r1, r2 = v[0] / v[2], v[1] / v[2]
    th = r1 * (r2 - 1) / (r1 * r2 - 1)
    ph = r2 * (r1 - 1) / (r1 * r2 - 1)
    s = (Fr(0), Fr(0))
    orb = [s]
    for _ in range(3):
        s = one_reset(s, v)
        orb.append(s)
    check(orb == [(0, 0), (1, 1), (0, 1), (0, 0)], f"V3 standard cycle {v} {orb}")
    a = one_reset((Fr(0), th), v)
    b = one_reset(a, v)
    c = one_reset(b, v)
    check(a == (ph, ph) and b == (th, Fr(1)) and c == (Fr(0), th), f"V3 theta cycle {v}")
    cnt += 1
print(f"V3: {cnt} speed vectors: standard 3-cycle and theta-cycle "
      f"(0,th)->(ph,ph)->(th,1)->(0,th) confirmed exactly")
check(cnt > 0, "V3 empty")

# V4
def inv3(M):
    k = len(M)
    A = [row[:] + [Fr(int(i == j)) for j in range(k)] for i, row in enumerate(M)]
    for c in range(k):
        piv = next(r_ for r_ in range(c, k) if A[r_][c] != 0)
        A[c], A[piv] = A[piv], A[c]
        A[c] = [a / A[c][c] for a in A[c]]
        for r_ in range(k):
            if r_ != c and A[r_][c] != 0:
                f = A[r_][c]
                A[r_] = [a - f * b for a, b in zip(A[r_], A[c])]
    return [row[k:] for row in A]


path = os.path.join(HERE, "..", "work", "A1_exact_reset_map", "certified_cycles4.json")
data = json.load(open(path))
cnt = 0
for d in data:
    if not d.get("attracting_certified"):
        continue
    v = tuple(Fr(c) for c in d["speeds"])
    p = d["period"]
    x0 = tuple(Fr(c) for c in d["start"])
    s = x0
    orbit = [s]
    for k in range(p):
        s = one_reset(s, v)
        orbit.append(s)
    check(orbit[-1] == x0, f"V4 not closed {d['speeds']} p={p}")
    check(all(orbit[k] != x0 for k in range(1, p)), f"V4 not minimal {d['speeds']} p={p}")
    # Jacobian of F^p at x0 by exact difference quotients
    m = len(x0)

    def Fp(y):
        for _ in range(p):
            y = one_reset(y, v)
        return y

    J = {}
    # one-sided directions into the simplex (x0 may lie on its boundary): d_k = c_k - x0
    cs = [(Fr(1, 4), Fr(1, 2), Fr(3, 4)), (Fr(1, 10), Fr(1, 2), Fr(2, 3)), (Fr(1, 3), Fr(2, 5), Fr(9, 10))]
    D = [[cs[k][i] - x0[i] for k in range(m)] for i in range(m)]  # columns = directions
    Dinv = inv3(D)
    for h in (Fr(1, 10**30), Fr(1, 3 * 10**30)):
        cols = []
        for k in range(m):
            e = tuple(x0[i] + h * D[i][k] for i in range(m))
            y = Fp(e)
            cols.append([(y[i] - x0[i]) / h for i in range(m)])
        JD = [[cols[j][i] for j in range(m)] for i in range(m)]
        J[h] = [[sum(JD[i][t] * Dinv[t][j] for t in range(m)) for j in range(m)] for i in range(m)]
    Js = list(J.values())
    check(Js[0] == Js[1], f"V4 Jacobian not locally constant {d['speeds']} p={p}")
    A = Js[0]

    def mm(X, Y):
        return [[sum(X[i][t] * Y[t][j] for t in range(m)) for j in range(m)] for i in range(m)]

    M = A
    ok = False
    for e in range(1, 65):
        if max(sum(abs(a) for a in row) for row in M) < 1:
            ok = True
            break
        M = mm(M, A)
    check(ok, f"V4 not contracting {d['speeds']} p={p}")
    # negative control
    bad = tuple(x0[i] + Fr(1, 10**6) * D[i][0] for i in range(m))
    check(Fp(bad) != bad, "V4 negative control closed")
    cnt += 1
    print(f"   V4 speeds={d['speeds']} period={p}: closed, minimal, locally affine, ||J^{e}||<1")
print(f"V4: {cnt} certified attracting cycles re-verified")
check(cnt > 0, "V4 empty")

# V5
cnt = 0
for n in range(3, 7):
    v = tuple(Fr(n + 3 - i, 1) for i in range(n))  # strictly decreasing
    s = tuple(Fr(0) for _ in range(n - 1))
    seen = [s]
    for _ in range(n):
        s = one_reset(s, v)
        seen.append(s)
    check(seen[-1] == seen[0] and len(set(seen[:-1])) == n, f"V5 n={n}")
    check(seen[1] == tuple(Fr(1) for _ in range(n - 1)), f"V5 n={n} second state")
    cnt += 1
print(f"V5: standard n-cycle confirmed for {cnt} values of n")
check(cnt > 0, "V5 empty")

# V6
v = (Fr(1), Fr(2), Fr(4), Fr(3))
S = sum(v)
fp = (v[0] / S, (v[0] + v[1]) / S, (v[0] + v[1] + v[2]) / S)
check(one_reset(fp, v) == fp, "V6 fixed point")
# eigenvector for eigenvalue -1 of the no-blocking linear part (state x2,x3,x4; r = v/v4):
# x2' = r1 s, x3' = x2 + r2 s, x4' = x3 + r3 s, s = 1 - x4.  Solve (J + I) w = 0.
r = [c / v[3] for c in v]
w = (r[0], r[1] - r[0], Fr(1))  # J w = -w iff r2 - r1 = r3 - 1 (flip hyperplane)
cnt = 0
for t in [Fr(k, 200) for k in range(-6, 7)]:
    pt = tuple(fp[i] + t * w[i] for i in range(3))
    a = one_reset(pt, v)
    b = one_reset(a, v)
    check(b == pt, f"V6 period-2 family fails at t={t}")
    cnt += 1
check(one_reset(tuple(fp[i] + Fr(1, 50) * w[i] for i in range(3)), v) !=
      tuple(fp[i] + Fr(1, 50) * w[i] for i in range(3)), "V6 family member is fixed (should be period 2)")
print(f"V6: {cnt} exact period-2 points on the segment fp + t*w checked for speeds (1,2,4,3)")

# V7 glue monotonicity (F03 Lemma 1) for non-increasing speeds, exact, via the event simulator
def glue(st):
    x = (Fr(0),) + tuple(st)
    return sum(x[i] == x[i + 1] for i in range(len(x) - 1)) + (x[-1] == 1)


cnt = 0
viol = 0
for _ in range(400):
    n = random.randint(3, 6)
    v = sorted((Fr(random.randint(10, 60), 10) for _ in range(n)), reverse=True)
    st = rand_state(n, random.choice([9, 31, 101]))
    for _k in range(30):
        st2 = one_reset(st, v)
        viol += glue(st2) < glue(st)
        cnt += 1
        st = st2
check(cnt > 0 and viol == 0, f"V7 glue count decreased {viol} times")
# negative control: with an increasing pair the count can decrease
negc = 0
for _ in range(300):
    v = (Fr(1), Fr(3), Fr(2), Fr(5, 2))
    st = rand_state(4, 50)
    st = (st[0], st[0], st[2])  # force a glue x2 = x3 between workers 2,3 with v2 < v3
    st2 = one_reset(st, v)
    negc += glue(st2) < glue(st)
check(negc > 0, "V7 negative control: glue never decreased for a non-monotone speed vector")
print(f"V7: {cnt} exact reset steps with non-increasing speeds, glue count never decreased; "
      f"negative control (speeds 1,3,2,5/2) decreased it in {negc} of 300 cases")

print("TOTAL FAILURES:", fails)
sys.exit(1 if fails else 0)
