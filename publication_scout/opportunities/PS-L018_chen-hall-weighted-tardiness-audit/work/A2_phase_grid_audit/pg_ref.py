"""Independent Python reference for Chen-Hall Sec. 6 (shares no code with pg_audit.cpp).

  falg(p, jobs)   : the phase-grid assignment algorithm literally (Sec. 6.2 steps 1-4); the min-cost matching is
                    solved by an exact DP over (slot index, set of matched jobs) instead of the Hungarian method.
  fstar_bruteforce: optimum by brute force over ALL integer start-time vectors in [r_j, rmax + N p]
                    (does not use the earliest-schedule dominance; integer starts suffice by left-shifting).
  fstar_perm      : optimum over permutations' earliest schedules (cross-check).
Modes:
  python3 pg_ref.py family <Nmax>         Proposition 3 family p=N, r_i=i(2N+1), d_i=r_i+N, w_i=1
  python3 pg_ref.py random <count> <seed> random tiny instances; checks (34), (35), 3/2-1/(2q), F* both ways
  python3 pg_ref.py argmax                re-evaluates the argmax instances printed by pg_audit.cpp
  python3 pg_ref.py negctl <count> <seed> negative controls: (a) a mutated algorithm that tests only ONE phase
                                          (that of the first job) must violate (34) somewhere; (b) a strengthened
                                          false bound 3/2-1/(2N)-1/100 must be violated by the Prop. 3 family
"""
import itertools
import random
import sys
from fractions import Fraction


