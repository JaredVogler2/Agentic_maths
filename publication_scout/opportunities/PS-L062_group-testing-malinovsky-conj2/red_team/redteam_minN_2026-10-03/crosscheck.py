"""Cross-check gscan (C, int128) against the discovery agent's exact Python (work/nested_dp.py: V, gpta_best,
pairwise_adaptive) and against verification/opt_multiset.py, on random rational instances, plus negative controls.
Asserts and prints counts (brief s.11)."""
import sys, random, subprocess
sys.dont_write_bytecode = True
from fractions import Fraction as F
sys.path.insert(0, '../../work'); sys.path.insert(0, '../../verification')
import nested_dp, opt_multiset

def run_c(lines):
    out = subprocess.run(['./gscan', '1'], input='\n'.join(lines) + '\n', capture_output=True, text=True, check=True).stdout
    res = []
    for ln in out.split('\n'):
        if not ln.strip(): continue
        t = ln.split(); M, N = int(t[0]), int(t[1]); ks = list(map(int, t[2:2+N]))
        o, g, a, gap = (F(int(x), M**N) for x in t[2+N:6+N])
        res.append((M, ks, o, g, a, gap))
    return res

random.seed(20261003)
inst = []
for N in (2, 3, 4, 5, 6):
    for _ in range({2: 30, 3: 30, 4: 30, 5: 15, 6: 6}[N]):
        M = random.choice([400, 1000, 100000])
        lo, hi = int(M * 0.29289321) + 1, int(M * 0.38196601)
        inst.append((M, [random.randint(lo, hi) for _ in range(N)]))
# include the N=7 counterexample and an N=7 random point
inst.append((40, [12]*4 + [15]*3)); inst.append((1000, [300, 310, 320, 330, 340, 350, 375]))
res = run_c([f"{M} {len(ks)} " + ' '.join(map(str, ks)) for M, ks in inst])
assert len(res) == len(inst)
nchk = 0; nviol = 0
for (M, ks, o, g, a, gap) in res:
    p = [F(k, M) for k in ks]; q = [1 - x for x in p]
    V, full = nested_dp.make_solver(q, one=F(1))
    oa = V(full, 0); oc = opt_multiset.opt(p)
    ga, _ = nested_dp.gpta_best(q, one=F(1)); aa = nested_dp.pairwise_adaptive(q, one=F(1))
    assert o == oa == oc, (ks, o, oa, oc)
    assert g == ga, (ks, g, ga)
    assert a == aa, (ks, a, aa)
    assert gap == g - o
    nchk += 1; nviol += gap > 0
    if len(ks) <= 6: assert gap == 0, ks
    if len(ks) == 7: assert gap > 0, ks
print(f"cross-check: {nchk} instances (N=2..7), C int128 == Python A (bitmask DP) == Python C (multiset DP) for OPT, "
      f"== Python A for GPTA* and ADAPT; violations among them: {nviol} (asserted: 0 for the {nchk-2} instances with N<=6, >0 for both N=7)")

# negative / positive controls
ctrl = [
  ("homogeneous p=3/10 N=6 (Yao-Hwang: pairwise optimal, gap must be 0)", 10, [3]*6, lambda o,g,a: g == o),
  ("homogeneous p=19/50 N=7 (gap must be 0)", 50, [19]*7, lambda o,g,a: g == o),
  ("homogeneous p=1/4 N=6 (outside range: pairwise must be strictly beaten)", 4, [1]*6, lambda o,g,a: g > o),
  ("p=1/10 N=6 out of range (OPT must beat GPTA*)", 10, [1]*6, lambda o,g,a: g > o),
  ("Malinovsky 2020 Ex.1 q=(.62,.62,.65,.68): OPT = GPTA* = 2403067/625000", 100, [38, 38, 35, 32],
       lambda o,g,a: o == g == F(2403067, 625000)),
  ("N=7 counterexample (3/10 x4, 3/8 x3): gap must be 567/320000", 40, [12]*4 + [15]*3,
       lambda o,g,a: g - o == F(567, 320000) and o == F(33126821, 5120000)),
]
res = run_c([f"{M} {len(ks)} " + ' '.join(map(str, ks)) for _, M, ks, _ in ctrl])
for (name, M, ks, test), (_, _, o, g, a, gap) in zip(ctrl, res):
    ok = test(o, g, a); print(f"control {'PASS' if ok else 'FAIL'}: {name}: OPT={float(o):.10f} GPTA*={float(g):.10f} gap={gap}")
    assert ok
print(f"controls: {len(ctrl)}/{len(ctrl)} passed")
