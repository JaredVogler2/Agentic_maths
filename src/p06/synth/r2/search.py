#!/usr/bin/env python3
"""R2 search driver: builds DSL alphabets (dsl.py), runs the C engine (r2eng.c) and stores
decoded results in results/P06/synth/r2/search_<run>.json.

Usage: python3 search.py RUN [RUN ...]      (runs are defined in RUNS below)
Environment: R2_SCRATCH = directory holding the compiled engine `r2eng`.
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

SCR = os.environ.get("R2_SCRATCH", "/tmp")
ENGINE = os.environ.get("R2_ENGINE", os.path.join(SCR, "r2eng"))
OUT = os.path.join(ROOT, "results/P06/synth/r2")


def branch_alphabet(direction, maxalt=2):
    """Bettinelli-default ops on adjacent pairs (and the default 02 op) with one branch on the
    third row at the conflict; the alternative parameters differ in <= maxalt of (tau, sP, sQ)."""
    kind = 1 if direction == 0 else 2
    ops = []
    for (i, j) in ((0, 1), (1, 2), (0, 2)):
        base = dsl.make_op(kind, i, j)
        base["cost"] = 1
        ops.append(dict(base))
        d = j - i
        for bc in (1, 2, 3, 4):
            for bo in (-1, 0, 1):
                for bv in (-1, 0, 1):
                    for atau in (-1, 0, 1):
                        for asP in ((-2, -1, 0) if d == 1 else (-3, -2, -1)):
                            for asQ in ((-3, -2, -1, 0) if d == 1 else (-5, -4, -3, -2)):
                                dev = (atau != base["tau"]) + (asP != base["sP"]) + (asQ != base["sQ"])
                                if dev == 0 or dev > maxalt:
                                    continue
                                o = dict(base)
                                o.update(bc=bc, bo=bo, bv=bv, atau=atau, asP=asP, asQ=asQ, cost=2 + dev)
                                ops.append(o)
    for t, o in enumerate(ops):
        o["id"] = t
    return ops


def mixed_alphabet(direction, maxdev=None):
    ops = dsl.alphabet(kinds=(1, 2), maxdev=maxdev)
    natural = 1 if direction == 0 else 2
    for o in ops:
        if o["kind"] != natural:
            o["cost"] += 1          # "inverse-type" move in this direction costs one more
    return ops


def km_alphabet(direction, maxdev=1, pairs=((0, 1), (1, 2), (0, 2))):
    """ops with <= maxdev parameter deviations, each also in conflict-register modes:
    km=1 (k := previous conflict + ko, ko in -1..1) and, for F, km=2 (global first conflict);
    a register mode costs +1."""
    kind = 1 if direction == 0 else 2
    base_ops = dsl.alphabet(kinds=(kind,), pairs=pairs, maxdev=maxdev)
    ops = []
    for o in base_ops:
        ops.append(dict(o))
        for ko in (-1, 0, 1):
            q = dict(o)
            q.update(km=1, ko=ko, cost=o["cost"] + 1)
            ops.append(q)
        if kind == 1:
            q = dict(o)
            q.update(km=2, ko=0, cost=o["cost"] + 1)
            ops.append(q)
    for t, o in enumerate(ops):
        o["id"] = t
    return ops


def word_alphabet(direction):
    """Bettinelli-default moves of both kinds on all pairs, plus register modes (cost 1 each):
    long braid-like words."""
    ops = []
    for kind in (1, 2):
        for (i, j) in ((0, 1), (1, 2), (0, 2)):
            for km, ko in ((0, 0), (1, 0), (2, 0)):
                if kind == 2 and km == 2:
                    continue
                o = dsl.make_op(kind, i, j)
                o.update(km=km, ko=ko, cost=1)
                ops.append(o)
    for t, o in enumerate(ops):
        o["id"] = t
    return ops


def shift_ops(start_id=0):
    ops = []
    for row in (0, 1, 2):
        for eps in (-1, 1):
            for ko in (-1, 0, 1, 2):
                for E in (0, 1):
                    ops.append(dsl.shift_op(row, eps, ko, E, cost=1 + (E == 1)))
    return ops


def with_shifts(ops):
    ops = ops + shift_ops()
    for t, o in enumerate(ops):
        o["id"] = t
    return ops


RUNS = {
    "F_d3c9b": (0, lambda: dsl.alphabet(kinds=(1,)), 3, 9),
    "B_d3c9b": (1, lambda: dsl.alphabet(kinds=(2,)), 3, 9),
    "FB_d3c8b": (0, lambda: mixed_alphabet(0), 3, 8),
    "BF_d3c8b": (1, lambda: mixed_alphabet(1), 3, 8),
    "Fkms_d4c6b": (0, lambda: with_shifts(km_alphabet(0, maxdev=1)), 4, 6),
    "Bkms_d4c6b": (1, lambda: with_shifts(km_alphabet(1, maxdev=1)), 4, 6),
    "words_F_d6b": (0, lambda: word_alphabet(0), 6, 6),
    "words_B_d6b": (1, lambda: word_alphabet(1), 6, 6),
    "F_d3c10": (0, lambda: dsl.alphabet(kinds=(1,)), 3, 10),
    "B_d3c10": (1, lambda: dsl.alphabet(kinds=(2,)), 3, 10),
    "words_F_d7": (0, lambda: word_alphabet(0), 7, 7),
    "words_B_d7": (1, lambda: word_alphabet(1), 7, 7),
    "Fkms_d4c6": (0, lambda: with_shifts(km_alphabet(0, maxdev=1)), 4, 6),
    "Bkms_d4c6": (1, lambda: with_shifts(km_alphabet(1, maxdev=1)), 4, 6),
    "Fkm_d3c7": (0, lambda: km_alphabet(0, maxdev=2), 3, 7),
    "Bkm_d3c7": (1, lambda: km_alphabet(1, maxdev=2), 3, 7),
    "Fkm_d4c6": (0, lambda: km_alphabet(0, maxdev=1), 4, 6),
    "words_F_d6": (0, lambda: word_alphabet(0), 6, 6),
    "words_B_d6": (1, lambda: word_alphabet(1), 6, 6),
    # name: (direction, alphabet builder, maxdepth, maxcost)
    "F_d3c9": (0, lambda: dsl.alphabet(kinds=(1,)), 3, 9),
    "F_d4c8": (0, lambda: dsl.alphabet(kinds=(1,)), 4, 8),
    "B_d3c9": (1, lambda: dsl.alphabet(kinds=(2,)), 3, 9),
    "B_d4c8": (1, lambda: dsl.alphabet(kinds=(2,)), 4, 8),
    "FB_d3c9": (0, lambda: mixed_alphabet(0), 3, 9),
    "BF_d3c9": (1, lambda: mixed_alphabet(1), 3, 9),
    "Fbr_d3c9": (0, lambda: branch_alphabet(0), 3, 9),
    "Bbr_d3c9": (1, lambda: branch_alphabet(1), 3, 9),
    "Fbr_d4c8": (0, lambda: branch_alphabet(0), 4, 8),
}


def run(name, topk=100, nmax=6):
    direction, build, depth, cost = RUNS[name]
    ops = build()
    alpha = os.path.join(SCR, f"alpha_{name}.txt")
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
    for r in near5[:10]:
        r["ops"] = [ops[i] for i in r["prog"]]
    for r in survivors:
        r["desc"] = " ; ".join(dsl.describe(ops[i]) for i in r["survivor"])
        r["ops"] = [ops[i] for i in r["survivor"]]
    for r in near[:10]:
        r["ops"] = [ops[i] for i in r["prog"]]
    rec = {"run": name, "direction": "Magog->Gog" if direction == 0 else "Gog->Magog",
           "alphabet_size": len(ops), "maxdepth": depth, "maxcost": cost, "nmax_tested": nmax,
           "summary": summary, "survivors": survivors, "near_misses": near, "near_misses_by_n5": near5,
           "wall_seconds": round(time.time() - t0, 1), "cpu_seconds": round(cpu, 1),
           "engine": "src/p06/synth/r2/r2eng.c", "command": f"search.py {name}"}
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"search_{name}.json"), "w") as f:
        json.dump(rec, f, indent=1)
    print(f"{name}: alphabet {len(ops)}, tested {summary['programs_tested']}, pruned {summary['prefix_pruned']}, "
          f"pass_n4 {summary['pass_n4']}, pass_n5 {summary['pass_n5']}, survivors {summary['survivors']}, "
          f"cpu {cpu:.0f}s", flush=True)
    for r in near[:4]:
        print(f"   [by n4] fail4={r['fail4']} n5 distinct-valid={r['distinct5']}/{r['total5']} cost={r['cost']}  {r['desc']}")
    for r in near5[:4]:
        print(f"   [by n5] fail4={r['fail4']} n5 distinct-valid={r['distinct5']}/{r['total5']} cost={r['cost']}  {r['desc']}")
    return rec


if __name__ == "__main__":
    for nm in sys.argv[1:]:
        run(nm)
