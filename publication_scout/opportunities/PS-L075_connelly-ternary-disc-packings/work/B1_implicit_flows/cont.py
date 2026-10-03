from b6flow import *
r=0.35; b=solve(r,3000); v=b[1]
for r in np.arange(0.35,0.4,0.001):
    s=least_squares(eqs, v, args=(r,), xtol=1e-15, ftol=1e-15); v=s.x
    print(round(r,4), density(v,r), max(abs(np.array(eqs(v,r)))), min_gap(v,r))
