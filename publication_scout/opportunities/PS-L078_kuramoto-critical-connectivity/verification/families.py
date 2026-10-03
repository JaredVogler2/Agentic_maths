"""Explicit graph families used to exercise verify_graph.py (built from their published definitions)."""
import math
import numpy as np

def ring_twisted(n, k, q=1):
    """Circulant C_n(1..k) (Wiley-Strogatz-Girvan k-nearest-neighbour ring) with q-twisted state theta_j = 2 pi q j/n."""
    edges = [(i, (i+s) % n) for i in range(n) for s in range(1, k+1)]
    edges = [tuple(sorted(e)) for e in edges]; edges = sorted(set(edges))
    return n, edges, [2*math.pi*q*j/n for j in range(n)]

def canale_spinning(k, a=None, b=None, c=None, d=None):
    """k-spinning S_k(G_p) of Canale's weighted graph (S2 Sec. II-V): vertices (u,i), u in Z8, i in Z_k;
    (u,i)~(u,j) for i!=j; for a weighted edge uv of weight w: (u,i)~(v,j) iff j in i + {0..w-1} (mod k).
    Edge classes (read off S2's Hessian): a:(2i,2i+1), c:(2i+1,2i+2), b:(j,j+2), d:(2i,2i+5).
    Default p_k = (k, k, k, ceil(k/2)-1) (S2 Theorem 2). Phases theta_(u,i) = phi_u, phi_j = (pi/2)floor(j/2) + alpha (j mod 2),
    tan(alpha) = c/(a-d)."""
    a = k if a is None else a; b = k if b is None else b; c = k if c is None else c
    d = (math.ceil(k/2) - 1) if d is None else d
    wedges = {}
    for i in range(4):
        wedges[(2*i, (2*i+1) % 8)] = a; wedges[((2*i+1) % 8, (2*i+2) % 8)] = c; wedges[(2*i, (2*i+5) % 8)] = d
    for j in range(8):
        wedges[(j, (j+2) % 8)] = b
    V = lambda u, i: u*k + i
    E = set()
    for u in range(8):
        for i in range(k):
            for j in range(i+1, k):
                E.add((V(u, i), V(u, j)))
    for (u, v), w in wedges.items():
        for i in range(k):
            for l in range(w):
                x, y = V(u, i), V(v, (i+l) % k)
                E.add(tuple(sorted((x, y))))
    alpha = math.atan(c/(a-d))
    phi = [math.pi/2*(j//2) + alpha*(j % 2) for j in range(8)]
    theta = [phi[u] for u in range(8) for i in range(k)]
    return 8*k, sorted(E), theta
