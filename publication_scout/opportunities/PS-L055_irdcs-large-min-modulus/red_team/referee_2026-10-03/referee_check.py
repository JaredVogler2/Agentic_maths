#!/usr/bin/env python3
"""Hostile-referee reimplementation of Theorem M, written from manuscript/theorem_m.md ONLY
(no project code read). Standard library only. Same LLM family as the authors: correlated evidence.

Builds the object of Table 1 from the formulas of Sections 2-5, then checks (D1)-(D3) and
irredundancy directly from the definition (traces are recomputed from (a mod m) over [1,n]).
"""
import sys

K = 45
Z_BLOCKS = [(0,31),(1,29),(2,32),(3,25),(5,28),(6,26),(12,41),(13,30),(16,42),(17,44),(18,43),(19,40)]
W_BLOCKS = [(9,27)]
TRIPLES = [(20,16),(21,14),(22,12),(23,15),(24,13)]
ABS_X = 14

def build(t, z_blocks=Z_BLOCKS, w_blocks=W_BLOCKS, triples=TRIPLES, absX=ABS_X,
          absorber_case=None, identity_sigma=False):
    """Return list of point-tuples (each a claimed class, given by its listed points)."""
    h = (t - 1) // 2
    n = K * t; N = n + 1
    P = lambda b, o: b * t + 1 + o
    pi = lambda j: (2 * j + 1) % t
    rho = lambda j: (2 * j) % t
    objs = []
    for (X, Y) in z_blocks:
        for j in range(t):
            objs.append((P(X, j), P(Y, pi(j))))
    for (X, Y) in w_blocks:
        Xp, Yp = K - 1 - Y, K - 1 - X
        for j in range(t):
            a, b = N - P(Yp, pi(j)), N - P(Xp, j)
            objs.append(tuple(sorted((a, b))))
    windows = []
    for (S, D) in triples:
        for j in range(t):
            d = D * t - h + j
            s = P(S, rho(j))
            objs.append((s - d, s, s + d))
        windows.append(S + D)
    s_, e_ = min(windows), max(windows)
    # lo / hi from the definition (o_j = rho(j) + j - h)
    o = [rho(j) + j - h for j in range(t)]
    lo = sorted(x + t for x in o if x < 0)
    hi = sorted(x - t for x in o if x >= t)
    B = set(range(t)) - set(lo) | {x + t for x in hi}
    Tp = set(lo) | {x + t for x in set(range(t)) - set(hi)}
    case = absorber_case if absorber_case is not None else t % 6
    if case == 1:
        a1, a3 = h, t + h + 1
    else:
        a1, a3 = h + 1, t + h
    def sigma(y):
        if identity_sigma:
            return y
        for (a, b) in ((0, a1), (a1, t), (t, a3), (a3, 2 * t)):
            if a <= y < b:
                return a + b - 1 - y
        raise ValueError
    for x in range(2 * t):
        y = sigma(x)
        if y in B:
            hp = P(s_ - 1, 0) + y
        elif y in Tp:
            hp = P(e_, 0) + y
        else:
            raise ValueError
        objs.append((P(absX, 0) + x, hp))
    return objs, (lo, hi, s_, e_)

def check(objs, n, scan=False):
    """Check IRDCS from the definition. Returns (ok, reasons, info)."""
    reasons = []
    classes = []
    for pts in objs:
        pts = sorted(pts)
        m = pts[1] - pts[0]
        # all listed points must be an AP in [1,n]
        if any(pts[i+1] - pts[i] != m for i in range(len(pts) - 1)):
            reasons.append(("not_AP", pts)); continue
        if not all(1 <= p <= n for p in pts):
            reasons.append(("out_of_range", pts)); continue
        classes.append((pts[0] % m, m, pts))
    cover = [0] * (n + 1)
    traces = []
    for (a, m, pts) in classes:
        if m < 2:
            reasons.append(("modulus<2", m))
        if scan:
            tr = [x for x in range(1, n + 1) if (x - a) % m == 0]
        else:
            first = a if a >= 1 else a + m
            tr = list(range(first, n + 1, m))
        if tr != pts:
            reasons.append(("trace_differs_from_listed_points", (a, m, pts, tr[:5])))
        if len(tr) < 2:
            reasons.append(("restricted_fail", (a, m)))
        traces.append(tr)
        for x in tr:
            cover[x] += 1
    unc = [x for x in range(1, n + 1) if cover[x] == 0]
    dbl = [x for x in range(1, n + 1) if cover[x] > 1]
    if unc: reasons.append(("uncovered", unc[:5], len(unc)))
    if dbl: reasons.append(("multiply_covered", dbl[:5], len(dbl)))
    mods = [m for (_, m, _) in classes]
    if len(set(mods)) != len(mods):
        reasons.append(("repeated_modulus", len(mods) - len(set(mods))))
    # irredundancy: removing any class must uncover something
    for tr in traces:
        if all(cover[x] >= 2 for x in tr):
            reasons.append(("redundant_class", tr[:3])); break
    sizes = sorted(set(len(tr) for tr in traces))
    return (not reasons), reasons, dict(mods=mods, sizes=sizes, nclasses=len(classes))

