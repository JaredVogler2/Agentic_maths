"""A1: the van den Berg-Ermakov growth-process comparison with the FULL exploration history (no conditioning-out).

Observation (ours, to be audited): in the vdBE growth process every vertex receives a xi-value exactly once, through
the edge to its parent, so the whole history is the set of values eta(e) on the edges e of the exploration tree.
The eps-variables are independent and each eta(e) depends on the two endpoint eps's, so the factor graph of the
history is a TREE and P(eps(b2) | history) is given exactly by belief propagation.  The children of the selected
vertex b2 are fresh (never touched), so the conditional law of their eta's is sum_beta P(eps(b2)=beta|hist) nu_beta.
We over-approximate the set of all reachable beliefs by boxes in ratio coordinates (ratios to state '11'),
compute a post-fixed point, and check stochastic domination of pi_{1-p} at every box corner (the domination
constraints are linear in the unnormalised belief of the parent c, so corners suffice).

Slots of a vertex v: 'M1','M2' (neighbours v+e1, v+e2: v is their min) and 'm1','m2' (v-e1, v-e2: v is their max).
Swapping e1<->e2 is a symmetry of L, so only slot TYPES ('M' or 'm') matter.
"""
import sys
from fractions import Fraction as F
from itertools import product
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import STATES, eta, prior, upsets, prod_prob

IDX = {s: i for i, s in enumerate(STATES)}  # 00,10,01,11
SLOTS = ['M1', 'M2', 'm1', 'm2']
TYPE = {'M1': 'M', 'M2': 'M', 'm1': 'm', 'm2': 'm'}


def factor(alpha, beta, slot_type, obs):
    """1 if eta of the edge between v (state alpha) and its neighbour in a slot of type slot_type (state beta)
    equals obs. Slot type 'M' means the neighbour is the max endpoint."""
    e = eta(alpha, beta) if slot_type == 'M' else eta(beta, alpha)
    return 1 if e == obs else 0


# ---- box arithmetic: a box is a list of 4 intervals [lo,hi] for g(s)/g('11'); entry 3 is [1,1] ----
def point(vec):
    return [[vec[i] / vec[3], vec[i] / vec[3]] for i in range(4)]


def corners(box):
    for c in product(*[(iv[0], iv[1]) if iv[0] != iv[1] else (iv[0],) for iv in box]):
        yield c


def message(box, slot_type, obs):
    """Message to v from the neighbour in slot of slot_type, whose belief (excluding this edge) lies in box.
    m(alpha) = sum_beta factor * g(beta).  Returns a box of ratios m(alpha)/m('11')."""
    lo = [None] * 4
    hi = [None] * 4
    for g in corners(box):
        m = [sum(factor(a, b, slot_type, obs) * g[IDX[b]] for b in STATES) for a in STATES]
        assert m[3] > 0
        for i in range(4):
            r = m[i] / m[3]
            lo[i] = r if lo[i] is None or r < lo[i] else lo[i]
            hi[i] = r if hi[i] is None or r > hi[i] else hi[i]
    return [[lo[i], hi[i]] for i in range(4)]


def mul(b1, b2):
    return [[b1[i][0] * b2[i][0], b1[i][1] * b2[i][1]] for i in range(4)]


def hull(boxes):
    return [[min(b[i][0] for b in boxes), max(b[i][1] for b in boxes)] for i in range(4)]


def contains(big, small):
    return all(big[i][0] <= small[i][0] and small[i][1] <= big[i][1] for i in range(4))


def opp(t):
    return 'm' if t == 'M' else 'M'


