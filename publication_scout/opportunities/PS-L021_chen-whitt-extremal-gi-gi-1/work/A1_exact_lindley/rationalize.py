"""Round float screen hits to rational instances (support points to denominator den, probabilities re-solved exactly
so that F in P_2(1,c2,[0,M]) and E[V] = rho exactly), then evaluate both sides exactly with exact.moment_A."""
from fractions import Fraction as Fr
from exact import *
import json, sys
def ratG(Gx, Gp, rho, den):
    xs = [Fr(round(x * den), den) for x in Gx]
    if len(xs) == 2:
        g1, g2 = xs; q = (rho - g1) / (g2 - g1); return {g1: 1 - q, g2: q} if 0 < q < 1 else None
    if len(xs) == 1: return {rho: Fr(1)}
    # 3 points: keep middle prob (rounded), fix the endpoints for mean
    pm = Fr(round(Gp[1] * 1000), 1000); g1, g2, g3 = xs
    rest = 1 - pm; m = (rho - pm * g2) / rest
    q = (m - g1) / (g3 - g1)
    if not (0 < q < 1): return None
    return {g1: rest * (1 - q), g2: pm, g3: rest * q}
def run(d, den):
    c2 = Fr(d["c2"]).limit_denominator(1000); M = Fr(d["M"]).limit_denominator(1000); rho = Fr(d["rho"]).limit_denominator(1000)
    xs = sorted({min(M, Fr(round(x * den), den)) for x in d["Fx"]})
    if len(xs) != 3: return None
    F = three_point(xs, Fr(1), 1 + c2); G = ratG(d["Gx"], d["Gp"], rho, den)
    if F is None or G is None: return None
    assert in_P2(F, c2, M)
    n, k = d["n"], d["k"]
    eF = moment_A(F, G, n, k); e0 = moment_A(F0(c2), G, n, k); eu = moment_A(Fu(c2, M), G, n, k)
    return dict(c2=c2, M=M, rho=rho, F=F, G=G, n=n, k=k, eF=eF, e0=e0, eu=eu, upper_viol=eF > e0, lower_viol=eF < eu)
if __name__ == "__main__":
    fn = sys.argv[1]; kmin = int(sys.argv[2]); den = int(sys.argv[3]) if len(sys.argv) > 3 else 100
    seen = 0
    for line in open(fn):
        d = json.loads(line)
        if d["k"] < kmin: continue
        r = run(d, den)
        if r is None: continue
        ok = r["upper_viol"] if d["side"] == "upper" else r["lower_viol"]
        rel = float(r["eF"] / r["e0"] - 1) if d["side"] == "upper" else float(1 - r["eF"] / r["eu"])
        print(d["side"], "n", r["n"], "k", r["k"], "exact violation:", ok, "rel %.3e" % rel,
              "c2", r["c2"], "M", r["M"], "rho", r["rho"], "F", {str(a): str(b) for a, b in r["F"].items()}, "G", {str(a): str(b) for a, b in r["G"].items()}, flush=True)
        seen += 1
        if seen >= 12: break