def admissible(t):
    return t % 2 == 1 and t % 3 != 0

def appendix_a():
    s = """53(58) 54(59) 55(60) 51(61) 52(62) 58(63) 59(64) 60(65) 56(66) 57(67) 38(68) 39(69) 40(70) 36(71) 37(72) 43(73)
44(74) 45(75) 41(76) 42(77) 23(78) 24(79) 25(80) 21(81) 22(82) 68(83) 69(84) 70(85) 66(86) 67(87) 50(88) 48(89)
46(90) 49(91) 47(92) 73(93) 77(94) 72(95) 74(96) 71(97) 33(98) 34(99) 35(100) 31(101) 32(102) 98(103) 99(104)
100(105) 96(106) 97(107) 18(108) 19(109) 20(110) 16(111) 17(112) 28(113) 29(114) 30(115) 26(116) 27(117) 80(118)
75(119) 79(120) 76(121) 78(122) 93(123) 94(124) 95(125) 91(126) 92(127) 83(128) 84(129) 85(130) 81(131) 82(132)
88(133) 89(134) 90(135) 86(136) 87(137) 8(138) 9(139) 10(140) 6(141) 7(142) 63(143) 64(144) 65(145) 61(146) 62(147)
13(148) 14(149) 15(150) 11(151) 12(152) 3(153) 4(154) 5(155) 1(156) 2(157)"""
    out = []
    for tok in s.split():
        a, m = tok[:-1].split("(")
        out.append((int(a), int(m)))
    return out

