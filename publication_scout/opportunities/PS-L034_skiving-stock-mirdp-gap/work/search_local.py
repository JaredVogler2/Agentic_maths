"""Guided (simulated-annealing) search for SSP instances with large gap z_LP - z_IP.
Instance = multiset of item lengths in [1, L-1] with n <= NMAX items. Exact evaluation via ssp_core.
usage: python3 search_local.py seed seconds out.json
Exploratory only: a heuristic search proves nothing about regions it did not exhaust."""
import sys, json, random, time, math
from fractions import Fraction as F
from collections import Counter
from ssp_core import solve_lp, solve_ip

NMAX = 12; LMIN, LMAX = 12, 120


def ev(items, L):
    c = Counter(items); l = tuple(sorted(c, reverse=True)); b = tuple(c[v] for v in l)
    tot = sum(items)
    zi, _ = solve_ip(l, L, b)
    if F(tot, L) - zi <= F(1, 2):           # cheap sound bound: gap <= l.b/L - z_IP
        return F(tot, L) - zi - 1, zi        # (penalised proxy, never reported as a gap)
    z = solve_lp(l, L, b)[0]
    return z - zi, zi


def mutate(items, L, rng):
    items = list(items); r = rng.random()
    if r < 0.45 and items:
        k = rng.randrange(len(items)); items[k] = min(L - 1, max(1, items[k] + rng.choice([-3, -2, -1, 1, 2, 3])))
    elif r < 0.6 and len(items) < NMAX:
        items.append(rng.randint(1, L - 1))
    elif r < 0.75 and len(items) > 3:
        items.pop(rng.randrange(len(items)))
    elif r < 0.9:
        k = rng.randrange(len(items)); items[k] = rng.randint(1, L - 1)
    else:  # rescale
        L2 = min(LMAX, max(LMIN, L + rng.choice([-5, -1, 1, 5])))
        items = [min(L2 - 1, max(1, round(v * L2 / L))) for v in items]; L = L2
    return sorted(items, reverse=True), L


def main():
    seed = int(sys.argv[1]); T = float(sys.argv[2]); out = sys.argv[3]
    rng = random.Random(seed)
    best_all = []
    t0 = time.time(); nev = 0
    while time.time() - t0 < T:
        L = rng.randint(LMIN, LMAX)
        if rng.random() < 0.2:
            L = 42; cur = [21, 14, 14] + [6] * 6        # Martinovic Remark 1, gap 43/42
        else:
            cur = sorted([rng.randint(L // 8 + 1, L - 1) for _ in range(rng.randint(5, NMAX))], reverse=True)
        cv, _ = ev(cur, L); nev += 1
        temp = 0.05
        for step in range(3000):
            if time.time() - t0 >= T: break
            nxt, L2 = mutate(cur, L, rng)
            try:
                v, zi = ev(nxt, L2); nev += 1
            except RecursionError:
                continue
            if v >= cv or rng.random() < math.exp(float(v - cv) / temp):
                cur, L, cv = nxt, L2, v
                if cv > F(1):
                    key = (L, tuple(cur))
                    if all(key != (e["L"], tuple(e["items"])) for e in best_all):
                        best_all.append({"L": L, "items": cur, "gap": str(cv), "gapf": float(cv)})
                        best_all.sort(key=lambda e: -F(e["gap"])); best_all[:] = best_all[:50]
            temp = max(0.005, temp * 0.999)
        json.dump({"seed": seed, "evaluations": nev, "seconds": time.time() - t0, "top": best_all}, open(out, "w"), indent=1)
        print(f"{time.time()-t0:.0f}s evals={nev} best={best_all[0]['gapf'] if best_all else None}", flush=True)


if __name__ == "__main__":
    main()
