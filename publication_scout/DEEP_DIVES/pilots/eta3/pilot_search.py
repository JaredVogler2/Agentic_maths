import itertools, time, random
from normal import is_normal, lmax, omax
random.seed(1)
K = 12
vals = [0, K, K - 1, K - 2, K // 2, K // 2 + 1]
bigjobs = [v for v in itertools.product(vals, repeat=3) if sum(1 for x in v if x) >= 2]
best = (0, None); t0 = time.time(); tested = 0
for nb in (1, 2, 3):
    combos = list(itertools.combinations_with_replacement(bigjobs, nb))
    random.shuffle(combos)
    for combo in combos[:400]:
        loads = [sum(j[i] for j in combo) for i in range(3)]
        for a in (K - 1, K - 2, K - 3, (K + 1) // 2):
            for extra in range(0, 5):
                L = max(loads) + extra * a
                fill = []
                ok = True
                for i in range(3):
                    r = L - loads[i]
                    if r < 0: ok = False; break
                    q, rem = divmod(r, a)
                    fill += [tuple(a if k == i else 0 for k in range(3))] * q
                    if rem: fill.append(tuple(rem if k == i else 0 for k in range(3)))
                if not ok: continue
                inst = list(combo) + fill
                if omax(inst) != K: continue
                rho = lmax(inst) / K
                if rho <= best[0]: continue
                nrm, _ = is_normal(inst, time_limit=10)
                tested += 1
                if nrm is False and rho > best[0]:
                    best = (rho, inst); print(f"non-normal rho={rho:.3f} big={combo} a={a} L={L}", flush=True)
print("tested", tested, "time", round(time.time() - t0, 1), "best", best[0])
