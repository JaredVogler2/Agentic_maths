"""Read gscan output on stdin; print counts (asserted > 0), number of violations (GAP>0), extreme gaps, and number
of instances where ADAPT != OPT (when ADAPT computed). Violating lines go to argv[1] if given."""
import sys
from fractions import Fraction as F
n = nv = nad = 0; best = worst = None; Ns = set(); viol_out = open(sys.argv[1], 'w') if len(sys.argv) > 1 else None
adapt_on = None
for ln in sys.stdin:
    t = ln.split()
    if not t: continue
    M, N = int(t[0]), int(t[1]); Ns.add(N); ks = t[2:2+N]
    o, g, a, gap = (int(x) for x in t[2+N:6+N]); n += 1
    if a != 0:
        adapt_on = True
        if a != o: nad += 1
    if gap > 0:
        nv += 1; fg = F(gap, M**N)
        if viol_out: viol_out.write(ln)
        if best is None or fg > best[0]: best = (fg, M, ks)
        if worst is None or fg < worst[0]: worst = (fg, M, ks)
    elif gap < 0:
        raise SystemExit("impossible: GPTA* < OPT")
assert n > 0
print(f"instances checked: {n} (N in {sorted(Ns)}); violations (GPTA* - OPT > 0): {nv}")
if nv:
    print(f"  largest gap  {best[0]} = {float(best[0]):.6e} at p = {best[2]} / {best[1]}")
    print(f"  smallest gap {worst[0]} = {float(worst[0]):.6e} at p = {worst[2]} / {worst[1]}")
if adapt_on: print(f"  instances with ADAPT != OPT: {nad}")
