"""Exact test of Yao (2011) conjectures (2.32)-(2.39) for Lin/Con/k/n:F, components in the first half (n >= 2*max index).
Usage: python3 test_conjectures.py KMIN KMAX NMAX_FACTOR [NCAP]  (n runs up to min(NMAX_FACTOR*k+1, NCAP))."""
import sys, time, json
from bi import I, more_c, more_u
kmin, kmax, fac = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); ncap = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 9
log = open(f"conj_k{kmin}-{kmax}_f{fac}.jsonl", "a"); t0 = time.time(); fails = 0; checks = 0
def rec(conj, k, n, i, j, kind, ok, info=""):
    global fails, checks
    checks += 1
    if not ok:
        fails += 1
        d = dict(conj=conj, k=k, n=n, i=i, j=j, kind=kind, info=info); print("FAIL", d, flush=True); log.write(json.dumps(d) + "\n"); log.flush()
for k in range(kmin, kmax + 1):
    for n in range(2 * k + 1, min(fac * k + 1, ncap) + 1):
        h = (n + 1) // 2  # components 1..ceil(n/2)
        def inr(*idx): return all(1 <= x <= h for x in idx) and n >= 2 * max(idx)
        if k >= 4 and inr(2 * k + 1): rec("2.32", k, n, 2 * k - 1, 2 * k + 1, "c", more_c(n, k, 2 * k - 1, 2 * k + 1))
        for i in range(2 * k + 1, 3 * k - 1):
            if inr(i + 1): rec("2.33", k, n, i + 1, i, "c", more_c(n, k, i + 1, i))
        for t in range(2, n // k + 1):
            for i in range(t * k + 2, h + 1):
                if inr(i, t * k + 1): rec("2.34", k, n, i, t * k + 1, "c", more_c(n, k, i, t * k + 1))
        for i in range(2 * k + 2, h + 1):
            if inr(i): ok, info = more_u(n, k, i, 2 * k + 1); rec("2.35", k, n, i, 2 * k + 1, "u", ok, info)
        for i in range(k + 2, h + 1):
            if inr(i): ok, info = more_u(n, k, i, k + 1); rec("2.36", k, n, i, k + 1, "u", ok, info)
        if inr(2 * k + 2): ok, info = more_u(n, k, 2 * k + 2, 2 * k + 1); rec("2.37", k, n, 2 * k + 2, 2 * k + 1, "u", ok, info)
        if inr(2 * k + 1): ok, info = more_u(n, k, 2 * k + 1, k + 1); rec("2.38", k, n, 2 * k + 1, k + 1, "u", ok, info)
        if inr(3 * k + 2): ok, info = more_u(n, k, 3 * k + 2, 3 * k + 1); rec("2.39", k, n, 3 * k + 2, 3 * k + 1, "u", ok, info)
    print(f"k={k} done: checks so far {checks}, fails {fails}, elapsed {time.time()-t0:.0f}s", flush=True)
print("TOTAL checks", checks, "fails", fails)
