"""(31)/(11): with OPT = formula (certified n<=4, solver-reported n=5), check  OPT <= K* = K-(P/2)Gamma*kappa  <=>  maxcut_G >= kappa
for every graph with no isolated vertices (the paper's hypothesis) and every 1<=kappa<=|F|; exact ints; parameters from rt build."""
import itertools, subprocess, sys
from driver import graphs, delta_for, RT
tot = bad = 0
for n in range(2, 7):
    for E in graphs(n):
        if not E or len({v for e in E for v in e}) < n: continue      # paper assumes no isolated vertices
        D = delta_for(n, E); Gamma = n * n // 4 + 1
        h = subprocess.run([RT, "build", str(n), "0", "1"] + list(map(str, D)), capture_output=True, text=True).stdout.split("\n")[0].split()
        par = {h[i]: int(h[i + 1]) for i in range(0, len(h), 2)}; K, P = par["K"], par["P"]
        pairs = list(itertools.combinations(range(n), 2))
        best = max(sum(D[i] for i, (a, b) in enumerate(pairs) if (x >> a & 1) != (x >> b & 1)) for x in range(1 << n))
        OPT = K - P // 2 * best
        mc = max(sum(1 for (a, b) in E if (x >> a & 1) != (x >> b & 1)) for x in range(1 << n))
        for kappa in range(1, len(E) + 1):
            Kstar = K - P // 2 * Gamma * kappa; tot += 1
            if (OPT <= Kstar) != (mc >= kappa) or not (0 < Kstar <= K): bad += 1; print("FAIL", n, E, kappa)
print(f"threshold31: {tot} (graph without isolated vertices, kappa) pairs for n=2..6, {bad} failures")
