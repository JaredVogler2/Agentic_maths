"""For every curated finite-n certificate (certificates/cw_counterexamples.json), compute the rigorous steady-state
moments (cw_steady_exact.steady_moments) of the violating pair and of the extremal pair, and report whether the
violation persists at n = infinity. Also re-checks the historical example of cw_verify.py (Fu, G vs G0).
Usage: python3 cw_steady_check.py"""
import json, time
from fractions import Fraction as Fr
from cw_steady_exact import steady_moments

def parse(D): return {Fr(x): Fr(p) for x, p in D.items()}

recs = json.load(open("certificates/cw_counterexamples.json"))
out = []
for r in recs:
    t0 = time.time()
    k = r["k"]; upper = r["tag"][0] == "U"
    F, G, Fe, Ge = parse(r["F"]), parse(r["G"]), parse(r["F_ext"]), parse(r["G_ext"])
    try:
        mv, iv = steady_moments(F, G); me, ie = steady_moments(Fe, Ge)
    except AssertionError as e:
        print(f"{r['tag']} n={r['n']} k={k}: steady-state computation failed: {e}"); continue
    viol = (mv[k] > me[k]) if upper else (mv[k] < me[k])
    undecided = not (mv[k] > me[k] or mv[k] < me[k])
    status = "UNDECIDED (balls overlap)" if undecided else ("PERSISTS at n = oo" if viol else "does NOT persist at n = oo")
    print(f"{r['tag']} n={r['n']} k={k}: steady E[W^{k}] violating {mv[k].mid().str(10)} vs extremal {me[k].mid().str(10)}"
          f" -> {status}  (degrees {iv['degree']}, {ie['degree']}; {time.time() - t0:.1f}s)", flush=True)
    out.append(dict(tag=r["tag"], n=r["n"], k=k, steady_violating=mv[k].str(20), steady_extremal=me[k].str(20),
                    persists=None if undecided else bool(viol)))
json.dump(out, open("certificates/cw_steady_check.json", "w"), indent=1)
