"""Canonical face spiral (Fowler-Manolopoulos): lexicographically smallest 1-based pentagon index list over all
face spirals; isomer number = rank of the canonical spiral among all isomers of C_n (lexicographic order).
Used only for identifying isomers (labels such as C44:38), never for acceptance of a result."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from clar_bruteforce import faces_nx

def dual(rot):
    E, faces = faces_nx(rot)
    # face containing directed half-edge (u,w)
    he = {}
    for i, f in enumerate(faces):
        for j in range(len(f)):
            he[(f[j], f[(j + 1) % len(f)])] = i
    drot = []
    for i, f in enumerate(faces):
        nb = [he[(f[(j + 1) % len(f)], f[j])] for j in range(len(f))]
        drot.append(nb)
    return drot

def spirals(drot):
    F = len(drot)
    best = None
    pos = [{x: k for k, x in enumerate(r)} for r in drot]
    for f1 in range(F):
        for f2 in drot[f1]:
            for d in (1, -1):
                s = [f1, f2]; vis = [False] * F; vis[f1] = vis[f2] = True
                ok = True; a_idx = 0
                while len(s) < F:
                    while a_idx < len(s) and all(vis[x] for x in drot[s[a_idx]]):
                        a_idx += 1
                    a = s[a_idx]; last = s[-1]
                    if last not in pos[a]: ok = False; break
                    nxt = drot[a][(pos[a][last] + d) % len(drot[a])]
                    if vis[nxt]: ok = False; break
                    s.append(nxt); vis[nxt] = True
                if not ok: continue
                code = tuple(k + 1 for k, x in enumerate(s) if len(drot[x]) == 5)
                if best is None or code < best: best = code
    return best

def canonical_spiral(rot):
    return spirals(dual(rot))
