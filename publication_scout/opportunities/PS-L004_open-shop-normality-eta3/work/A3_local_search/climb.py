"""A3: certificate-guided local search for abnormal O3 instances with large Lmax/omax (omax fixed = K).

State: a multiset of jobs with ops in {0..K}, at least one op equal to K, that is ABNORMAL (exact CP-SAT: no
schedule of makespan T = max(Lmax, dmax)). Score = (Lmax, margin) lexicographically, where margin = OPT - T
(exact optimal makespan minus the lower bound; > 0 certifies abnormality and measures 'how abnormal').
Moves: raise one op by 1..2; add a random small job; split a job into two; lower one op by 1; merge two jobs.
Accept a move if the result is abnormal and score does not decrease, or (sideways) with probability 0.1 if
abnormal with the same Lmax. Starts: the proportionate family (K,K,K)+3x(K-1,K-1,K-1), the 10-job family, and
the extremal shapes of A1 scaled to K, plus random abnormal seeds.
Usage: python3 climb.py K SEED BUDGET_SEC  -> appends JSON lines to results/climb_K{K}_s{SEED}.jsonl
"""
import json, os, random, sys, time
from ortools.sat.python import cp_model
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "verification"))
from common import lmax, dmax, omax, target, fmt  # noqa: E402

def opt_makespan(inst, ub, tl=20.0):
    """exact optimal makespan, searched in [T, ub]; returns (value, proven)"""
    T = target(inst); md = cp_model.CpModel(); mach = [[] for _ in range(3)]; ends = []
    for j, job in enumerate(inst):
        ivs = []
        for i, p in enumerate(job):
            if p == 0: continue
            s = md.NewIntVar(0, ub, ""); e = md.NewIntVar(0, ub, "")
            iv = md.NewIntervalVar(s, p, e, ""); mach[i].append(iv); ivs.append(iv); ends.append(e)
        if len(ivs) > 1: md.AddNoOverlap(ivs)
    for L in mach: md.AddNoOverlap(L)
    C = md.NewIntVar(T, ub, ""); md.AddMaxEquality(C, ends); md.Minimize(C)
    sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = tl; sv.parameters.num_search_workers = 1
    r = sv.Solve(md)
    if r == cp_model.OPTIMAL: return int(sv.ObjectiveValue()), True
    return None, False

def margin(inst):
    T = target(inst); ub = T + 2 * omax(inst) + 2
    v, ok = opt_makespan(inst, ub)
    return (v - T) if ok else None

def main():
    K, SEED, BUDGET = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    rng = random.Random(SEED)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    outp = os.path.join(HERE, "results", f"climb_K{K}_s{SEED}.jsonl")
    out = open(outp, "a")
    seeds = [[(K, K, K)] + [(K - 1,) * 3] * 3,
             [(K, K, K)] + [(K - 1, 0, 0)] * 3 + [(0, K - 1, 0)] * 3 + [(0, 0, K - 1)] * 3,
             [(K, K - 1, K)] * 3 + [(0, K, 0), (0, 0, 1)],
             [(K - 1, K - 1, K - 1)] * 3 + [(K, K, 0), (0, 0, K - 1)]]
    cache = {}
    def score(inst):
        key = tuple(sorted(inst))
        if key not in cache:
            if omax(inst) != K or any(sum(j) == 0 for j in inst) or len(inst) > 14: cache[key] = None
            else:
                mg = margin(inst); cache[key] = None if (mg is None or mg <= 0) else (lmax(inst), mg)
        return cache[key]
    def mutate(inst):
        inst = [list(j) for j in inst]; r = rng.random(); n = len(inst)
        if r < 0.35:
            j = rng.randrange(n); i = rng.randrange(3); inst[j][i] = min(K, inst[j][i] + rng.choice([1, 1, 2]))
        elif r < 0.5:
            inst.append([rng.choice([0, 0, 1, 2, rng.randint(1, K)]) for _ in range(3)])
        elif r < 0.65:
            j = rng.randrange(n); a = [rng.randint(0, x) for x in inst[j]]; b = [x - y for x, y in zip(inst[j], a)]
            inst[j] = a; inst.append(b)
        elif r < 0.85:
            j = rng.randrange(n); i = rng.randrange(3); inst[j][i] = max(0, inst[j][i] - 1)
        elif n > 2:
            j, k = rng.sample(range(n), 2); inst[j] = [x + y for x, y in zip(inst[j], inst[k])]; inst.pop(k)
        return [tuple(j) for j in inst if sum(j) > 0]
    t0 = time.time(); best = (0, 0); evals = 0; restarts = 0
    while time.time() - t0 < BUDGET:
        cur = list(rng.choice(seeds)); cs = score(cur); restarts += 1
        if cs is None: continue
        stall = 0
        while stall < 400 and time.time() - t0 < BUDGET:
            nxt = mutate(cur)
            if not nxt: continue
            s = score(nxt); evals += 1
            if s is not None and (s > cs or (s[0] == cs[0] and rng.random() < 0.1)):
                if s[0] > cs[0]: stall = 0
                cur, cs = nxt, s
                if (s[0], s[1]) > best:
                    best = (s[0], s[1])
                    rec = {"t": round(time.time() - t0, 1), "K": K, "lmax": s[0], "ratio": s[0] / K,
                           "margin": s[1], "inst": fmt(cur), "known_4_minus_3_over_K": 4 - 3 / K}
                    out.write(json.dumps(rec) + "\n"); out.flush()
            else:
                stall += 1
    out.write(json.dumps({"done": True, "K": K, "seed": SEED, "budget": BUDGET, "evals": evals,
                          "restarts": restarts, "best_lmax": best[0], "best_ratio": best[0] / K}) + "\n")
    out.close()

if __name__ == "__main__":
    main()
