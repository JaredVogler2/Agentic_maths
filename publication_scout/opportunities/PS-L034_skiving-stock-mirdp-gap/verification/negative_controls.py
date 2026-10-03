"""Negative controls: mutated certificates must be rejected by check_certificate.check."""
import sys, json, copy
from fractions import Fraction as F
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from check_certificate import check

def mutants(c):
    m = copy.deepcopy(c); m["gap"] = str(F(m["gap"]) + F(1, 1000)); yield "gap+eps", m
    m = copy.deepcopy(c); m["zLP"] = str(F(m["zLP"]) + F(1, 100)); m["gap"] = str(F(m["zLP"]) - m["zIP"]); yield "zLP+eps", m
    m = copy.deepcopy(c); m["zIP"] -= 1; m["gap"] = str(F(m["zLP"]) - m["zIP"]); m["ip_solution"] = m["ip_solution"][:-1]; yield "zIP-1 (gap+1)", m
    m = copy.deepcopy(c); i = max(range(len(m["lp_dual"])), key=lambda k: F(m["lp_dual"][k])); m["lp_dual"][i] = str(F(m["lp_dual"][i]) - F(1, 50)); yield "dual entry decreased", m
    m = copy.deepcopy(c); ys = [F(v) for v in m["lp_dual"]]; i = max(range(len(ys)), key=lambda k: ys[k]); j = min(range(len(ys)), key=lambda k: ys[k] if k != i else 10**9)
    e = ys[i] * m["b"][i] / 4; ys[i] -= e / m["b"][i]; ys[j] += e / m["b"][j]; m["lp_dual"] = [str(v) for v in ys]; yield "dual mass shifted (b.y kept)", m
    m = copy.deepcopy(c); m["lp_primal"][0]["x"] = str(F(m["lp_primal"][0]["x"]) + F(1, 50)); yield "primal x increased", m
    m = copy.deepcopy(c); m["b"][0] -= 1; yield "availability decreased", m
    m = copy.deepcopy(c); m["lp_primal"] = []; yield "empty primal", m

total = 0; rejected = 0
for fn in sys.argv[1:]:
    c = json.load(open(fn))
    check(c)  # original must pass
    for name, mc in mutants(c):
        total += 1
        try:
            check(mc); print("NOT REJECTED:", fn, name)
        except (AssertionError, ValueError, ZeroDivisionError) as e:
            rejected += 1; print("rejected", fn, name, "--", str(e)[:70])
print(f"mutants: {total}, rejected: {rejected}")
sys.exit(0 if total and rejected == total else 1)
