"""Stand-alone exact checker for the F01 box certificate (PS-L046).

Reads ONLY ../findings/F01_full-history-bound-0556788/certified_boxes_0556788.json (or the path given as argv[1]).
Uses only the Python standard library (fractions, itertools, json). Shares no code with work/ or red_team/.
Written from the definitions in ../findings/F01_full-history-bound-0556788/PROOF_reduction.md (Sections 2 and 5).

What it checks, in exact rational arithmetic, for each certificate (p = parameter of L, r = 1 - p):
  (C0) well-formedness: 0 <= lo <= hi for every interval; 8 boxes present.
  (C1) base: the prior ratio vector lies in U[M] and U[m].                                 (2 checks)
  (C2) U-step: for each parent slot type tp and EACH of the 27 option combinations of the 3 other slots
       (absent / rejected / accepted with subtree belief in U), the image box lies in U[tp].   (54 checks)
  (C3) D-step: for each (tp, tt), each parent box (D[x, opp(tp)] for x in {M,m}, and DR[opp(tp)]) taken
       separately, and each of the 9 option combinations of the 2 remaining slots: image in D[tp+tt]. (108 checks)
  (C4) DR-step: for each tt, each of the 27 combinations of the 3 other slots: image in DR[tt].   (54 checks)
  (C5) domination at a processed non-root vertex: for each parent slot type tp, each parent box (separately),
       each corner of that box and each of the 18 non-trivial up-sets of {0,1}^3:
       P_mix(A) - pi_r(A) > 0.
  (C6) root: 1 - (1-p)^2 >= r (xi(0) dominates Bernoulli(r)), and the 4-children law given eps(0) != 00
       dominates pi_r on all 166 non-trivial up-sets of {0,1}^4.
Box images are computed by corner enumeration; this is exact because each ratio coordinate of a message is a
linear-fractional function of the input ratios whose partial derivative in each coordinate has constant sign
(PROOF_reduction.md Lemma 5.2).
Negative controls (each must FAIL): NC1 certificate boxes re-used at 1-p = 0.556789; NC2 the stored best-effort
boxes for 1-p = 0.556789; NC3 coordinate-wise shrinkings of the certified boxes; NC4 wrong adjacency (diagonal
L-edge removed).
"""
import json
import sys
from fractions import Fraction as Fr
from itertools import product

STATES = [(0, 0), (1, 0), (0, 1), (1, 1)]  # (s0, s1) = (lower copy (v,0) open, upper copy (v,1) open)
COUNT = {}


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def eta_true(a, b):
    """a = eps of the min endpoint, b = eps of the max endpoint (max = min + e_i). L-edges between the copies:
    (min,0)-(max,0), (min,1)-(max,1), (min,1)-(max,0)."""
    return 1 if (a[0] and b[0]) or (a[1] and b[1]) or (a[1] and b[0]) else 0


def eta_wrong(a, b):  # NC4: the diagonal L-edge removed
    return 1 if (a[0] and b[0]) or (a[1] and b[1]) else 0


class Checker:
    def __init__(self, p, eta):
        self.p = p
        self.r = 1 - p
        q = 1 - p
        self.pi = [q * q, p * q, q * p, p * p]
        self.eta = eta

    def f(self, t, a, b):
        """indicator that v (state a) is eps-adjacent to its neighbour (state b) in a slot of type t.
        t = 'M': the neighbour is v + e_i (max endpoint); t = 'm': the neighbour is v - e_i."""
        return self.eta(a, b) if t == 'M' else self.eta(b, a)

    # boxes are lists of 4 intervals for the ratios g(s)/g(11), s in STATES order; last is [1,1]
    def point(self, g):
        return [[g[i] / g[3], g[i] / g[3]] for i in range(4)]

    def corners(self, box):
        return product(*[[iv[0]] if iv[0] == iv[1] else [iv[0], iv[1]] for iv in box])

    def msg(self, box, t, obs):
        """message to v from a neighbour in slot type t with belief (excluding the edge) in box, edge value obs."""
        lo, hi = [None] * 4, [None] * 4
        for g in self.corners(box):
            m = [sum(g[j] for j, b in enumerate(STATES) if self.f(t, a, b) == obs) for a in STATES]
            if m[3] <= 0:
                raise ValueError('message vanishes at state 11')
            for i in range(4):
                x = m[i] / m[3]
                lo[i] = x if lo[i] is None or x < lo[i] else lo[i]
                hi[i] = x if hi[i] is None or x > hi[i] else hi[i]
        return [[lo[i], hi[i]] for i in range(4)]

    @staticmethod
    def mul(*boxes):
        out = [[Fr(1), Fr(1)] for _ in range(4)]
        for b in boxes:
            out = [[out[i][0] * b[i][0], out[i][1] * b[i][1]] for i in range(4)]
        return out

    @staticmethod
    def inside(small, big):
        return all(big[i][0] <= small[i][0] and small[i][1] <= big[i][1] for i in range(4))

    def options(self, t, U):
        """message boxes from a non-parent neighbour in slot type t: absent, rejected, accepted."""
        opp = 'm' if t == 'M' else 'M'
        return [[[Fr(1), Fr(1)]] * 4,
                self.msg(self.point(self.pi), t, 0),
                self.msg(U[opp], t, 1)]


