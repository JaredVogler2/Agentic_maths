#!/usr/bin/env python3
"""Red-team replication of F02/F03.
1. Check every committed solution (work/A1_cf_pief_highs/runs/*.json, work/A2_open_group_attempt/runs/*.json)
   with rt_kep.check (own checker) and compare the recomputed objective with the claimed primal_value.
2. For every F02 instance compute an exact certified UB (own dual + exact integer DP).
3. Where floor(UB) > primal, solve with SCIP (different solver, own formulation).
Usage: rt_f02.py INSTDIR [--f03]
"""
import json, glob, os, sys, time, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rt_kep as K_

INST = sys.argv[1] if len(sys.argv) > 1 else "/tmp/kep/inst"
HERE = os.path.dirname(os.path.abspath(__file__))
OPP = os.path.abspath(os.path.join(HERE, "..", ".."))
do_f03 = "--f03" in sys.argv
out = open(os.path.join(HERE, "rt_f02_results.jsonl" if not do_f03 else "rt_f03_results.jsonl"), "w")

if not do_f03:
    files = sorted(glob.glob(os.path.join(OPP, "work/A1_cf_pief_highs/runs/*.json")))
else:
    files = sorted(glob.glob(os.path.join(OPP, "work/A2_open_group_attempt/runs/*.json")))
files = [f for f in files if not os.path.basename(f).startswith("test_")]
if not files:
    sys.exit("FAIL: no solution files")
nchk = nok = 0
per_inst = {}
for f in files:
    r = json.load(open(f))
    if "solution" not in r:
        print("no solution in", os.path.basename(f)); continue
    path = os.path.join(INST, r["instance"])
    pairs, ndds, arcs = K_.load(path)
    nchk += 1
    try:
        obj = K_.check(r["solution"], pairs, ndds, arcs, r["K"], r["L"], r["weighted"])
        good = (obj == r["primal_value"])
    except ValueError as e:
        obj, good = str(e), False
    nok += good
    print("%-45s claimed %s recomputed %s %s" % (os.path.basename(f), r["primal_value"], obj, "OK" if good else "MISMATCH"))
    key = (r["instance"], r["K"], r["L"], r["weighted"])
    per_inst.setdefault(key, []).append((r["primal_value"], r.get("mip_status"), r.get("lp_dual_bound_floor"), good))
print("CHECKED %d solution files, %d feasible with matching objective" % (nchk, nok))

agg = collections.defaultdict(list)
for key in sorted(per_inst):
    inst, Kk, Ll, w = key
    prim = max(p for p, _, _, g in per_inst[key] if g)
    claims = sorted(set(p for p, _, _, _ in per_inst[key]))
    t0 = time.time()
    num, lpval, ncyc = K_.certified_ub(os.path.join(INST, inst), Kk, Ll, w)
    ub = num / K_.SCALE
    ubf = num // K_.SCALE
    rec = {"instance": inst, "K": Kk, "L": Ll, "weighted": w, "their_primals": claims,
           "their_lp_floor": sorted(set(x for _, _, x, _ in per_inst[key])),
           "rt_lp_float": lpval, "rt_exact_ub_num": num, "rt_exact_ub_den": K_.SCALE, "rt_ub_floor": ubf,
           "ncycles": ncyc, "certified_by_rt_bound": ubf == prim, "t_bound": round(time.time() - t0, 1)}
    if ubf != prim and not do_f03:
        res = K_.scip_opt(os.path.join(INST, inst), Kk, Ll, w, tlim=600)
        pairs, ndds, arcs = K_.load(os.path.join(INST, inst))
        sv = K_.check(res["sol"], pairs, ndds, arcs, Kk, Ll, w)
        rec.update({"scip_optimal": res["optimal"], "scip_obj_checked": sv, "scip_bound": res["bound"]})
    print(json.dumps(rec)); sys.stdout.flush()
    out.write(json.dumps(rec) + "\n"); out.flush()
    g = inst.split("_pdd_")[1].rsplit("_", 1)[0]
    agg[(g, Kk, Ll, w)].append(prim)
for k, v in sorted(agg.items()):
    print("group", k, "n", len(v), "sum", sum(v), "mean", sum(v) / len(v))
