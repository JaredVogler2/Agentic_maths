#!/usr/bin/env python3
"""R2 (resumed run): failure analysis of recorded near-misses at n = 4..7 (Python reference
semantics of dsl.py; nothing is re-searched, the programs are read from the recorded search files).

Programs analysed:
  * the near-misses with the fewest n = 4 failures (fail4 = 7 of 42, the minimum over all runs)
    and the best F-only near-miss by n = 4 (fail4 = 9);
  * the best near-misses by the n = 5 score (from nearmiss_top.json, first 2 per direction).
For each program and n: #objects with an invalid image, #objects sharing a valid image, #good
(valid and unshared), and the same counts split into the END class (no conflict: Magog side =
no Bettinelli bug in either adjacent pair; Gog side = Bettinelli's inverse scan finds k = end for
both adjacent pairs) versus the CONFLICT class (all other objects).  For the first group also the
nearmiss.analyse tables (violated conditions, failing local configurations).
Writes results/P06/synth/r2/nearmiss_fail4min.json and prints a compact table.
"""
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit("/src/", 1)[0]
sys.path.insert(0, HERE)
import dsl  # noqa: E402
import f1  # noqa: E402
import nearmiss  # noqa: E402

OUT = os.path.join(ROOT, "results/P06/synth/r2")
WANT = [("search_Fkms_d4c6b.json", "S2(+1 from k-1, end:last) ; F01"),
        ("search_FB_d3c8b.json", "F01 ; B12(tau=1,sP=-2,E=1) ; F12(tau=1)"),
        ("search_BF_d3c8b.json", "F12(de=0,sQ=-3,E=1) ; B12(de=-1) ; B01"),
        ("search_Bkms_d4c6b.json", "S2(-1 from k-1, end:last) ; B01"),
        ("search_words_B_d7.json", "B01 ; B12{k=prev+0} ; B02 ; F12 ; F02 ; F01 ; B01"),
        ("search_Fkm_d4c6.json", "F12(E=3) ; F01 ; F12(E=3)")]


def norm(o):
    o = dict(o)
    o.setdefault("km", 0)
    o.setdefault("ko", 0)
    return o


def is_end(X, n, src):
    if src == 'M':
        a, b, c = X
        return (all(b[j + 1] <= a[j] + 1 for j in range(n - 2)) and
                all(c[j + 1] <= b[j] + 1 for j in range(n - 3)))
    x, y, z = X
    k01 = max(j for j in range(2, n) if y[j - 2] <= x[j])
    k12 = max(j for j in range(2, n - 1) if z[j - 2] <= y[j])
    return k01 == n - 1 and k12 == n - 2


def split(ops, n, direction):
    src, dst = ('M', 'G') if direction == 0 else ('G', 'M')
    ok = f1.is_gog_f1 if dst == 'G' else f1.is_magog_f1
    imgs = defaultdict(list)
    cls = {}
    bad = set()
    for X in f1.gen_f1(n, 3, src):
        cls[X] = is_end(X, n, src)
        Y = dsl.run(ops, X, n)
        if Y is None or not ok(Y, n, 3):
            bad.add(X)
        else:
            imgs[Y].append(X)
    shared = set(X for pre in imgs.values() if len(pre) > 1 for X in pre)
    r = {"total": len(cls), "invalid": len(bad), "in_collisions": len(shared),
         "good": len(cls) - len(bad) - len(shared)}
    for name, flag in (("END", True), ("CONFLICT", False)):
        members = [X for X, v in cls.items() if v == flag]
        nb = sum(1 for X in members if X in bad or X in shared)
        r[name] = {"size": len(members), "failing": nb}
    return r


def main():
    progs = []
    for fn, desc in WANT:
        rec = json.load(open(os.path.join(OUT, fn)))
        row = next(r for r in rec["near_misses"] + rec.get("near_misses_by_n5", [])
                   if r.get("desc") == desc and "ops" in r)
        progs.append(("fail4-min", rec["direction"], rec["run"], desc, row["cost"], row["fail4"],
                      [norm(o) for o in row["ops"]]))
    top = json.load(open(os.path.join(OUT, "nearmiss_top.json")))
    seen = {"Magog->Gog": 0, "Gog->Magog": 0}
    for r in top:
        if seen[r["direction"]] < 2:
            seen[r["direction"]] += 1
            progs.append(("n5-best", r["direction"], r["run"], r["desc"], r["cost"], r["fail4"],
                          [norm(o) for o in r["ops"]]))
    out = []
    for group, dirn, run, desc, cost, f4, ops in progs:
        d = 0 if dirn == "Magog->Gog" else 1
        assert " ; ".join(dsl.describe(o) for o in ops) == desc
        rec = {"group": group, "direction": dirn, "run": run, "desc": desc, "cost": cost, "fail4_engine": f4,
               "ops": ops, "split": {}}
        print(f"[{group}] [{dirn}] {desc}  (run {run}, cost {cost}, engine fail4 {f4})", flush=True)
        for n in (4, 5, 6, 7):
            s = split(ops, n, d)
            rec["split"][n] = s
            print(f"   n={n}: good {s['good']}/{s['total']} ({s['good'] / s['total']:.3f})  invalid {s['invalid']}  "
                  f"shared {s['in_collisions']}  | END class: {s['END']['failing']}/{s['END']['size']} fail, "
                  f"CONFLICT class: {s['CONFLICT']['failing']}/{s['CONFLICT']['size']} fail", flush=True)
        if group == "fail4-min":
            rec["analysis"] = nearmiss.analyse(ops, (4, 5, 6), d, top=6)
            a = rec["analysis"][4]
            print("      n=4 violations:", "; ".join(f"{tuple(k)}x{v}" for k, v in a["top_violations"][:4]))
            print("      n=4 failing configs:", "; ".join(f"{tuple(k)}x{v}/{t}" for k, v, t in a["top_failing_configs"][:3]))
        out.append(rec)
    with open(os.path.join(OUT, "nearmiss_fail4min.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
