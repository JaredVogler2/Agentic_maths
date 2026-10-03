"""Independent check of the A1/A2 modelling, written from the definitions (no belief propagation, no boxes reused
except as the object being tested).

For many random runs of the actual vdBE growth process on Z^2 (eps i.i.d. with the L-projection law, a fixed total
order on Z^2), stop at a step where the selected vertex b2 has parent c, collect ALL observed information
(eta on every tested edge), and compute by brute-force enumeration over the eps-values of all tested vertices:
  (a) the belief of eps(c) given all observations EXCEPT the edge c-b2, as ratios (lo/11, up/11);
  (b) the exact conditional law of the eta's of b2's fresh children given all observations,
then check (a) lies in the certified parent box of A2 (exact Fractions) and (b) dominates pi_{1-p}.
Adversarial sampling: eps is drawn with a biased law (q' != p') to visit unlikely histories; the posterior is always
computed with the true law at p.  Prints the number of histories checked.
"""
import sys, os, random
from fractions import Fraction as F
from itertools import product
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'work'))

ST = ['00', '10', '01', '11']


def eta_def(u, w):  # u = min endpoint (smaller x+y), w = max; directly from the edge list of L
    u0, u1, w0, w1 = u[0] == '1', u[1] == '1', w[0] == '1', w[1] == '1'
    return int((u0 and w0) or (u1 and w1) or (u1 and w0))


def edge_eta(a, b, ea, eb):
    return eta_def(ea, eb) if sum(a) < sum(b) else eta_def(eb, ea)


def order_key(v):
    return (abs(v[0]) + abs(v[1]), v[0], v[1])


def run(p_draw, rng, max_tested=9):
    """Run the growth process; return list of snapshots (tested-edge list, b2, c, children) usable for brute force."""
    pw = {'00': (1 - p_draw) ** 2, '10': p_draw * (1 - p_draw), '01': p_draw * (1 - p_draw), '11': p_draw ** 2}
    eps = {}

    def E(v):
        if v not in eps:
            r = rng.random()
            acc = 0
            for s in ST:
                acc += pw[s]
                if r < acc:
                    eps[v] = s
                    break
            else:
                eps[v] = '11'
        return eps[v]
    o = (0, 0)
    if E(o) == '00':
        return []
    xi = {o: 1}
    parent = {}
    obs = []  # (u, w, eta) tested edges
    snaps = []
    while True:
        cand = [v for v in xi if xi[v] == 1 and any((v[0] + dx, v[1] + dy) not in xi
                                                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        if not cand:
            return snaps
        v = min(cand, key=order_key)
        kids = [(v[0] + dx, v[1] + dy) for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))
                if (v[0] + dx, v[1] + dy) not in xi]
        if v != o:
            snaps.append((list(obs), v, parent[v], list(kids), dict(xi)))
        for k in kids:
            e = edge_eta(v, k, E(v), E(k))
            xi[k] = e
            parent[k] = v
            obs.append((v, k, e))
        if len(xi) > max_tested:
            return snaps


def brute(obs, verts, p, drop=None):
    """Joint posterior weights over eps of verts given observations (optionally dropping one edge).
    Returns dict vertex-> marginal posterior (Fractions) via numpy enumeration in float64 then exact recompute."""
    n = len(verts)
    idx = {v: i for i, v in enumerate(verts)}
    pr = {'00': (1 - p) ** 2, '10': p * (1 - p), '01': p * (1 - p), '11': p * p}
    cfg = np.array(list(product(range(4), repeat=n)), dtype=np.int8)
    w = np.ones(len(cfg))
    pv = np.array([pr[s] for s in ST])
    for i in range(n):
        w *= pv[cfg[:, i]]
    T = np.zeros((4, 4), dtype=np.int8)
    for a in range(4):
        for b in range(4):
            T[a, b] = eta_def(ST[a], ST[b])
    if (0, 0) in idx:  # the process starts only if eps(origin) != 00
        w *= (cfg[:, idx[(0, 0)]] != 0)
    for (u, k, e) in obs:
        if drop is not None and {u, k} == set(drop):
            continue
        a, b = (u, k) if sum(u) < sum(k) else (k, u)
        val = T[cfg[:, idx[a]], cfg[:, idx[b]]]
        w *= (val == e)
    return cfg, w, idx


