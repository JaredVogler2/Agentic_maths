"""Run rigorous steady-state bounds for the certificate instances; write JSON with exact rational bounds."""
import sys, json, time; sys.path.insert(0, "../A1_exact_lindley")
from fractions import Fraction as Fr
from exact import F0, Fu
from ss_certify import bounds
from table import INST
import mpmath
cases = json.loads(sys.argv[1]) if len(sys.argv) > 1 else None
out = {}
N = int(sys.argv[2]) if len(sys.argv) > 2 else 6000; n_iter = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
for name, I in INST.items():
    c2, M, G = I["c2"], I["M"], I["G"]
    dists = {"F0": F0(c2), "Fu": Fu(c2, M), **I["Fs"]}
    for dn, F in dists.items():
        t = time.time()
        L, th, res = bounds(F, G, (1, 2, 3, 4), N, n_iter)
        rec = {k: dict(lower=str(lb), upper_grid=str(ub), tail_upper=str(tl), lower_f=float(lb), upper_f=float(ub) + float(tl)) for k, (lb, ub, tl) in res.items()}
        out[f"{name}/{dn}"] = dict(L=L, theta=str(th), N=N, n_iter=n_iter, moments=rec)
        print(name, dn, "L", L, "theta", float(th), "secs %.0f" % (time.time() - t), {k: (v["lower_f"], v["upper_f"]) for k, v in rec.items()}, flush=True)
        json.dump(out, open(f"ss_cert_bounds_N{N}_it{n_iter}.json", "w"), indent=1)
