"""Factor D_o(a,b) = E[GPTA, order o](a,b) - E[cert tree](a,b) for all 35 value-orders (4 units at a, 3 at b)."""
import sympy as sp
exec(open('symbolic_gap.py').read().split('# compare with grid')[0])
for o in orders:
    print(name(o), sp.factor(G[o] - Etree))
