#!/usr/bin/env python3
"""Definition-level stable-matching counters (standard library only).

Written independently of the C search code in work/.  Two algorithms:

  count_brute(MP, WP)    : enumerate all n! perfect matchings, test every man-woman
                           pair for blocking directly from the definition.
  count_lattice(MP, WP)  : Gale-Shapley man-optimal matching, then breadth-first
                           exploration of the stable-matching lattice by eliminating
                           exposed rotations (Irving-Leather / Gusfield-Irving).
                           Every matching reached is re-checked for stability.

Instance format (plain text, 1-indexed, '#' comments allowed):
    n
    n lines: man i's preference list over women, best first
    n lines: woman j's preference list over men, best first

Definition: a perfect matching mu is stable iff there is no pair (m, w) with
m preferring w to mu(m) and w preferring m to mu^{-1}(w).
"""
import itertools
import sys


def read_instance(path):
    toks = []
    with open(path) as f:
        for line in f:
            line = line.split('#', 1)[0]
            toks.extend(int(t) for t in line.split())
    n = toks[0]
    body = toks[1:]
    assert len(body) == 2 * n * n, f"expected {2*n*n} entries, got {len(body)}"
    MP = [[x - 1 for x in body[i * n:(i + 1) * n]] for i in range(n)]
    WP = [[x - 1 for x in body[n * n + i * n:n * n + (i + 1) * n]] for i in range(n)]
    validate(MP, WP)
    return MP, WP


def validate(MP, WP):
    n = len(MP)
    assert len(WP) == n
    for L in MP + WP:
        assert sorted(L) == list(range(n)), f"not a permutation: {L}"


def ranks(P):
    n = len(P)
    R = [[0] * n for _ in range(n)]
    for a in range(n):
        for k, b in enumerate(P[a]):
            R[a][b] = k
    return R


def is_stable(MP, WP, match):
    """match[m] = woman.  Checks every pair (m, w) from the definition."""
    n = len(MP)
    MR, WR = ranks(MP), ranks(WP)
    husband = [None] * n
    for m, w in enumerate(match):
        assert husband[w] is None, "not a matching"
        husband[w] = m
    for m in range(n):
        for w in range(n):
            if MR[m][w] < MR[m][match[m]] and WR[w][m] < WR[w][husband[w]]:
                return False
    return True


def count_brute(MP, WP):
    n = len(MP)
    MR, WR = ranks(MP), ranks(WP)
    cnt = 0
    for perm in itertools.permutations(range(n)):
        husband = [0] * n
        for m, w in enumerate(perm):
            husband[w] = m
        ok = True
        for m in range(n):
            pm = MR[m][perm[m]]
            rm = MR[m]
            for w in range(n):
                if rm[w] < pm and WR[w][m] < WR[w][husband[w]]:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            cnt += 1
    return cnt


def gale_shapley(MP, WP):
    n = len(MP)
    WR = ranks(WP)
    nxt = [0] * n
    husband = [-1] * n
    free = list(range(n))
    while free:
        m = free.pop()
        w = MP[m][nxt[m]]
        nxt[m] += 1
        h = husband[w]
        if h == -1:
            husband[w] = m
        elif WR[w][m] < WR[w][h]:
            husband[w] = m
            free.append(h)
        else:
            free.append(m)
    match = [0] * n
    for w, m in enumerate(husband):
        match[m] = w
    return match


def exposed_rotations(MP, WP, match, WR, MR):
    """Rotations exposed in a stable matching (Gusfield-Irving def.).
    s(m) = first woman w after match[m] on m's list who prefers m to her partner;
    next(m) = husband of s(m).  Rotations are the cycles of next restricted to men
    for which s(m) exists."""
    n = len(MP)
    husband = [0] * n
    for m, w in enumerate(match):
        husband[w] = m
    nxt = {}
    for m in range(n):
        k = MR[m][match[m]] + 1
        while k < n:
            w = MP[m][k]
            if WR[w][m] < WR[w][husband[w]]:
                nxt[m] = husband[w]
                break
            k += 1
    rots = []
    seen = set()
    for start in nxt:
        if start in seen:
            continue
        path = []
        pos = {}
        m = start
        while m in nxt and m not in seen and m not in pos:
            pos[m] = len(path)
            path.append(m)
            m = nxt[m]
        if m in pos:
            cyc = path[pos[m]:]
            rots.append(cyc)
        seen.update(path)
    return rots, nxt


def eliminate(match, cyc, nxt):
    new = list(match)
    for m in cyc:
        new[m] = match[nxt[m]]
    return new


def count_lattice(MP, WP, return_all=False):
    MR, WR = ranks(MP), ranks(WP)
    m0 = tuple(gale_shapley(MP, WP))
    assert is_stable(MP, WP, m0)
    seen = {m0}
    stack = [m0]
    while stack:
        cur = stack.pop()
        rots, nxt = exposed_rotations(MP, WP, cur, WR, MR)
        for cyc in rots:
            new = tuple(eliminate(cur, cyc, nxt))
            if new not in seen:
                assert is_stable(MP, WP, new), "rotation elimination gave unstable matching"
                seen.add(new)
                stack.append(new)
    return (len(seen), seen) if return_all else len(seen)


# ---- converters for formats used in OEIS ----

def from_latin(L):
    """A351413 convention: L[m][w] = man m's rank of w (1..n); woman w ranks m n+1-L[m][w]."""
    n = len(L)
    MP = [sorted(range(n), key=lambda w: L[m][w]) for m in range(n)]
    WP = [sorted(range(n), key=lambda m: n + 1 - L[m][w]) for w in range(n)]
    validate(MP, WP)
    return MP, WP


def from_pair_table(T):
    """Ong et al. 2025 convention: T[m][w] = (man m's rank of w, w's rank of m)."""
    n = len(T)
    MP = [sorted(range(n), key=lambda w: T[m][w][0]) for m in range(n)]
    WP = [sorted(range(n), key=lambda m: T[m][w][1]) for w in range(n)]
    validate(MP, WP)
    return MP, WP


def write_instance(path, MP, WP, comment=""):
    n = len(MP)
    with open(path, "w") as f:
        for c in comment.splitlines():
            f.write(f"# {c}\n")
        f.write(f"{n}\n")
        for L in MP:
            f.write(" ".join(str(x + 1) for x in L) + "\n")
        for L in WP:
            f.write(" ".join(str(x + 1) for x in L) + "\n")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        MP, WP = read_instance(p)
        n = len(MP)
        c2 = count_lattice(MP, WP)
        c1 = count_brute(MP, WP) if n <= 9 else None
        print(f"{p}: n={n} brute={c1} lattice={c2}")
