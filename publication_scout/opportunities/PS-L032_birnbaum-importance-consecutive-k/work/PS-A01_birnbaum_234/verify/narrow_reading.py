"""Narrow reading of (2.34): compare j = tk+1 only with i in its own next block, tk+1 < i <= (t+1)k.
For FIXED i and j and n -> infinity, sign(I_n(i) - I_n(j)) -> sign(e(i-1) - e(j-1)) (Lemma 6 with both indices fixed).
So the narrow reading also fails for all large n if some t >= 2 and some i in (tk+1, (t+1)k] have e(i-1) < e(tk).
This script certifies (Arb balls) such a pair for each k, using t* = first t >= 2 with e(tk) > 0, and reports the i with
the smallest e(i-1). Usage: python3 verify/narrow_reading.py KMIN KMAX"""
import sys, json
import flint
from flint import arb, fmpz_poly
kmin, kmax = int(sys.argv[1]), int(sys.argv[2])
out = []
for k in range(kmin, kmax + 1):
    flint.ctx.prec = 64 + 4 * 60 * k
    N = [2 ** m for m in range(k)]
    while len(N) < 80 * k: N.append(sum(N[-k:]))
    psi = fmpz_poly([-1] * k + [1]); dpsi = psi.derivative()
    roots = [z for z, m in psi.complex_roots()]
    phi_c = [z for z in roots if z.abs_lower() > 1][0]; phi = phi_c.real
    C1 = (phi_c ** k / dpsi(phi_c)).real
    e = lambda m: arb(N[m]) / (C1 * phi ** m) - 1
    ts = next(t for t in range(2, 70 * k) if e(t * k) > 0)
    j = ts * k + 1
    cands = [(i, e(i - 1)) for i in range(j + 1, (ts + 1) * k + 1)]
    good = [(i, v) for i, v in cands if v < e(ts * k)]
    best = min(cands, key=lambda iv: float(iv[1].mid()))
    ok = bool(good)
    out.append(dict(k=k, t_star=ts, j=j, i_with_min_e=best[0], certified_pairs=[i for i, _ in good]))
    print(f"k={k}: t*={ts}, j={j}: i in ({j}, {(ts+1)*k}] with e(i-1) < e(t*k) certified: {[i for i, _ in good][:6]}"
          f"{'' if ok else '  NONE'}", flush=True)
json.dump(out, open(f"certificates/narrow_reading_k{kmin}-{kmax}.json", "w"), indent=1)
