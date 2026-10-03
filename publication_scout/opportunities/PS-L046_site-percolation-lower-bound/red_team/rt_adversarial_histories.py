"""Red-team adversarial search over REAL growth-process histories on Z^2 (no BP, no boxes).
Adversary chooses: which accepted, unprocessed vertex to process next (any order), and the observed eta outcomes
(any outcome of positive probability).  For every history and every accepted unprocessed non-root vertex b2 the exact
conditional law of b2's fresh children's eta's is computed by brute-force enumeration over eps of all examined
vertices; min slack over up-sets vs pi_{1-p} is recorded.  Beam search minimises that slack.
Usage: python3 rt_adversarial_histories.py p maxV beam"""
import sys, numpy as np
from itertools import product
p = float(sys.argv[1]); MAXV = int(sys.argv[2]); BEAM = int(sys.argv[3])
q = 1 - p
PR = np.array([q * q, p * q, q * p, p * p])
LOW = [0, 1, 0, 1]; UPP = [0, 0, 1, 1]
def adj(u, w):
    return int((LOW[u] and LOW[w]) or (UPP[u] and UPP[w]) or (UPP[u] and LOW[w]))
T = np.array([[adj(a, b) for b in range(4)] for a in range(4)])
NB = [(1, 0), (0, 1), (-1, 0), (0, -1)]
def eta_dir(a, b, v, w):  # states a at v, b at w
    return adj(a, b) if sum(w) > sum(v) else adj(b, a)
def upsets(k):
    pts = list(product((0, 1), repeat=k)); out = []
    for mask in range(1, 2 ** len(pts) - 1):
        A = {pts[i] for i in range(len(pts)) if mask >> i & 1}
        if all(tuple(1 if j == jj else x[j] for j in range(k)) in A for x in A for jj in range(k)):
            out.append(sorted(A))
    return out
UPS = {k: upsets(k) for k in range(1, 5)}

def posterior_all(verts, obs):
    n = len(verts); idx = {v: i for i, v in enumerate(verts)}
    cfg = np.indices((4,) * n).reshape(n, -1)
    w = np.prod(PR[cfg], axis=0)
    w = w * (cfg[idx[(0, 0)]] != 0)
    for (u, k, e) in obs:
        a, b = (u, k) if sum(u) < sum(k) else (k, u)
        w = w * (T[cfg[idx[a]], cfg[idx[b]]] == e)
    Z = w.sum()
    if Z <= 0: return None
    return {v: np.bincount(cfg[idx[v]], weights=w, minlength=4) / Z for v in verts}

def posterior(verts, obs, target):
    n = len(verts); idx = {v: i for i, v in enumerate(verts)}
    cfg = np.indices((4,) * n).reshape(n, -1)
    w = np.prod(PR[cfg], axis=0)
    w = w * (cfg[idx[(0, 0)]] != 0)
    for (u, k, e) in obs:
        a, b = (u, k) if sum(u) < sum(k) else (k, u)
        w = w * (T[cfg[idx[a]], cfg[idx[b]]] == e)
    Z = w.sum()
    if Z <= 0: return None
    return np.array([w[cfg[idx[target]] == s].sum() for s in range(4)]) / Z

def slack(b2, kids, post):
    pk = np.array([[sum(PR[a] * eta_dir(s, a, b2, k) for a in range(4)) for k in kids] for s in range(4)])
    law = {}
    for x in product((0, 1), repeat=len(kids)):
        law[x] = sum(post[s] * np.prod([pk[s][j] if x[j] else 1 - pk[s][j] for j in range(len(kids))]) for s in range(4))
    r = 1 - p
    return min(sum(law[x] for x in A) - sum(np.prod([r if xi else 1 - r for xi in x]) for x in A) for A in UPS[len(kids)])

# history: (xi dict v->0/1, processed frozenset, obs tuple)
def evaluate(h):
    xi, proc, obs = h
    verts = sorted(xi)
    best = (9, None)
    allp = posterior_all(verts, obs)
    if allp is None: return best
    for b2 in verts:
        if b2 == (0, 0) or xi[b2] != 1 or b2 in proc: continue
        kids = [(b2[0] + dx, b2[1] + dy) for dx, dy in NB if (b2[0] + dx, b2[1] + dy) not in xi]
        if not kids: continue
        post = allp[b2]
        s = slack(b2, kids, post)
        if s < best[0]: best = (s, b2)
    return best

def expand(h):
    xi, proc, obs = h
    for v in sorted(xi):
        if xi[v] != 1 or v in proc: continue
        kids = [(v[0] + dx, v[1] + dy) for dx, dy in NB if (v[0] + dx, v[1] + dy) not in xi]
        if len(xi) + len(kids) > MAXV: continue
        for out in product((0, 1), repeat=len(kids)):
            nxi = dict(xi); nobs = list(obs)
            for k, e in zip(kids, out):
                nxi[k] = e; nobs.append((v, k, e))
            yield (nxi, proc | {v}, tuple(nobs))

root = ({(0, 0): 1}, frozenset(), ())
frontier = list(expand(root))
seen = set(); nh = 0; overall = (9, None)
for depth in range(MAXV):
    scored = []
    for h in frontier:
        key = (tuple(sorted(h[0].items())), h[1])
        if key in seen: continue
        seen.add(key)
        s, b2 = evaluate(h)
        if b2 is None and s == 9: continue
        nh += 1
        scored.append((s, h, b2))
        if s < overall[0]: overall = (s, h, b2)
    if not scored: break
    scored.sort(key=lambda t: t[0])
    print(f'depth {depth}: histories evaluated so far {nh}; best slack this layer {scored[0][0]:.6e}', flush=True)
    frontier = [c for s, h, b in scored[:BEAM] for c in expand(h)]
print(f'TOTAL histories evaluated {nh}; min slack over real Z^2 histories at p={p}: {overall[0]:.6e}')
print('worst history obs:', overall[1][2], 'b2 =', overall[2])