def main():
    log = []
    def say(*a):
        line = " ".join(str(x) for x in a); print(line); log.append(line)
    allok = True
    # ---- positive: admissible t, theorem range plus t = 1 boundary ----
    scan_ts = [1, 5, 7, 11, 13]
    ts = [t for t in range(1, 302) if admissible(t)] + [1001, 2003]
    for t in ts:
        h = (t - 1) // 2; n = K * t
        objs, (lo, hi, s_, e_) = build(t)
        ok, rs, info = check(objs, n, scan=(t in scan_ts))
        mods = sorted(info["mods"])
        exp = list(range(12 * t - h, 31 * t + h + 1))
        if mods != exp: ok = False; rs.append(("moduli_not_interval",))
        if min(mods) * 2 != 23 * t + 1: ok = False; rs.append(("min_mod_formula",))
        if info["nclasses"] != 20 * t: ok = False; rs.append(("count",))
        if not set(info["sizes"]) <= {2, 3}: ok = False; rs.append(("sizes", info["sizes"]))
        # closed forms for lo/hi
        k = t // 6
        if t % 6 == 1:
            clo = [h + 1 + 3 * i for i in range(k)]; chi = [1 + 3 * i for i in range(k)]
        else:
            clo = [h + 1 + 3 * i for i in range(k + 1)]; chi = [3 * i for i in range(k + 1)]
        if (lo, hi) != (clo, chi): ok = False; rs.append(("lo_hi_closed_form", lo, hi, clo, chi))
        if (s_, e_) != (34, 38): ok = False; rs.append(("run_ends",))
        if not ok or t <= 13 or t in (1001, 2003):
            say(f"POS t={t} n={n} ok={ok} classes={info['nclasses']} minmod={min(mods)} maxmod={max(mods)} sizes={info['sizes']} scan={t in scan_ts} {rs[:3]}")
        allok &= ok
    say(f"POSITIVE: {len(ts)} values of t (all admissible t<=301 incl. t=1, plus 1001, 2003): all_ok={allok}")
    # ---- Appendix A ----
    objs5, _ = build(5)
    mine = sorted((min(p), max(p) - sorted(p)[-2] if len(p) > 1 else 0) for p in objs5)
    mine = sorted((min(p), sorted(p)[1] - sorted(p)[0]) for p in objs5)
    app = sorted(appendix_a())
    say(f"APPENDIX_A: {len(app)} classes; equals my t=5 build: {mine == app}")
    appobjs = []
    for (a, m) in app:
        appobjs.append(tuple(range(a, 226, m)))
    ok, rs, info = check(appobjs, 225, scan=True)
    say(f"APPENDIX_A as standalone IRDCS of [1,225] (full scan): ok={ok} minmod={min(info['mods'])} {rs[:2]}")
    allok &= ok and (mine == app)
    # ---- negative controls (each MUST fail) ----
    neg = []
    def negctl(name, objs, n):
        ok, rs, _ = check(objs, n)
        neg.append((name, ok))
        say(f"NEG {name}: rejected={not ok} reason={rs[0][0] if rs else None}")
    for t in (9, 15):  # 3 | t
        try:
            objs, _ = build(t); negctl(f"3|t t={t}", objs, K * t)
        except Exception as ex:
            neg.append((f"3|t t={t}", False)); say(f"NEG 3|t t={t}: rejected=True (construction breaks: {type(ex).__name__})")
    for t in (4, 8):  # even t
        try:
            objs, _ = build(t); negctl(f"even t={t}", objs, K * t)
        except Exception as ex:
            neg.append((f"even t={t}", False)); say(f"NEG even t={t}: rejected=True (construction breaks: {type(ex).__name__})")
    for t in (5, 7, 11, 13):
        objs, _ = build(t, z_blocks=Z_BLOCKS + [(9, 27)], w_blocks=[])
        negctl(f"(9,27) read as Z-type t={t}", objs, K * t)
    for t in (5, 7, 11, 13):
        objs, _ = build(t, absorber_case=(1 if t % 6 == 5 else 5))
        negctl(f"wrong absorber case (a1,a3) t={t}", objs, K * t)
        objs, _ = build(t, identity_sigma=True)
        negctl(f"identity sigma t={t}", objs, K * t)
        objs, _ = build(t, triples=[(20, 16), (21, 14), (22, 12), (23, 15), (24, 12)] )
        negctl(f"triple (24,12) instead of (24,13) t={t}", objs, K * t)
        objs, _ = build(t, absX=13)
        negctl(f"absorber X=13 t={t}", objs, K * t)
        objs, _ = build(t)
        objs = objs[:-1]
        negctl(f"drop one class t={t}", objs, K * t)
        objs, _ = build(t)
        p = objs[0]; objs[0] = (p[0] + 1, p[1] + 1)
        negctl(f"shift one pair by +1 t={t}", objs, K * t)
        # Lemma 6(1) tightness probe: (6,26) -> (6,25) and (19,40)->(19,39)
        zb = [b if b != (6, 26) else (6, 25) for b in Z_BLOCKS]
        try:
            objs, _ = build(t, z_blocks=zb); negctl(f"Z (6,25) t={t}", objs, K * t)
        except Exception as ex:
            say(f"NEG Z (6,25) t={t}: build error {ex}")
    rejected_all = all(not ok for (_, ok) in neg)
    say(f"NEGATIVE: {len(neg)} controls, all rejected={rejected_all}")
    # ---- tightness probe of Lemma 6(1) claim about (19,40) ----
    for (X, Y) in Z_BLOCKS:
        say(f"Zslack ({X},{Y}): Y-(2X+1)={Y-(2*X+1)}  2Y-X-46={2*Y-X-46}")
    say(f"OVERALL positive_ok={allok} negatives_all_rejected={rejected_all}")
    with open(__file__.replace("referee_check.py", "referee_check.log"), "w") as f:
        f.write("\n".join(log) + "\n")
    return 0 if (allok and rejected_all) else 1

if __name__ == "__main__":
    sys.exit(main())
