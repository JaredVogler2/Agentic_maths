"""LP relaxation of the red-team time-indexed model (candidate grid) on the constructed instances: is it integral?
HiGHS LP (floating point, solver-reported); a gap of order P >> 1e-6*|obj| indicates a fractional LP optimum."""
import sys, highspy, numpy as np
from driver import graphs, delta_for
import highs_ti as T
for n in (3, 4):
    for E in graphs(n):
        D = delta_for(n, E); par, jobs = T.build(n, D); V = T.formula(n, D, par)
        orig = highspy.HighsVarType.kInteger
        T.highspy.HighsVarType.kInteger = highspy.HighsVarType.kContinuous   # relax integrality
        res = T.solve(par, jobs, par["K"]); T.highspy.HighsVarType.kInteger = orig
        print(f"n={n} edges={[[a+1,b+1] for a,b in E]} OPT(formula)={V} LP={res['obj']:.1f} gap={V-res['obj']:.1f} gap/P={(V-res['obj'])/par['P']:.4f} status={res['status']}")
