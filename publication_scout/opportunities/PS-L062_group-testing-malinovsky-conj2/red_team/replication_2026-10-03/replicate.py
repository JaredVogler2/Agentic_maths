"""Independent red-team replication (written from the source definitions, no code reuse).
(1) GPTA expected tests by an analytic recursion on the remaining queue (Fractions).
(2) Nested optimum by a DP over type-count states (B counts, D counts).
(3) Controls: Malinovsky 2020 Table 1 (EP column), Yao-Hwang homogeneous, out-of-range negative control."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations, product
import sys, time

def gpta_E(order, mode="front"):
    """order: tuple of p values. Analytic recursion:
    f([])=0, f([a])=1,
    f([a,b]+R) = 1 + P(pos)*1 + p_j1*f(ret(j2,R)) + (qa qb + q_j1 p_j2)*f(R)."""
    @lru_cache(None)
    def f(seq):
        if not seq: return F(0)
        if len(seq) == 1: return F(1)
        a, b, R = seq[0], seq[1], seq[2:]
        qa, qb = 1 - a, 1 - b
        j1, j2 = (a, b) if a <= b else (b, a)  # j1 = arg max q
        nxt = (j2,) + R if mode == "front" else R + (j2,)
        return 1 + (1 - qa*qb) + j1*f(nxt) + (qa*qb + (1-j1)*j2)*f(R)
    return f(tuple(order))

def gpta_star(ps, mode="front"):
    best = None; n = 0
    for o in set(permutations(ps)):   # distinct orders of the multiset (value-equivalent)
        v = gpta_E(o, mode); n += 1
        if best is None or v < best[0]: best = (v, o)
    return best, n

def nested_opt(ps):
    types = sorted(set(ps)); T = len(types)
    q = [1 - t for t in types]
    cnt0 = tuple(ps.count(t) for t in types)
    def Q(s):
        r = F(1)
        for i in range(T): r *= q[i]**s[i]
        return r
    def subs(c):
        for s in product(*[range(x+1) for x in c]):
            yield s
    @lru_cache(None)
    def g(B):  # no contaminated set
        if sum(B) == 0: return F(0)
        best = None
        for S in subs(B):
            if sum(S) == 0: continue
            Bm = tuple(B[i]-S[i] for i in range(T))
            qs = Q(S)
            v = 1 + qs*g(Bm) + (1-qs)*(g(Bm) if sum(S) == 1 else h(Bm, S))
            if best is None or v < best: best = v
        return best
    @lru_cache(None)
    def h(B, D):  # D contaminated, |D|>=2
        best = None; QD = Q(D)
        for S in subs(D):
            if sum(S) == 0 or S == D: continue
            R = tuple(D[i]-S[i] for i in range(T))
            qs, qr = Q(S), Q(R)
            pneg = qs*(1-qr)/(1-QD)          # S clean given D contaminated
            ppos = (1-qs)/(1-QD)
            vneg = g(B) if sum(R) == 1 else h(B, R)
            Bp = tuple(B[i]+R[i] for i in range(T))  # R returned to binomial set (Result 1)
            vpos = g(Bp) if sum(S) == 1 else h(Bp, S)
            v = 1 + pneg*vneg + ppos*vpos
            if best is None or v < best: best = v
        return best
    return g(cnt0)

def main():
    t0 = time.time()
    lo, hi = 1 - 2**-0.5, (3 - 5**0.5)/2
    print("range [%.6f, %.6f]" % (lo, hi))
    # --- Control 1: Malinovsky 2020 Table 1, EP column (q values given) ---
    table = [((.68,.65,.62,.62),3.8576),((.68,.62,.65,.62),3.8449),((.68,.62,.62,.65),3.8545),
             ((.65,.68,.62,.62),3.8576),((.65,.62,.68,.62),3.8449),((.65,.62,.62,.68),3.8659),
             ((.62,.65,.68,.62),3.8449),((.62,.65,.62,.68),3.8659),((.62,.68,.65,.62),3.8449),
             ((.62,.68,.62,.65),3.8545),((.62,.62,.68,.65),3.8749),((.62,.62,.65,.68),3.8863)]
    ok = 0
    for qs, ep in table:
        ps = tuple(1 - F(str(x)) for x in qs)
        v = gpta_E(ps)
        m = abs(float(v) - ep) < 6e-5
        ok += m
        print("T1 q=%s GPTA=%s=%.6f paper=%.4f %s" % (qs, v, float(v), ep, "OK" if m else "MISMATCH"))
    print("Table1 rows matched: %d/12" % ok)
    pT1 = [1 - F(x) for x in ("0.62","0.62","0.65","0.68")]
    print("Table1 instance nested opt =", float(nested_opt(pT1)), " GPTA* =", float(gpta_star(pT1)[0][0]))
    # --- Control 2: Yao-Hwang homogeneous, p in range: GPTA (any order) == nested opt ---
    yh = 0; yhn = 0
    for p in (F(3,10), F(1,3), F(3,8), F(19,50)):
        for n in range(2, 9):
            a = gpta_E((p,)*n); b = nested_opt([p]*n); yhn += 1; yh += (a == b)
    print("Yao-Hwang homogeneous controls equal: %d/%d" % (yh, yhn))
    # --- Negative control: out of range (p=1/10 homogeneous, n=6): nested must beat pairwise ---
    p = F(1,10); a = gpta_E((p,)*6); b = nested_opt([p]*6)
    print("Neg control p=1/10 n=6: GPTA=%.6f nested=%.6f strictly better: %s" % (a, b, b < a))
    # --- Main claim ---
    ps = [F(3,10)]*4 + [F(3,8)]*3
    assert all(lo < float(x) < hi for x in ps)
    (gs, go), n = gpta_star(ps, "front")
    print("CLAIM instance: distinct value-orders checked = %d (of 5040 labelled orders)" % n)
    print("GPTA* (front) =", gs, "=", float(gs), "order", [str(x) for x in go])
    print("matches 33135893/5120000:", gs == F(33135893, 5120000))
    (ge, _), _ = gpta_star(ps, "end")
    print("GPTA* (end)   =", ge, "=", float(ge))
    opt = nested_opt(ps)
    print("nested opt    =", opt, "=", float(opt))
    print("matches 33126821/5120000:", opt == F(33126821, 5120000))
    print("gap GPTA*-opt =", gs - opt, " equals 567/320000:", gs - opt == F(567, 320000))
    # boundary / sensitivity: nearby instances
    for ps2 in ([F(3,10)]*3 + [F(3,8)]*3, [F(3,10)]*4 + [F(3,8)]*2, [F(3,10)]*5 + [F(3,8)]*2,
                [F(3,10)]*3 + [F(3,8)]*4):
        g2 = gpta_star(ps2)[0][0]; o2 = nested_opt(ps2)
        print("N=%d %s: GPTA*=%.9f nested=%.9f gap=%s" % (len(ps2), [str(x) for x in ps2], g2, o2, g2 - o2))
    print("time %.1fs" % (time.time() - t0))

if __name__ == "__main__":
    main()
