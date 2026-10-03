#!/usr/bin/env python3
"""Compare this folder's exact optima (work/A1_cf_pief_highs/runs) with the averages published in the S1 web app
(work/A0_benchmark_data/lp_cells: 'Value of LP relaxation' and 'LP Gap' of PIEF-CYCLE+PIEF-CHAIN, per 10-instance group).
Published average optimum = lpval - lpgap; the app rounds to 4 significant digits, so the check is an interval check:
our exact mean optimum must lie in [lpval_lo - gap_hi, lpval_hi - gap_lo]. Also reports our own LP mean."""
import json, glob, os, re, sys
from fractions import Fraction as F
B = os.path.dirname(os.path.abspath(__file__)) + "/.."
sys.path.insert(0, B + "/work/A0_benchmark_data")
from parse_shiny import parse
groups = [("50", "0.05", "3", "cycle_len", "1", 3, "w"), ("100", "0.10", "4", "cycle_lenp1", "1", 5, "w"),
          ("200", "0.20", "5", "2xcycle_len", "1", 10, "w"), ("100", "0.05", "6", "cycle_len", "0", 6, "u"),
          ("200", "0.10", "3", "2xcycle_len", "0", 6, "u")]
def cell(tag, rep):
    p = f"{B}/work/A0_benchmark_data/lp_cells/{tag}_{rep}.json"
    for r in parse(json.load(open(p))):
        if r[0] == "distPlot" and r[1] == "PIEF-CYCLE" and r[2] == "PIEF-CHAIN": return r[3].strip()
def interval(s):
    s = s.strip(); d = len(s.split(".")[1]) if "." in s else 0
    h = F(1, 2 * 10 ** d); v = F(s); return v - h, v + h
n = 0; ok_all = True
for (R, N, K, ch, w, L, wu) in groups:
    tag = f"{R}_{N.rstrip('0') if N!='0.05' else N}_{K}_{ch}_{w}"
    fs = sorted(glob.glob(f"{B}/work/A1_cf_pief_highs/runs/{R}_{N}_*_K{K}_L{L}_{wu}_pief.json"))
    rs = [json.load(open(f)) for f in fs]
    assert len(rs) == 10 and all(r["mip_status"] == "Optimal" for r in rs), (tag, len(rs))
    opt = F(sum(r["primal_value"] for r in rs), 10); lp = sum(r["lp_value"] for r in rs) / 10
    lv, lg = cell(tag, "lpval"), cell(tag, "lpgap")
    lvi = interval(lv)
    line = f"{tag}: our mean opt {float(opt):.4f}, our mean LP {lp:.4f}; app LP {lv} (our LP in rounding interval: {lvi[0] <= F(lp) <= lvi[1]})"
    if lg is not None:
        lgi = interval(lg); lo, hi = lvi[0] - lgi[1], lvi[1] - lgi[0]
        ok = lo <= opt <= hi; ok_all &= ok
        line += f"; app gap {lg} -> published mean opt in [{float(lo):.4f}, {float(hi):.4f}] : {'MATCH' if ok else 'MISMATCH'}"
        # with our LP mean substituted (assumes identical LP model): opt = LP - gap
        line += f"; our LP - app gap = {lp - float(F(lg)):.4f}"
    else:
        line += "; app gap not returned for this cell (opt check skipped)"
    n += 1; print(line)
print(f"groups compared: {n}; all opt-interval checks matched: {ok_all}")
sys.exit(0 if n and ok_all else 1)
