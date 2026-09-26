"""T2-R02 audit: independent re-verification (third implementation, gmpy2 mpq), written for the
take2 audit without reading the repository verifiers' code.  Reads the repository stores read-only.

1. every stored tuple: count square pairs a_i a_j + 1 (exact), check the claimed status;
2. order-4 triples: own group law on Y^2 = (X+bc)(X+ac)(X+ab): order of R, regularity;
3. the 4-cycle on T0 = {-64/255, 119/120, 225/136}: 19/21 with exactly the two diagonals failing;
4. collect every distinct absolute value for the global K7 search (written to values.txt).
"""
import json, glob, sys, itertools
from gmpy2 import mpq, is_square, mpz

REPO = "/home/user/Agentic_maths/"


def q(s):
    s = str(s)
    if "/" in s:
        p, d = s.split("/")
        return mpq(int(p), int(d))
    return mpq(int(s))


def sq(x):
    if x < 0:
        return False
    return is_square(x.numerator) and is_square(x.denominator)


def nonsquare_pairs(el):
    return [(i, j) for i, j in itertools.combinations(range(len(el)), 2) if not sq(el[i] * el[j] + 1)]


def read(path):
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line:
                yield json.loads(line)


values = set()
report = {}


def add_vals(el):
    for v in el:
        if v != 0:
            values.add(abs(v))


# 1. stores
def check_store(path, expect_missing, field="elements"):
    n = bad = 0
    for r in read(path):
        el = [q(x) for x in r[field]]
        add_vals(el)
        if "extensions" in r:
            add_vals([q(x) for x in r["extensions"]])
        if len(set(el)) != len(el) or any(v == 0 for v in el):
            bad += 1
            continue
        ns = nonsquare_pairs(el)
        n += 1
        if len(ns) != expect_missing:
            bad += 1
    report[path.replace(REPO, "")] = {"records": n, "not_as_expected": bad}


check_store(REPO + "results/P02/corpus/sextuples.jsonl", 0)
check_store(REPO + "results/P02/corpus/almost_septuples.jsonl", 1)
check_store(REPO + "results/P02/public/sextuples_rathbun.jsonl", 0)
check_store(REPO + "results/P02/public/sextuples_ratio.jsonl", 0)
check_store(REPO + "results/P02/public/almost_septuples_public.jsonl", 1)
check_store(REPO + "results/P02/corpus/quadruple_graphs.jsonl", 0, field="quadruple")
check_store(REPO + "results/P02/families/certs_6.jsonl", 0)
check_store(REPO + "results/P02/families/certs_5.jsonl", 0)
check_store(REPO + "results/P02/hub/s2/verify_all/certs_sextuple.jsonl", 0)
check_store(REPO + "results/P02/hub/s2/verify_all/certs_almost_septuple.jsonl", 1)
check_store(REPO + "results/P02/order4_theory/cycles_certs.jsonl", 2)

# almost-septuple missing pair must be exactly (x, y) = last two positions in corpus records
ok_xy = 0
tot = 0
for r in read(REPO + "results/P02/corpus/almost_septuples.jsonl"):
    el = [q(x) for x in r["elements"]]
    tot += 1
    if nonsquare_pairs(el) == [(5, 6)]:
        ok_xy += 1
report["corpus_almost_missing_pair_is_(6,7)"] = f"{ok_xy}/{tot}"

# distinct up to global sign
def canon(el):
    s = tuple(sorted(el))
    t = tuple(sorted(-v for v in el))
    return min(s, t)

keys_c = {canon([q(x) for x in r["elements"]]) for r in read(REPO + "results/P02/corpus/almost_septuples.jsonl")}
keys_p = {canon([q(x) for x in r["elements"]]) for r in read(REPO + "results/P02/public/almost_septuples_public.jsonl")}
report["almost_septuples_corpus_vs_public"] = {"corpus": len(keys_c), "public": len(keys_p),
                                               "corpus_minus_public": len(keys_c - keys_p),
                                               "public_minus_corpus": len(keys_p - keys_c)}


# 2. group law on monic model Y^2 = X^3 + a2 X^2 + a4 X + a6 (projective None = O)
class Curve:
    def __init__(self, a, b, c):
        self.a2 = a * b + a * c + b * c
        self.a4 = a * b * c * (a + b + c)
        self.a6 = (a * b * c) ** 2
        self.k = a * b * c

    def on(self, P):
        if P is None:
            return True
        X, Y = P
        return Y * Y == X ** 3 + self.a2 * X * X + self.a4 * X + self.a6

    def add(self, P, Q):
        if P is None:
            return Q
        if Q is None:
            return P
        X1, Y1 = P
        X2, Y2 = Q
        if X1 == X2 and Y1 == -Y2:
            return None
        if P == Q:
            lam = (3 * X1 * X1 + 2 * self.a2 * X1 + self.a4) / (2 * Y1)
        else:
            lam = (Y2 - Y1) / (X2 - X1)
        X3 = lam * lam - self.a2 - X1 - X2
        Y3 = -(Y1 + lam * (X3 - X1))
        return (X3, Y3)

    def mul(self, n, P):
        R = None
        B = P
        if n < 0:
            n = -n
            B = (P[0], -P[1])
        while n:
            if n & 1:
                R = self.add(R, B)
            B = self.add(B, B)
            n >>= 1
        return R

    def order(self, P, maxn=16):
        Q = P
        for n in range(1, maxn + 1):
            if Q is None:
                return n
            Q = self.add(Q, P)
        return 0

    def x_of(self, P):  # x on the E_abc model
        return P[0] / self.k


