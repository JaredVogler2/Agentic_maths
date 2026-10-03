#!/usr/bin/env python3
"""Coarse (cell-level) design search.  Odd N = 2K+1, n = 2K, K = k*t, t odd.
Left point x = K+1-a (a in [1,K]), right point x = K+b (b in [1,K]).  Cell i = [(i-1)t+1, i t].
Gadgets (all lanes L(s) = {s t + 1 + 2x : 0<=x<t}; distinct s => disjoint):
  TG(h, g, g2): right-middle triples T+(h,g), left-middle mirror T+(h,g2), hole pairs between the two 3-cell blocks.
  P(i,j): parallel pair block left cell i <-> right cell j, lane i+j-2, valid iff 2i+j>=k+3, i+2j>=k+3.
Usage: coarse.py k P [timelimit]"""
import sys, json
from ortools.sat.python import cp_model

def solve(k, P, tl=60):
    md = cp_model.CpModel()
    Lc = {}; Rc = {}  # cell -> list of usage literals
    lanes = {}
    def use(d, c, lit): d.setdefault(c, []).append(lit)
    def lane(s, lit): lanes.setdefault(s, []).append(lit)
    gad = {}
    for h in range(1, P + 1):
        opts = []
        for g in range(0, k + 1):
            if not (4*g + 6*h - 6 >= 2*k and g + 3*h <= k and 4*g + 10*h - 10 >= 2*k): continue
            for g2 in range(0, k + 1):
                if not (4*g2 + 6*h - 6 >= 2*k and g2 + 3*h <= k and 4*g2 + 10*h - 10 >= 2*k): continue
                Lb, Rb = g2 + 3*h - 3, g + 3*h - 3
                if not (2*Lb + Rb >= k and Lb + 2*Rb >= k): continue
                v = md.NewBoolVar(f"tg{h}_{g}_{g2}"); opts.append(v); gad[v] = (h, g, g2)
                use(Rc, h, v); use(Lc, h, v)
                use(Lc, g + h, v); use(Rc, g2 + h, v)
                for c in range(Lb + 1, Lb + 4): use(Lc, c, v)
                for c in range(Rb + 1, Rb + 4): use(Rc, c, v)
                for s in (g + 2*h - 2, g2 + 2*h - 2, Lb + Rb, Lb + Rb + 2, Lb + Rb + 4): lane(s, v)
        md.AddExactlyOne(opts)
    pb = {}
    for i in range(1, k + 1):
        for j in range(1, k + 1):
            if 2*i + j >= k + 3 and i + 2*j >= k + 3:
                v = md.NewBoolVar(""); pb[v] = (i, j)
                use(Lc, i, v); use(Rc, j, v); lane(i + j - 2, v)
    for c in range(1, k + 1):
        md.AddExactlyOne(Lc.get(c, [])); md.AddExactlyOne(Rc.get(c, []))
    for s, l in lanes.items(): md.AddAtMostOne(l)
    so = cp_model.CpSolver(); so.parameters.max_time_in_seconds = tl; so.parameters.num_workers = 2
    st = so.Solve(md)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE): return so.StatusName(st), None
    return "OK", {"k": k, "P": P, "tg": [gad[v] for v in gad if so.Value(v)], "pb": sorted(pb[v] for v in pb if so.Value(v))}

if __name__ == "__main__":
    k, P = int(sys.argv[1]), int(sys.argv[2]); tl = float(sys.argv[3]) if len(sys.argv) > 3 else 60
    st, sol = solve(k, P, tl); print(st); print(json.dumps(sol))
