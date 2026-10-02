"""Fine-level gadgets for the blow-up construction (MPS open problem (1)).

Coordinates: K blocks of size t (t odd, gcd(t,6)=1), N = K*t + 1, points 1..K*t.
Block b (0 <= b < K) is [b*t+1, b*t+t].  h = (t-1)/2.  Offsets j in [0, t).
Every gadget returns a list of classes; a class is a list of points (an arithmetic progression).
Moduli of a gadget built on block difference c lie in I(c) = [c*t-h, c*t+h].
"""


def h_of(t):
    return (t - 1) // 2


def pi_z(j, t):
    """Orthomorphism used by Z-type pair blocks: j -> (2j+1) mod t."""
    return (2 * j + 1) % t


def po_z(X, Y, t, K):
    """Pair block, Z-type: needs Y >= 2X+1 and 2Y-X >= K+1."""
    return [[X * t + 1 + j, Y * t + 1 + pi_z(j, t)] for j in range(t)]


def mirror(classes, t, K):
    N = K * t + 1
    return [sorted(N - p for p in c) for c in classes]


def po_w(X, Y, t, K):
    """Pair block, W-type (mirror of a Z-type block): needs 2Y-X >= K and Y >= 2X+2."""
    return mirror(po_z(K - 1 - Y, K - 1 - X, t, K), t, K)


def tq(S, D, t, K):
    """Queens triple block: middles = block S, firsts = block S-D, moduli I(D),
    thirds smeared over blocks S+D-1, S+D, S+D+1.
    Needs 2D >= S+1, S+2D >= K+1, S+D <= K-2, S >= D."""
    h = h_of(t)
    out = []
    for j in range(t):
        d = D * t - h + j
        s = S * t + 1 + (2 * j) % t
        out.append([s - d, s, s + d])
    return out


def tq_third_offsets(t):
    """Offsets o (relative to the start of block S+D) of the thirds of tq(S,D): o in [-h, 2t-3-h]."""
    h = h_of(t)
    res = []
    for j in range(t):
        s_off = (2 * j) % t
        d_off = -h + j
        # third = (S+D)t + 1 + s_off + d_off  -> offset o = s_off + d_off
        res.append(s_off + d_off)
    return res


def chain_pieces(t):
    """Split the residues of the thirds offsets into P_low (o<0), P_mid (0<=o<t), P_high (o>=t),
    returned as sets of in-block offsets (0..t-1)."""
    lo, mid, hi = set(), set(), set()
    for o in tq_third_offsets(t):
        if o < 0:
            lo.add(o + t)
        elif o < t:
            mid.add(o)
        else:
            hi.add(o - t)
    assert len(lo) + len(mid) + len(hi) == t and not (lo & mid) and not (lo & hi) and not (mid & hi)
    return lo, mid, hi


def split_po_z(X, Y1, R1, Y2, t, K):
    """Low block X paired with offsets R1 of block Y1 and the complementary offsets of block Y2,
    via j -> pi_z(j).  Needs the Z-type conditions for (X,Y1) and (X,Y2)."""
    out = []
    for j in range(t):
        o = pi_z(j, t)
        Y = Y1 if o in R1 else Y2
        out.append([X * t + 1 + j, Y * t + 1 + o])
    return out


def check(classes, n, minmod=2):
    """Literal IRDCS check of [1,n]: exact partition, each class a full residue class
    with >= 2 points, distinct moduli >= minmod.  Returns (ok, message, min modulus)."""
    seen = [0] * (n + 1)
    mods = set()
    for c in classes:
        c = sorted(c)
        if len(c) < 2:
            return False, 'class with <2 points %r' % c, None
        d = c[1] - c[0]
        if d < minmod:
            return False, 'modulus %d < %d' % (d, minmod), None
        if any(c[i + 1] - c[i] != d for i in range(len(c) - 1)):
            return False, 'not an AP %r' % c, None
        if c[0] - d >= 1 or c[-1] + d <= n or c[0] < 1 or c[-1] > n:
            return False, 'not a full residue class in [1,n]: %r' % c, None
        if d in mods:
            return False, 'repeated modulus %d' % d, None
        mods.add(d)
        for p in c:
            if seen[p]:
                return False, 'point %d covered twice' % p, None
            seen[p] = 1
    if not all(seen[1:]):
        miss = [p for p in range(1, n + 1) if not seen[p]]
        return False, 'uncovered points, e.g. %r (%d total)' % (miss[:10], len(miss)), None
    return True, 'ok', min(mods)


def tr(S, D, t, K):
    """Reversed queens triple block: middles = block S, thirds = block S+D (exact), moduli I(D),
    firsts smeared over blocks S-D-1, S-D, S-D+1 with the same piece pattern as tq thirds.
    Needs S >= D+1, 2D >= S+2, S+D <= K-1, S+2D >= K+1."""
    h = h_of(t)
    out = []
    for j in range(t):
        d = D * t + h - j
        s = S * t + 1 + (2 * j) % t
        out.append([s - d, s, s + d])
    return out


def split_src_z(Xs, Rs, Y, t, K):
    """High block Y paired with low pieces: offset j of the low side lies in block Xs[b] when j in Rs[b]
    (Rs partition [0,t)); pairs (X t+1+j, Y t+1+pi_z(j)).  Needs Z-type conditions for every (Xs[b], Y)."""
    out = []
    for j in range(t):
        b = [i for i, R in enumerate(Rs) if j in R][0]
        out.append([Xs[b] * t + 1 + j, Y * t + 1 + pi_z(j, t)])
    return out


def qq(S, D, t, K):
    """Queens quadruple block: firsts = block S-D, seconds = block S (exact), moduli I(D);
    thirds smeared (A pattern) over S+D-1..S+D+1, fourths smeared (C pattern) over S+2D-1..S+2D+1.
    Needs 2D >= S+1, S >= D, S+2D <= K-2, S+3D >= K+2."""
    h = h_of(t)
    out = []
    for j in range(t):
        d = D * t - h + j
        s = S * t + 1 + (2 * j) % t
        out.append([s - d, s, s + d, s + 2 * d])
    return out


def pieces_C(t):
    h = h_of(t)
    lo, mid, hi = set(), set(), set()
    for j in range(t):
        o = (2 * j) % t + 2 * j - 2 * h
        (lo.add(o + t) if o < 0 else mid.add(o) if o < t else hi.add(o - t))
    assert len(lo) + len(mid) + len(hi) == t
    return lo, mid, hi
