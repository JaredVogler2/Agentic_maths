#!/usr/bin/env python3
"""Resumable M = 5 run of ../positivity_flint.py (red-team session 2026-10-03).
Executes the committed script's setup code verbatim (everything before its 'ok = True' line: variables, matrix B,
det, cofactor_col), then loops over the same 81 polynomials (det + 4 l * 4 m * 5 T-parts) in the same order,
writing one JSON per polynomial to results/; polynomials with an existing result file are skipped.
Stops before starting a new polynomial once WALL_LIMIT seconds have elapsed.
A negative coefficient is NOT a counterexample (coefficient positivity is only a sufficient certificate)."""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "positivity_flint.py")
WALL_LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 2400.0
T_START = time.time()
src = open(SRC).read()
setup = src.split("\nok = True\n")[0]
sys.argv = ["positivity_flint.py", "5"]
g = {"__name__": "m5setup"}
exec(compile(setup, SRC, "exec"), g)
B, det, cofactor_col, S, prod, rho, th, zero, M = (g[k] for k in
    ("B", "det", "cofactor_col", "S", "prod", "rho", "th", "zero", "M"))
assert M == 5
RES = os.path.join(HERE, "results")
os.makedirs(RES, exist_ok=True)


def done(name):
    return os.path.exists(os.path.join(RES, name + ".json"))


def record(name, P, t0):
    cs = P.coeffs()
    neg = sum(1 for c in cs if c < 0)
    rec = {"name": name, "terms": len(cs), "negative_coefficients": neg, "zero_polynomial": len(cs) == 0,
           "seconds": round(time.time() - t0, 1), "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    tmp = os.path.join(RES, name + ".json.tmp")
    with open(tmp, "w") as f:
        json.dump(rec, f)
    os.replace(tmp, os.path.join(RES, name + ".json"))
    print(json.dumps(rec), flush=True)


def out_of_time():
    return time.time() - T_START > WALL_LIMIT


names_order = ["00_det"]
if not done("00_det"):
    t0 = time.time(); record("00_det", det(B), t0)
tparts = [("s", [1] * M)] + [(f"v{k}", [1 if x >= k else 0 for x in range(M)]) for k in range(1, M)]
idx = 1
stopped = False
for l in range(1, M):
    col = None
    for m in range(1, M):
        crosspairs = [(i, j) for i in range(m) for j in range(m, M)]
        for tname, w in tparts:
            name = f"{idx:02d}_C_m{m}_l{l}_{tname}"
            idx += 1
            if done(name):
                continue
            if out_of_time():
                stopped = True
                break
            if col is None:
                col = cofactor_col(B, l - 1)
            t0 = time.time()
            P = zero
            for (i, j) in crosspairs:
                wij = w[i] + w[j]
                if not wij:
                    continue
                others = prod(S(p, q) ** 2 for p, q in crosspairs if (p, q) != (i, j))
                qq = rho[i] * rho[j] * th[i] * th[j] * others
                acc = zero
                for r in range(i, j):
                    acc = acc + col[r]
                P = P + qq * acc * wij
            record(name, P, t0)
            del P
        if stopped:
            break
    if stopped:
        break
files = [f for f in os.listdir(RES) if f.endswith(".json")]
recs = [json.load(open(os.path.join(RES, f))) for f in files]
print(f"SUMMARY: {len(recs)} of 81 polynomials done; with negative coefficients: "
      f"{sum(1 for r in recs if r['negative_coefficients'] > 0)}; stopped_for_time={stopped}; "
      f"elapsed={time.time() - T_START:.0f}s", flush=True)
