#!/usr/bin/env python3
"""R3: Deutsch's involution on Dyck paths and the product map Pi(p,q) = (phi(p), rev(phi(q)))
in the height picture (statlib.py).  EXPERIMENTAL.

Paths are height sequences h (h_1 = 0, 0 <= h_{i+1} <= h_i + 1); as words: U at each h_i.
Deutsch: phi(empty) = empty, phi(U A D B) = U phi(B) D phi(A)  (first-return decomposition);
it exchanges (#returns, first-peak height) and (#double rises, #valleys).
"""
import sys
from functools import lru_cache
from collections import Counter


def h2w(h):
    """height sequence -> word over 'UD'"""
    w = []
    for i, v in enumerate(h):
        if i:
            w.extend('D' * (h[i - 1] + 1 - v))
        w.append('U')
    w.extend('D' * (h[-1] + 1 if h else 0))
    return ''.join(w)


def w2h(w):
    h = []
    cur = 0
    for c in w:
        if c == 'U':
            h.append(cur)
            cur += 1
        else:
            cur -= 1
    return tuple(h)


@lru_cache(maxsize=None)
def phi_w(w):
    if not w:
        return ''
    # first return
    d = 0
    for i, c in enumerate(w):
        d += 1 if c == 'U' else -1
        if d == 0:
            break
    A, B = w[1:i], w[i + 1:]
    return 'U' + phi_w(B) + 'D' + phi_w(A)


def rev_w(w):
    return ''.join('U' if c == 'D' else 'D' for c in reversed(w))


def phi(h):
    return w2h(phi_w(h2w(h)))


def rphi(h):
    return w2h(rev_w(phi_w(h2w(h))))


if __name__ == "__main__":
    sys.path.insert(0, __file__.rsplit('/', 1)[0])
    import wframe as W
    from statlib import gog_heights, mo_heights, feats
    from offset import dyck, ret, fph
    for L in range(1, 9):
        for h in dyck(L):
            assert w2h(h2w(h)) == h and phi(phi(h)) == h
            assert (ret(phi(h)), fph(phi(h))) == (fph(h), ret(h))
    print("phi: involution, exchanges (ret, fph): ok for L <= 8")
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    for n in range(3, N + 1):
        Ms = set(mo_heights(R) for R in W.gen_mo_w(n, 2))
        cnt = Counter()
        img = Counter()
        for R in W.gen_gog_w(n, 2):
            p, q = gog_heights(R)
            b, a = phi(p), rphi(q)
            inM = (b, a) in Ms
            fg = feats(p, q)
            fm = feats(b, a)
            u3 = fg['X.eq1'] == fm['L.last']
            cnt[(inM, u3)] += 1
            if inM:
                img[(b, a)] += 1
        print(n, sorted(cnt.items()), "injective on good:", all(v == 1 for v in img.values()), flush=True)
