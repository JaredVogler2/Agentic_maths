#!/usr/bin/env python3
"""Coarse (cell-level) design search, general version.  Odd N=2K+1, n=2K, K=k*t, t odd.
Left point x=K+1-a, right point x=K+b, a,b in [1,K]; cell i=[(i-1)t+1, it].  Lanes L(s)={st+1+2x}.
Families (side 'R' = middles on right; mirrored versions 'L' swap the roles of a and b):
  Tp(h,g): middles cell h, dense other-side cell g+h, sparse same-side block start g+3h-3 (cells +1..+3), lane g+2h-2.
           valid: 4g+6h-6>=2k, 4g+10h-10>=2k, g+3h<=k.
  Tm(h,g): middles cell h, dense same-side cell g-h+1, sparse other-side block start g-3h, lane g-2h.
           valid: 4g-10h>=2k, g-3h>=0, g-h+1<=k.
  HP(Lb,Rb): pairs the offset-0/2 holes of a sparse left block and a sparse right block; lanes Lb+Rb,+2,+4;
           valid: 2Lb+Rb>=k, Lb+2Rb>=k.
  P(i,j): lane i+j-2, valid 2i+j>=k+3, i+2j>=k+3.
Usage: coarse2.py k [timelimit] [hmax]"""
import sys, json
from ortools.sat.python import cp_model

def solve(k, tl=60, hmax=None, extra=None):
    hmax = hmax or k // 3
    md = cp_model.CpModel()
    cells = {('L', c): [] for c in range(1, k + 1)}; cells.update({('R', c): [] for c in range(1, k + 1)})
    blocks = {}  # (side, start) -> literals of families putting sparse part there
    lanes = {}
    rec = {}
    other = {'L': 'R', 'R': 'L'}
    def cell(sd, c, v):
        if (sd, c) not in cells: return False
        cells[sd, c].append(v); return True
    for sd in 'LR':
        for h in range(1, hmax + 1):
            for g in range(0, 2 * k):
                if 4*g + 6*h - 6 >= 2*k and 4*g + 10*h - 10 >= 2*k and g + 3*h <= k and g + h >= 1:
                    v = md.NewBoolVar(""); rec[v] = ('Tp', sd, h, g)
                    cell(sd, h, v); cell(other[sd], g + h, v)
                    blocks.setdefault((sd, g + 3*h - 3), []).append(v)
                    lanes.setdefault(g + 2*h - 2, []).append(v)
                if 4*g - 10*h >= 2*k and g - 3*h >= 0 and g - h + 1 <= k:
                    v = md.NewBoolVar(""); rec[v] = ('Tm', sd, h, g)
                    cell(sd, h, v); cell(sd, g - h + 1, v)
                    blocks.setdefault((other[sd], g - 3*h), []).append(v)
                    lanes.setdefault(g - 2*h, []).append(v)
    # block usage var
    bused = {}
    for key, l in blocks.items():
        sd, st = key
        if st < 0 or st + 3 > k:
            for v in l: md.Add(v == 0)
            continue
        u = md.NewBoolVar(""); md.Add(sum(l) == u); bused[key] = u
    hp = {}
    for (sd, lb) in [kk for kk in bused if kk[0] == 'L']:
        for (sd2, rb) in [kk for kk in bused if kk[0] == 'R']:
            if 2*lb + rb >= k and lb + 2*rb >= k:
                v = md.NewBoolVar(""); rec[v] = ('HP', lb, rb); hp[v] = (lb, rb)
                for s in (lb + rb, lb + rb + 2, lb + rb + 4): lanes.setdefault(s, []).append(v)
    for key, u in bused.items():
        sd, st = key
        md.Add(sum(v for v, (lb, rb) in hp.items() if (lb if sd == 'L' else rb) == st) == u)
        for c in range(st + 1, st + 4): cells[sd, c].append(u)
    for i in range(1, k + 1):
        for j in range(1, k + 1):
            if 2*i + j >= k + 3 and i + 2*j >= k + 3:
                v = md.NewBoolVar(""); rec[v] = ('P', i, j)
                cells['L', i].append(v); cells['R', j].append(v); lanes.setdefault(i + j - 2, []).append(v)
    for key, l in cells.items(): md.AddExactlyOne(l)
    for s, l in lanes.items(): md.AddAtMostOne(l)
    so = cp_model.CpSolver(); so.parameters.max_time_in_seconds = tl; so.parameters.num_workers = 2
    st = so.Solve(md)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE): return so.StatusName(st), None
    return "OK", sorted([rec[v] for v in rec if so.Value(v)], key=str)

if __name__ == "__main__":
    k = int(sys.argv[1]); tl = float(sys.argv[2]) if len(sys.argv) > 2 else 60
    st, sol = solve(k, tl); print(st); print(json.dumps(sol))
