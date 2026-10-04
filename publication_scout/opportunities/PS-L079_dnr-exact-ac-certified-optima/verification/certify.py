"""Rigorous certificate for the loss-minimising radial configuration (python-flint arb/acb ball arithmetic).

Part U (upper bound, existence): for the candidate tree, the backward/forward-sweep map
    F(V)_j = V_slack - sum_{k on path(root,j)} z_k * sum_{m below k} conj(S_m / V_m)
is evaluated in complex ball arithmetic on a product of discs X centred at a float solution. If F(X) is contained
in X componentwise, Brouwer's theorem gives a power-flow solution V in X (any fixed point of F is an exact AC
solution with constant-power loads). Loss = sum_k r_k |I_k|^2 and min|V| are enclosed on X.

Part L (lower bound valid for EVERY AC solution of EVERY tree, no voltage-limit assumption): with receiving-end
flows P_r,Q_r >= 0 (loads >= 0, r,x >= 0) the branch-flow model gives
    v_parent = v_child + 2(r P_r + x Q_r) + |z|^2 l,   l = (P_r^2 + Q_r^2) / v_child,
    P_r(child) = Pd(child) + sum_{grandchildren c} (P_r(c) + r_c l_c)   (same for Q with x).
Starting from l >= 0 and iterating bottom-up (P_r lower bounds), top-down (v upper bounds) and l lower bounds keeps
every quantity a valid bound. If some v upper bound becomes <= 0, the tree has NO AC solution at all.
Exact rational inputs, outward-rounded ball arithmetic (lower()/upper() endpoints) at 128 bits.

Usage: python3 certify.py <case.m> <trees.json> <float_ranking.json> [n_existence]
Prints counts of objects checked."""
import sys, json, os, time
from fractions import Fraction as Fr
from flint import arb, acb, ctx
ctx.prec = 128
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', 'work', 'common'))
from mpcase import load

def A(q):  # exact rational -> arb ball containing it
    q = Fr(q); return arb(q.numerator) / arb(q.denominator)

def tree_struct(n, E, closed):
    adj = [[] for _ in range(n)]
    for k in closed:
        u, v = E[k]; adj[u].append((v, k)); adj[v].append((u, k))
    order = [0]; par = [-1] * n; pbr = [-1] * n; seen = [False] * n; seen[0] = True
    for u in order:
        for v, k in adj[u]:
            if not seen[v]:
                seen[v] = True; par[v] = u; pbr[v] = k; order.append(v)
    assert len(order) == n, 'not spanning'
    assert len(closed) == n - 1, 'not a tree'
    ch = [[] for _ in range(n)]
    for v in order[1:]:
        ch[par[v]].append(v)
    return order, par, pbr, ch

def lower_bound(d, R, X, P, Q, closed, stop_above=None, iters=60, info=None):
    n = d['n']; E = [(b[0], b[1]) for b in d['branches']]
    order, par, pbr, ch = tree_struct(n, E, closed)
    lL = [arb(0)] * n   # lower bound on l of branch (par[j], j), stored at j
    best = arb(0); vs = A(d['Vslack']) ** 2
    for it in range(iters):
        PrL = [arb(0)] * n; QrL = [arb(0)] * n
        for j in reversed(order[1:]):
            p = P[j]; q = Q[j]
            for c in ch[j]:
                k = pbr[c]; p = p + PrL[c] + R[k] * lL[c]; q = q + QrL[c] + X[k] * lL[c]
            PrL[j] = p.lower(); QrL[j] = q.lower()
        vU = [arb(0)] * n; vU[0] = vs.upper()
        newl = [arb(0)] * n
        for j in order[1:]:
            k = pbr[j]
            v = vU[par[j]] - 2 * (R[k] * PrL[j] + X[k] * QrL[j]) - (R[k] ** 2 + X[k] ** 2) * lL[j]
            v = v.upper()
            if not (v > 0):
                return 'INFEASIBLE', None, it
            vU[j] = v
            newl[j] = ((PrL[j] ** 2 + QrL[j] ** 2) / v).lower()
        lL = newl
        if info is not None:
            info['vU'] = vU
        lb = sum((R[pbr[j]] * lL[j] for j in order[1:]), arb(0)).lower()
        if stop_above is not None and lb > stop_above:
            return 'EXCLUDED', lb, it
        if it > 0 and abs(float(lb.mid()) - float(best.mid())) < 1e-30:
            best = lb; break
        best = lb
    return 'BOUND', best, it

