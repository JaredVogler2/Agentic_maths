"""Second exact solver: HiGHS MIP for the Clar number (same exact-cover model + pentagon odd-set rows).
Used only as an independent cross-check of CP-SAT (agreement of two solvers = weaker certificate, labelled so)."""
import time
import numpy as np
import highspy
from clar_tools import hexes_edges

def mip_clar(adj, tl=600, threads=1, lower_cut=None, return_solution=False):
    n = len(adj); faces, hexes, edges = hexes_edges(adj)
    h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('time_limit', float(tl))
    h.setOptionValue('threads', threads)
    nx_ = len(hexes); ne = len(edges); N = nx_ + ne
    inf = highspy.kHighsInf
    for i in range(N): h.addVar(0, 1)
    h.changeColsIntegrality(N, np.arange(N, dtype=np.int32), np.array([highspy.HighsVarType.kInteger] * N))
    h.changeColsCost(nx_, np.arange(nx_, dtype=np.int32), np.array([-1.0] * nx_))
    cover = [[] for _ in range(n)]
    for i, f in enumerate(hexes):
        for v in f: cover[v].append(i)
    for j, (a, b) in enumerate(edges): cover[a].append(nx_ + j); cover[b].append(nx_ + j)
    for v in range(n): h.addRow(1, 1, len(cover[v]), np.array(cover[v], dtype=np.int32), np.ones(len(cover[v])))
    eidx = {e: j for j, e in enumerate(edges)}
    for f in faces:
        if len(f) == 5:
            fs = set(f); idx = [nx_ + eidx[(min(u, w), max(u, w))] for u in f for w in adj[u] if w not in fs]
            h.addRow(1, inf, len(idx), np.array(idx, dtype=np.int32), np.ones(len(idx)))
    t = time.time(); h.run()
    info = h.getInfo()
    st = h.modelStatusToString(h.getModelStatus())
    val = -info.objective_function_value if info.primal_solution_status else None
    if return_solution:
        H = M = None
        if val is not None:
            x = h.getSolution().col_value
            H = [hexes[i] for i in range(nx_) if x[i] > 0.5]
            M = [edges[j] for j in range(ne) if x[nx_ + j] > 0.5]
        return st, (round(val) if val is not None else None), -info.mip_dual_bound, round(time.time() - t, 1), H, M
    return st, (round(val) if val is not None else None), -info.mip_dual_bound, round(time.time() - t, 1)

if __name__ == '__main__':
    import sys
    from goldberg import gc_transform, dodecahedron
    D = dodecahedron()
    for hk in [(2, 0), (2, 1), (3, 0), (2, 2), (3, 1)]:
        g = gc_transform(D, *hk); print(hk, len(g), mip_clar(g, tl=float(sys.argv[1]) if len(sys.argv) > 1 else 600), flush=True)
