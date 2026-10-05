"""Red-team independent audit of Chen-Hall Sec. 6 (Theorem 2 (34)-(35), q-refinement, Lemma 6, Prop. 3).
Written from the paper text; does not use the discovery agent's pg_audit.cpp / pg_ref.py.

F*      : brute force over all permutations, left-shifted (exact ints).
F_alg   : algorithm exactly as Sec. 6.2: phases A = {r_j mod p}; for each phase a, slots
          T_a = {R_i(a) + k p : 0 <= k < N}, edge (j,t) iff t >= r_j, cost w_j (t+p-d_j)^+,
          rectangular min-cost assignment (scipy linear_sum_assignment on exact-int-valued
          float64 costs < 2^53, then the chosen matching is re-costed in exact ints).
Lemma 6 : the phase-a matching value equals the best phase-a grid schedule computed independently
          by brute force over permutations with grid left-justification.
Checks  : (34) 2W(F_alg-F*) <= p(W^2 - sum w^2);  (35) Phi_alg/Phi* <= 3/2 - sum w^2/(2W^2);
          q-bound 2q(F_alg-F*) <= pW(q-1) with q=|A|;  all in exact integer / Fraction arithmetic.
Modes   : exhaustive <N> <pmax> <rmax> <dmax> <wmax> | random <count> <seed> | climb <restarts> <seed> | prop3 <Nmax>
"""
import itertools, sys, random
from fractions import Fraction
import numpy as np
from scipy.optimize import linear_sum_assignment

BIG = 1 << 50


def fstar(p, J):
    best = None
    for perm in itertools.permutations(range(len(J))):
        C = 0; c = 0
        for j in perm:
            r, d, w = J[j]; C = max(C, r) + p; c += w * max(0, C - d)
            if best is not None and c >= best: break
        else:
            best = c if best is None or c < best else best
    return best


