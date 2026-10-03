"""A2b: run the A2 certification loop and WRITE the exact rational boxes to a JSON certificate file.

The float fixed point and the widening loop are heuristics; only the written boxes matter. They are re-checked by
../verification/check_boxes_exact.py, which reads only the JSON file and shares no code with work/.
Usage: python3 A2b_export_boxes.py OUT.json   (writes certificates for p = 443212/10^6 and 44322/10^5, plus the
       best-effort boxes for the negative control p = 443211/10^6, which must FAIL the checker)
"""
import sys, json, math
from fractions import Fraction as F
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from A1_tree_bp_box import Model, contains


def build(num, den, eps=F(1, 10 ** 6)):
    p = F(num, den)
    mf = Model(float(p))
    mf.iterate(n=500, tol=1e-15)
    m = Model(p)
    DEN = 2 ** 64

    def rnd(box):
        return [[F(math.floor(a * DEN), DEN), F(math.ceil(b * DEN), DEN)] if i < 3 else [F(1), F(1)]
                for i, (a, b) in enumerate(box)]

    def init(box):
        return rnd([[F(a) * (1 - eps), F(b) * (1 + eps)] if i < 3 else [1, 1] for i, (a, b) in enumerate(box)])

    def widen(big, img):
        out = []
        for i in range(4):
            a, b = big[i]
            c, d = img[i]
            lo = a if c >= a else c - 3 * (a - c)
            hi = b if d <= b else d + 3 * (d - b)
            out.append([max(lo, F(0)), hi])
        return rnd(out)
    m.U = {k: init(v) for k, v in mf.U.items()}
    m.D = {k: init(v) for k, v in mf.D.items()}
    m.DR = {k: init(v) for k, v in mf.DR.items()}
    for _ in range(200):
        U, D, DR = m.step(pure=True)
        if all(contains(m.U[k], U[k]) for k in U) and all(contains(m.D[k], D[k]) for k in D) \
                and all(contains(m.DR[k], DR[k]) for k in DR):
            break
        m.U = {k: widen(m.U[k], U[k]) for k in U}
        m.D = {k: widen(m.D[k], D[k]) for k in D}
        m.DR = {k: widen(m.DR[k], DR[k]) for k in DR}
    s = lambda box: [[str(a), str(b)] for a, b in box[:3]]
    return {'p': str(p),
            'U': {t: s(m.U[t]) for t in 'Mm'},
            'D': {tp + tt: s(m.D[(tp, tt)]) for tp in 'Mm' for tt in 'Mm'},
            'DR': {t: s(m.DR[t]) for t in 'Mm'}}


if __name__ == '__main__':
    out = sys.argv[1]
    doc = {
        'description': 'Exact rational box certificate for p_c^site(Z^2) >= 1-p (PS-L046 F01). Coordinates: for a '
                       'belief vector g on states (00,10,01,11) [s0 = lower copy (v,0), s1 = upper copy (v,1)], the box '
                       'bounds the ratios g(00)/g(11), g(10)/g(11), g(01)/g(11). Keys: U[t] = subtree belief of a '
                       'vertex whose parent sits in a slot of type t; D[tp+tt] = belief of a processed non-root '
                       'vertex with parent slot type tp, excluding its child in a slot of type tt; DR[tt] = same for '
                       'the root. Slot type M: the neighbour is the max endpoint (v+e_i); m: the neighbour is v-e_i. '
                       'See ../PROOF_reduction.md section 5.',
        'certificates': [build(443212, 10 ** 6), build(44322, 10 ** 5)],
        'negative_controls': [dict(build(443211, 10 ** 6), expected='FAIL',
                                   note='best-effort boxes from the same procedure at 1-p = 0.556789; the method '
                                        'optimum is 0.5567880904, so domination must fail')],
    }
    with open(out, 'w') as f:
        json.dump(doc, f, indent=1)
    print('wrote', out)
