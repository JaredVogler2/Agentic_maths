"""Shared definitions for the van den Berg-Ermakov (vdBE 1996) site-percolation lower-bound machinery.

Lattice L (vdBE Sect. 2.2): vertex set Z^2 x {0,1}; edges: Euclidean distance 1 (in-layer square edges and the
vertical edge (v,0)-(v,1)) plus diagonals (x,y,1)-(x+1,y,0) and (x,y,1)-(x,y+1,0).
Projection to S = Z^2: eps(v) = (s0, s1) = states of (v,0), (v,1); i.i.d. with
P(00)=q^2, P(10)=P(01)=pq, P(11)=p^2, q = 1-p.  Notation: '10' = only lower copy open ("lo"),
'01' = only upper copy open ("up").
Two S-neighbours u (min = smaller coordinate sum) and w (max) are eps-adjacent iff
   (s0(u) and s0(w)) or (s1(u) and s1(w)) or (s1(u) and s0(w)).
"""
from fractions import Fraction
from itertools import product

STATES = ['00', '10', '01', '11']


def s0(a):
    return a[0] == '1'


def s1(a):
    return a[1] == '1'


def eta(u_min, w_max):
    """eps-adjacency indicator for an S-edge whose min endpoint has state u_min, max endpoint w_max."""
    return int((s0(u_min) and s0(w_max)) or (s1(u_min) and s1(w_max)) or (s1(u_min) and s0(w_max)))


def prior(p):
    q = 1 - p
    return {'00': q * q, '10': p * q, '01': p * q, '11': p * p}


def upsets(k):
    """All increasing subsets of {0,1}^k (as frozensets of tuples), excluding empty and full."""
    pts = list(product((0, 1), repeat=k))
    res = []
    for mask in range(1, 2 ** len(pts) - 1):
        A = {pts[i] for i in range(len(pts)) if mask >> i & 1}
        ok = True
        for x in A:
            for j in range(k):
                if x[j] == 0:
                    y = x[:j] + (1,) + x[j + 1:]
                    if y not in A:
                        ok = False
                        break
            if not ok:
                break
        if ok:
            res.append(frozenset(A))
    return res


def prod_prob(A, probs):
    """P(A) under the product measure with success probabilities probs."""
    tot = 0
    for x in A:
        t = 1
        for xi, pi in zip(x, probs):
            t *= pi if xi else (1 - pi)
        tot += t
    return tot


def dominates(mu, k, r, ups=None):
    """Does the distribution mu (dict tuple->prob) stochastically dominate the product measure pi_r on {0,1}^k?
    Returns (bool, min slack, worst upset, number of upsets checked)."""
    ups = ups if ups is not None else upsets(k)
    worst = None
    n = 0
    for A in ups:
        n += 1
        s = sum(mu.get(x, 0) for x in A) - prod_prob(A, [r] * k)
        if worst is None or s < worst[0]:
            worst = (s, A)
    return worst[0] >= 0, worst[0], worst[1], n
