"""Red team: large real Z^2 growth histories (up to ~400 examined vertices), random adversarial processing order and
biased eps samplers. Posterior of the parent c (excluding edge c-b2) computed by my own tree BP over the observed-edge
tree; BP validated against brute-force enumeration on small histories first. Checks membership in the boxes of
rt_independent_certifier (float fixed point, rel. tol 1e-9) and the domination slack at p."""
import sys, random, numpy as np
from itertools import product
sys.path.insert(0, '.')
import rt_independent_certifier as RC
p = float(sys.argv[1]); NRUN = int(sys.argv[2]); MAXV = int(sys.argv[3])
q = 1 - p; PR = np.array([q*q, p*q, q*p, p*p])
T = np.array([[RC.adj(a, b) for b in range(4)] for a in range(4)])
NB = [(1, 0), (0, 1), (-1, 0), (0, -1)]
def tm(u, w):  # matrix M[a,b] = eta(state a at u, state b at w)
    return T if sum(w) > sum(u) else T.T
U, D, DR, _, _ = RC.run(p, False)
def dname(c, b):
    d = (b[0]-c[0], b[1]-c[1]); return {(1,0):'+1',(0,1):'+2',(-1,0):'-1',(0,-1):'-2'}[d]
BOX = {dc: RC.bhull([D[(x, dc)] for x in RC.DIRS if x != dc] + [DR[dc]]) for dc in RC.DIRS}
UPS = {k: RC.upsets(k) for k in range(1, 4)}

def bp_belief(c, excl, nbrs, obs):
    """unnormalised belief of c from all observed edges except c-excl (tree)."""
    def up(v, frm):
        b = PR.copy()
        if v == (0, 0): b[0] = 0
        for w in nbrs[v]:
            if w == frm or (v == c and w == excl): continue
            m = tm(v, w); e = obs[frozenset((v, w))]
            child = up(w, v)
            b = b * ((m == e).astype(float) @ child)
        return b
    return up(c, None)

def brute_belief(c, excl, verts, obs):
    n = len(verts); idx = {v: i for i, v in enumerate(verts)}
    cfg = np.indices((4,)*n).reshape(n, -1)
    w = np.prod(PR[cfg], axis=0) * (cfg[idx[(0,0)]] != 0)
    for k, e in obs.items():
        u, v = tuple(k)
        if {u, v} == {c, excl}: continue
        a, b = (u, v) if sum(u) < sum(v) else (v, u)
        w = w * (T[cfg[idx[a]], cfg[idx[b]]] == e)
    return np.bincount(cfg[idx[c]], weights=w, minlength=4)

def slack(b2, kids, post):
    pk = [[sum(PR[a] * tm(b2, k)[s, a] for a in range(4)) for k in kids] for s in range(4)]
    post = post / post.sum(); r = 1 - p; worst = 9
    for A in UPS[len(kids)]:
        la = sum(post[s] * np.prod([pk[s][j] if x[j] else 1-pk[s][j] for j in range(len(kids))]) for s in range(4) for x in A)
        pa = sum(np.prod([r if xi else 1-r for xi in x]) for x in A)
        worst = min(worst, la - pa)
    return worst

rng = random.Random(7); nchk = 0; nin = 0; worst = 9; nbp = 0; maxdev = 0
for run in range(NRUN):
    pd = rng.choice([p, 0.25, 0.35, 0.5, 0.6, 0.75, 0.9])
    pw = [(1-pd)**2, pd*(1-pd), pd*(1-pd), pd*pd]
    eps = {}
    E = lambda v: eps.setdefault(v, rng.choices(range(4), pw)[0])
    if E((0, 0)) == 0: continue
    xi = {(0, 0): 1}; parent = {}; nbrs = {(0, 0): []}; obs = {}; proc = set()
    while len(xi) < MAXV:
        cand = [v for v in xi if xi[v] == 1 and v not in proc]
        if not cand: break
        mode = run % 3
        v = rng.choice(cand) if mode == 0 else (min(cand, key=lambda t: abs(t[0])+abs(t[1])) if mode == 1 else max(cand, key=lambda t: abs(t[0])+abs(t[1])))
        kids = [(v[0]+dx, v[1]+dy) for dx, dy in NB if (v[0]+dx, v[1]+dy) not in xi]
        if v != (0, 0) and kids:
            c = parent[v]
            h = bp_belief(c, v, nbrs, obs)
            if len(xi) <= 9 and nbp < 400:
                hb = brute_belief(c, v, sorted(xi), obs)
                maxdev = max(maxdev, np.max(np.abs(h/h.sum() - hb/hb.sum()))); nbp += 1
            ratios = h / h[3]
            B = BOX[dname(c, v)]
            ok = all(B[i][0]*(1-1e-9) - 1e-12 <= ratios[i] <= B[i][1]*(1+1e-9) + 1e-12 for i in range(3))
            nin += ok; nchk += 1
            if not ok: print('OUTSIDE', ratios, B)
            post = PR * ((tm(v, c) == 1).astype(float) @ h)
            if v == (0,0): post[0] = 0
            worst = min(worst, slack(v, kids, post))
        proc.add(v)
        for k in kids:
            e = int(tm(v, k)[E(v), E(k)]); xi[k] = e; parent[k] = v
            nbrs[v].append(k); nbrs[k] = [v]; obs[frozenset((v, k))] = e
print(f'p={p}: BP vs brute-force validations {nbp}, max abs deviation {maxdev:.2e}')
print(f'histories/steps checked {nchk}; parent beliefs inside independent boxes {nin}/{nchk}; min domination slack {worst:.6e}')
