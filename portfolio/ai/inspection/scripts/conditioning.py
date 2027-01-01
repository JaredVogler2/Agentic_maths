"""Conditioned cluster law, effective resistances and compulsory failures."""
from fractions import Fraction as F
from collections import Counter
from math import prod
from .small import shapes,encode,optima,order_cost,brute,indices,probabilities


def inspect_tree(shape, probs, totals):
    parent,depth,masks,paths = encode(shape)
    n = len(parent)
    full = (1<<n)-1
    costs = [1]*n
    a,f = optima(paths,probs,costs)
    totals["tree_models"] += 1
    if n <= 5:
        assert brute(paths,probs,costs) == f
        totals["all_order_comparisons"] += 1
    breadth = sorted(range(n),key=depth.__getitem__)
    assert f <= order_cost(breadth,paths,probs,costs)
    children = {i:tuple(j for j,w in enumerate(parent) if w==i) for i in range(-1,n)}
    p = [F(z,4) for z in probs]
    _,_,weights = probabilities(probs)
    reach = [sum(1<<i for i,z in enumerate(masks) if z & x == z) for x in range(1<<n)]
    totals["tree_assignments"] += len(weights)
    for t in range(1,max(depth)+1):
        shallow = [z for z in paths if z.bit_count()<t]
        inner = 0
        for path in paths:
            if path.bit_count() >= t:
                inner |= path
        deep = sum(1<<i for i in indices(inner) if depth[i]<=t)
        last = sum(1<<i for i in indices(deep) if depth[i]==t)
        nodes = list(indices(deep))
        sons = {i:tuple(j for j in children[i] if 1<<j & deep) for i in [-1]+nodes}
        # q gives no shallow success below a given already reached node.
        q = {}
        for i in reversed([-1]+list(range(n))):
            if i>=0 and depth[i]>=t:
                q[i] = F(1)
            elif not children[i]:
                q[i] = F(0)
            else:
                q[i] = prod(1-p[j]+p[j]*q[j] for j in children[i])
        pe = {i:p[i]*q[i]/(1-p[i]+p[i]*q[i]) for i in nodes}
        assert all(0 < pe[i] <= p[i] for i in nodes)
        totals["changed_edges"] += sum(pe[i]<p[i] for i in nodes)
        # Direct conditioning by counting all weighted assignments.
        counts = Counter()
        for x,w in enumerate(weights):
            if not any(path & x == path for path in shallow):
                counts[reach[x] & deep] += w
        mass = sum(counts.values())
        assert mass == q[-1] * 4**n
        unavoidable = 0
        for mask,w in counts.items():
            pr = prod(pe[i] if mask & (1<<i) else 1-pe[i] for i in nodes
                      if parent[i] == -1 or mask&(1<<parent[i]))
            assert pr * mass == w
            totals["cluster_probabilities"] += 1
            if not (last & mask):
                parents = [-1]+list(indices(mask))
                boundary = [j for i in parents for j in sons[i] if not mask&(1<<j)]
                assert len(boundary) == 1+sum(len(sons[i])-1 for i in parents)
                # Every boundary edge owns a disjoint continuation to a leaf.
                extensions = []
                for j in boundary:
                    z = next(z for z in paths if z & (1<<j))
                    witness = z & (full ^ (masks[j] ^ (1<<j)))
                    assert all(not (y & witness) for y in extensions)
                    extensions.append(witness)
                unavoidable += len(boundary)*w
        assert F(unavoidable,4**n) <= a
        s = F(sum(w for z,w in counts.items() if z & last),mass)
        R = {}
        for i in reversed([-1]+nodes):
            R[i] = 1/sum(pe[j]/(1-pe[j]+R[j]) for j in sons[i]) if sons[i] else F(0)
        assert s <= 2/(1+R[-1])
        levels = [sum(1<<i for i in nodes if depth[i]==k) for k in range(1,t+1)]
        means = [F(sum((level & mask).bit_count()*w for mask,w in counts.items()),mass)
                 for level in levels]
        assert R[-1] >= sum(1/u for u in means)/2
        assert s <= 4*sum(means)/t**2
        totals["cuts"] += 1
    return f/a


def audit():
    totals = Counter()
    for n in range(1,9):
        for shape in shapes(n):
            totals["shapes"] += 1
            for probs in ([2]*n,[1+i%2 for i in range(n)]):
                ratio = inspect_tree(shape,probs,totals)
                totals["max_small_ratio"] = max(totals["max_small_ratio"],ratio)
    totals["max_small_ratio"] = str(totals["max_small_ratio"])
    return dict(totals)