def others(remove):
    rest = ['M', 'M', 'm', 'm']
    for t in remove:
        rest.remove(t)
    return rest


def upsets(k):
    pts = list(product((0, 1), repeat=k))
    res = []
    for mask in range(1, 2 ** len(pts) - 1):
        A = [pts[i] for i in range(len(pts)) if mask >> i & 1]
        S = set(A)
        if all(tuple(1 if j == i else x[j] for j in range(k)) in S for x in A for i in range(k)):
            res.append(A)
    return res


UP3, UP4 = upsets(3), upsets(4)
assert len(UP3) == 18 and len(UP4) == 166  # Dedekind numbers 20 and 168, minus empty and full


def pi_r(A, r):
    return sum(_prod(r if xi else 1 - r for xi in x) for x in A)


def _prod(it):
    out = Fr(1)
    for v in it:
        out *= v
    return out


def parse(cert):
    box = lambda L: [[Fr(a), Fr(b)] for a, b in L] + [[Fr(1), Fr(1)]]
    U = {t: box(cert['U'][t]) for t in 'Mm'}
    D = {(k[0], k[1]): box(cert['D'][k]) for k in ('MM', 'Mm', 'mM', 'mm')}
    DR = {t: box(cert['DR'][t]) for t in 'Mm'}
    return Fr(cert['p']), U, D, DR


