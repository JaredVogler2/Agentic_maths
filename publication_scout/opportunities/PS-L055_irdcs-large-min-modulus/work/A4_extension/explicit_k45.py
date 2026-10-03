"""Explicit IRDCS of [1, 45t] with minimum modulus (23t+1)/2, for every t >= 5 with gcd(t, 6) = 1.

Self-contained (standard library only; no solver).  This is the construction of
research/P05_MPS1_CONSTRUCTION_2026-10-02.md:
  * 45 blocks of t points, block b = [b t + 1, b t + t];  h = (t - 1)/2;  N = 45 t + 1;
  * 13 pair blocks, 5 queens triple blocks, 1 run absorber (the coarse plan below);
  * a coarse object with block difference c contributes fine moduli filling I(c) = [c t - h, c t + h];
    the coarse differences used are exactly 12, 13, ..., 31, so the fine moduli are exactly [12t - h, 31t + h].

usage: python3 explicit_k45.py t [t ...]        prints a summary; --write DIR writes P05-format certificates.
"""
import sys, json, os

K = 45
PAIRS_Z = [(0, 31), (1, 29), (2, 32), (3, 25), (5, 28), (6, 26), (12, 41), (13, 30), (16, 42), (17, 44),
           (18, 43), (19, 40)]
PAIRS_W = [(9, 27)]
TRIPLES = [(20, 16), (21, 14), (22, 12), (23, 15), (24, 13)]   # (S, D): middles block S, firsts block S-D
RUN = (34, 38)          # thirds windows S+D of the five triple blocks: 36, 35, 34, 38, 37
ABSORBER_LOW = 14       # low blocks 14 and 15


def construct(t):
    assert t >= 5 and t % 2 == 1 and t % 3 != 0
    h = (t - 1) // 2
    N = K * t + 1
    pos = lambda b, o: b * t + 1 + o          # point with offset o in block b
    classes = []
    # Z-type pair blocks: j -> (2j+1) mod t
    for X, Y in PAIRS_Z:
        classes += [[pos(X, j), pos(Y, (2 * j + 1) % t)] for j in range(t)]
    # W-type pair blocks: mirror images of Z-type blocks
    for X, Y in PAIRS_W:
        X0, Y0 = K - 1 - Y, K - 1 - X
        classes += [sorted([N - pos(Y0, (2 * j + 1) % t), N - pos(X0, j)]) for j in range(t)]
    # queens triple blocks: modulus D t - h + j, middle S t + 1 + (2j mod t)
    thirds = set()
    for S, D in TRIPLES:
        for j in range(t):
            d = D * t - h + j
            s = pos(S, (2 * j) % t)
            classes.append([s - d, s, s + d])
            thirds.add(s + d)
    # run absorber: low blocks X, X+1 (relative x in [0,2t)); free points of blocks s-1, s, e, e+1
    s0, e0 = RUN
    X = ABSORBER_LOW
    if t % 6 == 1:
        cuts = [0, h, t, t + h + 1, 2 * t]
    else:
        cuts = [0, h + 1, t, t + h, 2 * t]
    sigma = {}
    for a, b in zip(cuts, cuts[1:]):
        for x in range(a, b):
            sigma[x] = a + b - 1 - x
    # B = ([0,t) \ lo) u (hi + t) relative to block s0-1;  T' = lo u (([0,t) \ hi) + t) relative to block e0
    if t % 6 == 1:
        k = (t - 1) // 6
        lo = {h + 1 + 3 * i for i in range(k)}
        hi = {1 + 3 * i for i in range(k)}
    else:
        k = (t - 5) // 6
        lo = {h + 1 + 3 * i for i in range(k + 1)}
        hi = {3 * i for i in range(k + 1)}
    # the closed forms must agree with the definition via the thirds offsets o_j = (2j mod t) + j - h
    o = [(2 * j) % t + j - h for j in range(t)]
    assert lo == {x + t for x in o if x < 0} and hi == {x - t for x in o if x >= t}
    B = {y for y in range(t) if y not in lo} | {y + t for y in hi}
    for x in range(2 * t):
        y = sigma[x]
        if y in B:
            target = pos(s0 - 1, 0) + y
        else:
            target = pos(e0, 0) + y
        classes.append([pos(X, 0) + x, target])
    return classes, thirds, (lo, hi)


def check(classes, n):
    """Literal IRDCS check of [1, n]; returns the minimum modulus."""
    seen = bytearray(n + 1)
    mods = set()
    for c in classes:
        c = sorted(c)
        d = c[1] - c[0]
        assert len(c) >= 2 and d >= 2
        assert all(c[i + 1] - c[i] == d for i in range(len(c) - 1)), c
        assert 1 <= c[0] <= d and n - d < c[-1] <= n, c       # the class is a full residue class of [1, n]
        assert d not in mods, d
        mods.add(d)
        for p in c:
            assert not seen[p], p
            seen[p] = 1
    assert all(seen[1:]), 'not a cover'
    return min(mods), max(mods)


if __name__ == '__main__':
    args = sys.argv[1:]
    out = None
    if args and args[0] == '--write':
        out = args[1]
        args = args[2:]
        os.makedirs(out, exist_ok=True)
    for t in map(int, args):
        classes, thirds, _ = construct(t)
        n = K * t
        mn, mx = check(classes, n)
        h = (t - 1) // 2
        assert mn == 12 * t - h and mx == 31 * t + h and len(classes) == 20 * t
        print('t=%d n=%d classes=%d min modulus=%d (=(23t+1)/2) max modulus=%d ratio n/min=%.4f'
              % (t, n, len(classes), mn, mx, n / mn), flush=True)
        if out:
            cert = {'n': n, 'min_modulus': mn,
                    'classes': sorted(([min(c), c[1] - c[0]] for c in map(sorted, classes)), key=lambda x: x[1])}
            json.dump(cert, open(os.path.join(out, 'irdcs_n%d_t%d.json' % (n, t)), 'w'))

