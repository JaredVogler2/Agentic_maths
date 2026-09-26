#!/usr/bin/env python3
"""P06 / R8: summarise adaptive-grid JSONL files as markdown tables (one row per series, one column per q).

Usage: python3 summarize.py OUT.jsonl [OUT2.jsonl ...]
Cell text: U = UNSAT, S = SAT, T = TIMEOUT, E = ERROR; '(i)' = implied by monotonicity (not run);
time in seconds; for SAT runs: validation (n = 6) and held-out results, e.g. 'val 6: fail(undef 812)'.
"""
import json
import sys
from collections import OrderedDict


def cell(r):
    st = r["status"]
    if r.get("implied"):
        return {"SAT": "S(i)", "UNSAT": "U(i)"}.get(st, st)
    t = r.get("time")
    tt = "" if t is None else " %.0fs" % t
    if st == "UNSAT":
        return "U" + tt
    if st.startswith("SAT"):
        s = "S" + tt
        if st != "SAT":
            s += "*"
        v = r.get("validation") or []
        h = r.get("heldout") or []
        parts = []
        for x in v + h:
            if x.get("ok"):
                parts.append("%d ok" % x["n"])
            else:
                why = []
                for kk in ("undefined", "badval", "invalid", "collisions"):
                    if x.get(kk):
                        why.append("%s %d" % (kk[:5], x[kk]))
                parts.append("%d FAIL(%s)" % (x["n"], ",".join(why)))
                break
        if parts:
            s += "; " + ", ".join(parts)
        return s
    if st.startswith("TIMEOUT"):
        return "T" + (" %.0fs" % r["wall_s"] if r.get("wall_s") else "")
    return st


def main():
    rows = OrderedDict()
    for fn in sys.argv[1:]:
        for line in open(fn):
            if not line.strip():
                continue
            r = json.loads(line)
            sid, q = r["id"].rsplit("_q", 1)
            rows.setdefault(sid, {})[int(q)] = r
    qs = sorted({q for d in rows.values() for q in d})
    print("| series | " + " | ".join("q=%d" % q for q in qs) + " |")
    print("|---|" + "---|" * len(qs))
    for sid, d in rows.items():
        print("| %s | " % sid + " | ".join(cell(d[q]) if q in d else "" for q in qs) + " |")


if __name__ == "__main__":
    main()
