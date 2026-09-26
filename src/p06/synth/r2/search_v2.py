#!/usr/bin/env python3
"""R2 (resumed run): re-run the register-reading searches with the register-sound engine
r2eng_v2.c.

r2eng.c pruned a prefix as soon as two objects reached the same F1 state at n = 4.  That is
sound for register-free alphabets, but not when a later op reads the conflict register KREG
(km = 1 ops and SHIFT ops): two objects with equal states but different registers can still be
separated.  r2eng_v2.c prunes only on equal (state, register) pairs; prune_check.py confirms both
engines' counts against brute force on small alphabets.  Op semantics and the eval path are
unchanged, so the register-free runs of search.py stand as recorded.

Writes results/P06/synth/r2/search_v2_<RUN>.json (same layout as search.py, plus the v2 summary
field register_split = prefixes that merge states but not (state, register) pairs).
Usage: R2_SCRATCH=<dir with compiled r2eng_v2> python3 search_v2.py RUN [RUN ...]
       (RUN names as in search.RUNS)
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit("/src/", 1)[0]
sys.path.insert(0, HERE)
import dsl  # noqa: E402
import search  # noqa: E402

SCR = os.environ.get("R2_SCRATCH", "/tmp")
ENGINE = os.environ.get("R2_ENGINE_V2", os.path.join(SCR, "r2eng_v2"))
OUT = os.path.join(ROOT, "results/P06/synth/r2")


def run(name, topk=100, nmax=6):
    direction, build, depth, cost = search.RUNS[name]
    ops = build()
    alpha = os.path.join(SCR, f"alpha_v2_{name}.txt")
    with open(alpha, "w") as f:
        f.write("\n".join(dsl.op_line(o) for o in ops) + "\n")
    t0 = time.time()
    c0 = os.times()
    with open(alpha) as fin:
        res = subprocess.run(["nice", "-n", "5", ENGINE, "search", str(direction), str(depth), str(cost),
                              str(nmax), str(topk)], stdin=fin, capture_output=True, text=True, check=True)
    c1 = os.times()
    cpu = (c1.children_user - c0.children_user) + (c1.children_system - c0.children_system)
    rows = [json.loads(ln) for ln in res.stdout.splitlines() if ln.strip()]
    summary = [r for r in rows if "summary" in r][0]["summary"]
    survivors = [r for r in rows if "survivor" in r]
    near = [r for r in rows if "near" in r]
    near5 = [r for r in rows if "near5" in r]
    for r in near + near5:
        r["desc"] = " ; ".join(dsl.describe(ops[i]) for i in r["prog"])
    for r in near5[:10] + near[:10]:
        r["ops"] = [ops[i] for i in r["prog"]]
    for r in survivors:
        r["desc"] = " ; ".join(dsl.describe(ops[i]) for i in r["survivor"])
        r["ops"] = [ops[i] for i in r["survivor"]]
    rec = {"run": name, "engine": "src/p06/synth/r2/r2eng_v2.c (register-sound pruning)",
           "direction": "Magog->Gog" if direction == 0 else "Gog->Magog",
           "alphabet_size": len(ops), "maxdepth": depth, "maxcost": cost, "nmax_tested": nmax,
           "summary": summary, "survivors": survivors, "near_misses": near, "near_misses_by_n5": near5,
           "wall_seconds": round(time.time() - t0, 1), "cpu_seconds": round(cpu, 1),
           "command": f"search_v2.py {name}"}
    with open(os.path.join(OUT, f"search_v2_{name}.json"), "w") as f:
        json.dump(rec, f, indent=1)
    print(f"v2 {name}: alphabet {len(ops)}, tested {summary['programs_tested']}, pruned {summary['prefix_pruned']}, "
          f"register_split {summary['register_split']}, pass_n4 {summary['pass_n4']}, pass_n5 {summary['pass_n5']}, "
          f"survivors {summary['survivors']}, cpu {cpu:.0f}s", flush=True)
    for r in near[:3]:
        print(f"   [by n4] fail4={r['fail4']} n5 distinct-valid={r['distinct5']}/{r['total5']} cost={r['cost']}  {r['desc']}",
              flush=True)
    return rec


if __name__ == "__main__":
    for nm in sys.argv[1:]:
        run(nm)