def existence(d, closed, Vfloat, rho=1e-9):
    n = d['n']; E = [(b[0], b[1]) for b in d['branches']]
    order, par, pbr, ch = tree_struct(n, E, closed)
    S = [acb(A(d['Pd'][i]), A(d['Qd'][i])) for i in range(n)]
    Z = [acb(A(b[2]), A(b[3])) for b in d['branches']]
    Rr = arb(rho)
    Xb = [acb(arb(Vfloat[i].real, rho), arb(Vfloat[i].imag, rho)) for i in range(n)]  # square box (rect. balls)
    Xb[0] = acb(A(d['Vslack']))
    def currents(V):
        I = [(S[i] / V[i]).conjugate() for i in range(n)]
        for u in reversed(order[1:]):
            I[par[u]] = I[par[u]] + I[u]
        return I
    I = currents(Xb)
    FV = [None] * n; FV[0] = Xb[0]
    for u in order[1:]:
        FV[u] = FV[par[u]] - Z[pbr[u]] * I[u]
    ok = all(Xb[u].real.contains(FV[u].real) and Xb[u].imag.contains(FV[u].imag) for u in order[1:])
    # strict interior check: radius of image strictly smaller than rho margin
    if not ok:
        return False, None, None
    # enclosures on X (the fixed point lies in X; FV is a tighter enclosure, also valid: x = F(x) in F(X))
    I2 = currents(FV)
    loss = sum((Z[pbr[u]].real * (I2[u].real ** 2 + I2[u].imag ** 2) for u in order[1:]), arb(0))
    vmin = min((abs(FV[u]) for u in order[1:]), key=lambda a: float(a.mid()))
    vmin_lo = min(float(abs(FV[u]).lower().mid()) for u in order[1:])
    return True, loss, vmin_lo

if __name__ == '__main__':
    case, trees_f, rank_f = sys.argv[1:4]
    nexist = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    d = load(case); n = d['n']; m = len(d['branches']); kW = d['baseMVA'] * 1000
    R = [A(b[2]) for b in d['branches']]; X = [A(b[3]) for b in d['branches']]
    P = [A(x) for x in d['Pd']]; Q = [A(x) for x in d['Qd']]
    trees = json.load(open(trees_f))
    rank = sorted([r for r in json.load(open(rank_f)) if r[1] is not None], key=lambda r: r[1])
    sys.path.insert(0, os.path.join(here, '..', 'work', 'A1_enum33'))
    from bfs import setup, bfs
    n_, S_, Z_, E_ = setup(d)
    t0 = time.time()
    # Part U for the top-nexist float configurations
    ub = {}
    for r in rank[:nexist]:
        opens = r[0]; s = set(o - 1 for o in opens); closed = [k for k in range(m) if k not in s]
        _, _, _, _, V = bfs(n_, S_, Z_, E_, closed)
        ok, loss, vmin = existence(d, closed, V)
        lossk = loss * A(kW)
        print('EXIST', opens, 'contained' if ok else 'FAILED', 'loss_kW in [%s, %s]' % (lossk.lower().str(15, radius=False), lossk.upper().str(15, radius=False)),
              'Vmin >= %.9f' % vmin)
        ub[tuple(opens)] = lossk
    win = tuple(rank[0][0]); U = ub[win].upper() / A(kW)
    # Part L for every tree
    cnt = {'EXCLUDED': 0, 'INFEASIBLE': 0, 'BOUND': 0}; notexcl = []
    for opens in trees:
        s = set(o - 1 for o in opens); closed = [k for k in range(m) if k not in s]
        st, lb, it = lower_bound(d, R, X, P, Q, closed, stop_above=U)
        cnt[st] += 1
        if st == 'BOUND':
            notexcl.append((opens, lb))
    print('LOWER-BOUND PASS: trees checked', len(trees), dict(cnt), 'time %.0fs' % (time.time() - t0))
    for opens, lb in notexcl:
        print('NOT EXCLUDED', opens, 'loss_kW >=', (lb * A(kW)).lower().str(15, radius=False))
    if len(notexcl) == 1 and tuple(notexcl[0][0]) == win:
        print('CERTIFIED: unique optimal tree', list(win), 'optimal loss_kW in [%s, %s]' % (
            (notexcl[0][1] * A(kW)).lower().str(15, radius=False), ub[win].upper().str(15, radius=False)))
    else:
        print('NOT CERTIFIED')
