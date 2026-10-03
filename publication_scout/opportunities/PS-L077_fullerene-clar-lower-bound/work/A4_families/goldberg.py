"""Goldberg-Coxeter transform GC_{h,k} of a cubic plane graph (rotation system), written from scratch (A4).

Method: dual triangulation T* (vertices = faces of G, triangles = vertices of G). Each triangle of T* is replaced by
the equilateral triangle of the Eisenstein lattice Z[w] (w = e^{i pi/3}) with corners 0, z, z*w, z = h + k*w.
A lattice point is identified by its barycentric coordinates (scaled by T = h^2+hk+k^2) with respect to the corner
labels (faces of G); zero coordinates are dropped, so points on shared edges/corners get one key automatically
(valid because T* has no two triangles on the same vertex triple). Lattice neighbours that fall outside the current
triangle are found by developing (unfolding) adjacent triangles along the unit segment. The new fullerene is the dual
of the resulting triangulation. All arithmetic is exact integer arithmetic.
"""
import sys
sys.path.insert(0, __file__.rsplit('/', 2)[0])
from fullerene_io import faces_of

DIRS = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]  # 1, w, w^2, w^3, w^4, w^5 (ccw)

def mul(p, q):
    a, b = p; c, d = q
    return (a * c - b * d, a * d + b * c + b * d)

def conj(p):
    a, b = p
    return (a + b, -b)

def add(p, q): return (p[0] + q[0], p[1] + q[1])
def sub(p, q): return (p[0] - q[0], p[1] - q[1])
W = (0, 1)

def dual_triangulation(adj):
    faces = faces_of(adj)
    dart_face = {}
    for fi, f in enumerate(faces):
        for j in range(len(f)):
            dart_face[(f[j], f[(j + 1) % len(f)])] = fi
    tris = []
    for u, row in enumerate(adj):
        tris.append(tuple(dart_face[(u, w)] for w in row))
    third = {}
    for (a, b, c) in tris:
        for (x, y, zz) in ((a, b, c), (b, c, a), (c, a, b)):
            assert (x, y) not in third
            third[(x, y)] = zz
    return faces, tris, third

def gc_transform(adj, h, k):
    """Return rotation system (list of 3-lists) of GC_{h,k}(G). (1,0) returns a copy."""
    if (h, k) == (1, 0):
        return [list(r) for r in adj]
    assert h >= 1 and k >= 0
    T = h * h + h * k + k * k
    assert T >= 3
    z = (h, k)
    faces, tris, third = dual_triangulation(adj)

    def bary(q, placed):
        (A, pA), (B, pB), (C, pC) = placed
        e = sub(pB, pA)
        S, U = mul(sub(q, pA), conj(e))
        return (T - S - U, S, U)

    def key_of(placed, lam):
        return tuple(sorted((placed[i][0], lam[i]) for i in range(3) if lam[i] > 0))

    def locate(placed, p, q):
        """p is in the closed placed triangle; develop along segment p->q; return key of q."""
        for _ in range(1000):
            lq = bary(q, placed)
            if min(lq) >= 0:
                return key_of(placed, lq)
            lp = bary(p, placed)
            # exit edge: opposite corner X with lq[X] < 0 and smallest crossing parameter lp/(lp-lq)
            best = None
            for X in range(3):
                if lq[X] < 0:
                    num, den = lp[X], lp[X] - lq[X]
                    if best is None or num * best[2] < best[1] * den:
                        best = (X, num, den)
            X = best[0]
            Y, Z = (X + 1) % 3, (X + 2) % 3
            (lx, px), (ly, py), (lz, pz) = placed[X], placed[Y], placed[Z]
            # triangle (lx, ly, lz) cyclic; neighbour across edge (ly, lz) is (lz, ly, w)
            wl = third[(lz, ly)]
            pw = sub(add(py, pz), px)
            placed = ((lz, pz), (ly, py), (wl, pw))
        raise RuntimeError('develop did not terminate')

    rot = {}
    corner_keys = set((((f, T),)) for f in range(len(faces)))
    for (a, b, c) in tris:
        placed = ((a, (0, 0)), (b, z), (c, mul(z, W)))
        # lattice points in triangle: bounding box
        xs = [0, z[0], mul(z, W)[0]]; ys = [0, z[1], mul(z, W)[1]]
        for i in range(min(xs) - 1, max(xs) + 2):
            for j in range(min(ys) - 1, max(ys) + 2):
                p = (i, j)
                lam = bary(p, placed)
                if min(lam) < 0: continue
                key = key_of(placed, lam)
                if key in corner_keys or key in rot: continue
                rot[key] = [locate(placed, p, add(p, d)) for d in DIRS]
    # sanity: symmetric adjacency among non-corners; collect corner neighbours
    nbrs = {}
    for p, r in rot.items():
        assert len(set(r)) == 6, 'degenerate neighbourhood'
        for q in r:
            nbrs.setdefault(q, set()).add(p)
            if q in rot:
                assert p in rot[q], 'asymmetric adjacency'
    # oriented small triangles from non-corner vertices
    tri_set = set()
    for p, r in rot.items():
        for i in range(6):
            t = (p, r[i], r[(i + 1) % 6])
            m = min(range(3), key=lambda s: t[s])
            tri_set.add(t[m:] + t[:m])
    tri_list = sorted(tri_set)
    tid = {t: i for i, t in enumerate(tri_list)}
    edge_tri = {}
    for t in tri_list:
        for s in range(3):
            de = (t[s], t[(s + 1) % 3])
            assert de not in edge_tri, 'directed edge in two triangles'
            edge_tri[de] = tid[t]
    out = []
    for t in tri_list:
        out.append([edge_tri[(t[(s + 1) % 3], t[s])] for s in range(3)])
    nv = len(adj)
    assert len(out) == T * nv, (len(out), T * nv)
    return out

