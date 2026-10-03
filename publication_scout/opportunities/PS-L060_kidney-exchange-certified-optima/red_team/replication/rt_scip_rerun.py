#!/usr/bin/env python3
"""Re-solve the F02 instances not certified by the exact LP bound with SCIP, relative gap 0."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rt_kep as K_
INST = sys.argv[1] if len(sys.argv) > 1 else "/tmp/kep/inst"
rows = [json.loads(l) for l in open("rt_f02_results.jsonl")]
todo = [r for r in rows if not r["certified_by_rt_bound"]]
if not todo: sys.exit("FAIL: nothing to do")
agree = 0
for r in todo:
    p = os.path.join(INST, r["instance"])
    res = K_.scip_opt(p, r["K"], r["L"], r["weighted"], tlim=900)
    pairs, ndds, arcs = K_.load(p)
    v = K_.check(res["sol"], pairs, ndds, arcs, r["K"], r["L"], r["weighted"])
    ok = res["optimal"] and v == r["their_primals"][0] and abs(res["bound"] - v) < 1e-6
    agree += ok
    print(r["instance"], "theirs", r["their_primals"], "scip_checked", v, "scip_bound", res["bound"], "optimal", res["optimal"], "AGREE" if ok else "DISAGREE", flush=True)
print("SCIP (gap 0) agreement on %d/%d LP-uncertified instances" % (agree, len(todo)))
