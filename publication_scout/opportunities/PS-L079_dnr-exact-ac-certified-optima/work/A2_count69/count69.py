"""Matrix-tree count of spanning trees for the 69-bus reconfiguration graph: MATPOWER case69 (68 branches, radial)
plus 5 tie lines whose END POINTS are UNVERIFIED_FROM_MEMORY: (11,43),(13,21),(15,46),(50,59),(27,65).
The count does not depend on impedances. Also counts 5-subsets C(73,5) for scale."""
import sys, math
sys.path.insert(0, 'common'); sys.path.insert(0, 'A1_enum33'); sys.path.insert(0, '../common')
from mpcase import load
from enumerate_trees import matrix_tree_count
d = load('data/case69.m'); E = [(b[0], b[1]) for b in d['branches']]
ties = [(11, 43), (13, 21), (15, 46), (50, 59), (27, 65)]
E2 = E + [(a - 1, b - 1) for a, b in ties]
print('buses', d['n'], 'branches', len(E2), 'C(73,5) =', math.comb(len(E2), 5), 'spanning trees (matrix-tree) =', matrix_tree_count(d['n'], E2))
