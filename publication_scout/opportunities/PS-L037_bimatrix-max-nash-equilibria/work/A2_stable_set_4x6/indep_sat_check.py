"""Second, independent implementation of the 4x6 claim's computational step: for every polytope with >=32 facets in
the facet file, decide with a SAT solver (python-sat, CaDiCaL, sequential-counter cardinality encodings) whether two
disjoint stable sets of size K exist in the graph of the dual simple polytope. Graph built directly: two simplicial
facets are adjacent iff they share exactly 3 vertices. Shares no code with stableset.py. Expectation for the claim:
UNSAT for K=16 for every polytope. Positive control: SAT for K=15 on the polytopes whose bound is 30."""
import sys, re
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
def facets_of(s):
    nums = [int(x) for x in re.findall(r'\d+', re.sub(r'np\.int32', '', s))]
    return [tuple(nums[i:i + 4]) for i in range(0, len(nums), 4)]
def two_stable(facets, K):
    V = len(facets); pool = IDPool()
    a = [pool.id(('a', v)) for v in range(V)]; b = [pool.id(('b', v)) for v in range(V)]
    cl = []
    for v in range(V): cl.append([-a[v], -b[v]])
    for u in range(V):
        for v in range(u + 1, V):
            if len(set(facets[u]) & set(facets[v])) == 3:
                cl.append([-a[u], -a[v]]); cl.append([-b[u], -b[v]])
    for lits in (a, b):
        enc = CardEnc.atleast(lits=lits, bound=K, vpool=pool, encoding=EncType.seqcounter); cl += enc.clauses
    with Cadical153(bootstrap_with=cl) as s:
        return s.solve()
if __name__ == '__main__':
    K = int(sys.argv[2]); n = 0; sat = []; nv = {}
    for line in open(sys.argv[1]):
        if not line.strip(): continue
        tag, nf, ok, rest = line.split(' ', 3)
        if len(sys.argv) > 3 and tag not in sys.argv[3].split(','): continue
        F = facets_of(rest); assert len(F) == int(nf) and all(len(set(f)) == 4 for f in F)
        n += 1; nv[len(F)] = nv.get(len(F), 0) + 1
        if two_stable(F, K): sat.append(tag)
    print(f"K={K}: polytopes checked: {n} by vertex count {dict(sorted(nv.items()))}; SAT (two disjoint stable sets of size {K} exist) for {len(sat)}: {sat[:20]}")