def root(v):
    return mpq(int(mpz(v.numerator).isqrt() if False else __import__("gmpy2").isqrt(v.numerator)),
               int(__import__("gmpy2").isqrt(v.denominator)))


def triple_data(T):
    a, b, c = T
    r2, s2, t2 = a * b + 1, a * c + 1, b * c + 1
    assert sq(r2) and sq(s2) and sq(t2), "not Diophantine"
    r, s, t = root(r2), root(s2), root(t2)
    E = Curve(a, b, c)
    R = (mpq(1), r * s * t)
    S = (mpq(0), a * b * c)
    assert E.on(R) and E.on(S)
    return E, R, S, (r, s, t)


def is_regular(T):
    for (a, b, c) in itertools.permutations(T):
        r = root(a * b + 1)
        if c == a + b + 2 * r or c == a + b - 2 * r:
            return True
    return False


o4 = {}
for rec in read(REPO + "results/P02/order4/triples.jsonl"):
    T = tuple(q(x) for x in rec["triple"])
    key = canon(list(T))
    E, R, S, _ = triple_data(T)
    ordR = E.order(R)
    ordS = E.order(S, 24)
    crit = any((1 + B * C) ** 2 == B * C * (A - B) * (A - C) for (A, B, C) in itertools.permutations(T))
    harm = any(1 / (1 + A * B) + 1 / (1 + A * C) == 1 / (1 + B * C) for (A, B, C) in itertools.permutations(T))
    o4[key] = {"ordR": ordR, "ordS": ordS, "regular": is_regular(T), "crit": crit, "harm": harm,
               "claimed_regular": rec.get("regular")}
    add_vals(T)
rows = list(o4.values())
report["order4_triples"] = {
    "distinct": len(rows),
    "ordR_4": sum(r["ordR"] == 4 for r in rows),
    "criterion": sum(r["crit"] for r in rows),
    "harmonic": sum(r["harm"] for r in rows),
    "regular": sum(r["regular"] for r in rows),
    "S_torsion(order<=24)": sum(r["ordS"] > 0 for r in rows),
    "regular_iff_S_torsion": all(r["regular"] == (r["ordS"] > 0) for r in rows),
    "regular_flag_matches_repo": all(r["regular"] == r["claimed_regular"] for r in rows),
}

# 3. the 4-cycle on T0
T0 = (q("-64/255"), q("119/120"), q("225/136"))
E, R, S, _ = triple_data(T0)
cyc = []
for m in (3, 5, 7, -3):
    P = E.mul(m, S)  # m odd: P in S + 2E
    d = [E.x_of(E.add(P, E.mul(i, R))) for i in range(4)]
    el = list(T0) + d
    ok_coset = all(sq(v * x + 1) for v in T0 for x in d)
    cyc.append({"m": m, "distinct_nonzero": len(set(el)) == 7 and all(v != 0 for v in el),
                "nonsquare": nonsquare_pairs(el), "coset_ok": ok_coset})
report["T0_4cycles"] = cyc

# Gamma-family theorem, numerically on its first members
gam = []
for (X1, X2) in [(15, 8), (2415, -1768), (8109409, 10130640)]:
    H2 = X1 * X1 + X2 * X2
    n2 = X1 * X1 - X1 * X2 + X2 * X2
    H = int(__import__("gmpy2").isqrt(H2))
    n = int(__import__("gmpy2").isqrt(n2))
    assert H * H == H2 and n * n == n2
    a = mpq(H * (X1 - X2), X1 * X2)
    b = mpq(X1 * X1, H * X2)
    c = mpq(-X2 * X2, H * X1)
    E, R, S, _ = triple_data((a, b, c))
    gam.append({"X": (X1, X2), "ordR": E.order(R), "ordS": E.order(S, 24), "regular": is_regular((a, b, c)),
                "ab+1": str(a * b + 1) == str(mpq(n * n, X2 * X2))})
report["gamma_members"] = gam

# known.py-type objects from the research notes (almost-septuples from the frozen statement)
with open("values.txt", "w") as fh:
    for v in sorted(values):
        fh.write(f"{v.numerator} {v.denominator}\n")
report["distinct_abs_values"] = len(values)
print(json.dumps(report, indent=1, default=str))
