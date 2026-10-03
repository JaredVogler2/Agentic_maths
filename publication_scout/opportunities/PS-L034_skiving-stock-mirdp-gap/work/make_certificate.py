"""Produce a JSON gap certificate for an SSP instance using ssp_core (search code).
usage: python3 make_certificate.py L "l1,l2,..." "b1,b2,..." out.json [source-note]"""
import sys, json
from fractions import Fraction as F
from ssp_core import solve_lp, solve_ip

L = int(sys.argv[1]); l = tuple(map(int, sys.argv[2].split(','))); b = tuple(map(int, sys.argv[3].split(',')))
z, pats, x, y = solve_lp(l, L, b)
zi, sol = solve_ip(l, L, b)
prim = [{"pattern": list(p), "x": str(v)} for p, v in zip(pats, x) if p is not None and v != 0]
cert = {"problem": "1D skiving stock problem, Gilmore-Gomory pattern LP (patterns a in Z_+^m, l.a >= L, a not bounded by b)",
        "gap_definition": "Delta(E) = z_LP - z_IP (Martinovic 2020/2022 Def. 2)",
        "L": L, "l": list(l), "b": list(b), "zLP": str(z), "zIP": zi, "gap": str(z - zi),
        "lp_primal": prim, "lp_dual": [str(v) for v in y], "ip_solution": [list(p) for p in sol],
        "note": sys.argv[5] if len(sys.argv) > 5 else ""}
json.dump(cert, open(sys.argv[4], "w"), indent=1)
print("gap", z - zi, "zLP", z, "zIP", zi)