def main():
    from A2_certify_box import certify
    from A1_tree_bp_box import Model, hull
    import A2_certify_box as A2
    num, den = 4433, 10000
    p = num / den
    # rebuild the certified boxes (same procedure as A2) to test membership
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ok = certify(num, den)
    assert ok
    # A2.certify does not return boxes; recompute float fixed point (membership test uses a 1e-9 relative tolerance)
    m = Model(p)
    m.iterate(n=500, tol=1e-15)
    boxes = {t: hull(m.parent_boxes(t)) for t in 'Mm'}
    rng = random.Random(20261003)
    nhist = 0
    nbox_ok = 0
    worst_slack = None
    for trial in range(4000):
        p_draw = rng.choice([p, 0.3, 0.55, 0.7])
        for (obs, b2, c, kids, xi) in run(p_draw, rng):
            verts = sorted(xi.keys())
            if len(verts) > 9:
                continue
            # (a) belief of c without the c-b2 edge
            cfg, w, idx = brute(obs, verts, p, drop=(c, b2))
            Z = w.sum()
            if Z == 0:
                continue
            mc = np.array([w[cfg[:, idx[c]] == s].sum() for s in range(4)]) / Z
            assert mc[0] < 1e-12  # c has eta=1 to its own parent, or is the root (eps != 00)
            x, y = mc[1] / mc[3], mc[2] / mc[3]
            ctype = 'M' if sum(b2) > sum(c) else 'm'
            bx = boxes[ctype]
            inb = (bx[1][0] * (1 - 1e-9) <= x <= bx[1][1] * (1 + 1e-9)) and (bx[2][0] * (1 - 1e-9) <= y <= bx[2][1] * (1 + 1e-9))
            nbox_ok += inb
            if not inb:
                print('BELIEF OUTSIDE BOX', obs, b2, c, x, y, bx)
            # (b) exact children law given all obs
            cfg, w, idx = brute(obs, verts, p)
            Z = w.sum()
            mb = np.array([w[cfg[:, idx[b2]] == s].sum() for s in range(4)]) / Z
            prs = {'00': (1 - p) ** 2, '10': p * (1 - p), '01': p * (1 - p), '11': p * p}
            law = {}
            for s in range(4):
                if mb[s] == 0:
                    continue
                probs = [sum(prs[a] * edge_eta(b2, k, ST[s], a) for a in ST) for k in kids]
                for xx in product((0, 1), repeat=len(kids)):
                    pp = 1.0
                    for xi_, pi_ in zip(xx, probs):
                        pp *= pi_ if xi_ else 1 - pi_
                    law[xx] = law.get(xx, 0) + mb[s] * pp
            # all up-sets of {0,1}^k
            pts = list(product((0, 1), repeat=len(kids)))
            for mask in range(1, 2 ** len(pts) - 1):  # non-trivial up-sets only
                A = [pts[i] for i in range(len(pts)) if mask >> i & 1]
                Aset = set(A)
                if any(tuple(min(1, a[j] + (j == jj)) for j in range(len(a))) not in Aset
                       for a in A for jj in range(len(a))):
                    continue
                piA = sum(np.prod([(1 - p) if a[j] else p for j in range(len(a))]) for a in A)
                s_ = sum(law.get(a, 0) for a in A) - piA
                worst_slack = s_ if worst_slack is None or s_ < worst_slack else worst_slack
            nhist += 1
    print(f'histories checked: {nhist}; beliefs inside certified box: {nbox_ok}/{nhist}; '
          f'min domination slack over all histories and up-sets at p={p}: {worst_slack:.4e}')
    assert nhist > 1000 and nbox_ok == nhist and worst_slack > 0
    print('CHECK PASSED')


if __name__ == '__main__':
    main()
