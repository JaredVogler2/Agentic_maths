#!/usr/bin/env python3
"""Lemma-by-lemma check of PROOF_helix_family.md (PS-L041, F06) for k = 1..KMAX (default 40).

Self-contained: re-implements the swap schedule S_k from its definition (the rule of
work/A7_helix_family/helix_explicit.py, re-typed here, not imported) and checks every lemma of the
proof directly from the preference lists, using only the definitions of stability, s_M, next_M and
exposed rotation.  It does not use any existing counter.  Prints, per k, how many objects each lemma
was tested on.  Usage: python3 check_helix_proof_lemmas.py [KMAX] [--quick]

Lemma labels follow the proof:
  L1  closed forms of the slots C0_t, C1_s (men mu0/mu1, women nu)
  L2  all couples (slots) distinct  (CRT argument)
  L3  preference lists = partner sequences ordered by slot index (men ascending, women descending),
      lag-k men's partner sequence is all n women
  L4  person chains: each slot is consumed by the rotation that creates that person's next slot;
      steps are k (lag-k men), k+1 (lag-(k+1) men), alternating k / k+1 (women); all are H-relations
  L5  for an ideal I of H: M_I is a perfect matching (formula) and equals the matching obtained by
      applying the swaps of I in a linear-extension order
  L6  M_I is stable (blocking-pair test on all n^2 pairs)
  L7  exposed rotations of M_I (computed from definitions) are exactly rho_u, u minimal in [R]\\I;
      phi is non-increasing along next_M, strictly decreasing off these 2-cycles;
      eliminating rho_u gives M_{I+u}
  L8  M_emptyset: every man has his first choice; M_[R]: every woman has her first choice
  L9  type-1 predecessors of rho_u are exactly rho_{u-k}, rho_{u-k-1} (when >= 0); no type-2 label
      (each man in rho_u moves to the woman immediately after his current one on his list)
  L10 Hasse diagram (transitive reduction) of H: covers of t are exactly {t-k, t-k-1} (k >= 2)
  L11 (k <= 5) all ideals enumerated, full L5-L7 check on each, I -> M_I injective; (k <= 4) brute force over all n!
      matchings: stable matchings are exactly {M_I}
"""
import sys, random, itertools, time

KMAX = 40
QUICK = False
for a in sys.argv[1:]:
    if a == "--quick":
        QUICK = True
    else:
        KMAX = int(a)

def build(k):
    """Simulate the schedule exactly as defined; return slots, rotations, lists."""
    n = 2 * k + 1; R = 2 * k * k
    init = [(i, i) for i in range(n)]; it = iter(init)
    C0, C1 = {}, {}
    rots = []
    for t in range(R):
        if t - k < 0:
            C0[t - k] = next(it)
        X = C0[t - k]
        if t - k - 1 < 0:
            C1[t - k - 1] = next(it)
        Y = C1[t - k - 1]
        (a, w), (b, w2) = X, Y
        C0[t] = (a, w2); C1[t] = (b, w)
        rots.append((X, Y))
    assert next(it, None) is None  # all n initial couples used
    return n, R, C0, C1, rots

def lists_from_slots(n, C0, C1):
    slots = [(t, 0, c) for t, c in C0.items()] + [(s, 1, c) for s, c in C1.items()]
    slots.sort()
    mseq = [[] for _ in range(n)]; wseq = [[] for _ in range(n)]
    for (t, tr, (m, w)) in slots:
        mseq[m].append(w); wseq[w].append(m)
    MP = [s + [w for w in range(n) if w not in s] for s in mseq]
    WP = [s[::-1] + [m for m in range(n) if m not in s] for s in wseq]
    return MP, WP, mseq, wseq