def falg(p, jobs, return_phase_values=False, only_first_phase=False):
    N = len(jobs)
    A = sorted({r % p for r, d, w in jobs})
    if only_first_phase:
        A = [jobs[0][0] % p]
    best = None
    vals = {}
    for a in A:
        R = [a + p * (-((a - r) // p)) for r, d, w in jobs]     # a + p*ceil((r-a)/p)
        T = sorted({R[i] + k * p for i in range(N) for k in range(N)})
        INF = None
        # dp over slots in increasing order; state = frozenset bitmask of matched jobs
        dp = {0: 0}
        for t in T:
            nd = dict(dp)
            for mask, c in dp.items():
                for j, (r, d, w) in enumerate(jobs):
                    if not (mask >> j) & 1 and t >= r:
                        nm = mask | (1 << j)
                        cc = c + w * max(0, t + p - d)
                        if nm not in nd or cc < nd[nm]:
                            nd[nm] = cc
            dp = nd
        v = dp[(1 << N) - 1]
        vals[a] = v
        best = v if best is None else min(best, v)
    return (best, vals) if return_phase_values else best


def cost(p, jobs, starts):
    return sum(w * max(0, s + p - d) for (r, d, w), s in zip(jobs, starts))


def fstar_bruteforce(p, jobs):
    N = len(jobs)
    hi = max(r for r, _, _ in jobs) + N * p
    best = None
    for starts in itertools.product(*[range(r, hi + 1) for r, _, _ in jobs]):
        ss = sorted(starts)
        if any(b - a < p for a, b in zip(ss, ss[1:])):
            continue
        c = cost(p, jobs, starts)
        best = c if best is None else min(best, c)
    return best


def fstar_perm(p, jobs):
    best = None
    for perm in itertools.permutations(range(len(jobs))):
        C, F = 0, 0
        for j in perm:
            r, d, w = jobs[j]
            C = max(r, C) + p
            F += w * max(0, C - d)
        best = F if best is None else min(best, F)
    return best


def checks(p, jobs, Fs, Fa):
    W = sum(w for _, _, w in jobs)
    S2 = sum(w * w for _, _, w in jobs)
    N = len(jobs)
    q = len({r % p for r, _, _ in jobs})
    ratio = Fraction(Fa + p * W, Fs + p * W)
    return dict(
        c34=2 * W * (Fa - Fs) <= p * (W * W - S2),
        c35=ratio <= Fraction(3, 2) - Fraction(S2, 2 * W * W),
        cN=ratio <= Fraction(3, 2) - Fraction(1, 2 * N),
        cq=ratio <= Fraction(3, 2) - Fraction(1, 2 * q),
        ratio=ratio)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "family":
        for N in range(1, int(sys.argv[2]) + 1):
            p = N
            jobs = [(i * (2 * N + 1), i * (2 * N + 1) + N, 1) for i in range(N)]
            Fa, vals = falg(p, jobs, True)
            Fs = cost(p, jobs, [r for r, _, _ in jobs])   # schedule at releases: feasible (gaps 2N+1 >= p), cost 0
            ss = sorted(r for r, _, _ in jobs)
            assert all(b - a >= p for a, b in zip(ss, ss[1:])) and Fs == 0
            c = checks(p, jobs, Fs, Fa)
            target = Fraction(3, 2) - Fraction(1, 2 * N)
            print(f"N={N} F*=0 Falg={Fa} (claimed N(N-1)/2={N*(N-1)//2}) per-phase={sorted(set(vals.values()))} "
                  f"ratio={c['ratio']} target={target} equal={c['ratio'] == target}")
    elif mode == "random":
        count, seed = int(sys.argv[2]), int(sys.argv[3])
        rng = random.Random(seed)
        n_ok = 0
        worst = Fraction(0)
        mism = 0
        for it in range(count):
            N = rng.randint(1, 3)
            p = rng.randint(1, 4)
            jobs = [(rng.randint(0, 8), rng.randint(0, 12), rng.randint(1, 3)) for _ in range(N)]
            Fs = fstar_bruteforce(p, jobs)
            Fp = fstar_perm(p, jobs)
            if Fs != Fp:
                mism += 1
            Fa = falg(p, jobs)
            c = checks(p, jobs, Fs, Fa)
            if c["c34"] and c["c35"] and c["cN"] and c["cq"] and Fa >= Fs:
                n_ok += 1
            worst = max(worst, c["ratio"])
        print(f"random count={count} seed={seed}: all-checks-pass={n_ok}/{count}; Fstar brute-force vs permutation "
              f"mismatches={mism}; worst ratio={worst} ({float(worst):.6f})")
    elif mode == "negctl":
        count, seed = int(sys.argv[2]), int(sys.argv[3])
        rng = random.Random(seed)
        bad = 0
        for it in range(count):
            N = rng.randint(2, 4)
            p = rng.randint(2, 5)
            jobs = [(rng.randint(0, 12), rng.randint(0, 16), rng.randint(1, 4)) for _ in range(N)]
            Fs = fstar_perm(p, jobs)
            Fa = falg(p, jobs, only_first_phase=True)
            if not checks(p, jobs, Fs, Fa)["c34"]:
                bad += 1
        print(f"negctl (a): single-phase mutant violates (34) on {bad}/{count} random instances (expected > 0)")
        viol = 0
        for N in range(2, 10):
            p = N
            jobs = [(i * (2 * N + 1), i * (2 * N + 1) + N, 1) for i in range(N)]
            ratio = Fraction(falg(p, jobs) + p * N, p * N)
            if ratio > Fraction(3, 2) - Fraction(1, 2 * N) - Fraction(1, 100):
                viol += 1
        print(f"negctl (b): false bound 3/2-1/(2N)-1/100 violated for {viol}/8 family members N=2..9 (expected 8)")
    elif mode == "argmax":
        cases = [
            (3, [(0, 3, 1), (4, 7, 1), (8, 11, 1)], 0, 3),
            (2, [(0, 2, 1), (3, 5, 1)], 0, 1),
            (4, [(0, 4, 1), (5, 9, 1), (11, 15, 1), (13, 17, 1)], 2, 7),
            (3, [(5, 8, 4), (24, 26, 2), (24, 30, 2), (3, 18, 2), (10, 12, 4)], 6, 18),
            (4, [(6, 10, 4), (25, 25, 4), (15, 10, 1), (0, 3, 3), (12, 12, 2), (16, 21, 1)], 40, 58),
            (3, [(20, 27, 1), (2, 6, 2), (7, 9, 2), (0, 2, 1), (20, 34, 1), (12, 39, 1), (23, 24, 1)], 5, 10),
        ]
        for p, jobs, Fs_c, Fa_c in cases:
            Fs = fstar_perm(p, jobs)
            Fa = falg(p, jobs)
            print(f"p={p} N={len(jobs)} C++ (F*,Falg)=({Fs_c},{Fa_c}) Python=({Fs},{Fa}) agree={(Fs, Fa) == (Fs_c, Fa_c)}")
