"""Exact finite adaptive and fixed-order optimization on small monotone DNFs.

Paths are bit masks. Each is a conjunction of passing tests. No edge is
queried twice and a fixed order cannot skip irrelevant tests before stopping.
Probabilities are integer multiples of 1/4. Costs are positive integers.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations


def subsets(mask):
    x = mask
    while True:
        yield x
        if not x:
            break
        x = (x-1) & mask


def indices(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length()-1
        mask -= low


def truth(paths, full):
    return [any(x & p == p for p in paths) for x in range(full+1)]


def probabilities(probs):
    win, lose = [1], [1]
    for p in probs:
        win += [x*p for x in win]
        lose += [x*(4-p) for x in lose]
    full = len(win)-1
    return win, lose, [win[x]*lose[full^x] for x in range(full+1)]


def optima(paths, probs, costs):
    n = len(probs)
    size, den = 1<<n, 4**n
    full = size-1
    fun = truth(paths,full)
    win, lose, _ = probabilities(probs)
    @lru_cache(maxsize=None)
    def adaptive(seen, good):
        rem = full ^ seen
        if fun[good] == fun[good | rem]:
            return 0
        scale = 4**rem.bit_count()
        return min(costs[i]*scale + probs[i]*adaptive(seen|1<<i,good|1<<i)
                   + (4-probs[i])*adaptive(seen|1<<i,good) for i in indices(rem))
    # At a subset, accumulate the unconditional probability that observing
    # exactly this subset still leaves the outcome undetermined.
    unresolved = [0]*size
    best = [0]*size
    for seen in range(full-1,-1,-1):
        rem = full ^ seen
        live = sum(win[g]*lose[seen^g] for g in subsets(seen) if fun[g] != fun[g|rem])
        unresolved[seen] = live*(4**rem.bit_count())
        best[seen] = min(costs[i]*unresolved[seen]+best[seen|1<<i] for i in indices(rem))
    a, b = F(adaptive(0,0),den), F(best[0],den)
    adaptive.cache_clear()
    assert 1 <= a <= b <= sum(costs)
    return a,b


def per_order(order, paths, costs, state):
    full = (1<<len(order))-1
    seen = good = amount = 0
    for i in order:
        seen |= 1<<i
        good |= state & (1<<i)
        amount += costs[i]
        if any(p & good == p for p in paths) or all(p & (seen^good) for p in paths):
            return amount
    raise AssertionError((full, paths, state))


def order_cost(order, paths, probs, costs):
    _, _, weight = probabilities(probs)
    return F(sum(w*per_order(order,paths,costs,x) for x,w in enumerate(weight)),4**len(order))


def brute(paths, probs, costs):
    return min(order_cost(seq,paths,probs,costs) for seq in permutations(range(len(probs))))


@lru_cache(maxsize=None)
def shapes(n):
    """All non-plane rooted unary/binary tree shapes with n edges."""
    if n == 0:
        return ((),)
    out = [(x,) for x in shapes(n-1)]
    for a in range(n-1):
        b = n-2-a
        if a>b:
            continue
        out.extend((x,y) for x in shapes(a) for y in shapes(b) if a<b or x<=y)
    return tuple(out)


def encode(shape):
    # Nodes other than the root carry the index of their incoming edge.
    parent, depth, masks, leaves = [],[],[],[]
    def explore(node, k, d, mask):
        if not node:
            leaves.append(mask)
        for child in node:
            i = len(parent)
            parent.append(k)
            depth.append(d+1)
            masks.append(mask|1<<i)
            explore(child,i,d+1,mask|1<<i)
    explore(shape,-1,0,0)
    return parent,depth,masks,leaves
