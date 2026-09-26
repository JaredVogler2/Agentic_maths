"""T2-N05 pilot library: constructions and exact checks for girth / cyclic connectivity / 3-edge-colourability.
All graphs are (n, edges) with edges a list of (u, v) pairs, vertices 0..n-1."""
import subprocess, time, os, itertools, random
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------- constructions ----------------
def lcf(n, pattern):
    E = [(i, (i + 1) % n) for i in range(n)]
    for i in range(n):
        j = (i + pattern[i % len(pattern)]) % n
        if i < j: E.append((i, j))
    return n, sorted(set(tuple(sorted(e)) for e in E))

def petersen():
    E = [(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    return 10, [tuple(sorted(e)) for e in E]

def mcgee():  # (3,7)-cage, 24 vertices, LCF [12,7,-7]^8
    return lcf(24, [12, 7, -7])

def coxeter():  # 28 vertices, girth 7, class 1
    a = lambda i: i % 7; b = lambda i: 7 + i % 7; c = lambda i: 14 + i % 7; d = lambda i: 21 + i % 7
    E = []
    for i in range(7):
        E += [(a(i), a(i + 1)), (b(i), b(i + 2)), (c(i), c(i + 3)), (d(i), a(i)), (d(i), b(i)), (d(i), c(i))]
    return 28, sorted(set(tuple(sorted(e)) for e in E))

def flower(k):  # Isaacs flower snark J_k (k odd): a_i centre, b_i on k-cycle, c_i,d_i on twisted 2k-cycle
    A = lambda i: 4 * (i % k); B = lambda i: 4 * (i % k) + 1; C = lambda i: 4 * (i % k) + 2; D = lambda i: 4 * (i % k) + 3
    E = []
    for i in range(k):
        E += [(A(i), B(i)), (A(i), C(i)), (A(i), D(i)), (B(i), B(i + 1))]
        if i < k - 1: E += [(C(i), C(i + 1)), (D(i), D(i + 1))]
    E += [(C(k - 1), D(0)), (D(k - 1), C(0))]
    return 4 * k, [tuple(sorted(e)) for e in E]

# ---------------- structural checks (C helper) ----------------
def check_struct(n, E, five=False, timeout=3600):
    exe = os.path.join(HERE, 'snarkcheck')
    inp = '%d %d\n' % (n, len(E)) + ''.join('%d %d\n' % e for e in E)
    t = time.time()
    out = subprocess.run([exe] + (['5'] if five else []), input=inp, capture_output=True, text=True, timeout=timeout).stdout
    res = {'raw': out.strip(), 'secs': round(time.time() - t, 3)}
    for tok in out.replace('\n', ' ').split():
        if '=' in tok:
            k, v = tok.split('=', 1)
            try: res[k] = int(v)
            except ValueError: pass
    return res

def girth_py(n, E):  # independent pure-python girth (BFS from every vertex)
    adj = [[] for _ in range(n)]
    for u, v in E: adj[u].append(v); adj[v].append(u)
    g = 10 ** 9
    for s in range(n):
        dist = {s: 0}; par = {s: -1}; q = [s]
        for v in q:
            for w in adj[v]:
                if w == par[v]: continue
                if w in dist: g = min(g, dist[v] + dist[w] + 1)
                else: dist[w] = dist[v] + 1; par[w] = v; q.append(w)
    return g

# ---------------- 3-edge-colouring by SAT ----------------
def colour_cnf(n, E):
    """x(e,c) var = 3*e+c+1. Exactly one colour per edge; edges sharing a vertex differ."""
    cl = []
    inc = [[] for _ in range(n)]
    for i, (u, v) in enumerate(E): inc[u].append(i); inc[v].append(i)
    for i in range(len(E)):
        cl.append([3 * i + 1, 3 * i + 2, 3 * i + 3])
        for c1, c2 in itertools.combinations(range(3), 2): cl.append([-(3 * i + c1 + 1), -(3 * i + c2 + 1)])
    for v in range(n):
        for i, j in itertools.combinations(inc[v], 2):
            for c in range(3): cl.append([-(3 * i + c + 1), -(3 * j + c + 1)])
    # symmetry breaking: colours of the three edges at vertex 0 fixed (valid for cubic graphs)
    if len(inc[0]) == 3:
        for k, i in enumerate(inc[0]): cl.append([3 * i + k + 1])
    return cl

def colour_sat(n, E, solver='cadical195'):
    from pysat.solvers import Solver
    cl = colour_cnf(n, E)
    t = time.time()
    with Solver(name=solver, bootstrap_with=cl) as s:
        ok = s.solve(); model = s.get_model() if ok else None
    dt = time.time() - t
    col = None
    if ok:
        ms = set(x for x in model if x > 0)
        col = [next(c for c in range(3) if 3 * i + c + 1 in ms) for i in range(len(E))]
        assert verify_colouring(n, E, col)
    return ok, col, dt

def verify_colouring(n, E, col):
    seen = [set() for _ in range(n)]
    for (u, v), c in zip(E, col):
        if c in seen[u] or c in seen[v]: return False
        seen[u].add(c); seen[v].add(c)
    return True

def write_dimacs(cl, path):
    nv = max(abs(x) for c in cl for x in c)
    with open(path, 'w') as f:
        f.write('p cnf %d %d\n' % (nv, len(cl)))
        for c in cl: f.write(' '.join(map(str, c)) + ' 0\n')

# ---------------- nowhere-zero Z2xZ2 flow by SAT (independent encoding; works for multigraphs) ----------------
def flow_cnf(n, E):
    """edge i gets (p_i, q_i) in Z2^2 \\ {0}; at every vertex XOR of p's = 0 and XOR of q's = 0 (Tseitin chains)."""
    m = len(E); P = lambda i: 2 * i + 1; Q = lambda i: 2 * i + 2
    cl = [[P(i), Q(i)] for i in range(m)]
    nxt = [2 * m]
    def newv(): nxt[0] += 1; return nxt[0]
    inc = [[] for _ in range(n)]
    for i, (u, v) in enumerate(E):
        if u == v: continue  # loop contributes twice -> cancels
        inc[u].append(i); inc[v].append(i)
    def xor_zero(lits):
        # enforce XOR(lits) = 0 via chain t_k = t_{k-1} xor l_k
        if not lits: return
        acc = lits[0]
        for l in lits[1:]:
            t = newv()
            cl.extend([[-t, acc, l], [-t, -acc, -l], [t, -acc, l], [t, acc, -l]])
            acc = t
        cl.append([-acc])
    for v in range(n):
        xor_zero([P(i) for i in inc[v]]); xor_zero([Q(i) for i in inc[v]])
    return cl

def flow_sat(n, E, solver='glucose4'):
    from pysat.solvers import Solver
    cl = flow_cnf(n, E)
    t = time.time()
    with Solver(name=solver, bootstrap_with=cl) as s:
        ok = s.solve()
    return ok, time.time() - t

def to_edgelist_text(n, E, comment=''):
    return ('# ' + comment + '\n' if comment else '') + '%d %d\n' % (n, len(E)) + ''.join('%d %d\n' % e for e in E)
