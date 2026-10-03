"""Fullerene from a face spiral (pentagon positions, 1-based) by the spiral windup on the dual triangulation.
Written from scratch for A4. Returns the cubic rotation system or None if the spiral does not close.
Boundary of the partial disk is kept as a list cyc = [c0, ..., c_end] (c_end adjacent to c0). A new face k is glued
across the boundary edge (c_end, c0) (triangle (c_end, c0, k)); saturated boundary faces at either end are then
closed off (triangles (c0, c1, k) or (c_{end-1}, c_end, k)). All triangles get the same orientation."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def windup(F, pent):
    deg = [6] * (F + 1)
    for p in pent: deg[p] = 5
    nb = [set() for _ in range(F + 1)]
    tris = []
    def link(a, b):
        if b in nb[a]: return True
        nb[a].add(b); nb[b].add(a)
        return len(nb[a]) <= deg[a] and len(nb[b]) <= deg[b]
    if F < 3: return None
    link(1, 2)
    cyc = [1, 2]
    for k in range(3, F + 1):
        if not link(k, cyc[-1]) or not link(k, cyc[0]): return None
        tris.append((cyc[-1], cyc[0], k))
        while True:
            changed = False
            if len(cyc) > 2 and len(nb[cyc[0]]) == deg[cyc[0]]:
                c0 = cyc.pop(0)
                if not link(k, cyc[0]): return None
                tris.append((c0, cyc[0], k)); changed = True
            if len(cyc) > 2 and len(nb[cyc[-1]]) == deg[cyc[-1]]:
                ce = cyc.pop()
                if not link(k, cyc[-1]): return None
                tris.append((cyc[-1], ce, k)); changed = True
            if not changed: break
        cyc.append(k)
    # close: remaining boundary must form the last triangles around the final face(s)
    # after the last face, every face must be saturated and the boundary must be a triangle (cyc of length 3)
    if len(cyc) != 3: return None
    a, b, c = cyc
    tris.append((a, b, c)) if True else None
    for f in range(1, F + 1):
        if len(nb[f]) != deg[f]: return None
    if len(tris) != 2 * F - 4: return None
    # cubic dual
    tid = {}
    for i, t in enumerate(tris):
        for s in range(3):
            de = (t[s], t[(s + 1) % 3])
            if de in tid: return None
            tid[de] = i
    adj = []
    for t in tris:
        row = []
        for s in range(3):
            o = tid.get((t[(s + 1) % 3], t[s]))
            if o is None: return None
            row.append(o)
        adj.append(row)
    return adj

def from_spiral(v, pent):
    F = v // 2 + 2
    adj = windup(F, sorted(pent))
    if adj is None: return None
    from goldberg import validate_fullerene
    try:
        validate_fullerene(adj)
    except AssertionError:
        return None
    return adj
