"""Pilot 3: hill-climb (OPT-LB)/omax over small integer open-shop instances (m = 3 or 4). Exploratory."""
import random, sys, time
from opt import opt, lb, omax
m = int(sys.argv[1]); SEED = int(sys.argv[2]); BUDGET = float(sys.argv[3]); K = 6
rng = random.Random(SEED)
def score(inst):
    o = opt(inst, time_limit=10)
    if o is None: return None
    return (o - lb(inst)) / omax(inst), o
def mutate(inst):
    inst = [list(j) for j in inst]
    r = rng.random()
    if r < 0.5:
        j = rng.randrange(len(inst)); i = rng.randrange(m); inst[j][i] = max(0, min(K, inst[j][i] + rng.choice([-1, 1])))
    elif r < 0.7 and len(inst) < 9:
        inst.append([rng.randint(0, K) if rng.random() < 0.5 else 0 for _ in range(m)])
    elif len(inst) > 2:
        inst.pop(rng.randrange(len(inst)))
    inst = [tuple(j) for j in inst if any(j)]
    return inst if inst else None
best_global = (-1, None); t0 = time.time(); evals = 0
while time.time() - t0 < BUDGET:
    cur = [tuple(rng.randint(0, K) for _ in range(m)) for _ in range(rng.randint(2, 6))]
    s = score(cur); evals += 1
    if s is None: continue
    cur_s = s[0]
    for it in range(300):
        nxt = mutate(cur)
        if not nxt: continue
        s = score(nxt); evals += 1
        if s is None: continue
        if s[0] >= cur_s:
            cur, cur_s = nxt, s[0]
            if cur_s > best_global[0]:
                best_global = (cur_s, (cur, s[1], lb(cur), omax(cur)))
                print(f"[{time.time()-t0:6.1f}s] (OPT-LB)/omax = {cur_s:.4f} OPT={s[1]} LB={lb(cur)} omax={omax(cur)} inst={cur}", flush=True)
        if time.time() - t0 > BUDGET: break
print(f"done m={m} evals={evals} best={best_global[0]:.4f} {best_global[1]}")