def validate_fullerene(adj):
    """Return (n, n_pent, n_hex). Asserts cubic, symmetric, Euler characteristic 2 (plane embedding), faces 5/6."""
    n = len(adj)
    for u, r in enumerate(adj):
        assert len(r) == 3 and len(set(r)) == 3 and u not in r
        for w in r:
            assert u in adj[w]
    fs = faces_of(adj)
    e = 3 * n // 2
    assert n - e + len(fs) == 2, 'not a plane embedding (Euler)'
    sizes = [len(f) for f in fs]
    assert set(sizes) <= {5, 6}
    np_, nh = sizes.count(5), sizes.count(6)
    assert np_ == 12 and nh == n // 2 - 10
    return n, np_, nh

def map_automorphisms(adj):
    """Number of automorphisms of the plane map (orientation preserving and reversing). For 3-connected plane graphs
    this equals |Aut(G)| (Whitney)."""
    n = len(adj)
    pos = [{w: i for i, w in enumerate(r)} for r in adj]
    def try_map(u0, w0, rev):
        img = [-1] * n; img[0] = u0
        stack = [(0, adj[0][0], u0, w0)]
        seen = set()
        while stack:
            a, b, ia, ib = stack.pop()
            if (a, b) in seen: continue
            seen.add((a, b))
            i = pos[a][b]; j = pos[ia].get(ib)
            if j is None: return False
            for s in range(3):
                x = adj[a][(i + s) % 3]
                y = adj[ia][(j + (s if not rev else -s)) % 3]
                if img[x] == -1:
                    img[x] = y
                elif img[x] != y:
                    return False
                stack.append((x, a, y, ia))
        return len(set(img)) == n
    cnt = 0
    for u in range(n):
        for w in adj[u]:
            for rev in (False, True):
                if try_map(u, w, rev): cnt += 1
    return cnt

def dodecahedron():
    # C20 via its unique buckygen output is safer; build from GC-free description: pentagonal dodecahedron
    import subprocess, io
    from fullerene_io import read_planar_code
    B = __file__.rsplit('/', 2)[0] + '/buckygen/buckygen-1.1/buckygen'
    p = subprocess.run([B, '-d', '20d'], capture_output=True)
    gs = list(read_planar_code(io.BytesIO(p.stdout)))
    assert len(gs) == 1
    return gs[0]

if __name__ == '__main__':
    h, k = int(sys.argv[1]), int(sys.argv[2])
    g = gc_transform(dodecahedron(), h, k)
    print(validate_fullerene(g), map_automorphisms(g))

def planar_code(adj):
    """buckygen-style planar_code bytes (1-byte entries, n < 256) for the rotation system."""
    assert len(adj) < 256
    b = bytearray(b'>>planar_code<<'); b.append(len(adj))
    for r in adj:
        b += bytes(x + 1 for x in r); b.append(0)
    return bytes(b)

def canonical_spiral(adj):
    """Canonical general face spiral (pentagon positions) via work/A3_spiral/spiralc (v <= 256)."""
    import subprocess
    S = __file__.rsplit('/', 2)[0] + '/A3_spiral/spiralc'
    r = subprocess.run([S], input=planar_code(adj), capture_output=True)
    return list(map(int, r.stdout.split()))