class Model:
    """U[t]: belief of a vertex whose PARENT is in a slot of type t, from its own children only (box).
    D[(tp, tt)]: belief of a processed vertex whose parent is in a slot of type tp, excluding the child in a target
    slot of type tt (tp, tt in slots that are distinct), including the parent message and the other children.
    DR[tt]: same for the root (no parent; eps(root) != 00 by definition of the start)."""

    def __init__(self, p):
        self.p = p
        pr = prior(p)
        self.prior_vec = [pr[s] for s in STATES]
        self.prior = point(self.prior_vec)
        self.U = {'M': self.prior, 'm': self.prior}
        pvec_root = list(self.prior_vec)
        pvec_root[0] = 0 * pvec_root[0]
        self.prior_root = point(pvec_root)
        self.D = {}
        for tp in 'Mm':
            for tt in 'Mm':
                self.D[(tp, tt)] = None
        self.DR = {'M': None, 'm': None}

    def child_options(self, slot_type):
        """Possible message boxes from a non-parent, non-target neighbour in a slot of slot_type."""
        one = [[1, 1]] * 4
        # child x in slot of type 'M' of v has v in x's slot of type 'm' -> x's parent slot type is 'm'
        Ux = self.U[opp(slot_type)]
        return [one, message(self.prior, slot_type, 0), message(Ux, slot_type, 1)]

    def other_children_box(self, slots):
        boxes = [[[1, 1]] * 4]
        for s in slots:
            opts = self.child_options(TYPE[s])
            boxes = [mul(b, o) for b in boxes for o in opts]
        return hull(boxes)

    def step(self, pure=False):
        newU = {}
        for tpar in 'Mm':
            psl = 'M1' if tpar == 'M' else 'm1'
            others = [s for s in SLOTS if s != psl]
            img = mul(self.prior, self.other_children_box(others))
            newU[tpar] = img if pure else hull([self.U[tpar], img])
        newD = {}
        for tpar in 'Mm':
            psl = 'M1' if tpar == 'M' else 'm1'
            # parent message: parent d sits in slot psl of v; v sits in slot of type opp(tpar) of d,
            # so d's D-type has target type opp(tpar); d's own parent type is free (either, or d is root).
            pboxes = [self.D[(t2, opp(tpar))] for t2 in 'Mm' if self.D[(t2, opp(tpar))] is not None]
            if self.DR[opp(tpar)] is not None:
                pboxes.append(self.DR[opp(tpar)])
            if not pboxes:
                continue
            pmsg = message(hull(pboxes), TYPE[psl], 1)
            for tt in 'Mm':
                cands = [s for s in SLOTS if s != psl and TYPE[s] == tt]
                tsl = cands[0]
                others = [s for s in SLOTS if s not in (psl, tsl)]
                b = mul(mul(self.prior, pmsg), self.other_children_box(others))
                old = self.D[(tpar, tt)]
                newD[(tpar, tt)] = b if (old is None or pure) else hull([old, b])
        newDR = {}
        for tt in 'Mm':
            tsl = 'M1' if tt == 'M' else 'm1'
            others = [s for s in SLOTS if s != tsl]
            b = mul(self.prior_root, self.other_children_box(others))
            old = self.DR[tt]
            newDR[tt] = b if (old is None or pure) else hull([old, b])
        return newU, newD, newDR

    def iterate(self, n=200, tol=1e-13, verbose=False):
        for it in range(n):
            U, D, DR = self.step()
            change = 0
            for k in U:
                change = max(change, max(abs(U[k][i][j] - self.U[k][i][j]) for i in range(4) for j in range(2)))
            for k in D:
                if self.D.get(k) is None:
                    change = 1
                else:
                    change = max(change, max(abs(D[k][i][j] - self.D[k][i][j]) for i in range(4) for j in range(2)))
            self.U.update(U)
            self.D.update(D)
            self.DR.update(DR)
            if verbose:
                print(it, float(change))
            if change < tol and it > 3:
                return it
        return n

    def parent_boxes(self, tt):
        bs = [self.D[(t2, tt)] for t2 in 'Mm' if self.D.get((t2, tt)) is not None]
        if self.DR[tt] is not None:
            bs.append(self.DR[tt])
        return bs


UPS3 = upsets(3)
UPS4 = upsets(4)


def child_law_check(p, hbox, ctype, ups=UPS3):
    """b2 sits in slot of type ctype of its parent c (ctype 'M': b2 = c + e_i, so c is in b2's 'm' slot).
    hbox: box of c's belief excluding the edge to b2.  Children of b2: its 3 non-parent slots.
    Returns min slack over corners x up-sets, and counts."""
    q = 1 - p
    r = 1 - p
    pr = prior(p)
    pslot_type_of_b2 = opp(ctype)  # type of the slot of b2 containing c
    psl = 'M1' if pslot_type_of_b2 == 'M' else 'm1'
    kids = [s for s in SLOTS if s != psl]
    worst = None
    n = 0
    for h in corners(hbox):
        # posterior of b2
        w = {}
        for b in STATES:
            w[b] = pr[b] * sum(factor(b, g, TYPE[psl], 1) * h[IDX[g]] for g in STATES)
        Z = sum(w.values())
        # child marginal probabilities given eps(b2)=b: fresh child state ~ prior
        law = {}
        for b in STATES:
            if w[b] == 0:
                continue
            probs = [sum(pr[a] * factor(b, a, TYPE[s], 1) for a in STATES) for s in kids]
            for x in product((0, 1), repeat=3):
                law[x] = law.get(x, 0) + w[b] / Z * prod_prob([x], probs)
        for A in ups:
            n += 1
            s = sum(law[x] for x in A) - prod_prob(A, [r] * 3)
            if worst is None or s < worst[0]:
                worst = (s, h, A)
    return worst, n


def root_check(p):
    pr = prior(p)
    w = {b: (pr[b] if b != '00' else 0) for b in STATES}
    Z = sum(w.values())
    law = {}
    for b in STATES:
        if w[b] == 0:
            continue
        probs = [sum(pr[a] * factor(b, a, TYPE[s], 1) for a in STATES) for s in SLOTS]
        for x in product((0, 1), repeat=4):
            law[x] = law.get(x, 0) + w[b] / Z * prod_prob([x], probs)
    worst = min(sum(law[x] for x in A) - prod_prob(A, [1 - p] * 4) for A in UPS4)
    return worst, len(UPS4)


def bound_holds(p, verbose=False):
    m = Model(p)
    its = m.iterate()
    tot = 0
    worst = None
    for ctype in 'Mm':
        hb = hull(m.parent_boxes(ctype))
        wv, n = child_law_check(p, hb, ctype)
        tot += n
        if worst is None or wv[0] < worst[0]:
            worst = (wv[0], ctype, hb)
    rw, n = root_check(p)
    tot += n
    if verbose:
        print(f'p={float(p):.6f} iters={its} worst slack={float(worst[0]):.3e} (ctype {worst[1]}) root slack={float(rw):.3e}'
              f' checked={tot}')
        print('   parent box (ratios 00,10,01 to 11):', [[float(a), float(b)] for a, b in worst[2][:3]])
    return worst[0] >= 0 and rw >= 0, m


if __name__ == '__main__':
    for p in [0.4439170868, 0.444, 0.440, 0.435, 0.43, 0.42]:
        bound_holds(p, verbose=True)
    lo, hi = 0.40, 0.4439170868
    for _ in range(40):
        mid = (lo + hi) / 2
        if bound_holds(mid)[0]:
            hi = mid
        else:
            lo = mid
    print(f'float critical p for full-history box method: {hi:.10f} => candidate lower bound {1 - hi:.10f}')
