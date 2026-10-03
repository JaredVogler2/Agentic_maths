"""Method A: Clar number by CP-SAT (Hansen-Zheng style exact-cover ILP).
x_h (hexagon in Clar set), y_e (edge in matching); every vertex covered exactly once."""
import sys, json, subprocess, time
sys.path.insert(0, __file__.rsplit('/', 2)[0])
from fullerene_io import read_planar_code, faces_of
from ortools.sat.python import cp_model

def clar_cpsat(adj, want_solution=False):
    n = len(adj)
    faces = faces_of(adj)
    assert len(faces) == n // 2 + 2
    hexes = [f for f in faces if len(f) == 6]
    assert sum(1 for f in faces if len(f) == 5) == 12 and len(hexes) + 12 == len(faces)
    edges = sorted({(min(u, w), max(u, w)) for u in range(n) for w in adj[u]})
    m = cp_model.CpModel()
    x = [m.NewBoolVar('') for _ in hexes]
    y = [m.NewBoolVar('') for _ in edges]
    cover = [[] for _ in range(n)]
    for i, h in enumerate(hexes):
        for v in h: cover[v].append(x[i])
    for j, (a, b) in enumerate(edges):
        cover[a].append(y[j]); cover[b].append(y[j])
    for v in range(n):
        m.AddExactlyOne(cover[v])
    m.Maximize(sum(x))
    s = cp_model.CpSolver()
    s.parameters.num_workers = 1
    st = s.Solve(m)
    assert st == cp_model.OPTIMAL
    val = round(s.ObjectiveValue())
    if want_solution:
        H = [i for i in range(len(hexes)) if s.Value(x[i])]
        M = [edges[j] for j in range(len(edges)) if s.Value(y[j])]
        return val, [hexes[i] for i in H], M
    return val

if __name__ == '__main__':
    v = int(sys.argv[1])
    out = sys.argv[2] if len(sys.argv) > 2 else None
    p = subprocess.run(['buckygen/buckygen-1.1/buckygen', '-d', f'{v}d'], capture_output=True)
    t = time.time()
    vals = [clar_cpsat(adj) for adj in read_planar_code(__import__('io').BytesIO(p.stdout))]
    hist = {}
    for c in vals: hist[c] = hist.get(c, 0) + 1
    print(json.dumps({'v': v, 'n_isomers': len(vals), 'hist': dict(sorted(hist.items())), 'min': min(vals), 'max': max(vals), 'sec': round(time.time()-t, 1)}))
    if out:
        open(out, 'w').write('\n'.join(map(str, vals)) + '\n')
