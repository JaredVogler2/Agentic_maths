"""Pilot 2: randomized hill-climbing for abnormal O3 instances with large Lmax/omax.
Instances are integer (omax = K); loads are equalised with single-operation fillers (padding preserves abnormality).
Abnormality is decided exactly by CP-SAT (INFEASIBLE at T = L). Exploratory only."""
import random, sys, time
from normal import is_normal
K = int(sys.argv[1]) if len(sys.argv) > 1 else 24
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 0
BUDGET = float(sys.argv[3]) if len(sys.argv) > 3 else 300
rng = random.Random(SEED)
def equalise(core, fill_len, L):
    """core: list of 3-tuples; fill_len[i]: preferred filler length on machine i; pad each machine to load L."""
    loads = [sum(j[i] for j in core) for i in range(3)]
    inst = list(core)
    for i in range(3):
        r = L - loads[i]
        if r < 0: return None
        q, rem = divmod(r, fill_len[i])
        inst += [tuple(fill_len[i] if k == i else 0 for k in range(3))] * q
        if rem: inst.append(tuple(rem if k == i else 0 for k in range(3)))
    return inst
def rand_core():
    n = rng.randint(1, 4); core = []
    for _ in range(n):
        mask = rng.choice([(1,1,1),(1,1,0),(1,0,1),(0,1,1),(1,1,1)])
        core.append(tuple(rng.randint(K//2, K) if b else 0 for b in mask))
    if max(max(j) for j in core) < K:  # make sure omax = K
        j = list(core[0]); k = next(i for i in range(3) if j[i]); j[k] = K; core[0] = tuple(j)
    return core
best = (0, None); t0 = time.time(); checks = 0
while time.time() - t0 < BUDGET:
    core = rand_core(); fl = [rng.randint(K//2, K) for _ in range(3)]
    L = max(sum(j[i] for j in core) for i in range(3))
    # climb L while abnormal
    while True:
        inst = equalise(core, fl, L + 1)
        if inst is None: break
        nrm, _ = is_normal(inst, T=L + 1, time_limit=5); checks += 1
        if nrm is False:
            L += 1
            if L / K > best[0]:
                best = (L / K, (core, fl, L)); print(f"[{time.time()-t0:6.1f}s] abnormal ratio {L/K:.4f} core={core} fill={fl} L={L}", flush=True)
        else:
            break
print(f"done: checks={checks} best ratio={best[0]:.4f} ({best[1]})")