def check_k(k, out):
    t0 = time.time()
    n, R, C0, C1, rots = build(k)
    cnt = {}
    # ---------- L1 closed forms
    mu0 = lambda r: 2 * r
    mu1 = lambda s: 2 * s + 1 if s < k else 2 * k
    def nu(c):
        c %= n
        if c < k: return 2 * c + 1
        if c == k: return 2 * k
        return 2 * (c - k - 1)
    assert sorted(nu(c) for c in range(n)) == list(range(n))
    c1 = 0
    for t, (m, w) in C0.items():
        assert m == mu0(t % k) and w == nu(t), ("L1", k, t); c1 += 1
    for s, (m, w) in C1.items():
        assert m == mu1(s % (k + 1)) and w == nu(s - k), ("L1", k, s); c1 += 1
    assert set(C0) == set(range(-k, R)) and set(C1) == set(range(-k - 1, R))
    cnt["L1"] = c1
    # ---------- L2 distinct couples
    allc = list(C0.values()) + list(C1.values())
    assert len(set(allc)) == len(allc) == (R + k) + (R + k + 1)
    slot_of = {c: (t, 0) for t, c in C0.items()}
    slot_of.update({c: (s, 1) for s, c in C1.items()})
    cnt["L2"] = len(allc)
    # ---------- L3 lists
    MP, WP, mseq, wseq = lists_from_slots(n, C0, C1)
    for m in range(n):
        idx = [slot_of[(m, w)][0] for w in mseq[m]]
        assert idx == sorted(idx) and len(set(idx)) == len(idx)
        if m < 2 * k and m % 2 == 0:
            assert len(mseq[m]) == n and sorted(mseq[m]) == list(range(n))
        else:
            assert len(mseq[m]) in (2 * k - 1, 2 * k)
    for w in range(n):
        idx = [slot_of[(m, w)][0] for m in wseq[w]]
        assert idx == sorted(idx) and len(set(idx)) == len(idx)
        assert sum(1 for x in idx if x < 0) == 1
    MR = [[0] * n for _ in range(n)]; WR = [[0] * n for _ in range(n)]
    for m in range(n):
        for r, w in enumerate(MP[m]): MR[m][w] = r
    for w in range(n):
        for r, m in enumerate(WP[w]): WR[w][m] = r
    cnt["L3"] = 2 * n
    # ---------- L4 chains
    # rotation u consumes C0_{u-k}, C1_{u-k-1}; creates C0_u, C1_u
    consumer = {}
    for t in C0: consumer[(t, 0)] = t + k if t + k < R else None
    for s in C1: consumer[(s, 1)] = s + k + 1 if s + k + 1 < R else None
    c4 = 0
    for m in range(n):
        sl = [slot_of[(m, w)] for w in mseq[m]]
        for x, y in zip(sl, sl[1:]):
            assert consumer[x] == y[0] and y[0] - x[0] in (k, k + 1); c4 += 1
        assert consumer[sl[-1]] is None
    for w in range(n):
        sl = [slot_of[(m, w)] for m in wseq[w]]
        for x, y in zip(sl, sl[1:]):
            assert consumer[x] == y[0] and y[0] - x[0] in (k, k + 1) and x[1] != y[1]; c4 += 1
        assert consumer[sl[-1]] is None
    cnt["L4"] = c4
    # ---------- H down-sets as bitmasks
    down = []
    for t in range(R):
        d = 1 << t
        if t - k >= 0: d |= down[t - k]
        if t - k - 1 >= 0: d |= down[t - k - 1]
        down.append(d)
    preds = lambda u: [p for p in (u - k, u - k - 1) if p >= 0]
    def is_ideal(I):
        return all(all(p in I for p in preds(u)) for u in I)
    # ---------- L10 transitive reduction of H
    c10 = 0
    for t in range(R):
        strict = down[t] & ~(1 << t)
        U = 0
        for x in range(t):
            if (strict >> x) & 1: U |= down[x] & ~(1 << x)
        cv = strict & ~U
        covers = [s for s in range(t) if (cv >> s) & 1]
        expect = preds(t) if k >= 2 else preds(t)[:1]
        assert covers == sorted(expect), ("L10", k, t, covers)
        c10 += 1
    cnt["L10"] = c10
    # ---------- matching of an ideal
    def M_of(I):
        Is = set(I)
        inI = lambda t: t < 0 or t in Is
        match = [None] * n; husb = [None] * n
        for t, (m, w) in C0.items():
            if inI(t) and not (t + k < R and (t + k) in Is):
                assert match[m] is None and husb[w] is None; match[m] = w; husb[w] = m
        for s, (m, w) in C1.items():
            if inI(s) and not (s + k + 1 < R and (s + k + 1) in Is):
                assert match[m] is None and husb[w] is None; match[m] = w; husb[w] = m
        assert None not in match and None not in husb
        return tuple(match)
    def stable(match):
        husb = [0] * n
        for m, w in enumerate(match): husb[w] = m
        for m in range(n):
            pm = MR[m][match[m]]
            for w in MP[m][:pm]:
                if WR[w][m] < WR[w][husb[w]]: return False
        return True
    def exposed(match):
        husb = [0] * n
        for m, w in enumerate(match): husb[w] = m
        nxt = {}; sM = {}
        for m in range(n):
            for w in MP[m][MR[m][match[m]] + 1:]:
                if WR[w][m] < WR[w][husb[w]]:
                    sM[m] = w; nxt[m] = husb[w]; break
        # cycles of the partial function nxt
        cyc = []; state = {}
        for m0 in nxt:
            path = []; m = m0
            while m in nxt and m not in state:
                state[m] = m0; path.append(m); m = nxt[m]
            if m in state and state[m] == m0 and m in path:
                cyc.append(path[path.index(m):])
        return nxt, sM, cyc
    # phi(m) = rotation that consumes m's current slot
    def phi(match, m):
        return consumer[slot_of[(m, match[m])]]
    c5 = c6 = c7 = c7cyc = 0
    def full_check(I):
        nonlocal c5, c6, c7, c7cyc
        Is = set(I)
        assert is_ideal(Is)
        M = M_of(Is)
        # L5: equals sequential application along a linear extension (sorted order is one)
        cur = [None] * n
        for i in range(n): cur[i] = i
        for u in sorted(Is):
            (a, w), (b, w2) = rots[u]
            assert cur[a] == w and cur[b] == w2, ("L5 applicability", k, u)
            cur[a] = w2; cur[b] = w
        assert tuple(cur) == M; c5 += 1
        # L6
        assert stable(M), ("L6", k); c6 += 1
        # L7
        nxt, sM, cyc = exposed(M)
        mins = sorted(u for u in range(R) if u not in Is and all(p in Is for p in preds(u)))
        got = []
        for C in cyc:
            assert len(C) == 2, ("L7 cycle length", k, C)
            us = {phi(M, m) for m in C}
            assert len(us) == 1; u = us.pop()
            (a, w), (b, w2) = rots[u]
            assert set(C) == {a, b}
            got.append(u)
        assert sorted(got) == mins, ("L7", k, sorted(got), mins)
        for m in range(n):
            if m in nxt:
                u = phi(M, m); v = phi(M, nxt[m])
                assert u is not None and v is not None and v <= u
                # s_M(m) is the woman immediately after M(m) on m's list
                assert MR[m][sM[m]] == MR[m][M[m]] + 1
                if v == u: assert u in mins
            else:
                assert phi(M, m) is None
        for u in mins:
            (a, w), (b, w2) = rots[u]
            M2 = list(M); M2[a] = w2; M2[b] = w
            assert tuple(M2) == M_of(Is | {u}); c7 += 1
        c7cyc += len(cyc)
    # ideals to test
    ideals = [set(), set(range(R))]
    us = list(range(R))
    rng = random.Random(1000 + k)
    if k > 12:
        us = sorted(rng.sample(us, min(R, 60 if QUICK else 150)))
    for u in us:
        d = {s for s in range(R) if (down[u] >> s) & 1}
        ideals.append(d); ideals.append(d - {u})
    nrand = 40 if QUICK else 150
    for _ in range(nrand):
        avail = {u for u in range(R) if not preds(u)}; I = set()
        L = rng.randint(0, R)
        while len(I) < L:
            u = rng.choice(sorted(avail)); I.add(u); avail.discard(u)
            for v in (u + k, u + k + 1):
                if v < R and v not in I and all(p in I for p in preds(v)): avail.add(v)
        ideals.append(I)
    for I in ideals:
        full_check(I)
    cnt["L5"] = c5; cnt["L6"] = c6; cnt["L7_ideals"] = c6; cnt["L7_cycles"] = c7cyc; cnt["L7_elims"] = c7
    # ---------- L8
    M0 = M_of(set()); Mz = M_of(set(range(R)))
    assert all(MP[m][0] == M0[m] for m in range(n))
    hz = [0] * n
    for m, w in enumerate(Mz): hz[w] = m
    assert all(WP[w][0] == hz[w] for w in range(n))
    cnt["L8"] = 2
    # ---------- L9 type-1 / type-2
    creator = {c: (t if t >= 0 else None) for c, (t, tr) in slot_of.items()}
    c9 = 0
    for u in range(R):
        (a, w), (b, w2) = rots[u]
        t1 = sorted(x for x in (creator[(a, w)], creator[(b, w2)]) if x is not None)
        assert t1 == sorted(preds(u)), ("L9", k, u); c9 += 1
        assert MR[a][w2] == MR[a][w] + 1 and MR[b][w] == MR[b][w2] + 1
    cnt["L9"] = c9
    # ---------- L11 exhaustive for small k
    if k <= 5:
        allI = []
        def rec(t, I):
            if t == R: allI.append(frozenset(I)); return
            rec(t + 1, I)
            if all(p in I for p in preds(t)):
                I.add(t); rec(t + 1, I); I.discard(t)
        rec(0, set())
        Ms = {}
        for I in allI:
            M = M_of(I); assert M not in Ms; Ms[M] = I
            if k <= 5: full_check(set(I))
        cnt["L11_ideals"] = len(allI)
        if k <= 4:
            stab = set(p for p in itertools.permutations(range(n)) if stable(p))
            assert stab == set(Ms), ("L11 brute", k)
            cnt["L11_bruteforce_perms"] = 1
            for x in range(2, n + 1): cnt["L11_bruteforce_perms"] *= x
            cnt["L11_stable"] = len(stab)
    line = f"k={k} n={n} R={R}: PASS  " + "  ".join(f"{a}={b}" for a, b in cnt.items()) + f"  ({time.time()-t0:.1f}s)"
    print(line, flush=True); out.write(line + "\n"); out.flush()
    return cnt

if __name__ == "__main__":
    import os
    fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_helix_proof_lemmas.partial.out")
    tot = {}
    with open(fn, "w") as out:
        for k in range(1, KMAX + 1):
            c = check_k(k, out)
            for a, b in c.items(): tot[a] = tot.get(a, 0) + b
        line = f"ALL PASS for k = 1..{KMAX}. Totals: " + "  ".join(f"{a}={b}" for a, b in tot.items())
        print(line); out.write(line + "\n")
