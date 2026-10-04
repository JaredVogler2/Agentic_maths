"""A1: local search over integer O4||Cmax instances maximising C*/beta*.

Domain of one run: m machines (default 4), n jobs, integer matrix entries in [0, B], beta*(P) <= B
(beta* is recomputed for every candidate; the score is the exact Fraction C*/beta*).
C* comes from CP-SAT (oracle 1, single worker). Every instance that reaches a new best ratio is logged with its
schedule; certification by the independent oracle and checker is done afterwards (verify_best.py).

Moves: (a) set one entry to a random value; (b) +-1 on one entry; (c) transfer d units between two entries.
Acceptance: Metropolis on score = ratio + lam * total work / (m B) (lam small, so ratio dominates; the work term
rewards tight instances and breaks the huge C* = beta* plateau), restart from a random or seeded state.
Usage: python3 hillclimb.py --m 4 --n 5 --B 8 --iters 20000 --seed 1 --out runs/m4_n5_B8_s1.jsonl
"""
import argparse, json, math, os, random, sys, time
from fractions import Fraction

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "A0_tools"))
import cpsat_solver

CACHE = {}


def beta(P):
    m, n = len(P), len(P[0])
    return max([sum(P[i]) for i in range(m)] + [sum(P[i][j] for i in range(m)) for j in range(n)])


def cstar(P):
    key = tuple(map(tuple, P))
    if key in CACHE:
        return CACHE[key]
    st, C, starts = cpsat_solver.solve(P, time_limit=30)
    if st != "OPTIMAL":
        C = None
    CACHE[key] = (C, starts)
    return CACHE[key]


def ratio(P):
    b = beta(P)
    if b == 0:
        return Fraction(0), None, None
    C, starts = cstar(P)
    if C is None:
        return Fraction(0), None, None
    return Fraction(C, b), C, starts


def random_state(m, n, B, rng):
    while True:
        P = [[rng.choice([0, 0, rng.randint(1, B)]) for _ in range(n)] for _ in range(m)]
        if 0 < beta(P) <= B:
            return P


def seeded_state(m, n, B, rng):
    # W(3) structure scaled into beta = B (if 3 | B), embedded in m machines, extra jobs empty, then perturbed
    P = [[0] * n for _ in range(m)]
    k = B // 3
    for j in range(3):
        P[j][j] = 2 * k
    for i in range(3):
        P[i][3 % n] = k if n > 3 else P[i][3 % n]
    return P


def neighbour(P, B, rng):
    m, n = len(P), len(P[0])
    Q = [r[:] for r in P]
    t = rng.random()
    i, j = rng.randrange(m), rng.randrange(n)
    if t < 0.3:
        Q[i][j] = rng.randint(0, B)
    elif t < 0.7:
        Q[i][j] = max(0, min(B, Q[i][j] + rng.choice([-1, 1])))
    else:
        i2, j2 = rng.randrange(m), rng.randrange(n)
        d = rng.randint(1, max(1, B // 3))
        d = min(d, Q[i][j])
        Q[i][j] -= d
        Q[i2][j2] = min(B, Q[i2][j2] + d)
    return Q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--m", type=int, default=4)
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--B", type=int, default=8)
    ap.add_argument("--iters", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--temp", type=float, default=0.02)
    ap.add_argument("--restart", type=int, default=3000)
    ap.add_argument("--lam", type=float, default=0.03)
    ap.add_argument("--seedfrac", type=float, default=0.3)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    f = open(a.out, "w")
    best = Fraction(0)
    cur = random_state(a.m, a.n, a.B, rng)
    def score(P, r):
        return float(r) + a.lam * sum(map(sum, P)) / (a.m * a.B)
    cr, _, _ = ratio(cur)
    cs = score(cur, cr)
    since = 0
    t0 = time.time()
    evals = 0
    hist = {}
    for it in range(a.iters):
        if since >= a.restart:
            cur = seeded_state(a.m, a.n, a.B, rng) if rng.random() < a.seedfrac else random_state(a.m, a.n, a.B, rng)
            cr, _, _ = ratio(cur)
            cs = score(cur, cr)
            since = 0
        Q = neighbour(cur, a.B, rng)
        b = beta(Q)
        if b == 0 or b > a.B:
            continue
        r, C, starts = ratio(Q)
        evals += 1
        hist[str(r)] = hist.get(str(r), 0) + 1
        sc = score(Q, r)
        if sc >= cs or rng.random() < math.exp((sc - cs) / a.temp):
            cur, cr, cs = Q, r, sc
        since += 1
        if r > best:
            best = r
            since = 0
            rec = {"iter": it, "ratio": str(r), "ratio_float": float(r), "C": C, "beta": b, "P": Q,
                   "starts": {f"{k[0]},{k[1]}": v for k, v in starts.items()}, "elapsed": round(time.time() - t0, 1)}
            f.write(json.dumps(rec) + "\n")
            f.flush()
    summ = {"summary": True, "m": a.m, "n": a.n, "B": a.B, "iters": a.iters, "seed": a.seed, "evals": evals,
            "distinct_instances": len(CACHE), "best_ratio": str(best), "elapsed": round(time.time() - t0, 1),
            "ratio_histogram_top": sorted(hist.items(), key=lambda kv: -Fraction(kv[0]))[:5]}
    f.write(json.dumps(summ) + "\n")
    f.close()
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