def rounded(r, a, p):
    return a + p * (-(-(r - a) // p))  # a + p*ceil((r-a)/p)


def phase_matching(p, J, a):
    N = len(J)
    slots = sorted({rounded(r, a, p) + k * p for (r, _, _) in J for k in range(N)})
    cost = np.full((N, len(slots)), float(BIG))
    for j, (r, d, w) in enumerate(J):
        for s, t in enumerate(slots):
            if t >= r:
                c = w * max(0, t + p - d); assert c < (1 << 52); cost[j, s] = float(c)
    rows, cols = linear_sum_assignment(cost)
    tot = 0
    for j, s in zip(rows, cols):
        r, d, w = J[j]; t = slots[s]; assert t >= r
        tot += w * max(0, t + p - d)
    return tot


def phase_brute(p, J, a):
    best = None
    for perm in itertools.permutations(range(len(J))):
        prev = None; c = 0
        for j in perm:
            r, d, w = J[j]; s = rounded(r, a, p)
            if prev is not None and s < prev + p: s = prev + p   # stays on the grid (prev on grid)
            prev = s; c += w * max(0, s + p - d)
        best = c if best is None or c < best else best
    return best


def audit(p, J, check_lemma6=True):
    A = sorted({r % p for (r, _, _) in J})
    vals = []
    for a in A:
        m = phase_matching(p, J, a)
        if check_lemma6:
            b = phase_brute(p, J, a)
            if b != m: return dict(lemma6_fail=(a, m, b))
        vals.append(m)
    Falg = min(vals); Fs = fstar(p, J)
    W = sum(w for _, _, w in J); S2 = sum(w * w for _, _, w in J); q = len(A)
    ok34 = 2 * W * (Falg - Fs) <= p * (W * W - S2)
    ratio = Fraction(Falg + p * W, Fs + p * W)
    ok35 = ratio <= Fraction(3, 2) - Fraction(S2, 2 * W * W)
    okN = ratio <= Fraction(3, 2) - Fraction(1, 2 * len(J))
    okq = 2 * q * (Falg - Fs) <= p * W * (q - 1)
    tight = (W * W - S2) and Fraction(2 * W * (Falg - Fs), p * (W * W - S2)) or Fraction(0)
    return dict(Falg=Falg, Fs=Fs, ok=ok34 and ok35 and okN and okq and Falg >= Fs, ratio=ratio, tight=tight,
                flags=(ok34, ok35, okN, okq))


def exhaustive(N, pmax, rmax, dmax, wmax):
    cnt = bad = 0; best = Fraction(0); bestI = None
    for p in range(1, pmax + 1):
        for R in itertools.combinations_with_replacement(range(rmax + 1), N):
            for Dd in itertools.product(range(dmax + 1), repeat=N):
                for Ww in itertools.product(range(1, wmax + 1), repeat=N):
                    J = list(zip(R, Dd, Ww)); res = audit(p, J); cnt += 1
                    if "lemma6_fail" in res or not res["ok"]:
                        bad += 1; print("VIOLATION", p, J, res); continue
                    if res["tight"] > best: best, bestI = res["tight"], (p, J)
    print(f"exhaustive N={N} p<={pmax} r<={rmax} d<={dmax} w<={wmax}: {cnt} instances, {bad} violations; "
          f"max (F_alg-F*)/D(I) = {best} at {bestI}")


def rand_inst(rng):
    N = rng.randint(2, 6); p = rng.choice([2, 3, 4, 5, 7, 10, 13, 50])
    span = rng.choice([p, 2 * p, 4 * p, 10 * p])
    J = []
    for _ in range(N):
        r = rng.randint(0, span); typ = rng.random()
        d = r + p if typ < .3 else (rng.randint(0, r + 1) if typ < .45 else rng.randint(0, span + 3 * p))
        J.append((r, d, rng.choice([1, 1, 2, 3, 5, 10, 100])))
    return p, J


def random_mode(count, seed):
    rng = random.Random(seed); bad = 0; best = Fraction(0); bestI = None
    for _ in range(count):
        p, J = rand_inst(rng); res = audit(p, J)
        if "lemma6_fail" in res or not res["ok"]:
            bad += 1; print("VIOLATION", p, J, res); continue
        if res["tight"] > best: best, bestI = res["tight"], (p, J)
    print(f"random: {count} instances (seed {seed}), {bad} violations; max (F_alg-F*)/D(I) = {best} ({float(best):.4f}) at {bestI}")


def climb(restarts, seed):
    """Hill-climb to maximise (F_alg - F*)/D(I) and the Phi-ratio slack; any value > 1 refutes (34)."""
    rng = random.Random(seed); gbest = Fraction(0); gI = None; evals = 0
    for _ in range(restarts):
        p, J = rand_inst(rng); cur = audit(p, J, check_lemma6=False); evals += 1
        if not cur["ok"]: print("VIOLATION", p, J, cur); return
        for step in range(150):
            J2 = [list(x) for x in J]; j = rng.randrange(len(J2)); f = rng.randrange(3)
            J2[j][f] = max(0 if f < 2 else 1, J2[j][f] + rng.choice([-p, -1, 1, p, rng.randint(-3 * p, 3 * p)]))
            J2 = [tuple(x) for x in J2]
            res = audit(p, J2, check_lemma6=False); evals += 1
            if not res["ok"]: print("VIOLATION", p, J2, res); return
            if res["tight"] >= cur["tight"]: J, cur = J2, res
        if cur["tight"] > gbest: gbest, gI = cur["tight"], (p, J, cur["ratio"])
    print(f"climb: {restarts} restarts, {evals} evaluations, 0 violations; max (F_alg-F*)/D(I) = {gbest} ({float(gbest):.4f}) at {gI}")


def prop3(Nmax):
    for N in range(1, Nmax + 1):
        p = N; J = [(i * (2 * N + 1), i * (2 * N + 1) + N, 1) for i in range(N)]
        A = sorted({r % p for r, _, _ in J})
        Falg = min(phase_matching(p, J, a) for a in A)
        Fs = 0  # each job at its release: on time (verified below)
        assert all(r + p <= d for r, d, _ in J) and all(J[i + 1][0] >= J[i][0] + p for i in range(N - 1))
        ratio = Fraction(Falg + p * N, Fs + p * N)
        print(f"prop3 N={N}: F_alg={Falg} (claimed {N*(N-1)//2}) ratio={ratio} claimed={Fraction(3,2)-Fraction(1,2*N)} "
              f"match={Falg == N*(N-1)//2 and ratio == Fraction(3,2)-Fraction(1,2*N)}")


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "exhaustive": exhaustive(*map(int, sys.argv[2:7]))
    elif m == "random": random_mode(int(sys.argv[2]), int(sys.argv[3]))
    elif m == "climb": climb(int(sys.argv[2]), int(sys.argv[3]))
    elif m == "prop3": prop3(int(sys.argv[2]))
    elif m == "random7":
        rng = random.Random(int(sys.argv[3])); bad = 0; cnt = int(sys.argv[2]); best = Fraction(0)
        for _ in range(cnt):
            p, J = rand_inst(rng)
            while len(J) < 7:
                p2, J2 = rand_inst(rng); J = (J + [(r % (4 * p + 1), d, w) for r, d, w in J2])[:7]
            res = audit(p, J, check_lemma6=(rng.random() < 0.1))
            if "lemma6_fail" in res or not res["ok"]: bad += 1; print("VIOLATION", p, J, res); continue
            best = max(best, res["tight"])
        print(f"random7: {cnt} instances with N=7 (10% also Lemma-6 brute-checked), {bad} violations; max (F_alg-F*)/D(I) = {float(best):.4f}")
    elif m == "negctl":
        # NC-a: claimed bound with a factor 1/2 too strong must be violated somewhere; NC-b: single-phase variant
        rng = random.Random(7); v_a = v_b = 0; n = 3000
        for _ in range(n):
            p, J = rand_inst(rng); res = audit(p, J, check_lemma6=False)
            W = sum(w for *_, w in J); S2 = sum(w * w for *_, w in J)
            if 4 * W * (res["Falg"] - res["Fs"]) > p * (W * W - S2): v_a += 1
            a0 = J[0][0] % p; F1 = phase_matching(p, J, a0)
            if 2 * W * (F1 - res["Fs"]) > p * (W * W - S2): v_b += 1
        print(f"negctl over {n} random instances: halved-bound violated {v_a} times; first-job-phase-only variant violates (34) {v_b} times")