def check(p, U, D, DR, eta=eta_true, verbose=True, tag=''):
    C = Checker(p, eta)
    opp = lambda t: 'm' if t == 'M' else 'M'
    res = {'contain_ok': 0, 'contain_fail': 0, 'dom_ok': 0, 'dom_fail': 0}
    minslack = None
    # C0
    for b in list(U.values()) + list(D.values()) + list(DR.values()):
        for lo, hi in b:
            if not (0 <= lo <= hi):
                res['contain_fail'] += 1

    def rec(ok):
        res['contain_ok' if ok else 'contain_fail'] += 1
    try:
        prior = C.point(C.pi)
        for t in 'Mm':  # C1
            rec(C.inside(prior, U[t]))
        for tp in 'Mm':  # C2
            opts = [C.options(t, U) for t in others([tp])]
            for combo in product(*opts):
                rec(C.inside(C.mul(prior, *combo), U[tp]))
        for tp in 'Mm':  # C3
            pboxes = [D[(x, opp(tp))] for x in 'Mm'] + [DR[opp(tp)]]
            for tt in 'Mm':
                opts = [C.options(t, U) for t in others([tp, tt])]
                for pb in pboxes:
                    pm = C.msg(pb, tp, 1)
                    for combo in product(*opts):
                        rec(C.inside(C.mul(prior, pm, *combo), D[(tp, tt)]))
        root_prior = C.point([0] + C.pi[1:])
        for tt in 'Mm':  # C4
            opts = [C.options(t, U) for t in others([tt])]
            for combo in product(*opts):
                rec(C.inside(C.mul(root_prior, *combo), DR[tt]))
        # C5
        for tp in 'Mm':
            kids = others([tp])
            phi = {(t, a): sum(C.pi[j] for j, b in enumerate(STATES) if C.f(t, a, b) == 1)
                   for t in 'Mm' for a in STATES}
            for pb in [D[(x, opp(tp))] for x in 'Mm'] + [DR[opp(tp)]]:
                for h in C.corners(pb):
                    w = [C.pi[i] * sum(h[j] for j, g in enumerate(STATES) if C.f(tp, a, g) == 1)
                         for i, a in enumerate(STATES)]
                    Z = sum(w)
                    law = {}
                    for x in product((0, 1), repeat=3):
                        law[x] = sum(w[i] / Z * _prod(phi[(kids[k], a)] if x[k] else 1 - phi[(kids[k], a)]
                                                      for k in range(3)) for i, a in enumerate(STATES))
                    for A in UP3:
                        s = sum(law[x] for x in A) - pi_r(A, C.r)
                        res['dom_ok' if s > 0 else 'dom_fail'] += 1
                        minslack = s if minslack is None or s < minslack else minslack
        # C6
        rootok = (1 - (1 - p) ** 2) >= C.r
        res['dom_ok' if rootok else 'dom_fail'] += 1
        w = [Fr(0)] + C.pi[1:]
        Z = sum(w)
        kids = ['M', 'M', 'm', 'm']
        law = {}
        for x in product((0, 1), repeat=4):
            law[x] = sum(w[i] / Z * _prod(
                (lambda ph: ph if x[k] else 1 - ph)(sum(C.pi[j] for j, b in enumerate(STATES) if C.f(kids[k], a, b)))
                for k in range(4)) for i, a in enumerate(STATES))
        rootmin = None
        for A in UP4:
            s = sum(law[x] for x in A) - pi_r(A, C.r)
            res['dom_ok' if s > 0 else 'dom_fail'] += 1
            rootmin = s if rootmin is None or s < rootmin else rootmin
    except ValueError as e:
        res['contain_fail'] += 1
        rootmin = None
        if verbose:
            print(f'  {tag} error: {e}')
    good = res['contain_fail'] == 0 and res['dom_fail'] == 0
    if verbose:
        print(f'  {tag} p = {p} (1-p = {float(1 - p):.6f}): containments {res["contain_ok"]} ok / '
              f'{res["contain_fail"]} fail; domination inequalities {res["dom_ok"]} ok / {res["dom_fail"]} fail; '
              f'min non-root slack {float(minslack) if minslack is not None else "n/a"}; root min slack '
              f'{float(rootmin) if rootmin is not None else "n/a"} => {"PASS" if good else "FAIL"}')
    return good, res


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else __file__.rsplit('/', 1)[0] + \
        '/../findings/F01_full-history-bound-0556788/certified_boxes_0556788.json'
    with open(path) as fh:
        doc = json.load(fh)
    print(f'certificate file: {path}')
    allgood = True
    print('== certificates (each must PASS) ==')
    certs = [parse(c) for c in doc['certificates']]
    for p, U, D, DR in certs:
        g, _ = check(p, U, D, DR, tag='[cert]')
        allgood &= g
        if g:
            print(f'  => CERTIFIED: p_c^site(Z^2) >= {1 - p} = {float(1 - p):.6f} (given PROOF_reduction.md)')
    print('== negative controls (each must FAIL) ==')
    nc_ok = 0
    nc_tot = 0
    p0, U0, D0, DR0 = certs[0]
    g, _ = check(Fr(443211, 10 ** 6), U0, D0, DR0, tag='[NC1 cert boxes at 1-p=0.556789]')
    nc_tot += 1; nc_ok += (not g)
    for c in doc.get('negative_controls', []):
        p, U, D, DR = parse(c)
        g, _ = check(p, U, D, DR, tag='[NC2 stored best-effort boxes]')
        nc_tot += 1; nc_ok += (not g)
    # NC3: shrink each coordinate of each box by 1% of its width from above, and separately from below
    nshr = nfail = 0
    for name, store in (('U', U0), ('D', D0), ('DR', DR0)):
        for key in list(store):
            for i in range(3):
                lo, hi = store[key][i]
                if lo == hi:
                    continue
                for side in (0, 1):
                    new = [iv[:] for iv in store[key]]
                    d = (hi - lo) / 100
                    new[i] = [lo, hi - d] if side == 0 else [lo + d, hi]
                    mod = dict(store); mod[key] = new
                    args = {'U': U0, 'D': D0, 'DR': DR0}
                    args[name] = mod
                    g, _ = check(p0, args['U'], args['D'], args['DR'], verbose=False)
                    nshr += 1; nfail += (not g)
    print(f'  [NC3 shrunken boxes] {nfail} of {nshr} single-coordinate 1% shrinkings FAIL '
          f'(the rest have slack in that coordinate)')
    nc_tot += 1; nc_ok += (nfail >= 1)
    g, _ = check(p0, U0, D0, DR0, eta=eta_wrong, tag='[NC4 adjacency without diagonal]')
    nc_tot += 1; nc_ok += (not g)
    print(f'negative controls behaving as expected: {nc_ok} of {nc_tot}')
    allgood &= (nc_ok == nc_tot)
    print('OVERALL:', 'ALL CHECKS PASSED' if allgood else 'SOMETHING FAILED')
    return 0 if allgood else 1


if __name__ == '__main__':
    sys.exit(main())
