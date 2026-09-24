#!/usr/bin/env python3
"""Audit A2 of research/P05_PROOF.md: the induction thresholds of Theorem A (N3 bases
41..81, step a >= 82) and Theorem B (M3 bases 109..326, step n >= 327), the Main Theorem
case split (17..108 direct, >= 109 via M3), and the 3-adic separation (Lemma 3.2).
Findings: research/P05_AUDIT_THRESHOLDS.md.

Independence: nothing under src/p05 is imported or read, and none of the proof writer's
scratch scripts is reused.  The only data read are the certificate files
results/P05/base/{N3,M3,P}/nNNNN.json: file names and the header fields "n"/"family"
(parts 2 and 4) and the moduli lists (part 3).  Residues are never used and no cover is
materialised; the validity of the certificates themselves is taken from reviewer R3 and
the manifest recorded in section 11.2 of the proof (re-hashed here).

Parts (numbered as in the audit request):
  (1) For every residue class (a mod 2, n mod 3): a symbolic proof (sympy floor
      simplification, then exact linear reasoning in k) that each recursive lane length
      is >= its base threshold and < the original length, and that the single-class
      lane has >= 2 points; the exact first length at which each step's conditions hold
      (for the proof's lanes, the other N3 lane, and any lane assignment); brute-force
      cross-checks.
  (2) A length-only closure seeded ONLY by the (H) lengths present on disk, for three
      rules: "literal" (the proof: bases below 82 / 327, fixed lanes), "fixed" (the
      proof's lanes, a step allowed wherever its lane conditions hold) and "any" (any
      lane assignment of Propositions 4.1/4.2).  Every n in [17, X] must be covered
      (default X = 10**7).  A pure-Python reference closure is cross-checked against the
      vectorised one.
  (3) Moduli-only materialisation of the literal construction: M3 moduli for every
      n in [109, NMAX], N3 moduli for every a in [41, NMAX] (default NMAX = 30000);
      distinctness, divisibility by 3, multiplicities of 3 and of 2, and the three
      3-adic groups {3}, 3*D_N (v_3 = 1), 3*D_M (v_3 >= 2) of Lemma 3.2.
  (4) The sharpness remarks of sections 6 and 7: minimal subsets of (H) for the literal
      rule, the fixed rule and any lane assignment (necessity witnesses, sufficiency),
      the "lower end is forced" arithmetic, the alternative base set of section 10.3,
      and (optional, needs ortools) the minimum number of certificate files among ALL
      files on disk.

Usage:
  python3 tests/p05/audit_thresholds.py                   # full audit, JSON summary
  python3 tests/p05/audit_thresholds.py --quick           # X = 10**5, NMAX = 3000
  python3 tests/p05/audit_thresholds.py --json OUT.json   # also write the summary
  python3 -m unittest discover -s tests/p05 -p audit_thresholds.py   # quick limits
Exit status 0 iff every asserted check passes.
"""
import argparse
import hashlib
import json
import re
import sys
import time
import unittest
from itertools import permutations
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
BASE_DIR = REPO / "results" / "P05" / "base"
FAMS = ("N3", "M3", "P")

# Hypothesis (H), research/P05_PROOF.md section 5, and the manifest of section 11.2.
H_RANGES = {"N3": (41, 81), "M3": (109, 326), "P": (17, 108)}
H_COUNT = 351
H_MANIFEST_SHA256 = "f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b"

L_N3 = 41      # Theorem A: N3 base threshold
K_M3 = 109     # Theorem B: M3 base threshold
A_STEP = 82    # Theorem A: induction step for a >= 82
N_STEP = 327   # Theorem B: induction step for n >= 327
P_LO = 17      # Main Theorem: every n >= 17

# External inputs, used ONLY to re-check the arithmetic of the "lower end is forced by the
# data" remarks of sections 6 and 7: the non-existence results of section 10.2 (CP-SAT),
# reproduced by reviewer R2 with pysat/CaDiCaL and a C enumerator, plus the trivial
# n <= 2.  Nothing else in this audit depends on them.
NO_N3 = set(range(1, 34)) | {35, 40}
NO_M3 = set(range(1, 98)) | {108}

RULES = ("literal", "fixed", "any")


def ell(n, q, r):
    """Lane length l_r(n, q) = floor((n - r)/q) + 1 (section 2).  Also works on numpy arrays."""
    return (n - r) // q + 1


class Audit:
    """Records every asserted check; the audit fails iff some check fails."""

    def __init__(self):
        self.checks = []

    def check(self, cond, name, detail=None):
        entry = {"check": name, "ok": bool(cond)}
        if detail is not None:
            entry["detail"] = detail
        self.checks.append(entry)
        return bool(cond)

    def failures(self):
        return [c for c in self.checks if not c["ok"]]


# ---------------------------------------------------------------------------------------
# data: the certificate files on disk (lengths; moduli only in part 3)
# ---------------------------------------------------------------------------------------
def scan_disk(audit):
    """{fam: {n: Path}} for every results/P05/base/<fam>/nNNNN.json.  The header fields
    "n" and "family" must agree with the file name and directory."""
    disk = {}
    bad = []
    for fam in FAMS:
        disk[fam] = {}
        for p in sorted((BASE_DIR / fam).glob("n*.json")):
            m = re.fullmatch(r"n(\d+)\.json", p.name)
            if m is None:
                continue
            n = int(m.group(1))
            head = json.loads(p.read_text())
            if head.get("n") != n or head.get("family") != fam:
                bad.append(str(p))
            disk[fam][n] = p
    audit.check(not bad, "disk: header n/family match file name", bad[:5] or None)
    return disk


def h_seeds_on_disk(disk):
    """The (H) lengths that actually exist on disk, per family."""
    return {fam: {n for n in disk[fam] if H_RANGES[fam][0] <= n <= H_RANGES[fam][1]}
            for fam in FAMS}


def all_seeds_on_disk(disk):
    return {fam: set(disk[fam]) for fam in FAMS}


def h_manifest(disk):
    """SHA-256 of the lines FAM/nNNNN.json:<sha256>\\n in the order N3, M3, P (section 11.2)."""
    h = hashlib.sha256()
    for fam in ("N3", "M3", "P"):
        lo, hi = H_RANGES[fam]
        for n in range(lo, hi + 1):
            digest = hashlib.sha256(disk[fam][n].read_bytes()).hexdigest() if n in disk[fam] else "MISSING"
            h.update(f"{fam}/n{n:04d}.json:{digest}\n".encode())
    return h.hexdigest()


def load_h_moduli(disk):
    """Moduli lists (only) of the (H) files: {fam: {n: tuple of ints}}."""
    mods = {}
    for fam in FAMS:
        lo, hi = H_RANGES[fam]
        mods[fam] = {}
        for n in range(lo, hi + 1):
            classes = json.loads(disk[fam][n].read_text())["classes"]
            ms = tuple(c[1] for c in classes)
            if not all(type(m) is int for m in ms):
                raise TypeError(f"{fam}/{n}: non-integer modulus")
            mods[fam][n] = ms
    return mods


# ---------------------------------------------------------------------------------------
# part 1: symbolic lane arithmetic per residue class
# ---------------------------------------------------------------------------------------
# A step: q, the first length at which the proof applies it, and its lanes as
# role -> (r, threshold).  Roles: "rec" = recursion lane of the same family (length >= T
# and < n), "aux" = the N3 lane inside the M3 step (length >= T; Theorem A has no upper
# bound, "< n" is recorded for information), "single" = the single-class lane (>= 2).
STEPS = {
    "ThmA: Prop 4.1 with r=2, r_s=1 (proof)": {
        "q": 2, "start": A_STEP, "lanes": {"rec": (2, L_N3), "single": (1, 2)}},
    "Prop 4.1 with r=1, r_s=2 (other lane)": {
        "q": 2, "start": 81, "lanes": {"rec": (1, L_N3), "single": (2, 2)}},
    "ThmB: Prop 4.2 with r_v=1, r_i=2, r_s=3 (proof)": {
        "q": 3, "start": N_STEP, "lanes": {"rec": (1, K_M3), "aux": (2, L_N3), "single": (3, 2)}},
    "ThmB lanes, conditions-only start 325": {
        "q": 3, "start": 325, "lanes": {"rec": (1, K_M3), "aux": (2, L_N3), "single": (3, 2)}},
}


def _nonneg_poly(expr, j, sp):
    """True iff expr is a polynomial in j with all coefficients >= 0 (hence >= 0 for every
    integer j >= 0).  This is a sufficient condition, used as a proof certificate."""
    poly = sp.Poly(sp.expand(expr), j)
    return all(c >= 0 for c in poly.all_coeffs())


def symbolic_step(name, spec, audit):
    """For each residue s mod q, write n = q k + s, simplify every lane length to k + beta
    with sympy, substitute k = k0 + j (k0 = least k with q k + s >= start) and certify the
    margins as polynomials in j >= 0 with non-negative coefficients."""
    import sympy as sp
    k, j = sp.symbols("k j", integer=True, nonnegative=True)
    q, start = spec["q"], spec["start"]
    rows = []
    for s in range(q):
        n_expr = q * k + s
        k0 = max(0, -((s - start) // q))          # ceil((start - s)/q)
        row = {"n": f"{q}k+{s}", "k>=": k0, "first n": q * k0 + s, "lanes": {}}
        for role, (r, T) in spec["lanes"].items():
            ell_expr = sp.simplify(sp.floor((n_expr - r) / sp.Integer(q)) + 1)
            beta = sp.simplify(ell_expr - k)
            ok_form = bool(beta.is_Integer) and int(beta) == (s - r) // q + 1
            audit.check(ok_form, f"sym {name} s={s} lane {r}: l = k + beta, beta integer")
            sub = {k: k0 + j}
            margins = {}
            if role in ("rec", "aux"):
                margins[f"l_{r} - {T}"] = (ell_expr - T).subs(sub)
                margins[f"n - l_{r} - 1"] = (n_expr - ell_expr - 1).subs(sub)
            else:
                margins[f"l_{r} - 2"] = (ell_expr - 2).subs(sub)
            proved = {}
            for mname, e in margins.items():
                ok = _nonneg_poly(e, j, sp)
                proved[mname] = f"{sp.expand(e)} >= 0"
                audit.check(ok, f"sym {name} s={s}: {mname} >= 0 for all k >= {k0}")
            row["lanes"][f"{role} (r={r})"] = {"l": str(sp.expand(ell_expr)), "certified": proved}
        rows.append(row)
    return rows


def first_valid_k(q, s, lanes):
    """Least k >= 1 such that every condition of the step holds at n = q k + s (conditions
    are monotone in k).  Lanes: role -> (r, T)."""
    kmin = 1                                  # n >= q (Propositions 4.1/4.2 need n >= q)
    for role, (r, T) in lanes.items():
        beta = (s - r) // q + 1               # l_r(qk+s, q) = k + beta
        if role == "single":
            kmin = max(kmin, 2 - beta)
        else:
            kmin = max(kmin, T - beta)
            if role == "rec":                 # l < n  <=>  (q-1) k >= 1 + beta - s
                kmin = max(kmin, -(-(1 + beta - s) // (q - 1)))
    return kmin


def exact_threshold(q, assignments):
    """Least N such that for every n >= N some lane assignment satisfies all conditions
    (per residue class the valid k form a tail; the union over assignments is the tail
    from the smallest start).  Returns (N, {s: first valid n in class s})."""
    first = {}
    for s in range(q):
        first[s] = min(q * first_valid_k(q, s, lanes) + s for lanes in assignments)
    largest_fail = max(first[s] - q for s in range(q))
    return largest_fail + 1, first


def step_ok_int(n, q, lanes):
    """Integer (brute-force) evaluation of a step's conditions at length n."""
    if n < q:
        return False
    for role, (r, T) in lanes.items():
        length = ell(n, q, r)
        if role == "single":
            if length < 2:
                return False
        else:
            if length < T:
                return False
            if role == "rec" and not length < n:
                return False
    return True


N3_ASSIGN = {"fixed": [{"rec": (2, L_N3), "single": (1, 2)}],
             "any": [{"rec": (2, L_N3), "single": (1, 2)}, {"rec": (1, L_N3), "single": (2, 2)}]}
M3_ASSIGN = {"fixed": [{"rec": (1, K_M3), "aux": (2, L_N3), "single": (3, 2)}],
             "any": [{"rec": (v, K_M3), "aux": (i, L_N3), "single": (s, 2)}
                     for v, i, s in permutations((1, 2, 3))]}


def part1(audit, brute_hi):
    out = {"symbolic": {}, "thresholds": {}}
    try:
        import sympy  # noqa: F401
        have_sympy = True
    except ImportError:
        have_sympy = False
    audit.check(have_sympy, "part1: sympy available for the symbolic proof")
    if have_sympy:
        for name, spec in STEPS.items():
            out["symbolic"][name] = symbolic_step(name, spec, audit)

    # brute force: lane lengths are point counts, Lemma 2.2 table, q = 2, 3
    bad = 0
    for q in (2, 3):
        for n in range(q, 3001):
            counts = [0] * (q + 1)
            for x in range(1, n + 1):
                counts[(x - 1) % q + 1] += 1
            if any(counts[r] != ell(n, q, r) for r in range(1, q + 1)):
                bad += 1
            k, s = divmod(n, q)
            if q == 2 and [ell(n, 2, 1), ell(n, 2, 2)] != [k + s, k]:
                bad += 1
            if q == 3 and [ell(n, 3, r) for r in (1, 2, 3)] != [k + (s >= 1), k + (s >= 2), k]:
                bad += 1
    audit.check(bad == 0, "part1: lane lengths = point counts and Lemma 2.2 table, n <= 3000")

    # brute force: the proof's steps hold on [start, brute_hi] and the recursion lane lies
    # in [threshold, n - 1]; single lane >= 2
    for name, spec in STEPS.items():
        q, start, lanes = spec["q"], spec["start"], spec["lanes"]
        fails = [n for n in range(start, brute_hi + 1) if not step_ok_int(n, q, lanes)]
        audit.check(not fails, f"part1 brute: {name} holds for n in [{start}, {brute_hi}]",
                    fails[:5] or None)

    # exact thresholds (sharpness) for the fixed lanes and for any lane assignment
    for fam, table, q in (("N3", N3_ASSIGN, 2), ("M3", M3_ASSIGN, 3)):
        for rule, assigns in table.items():
            N, first = exact_threshold(q, assigns)
            # brute-force confirmation on [1, 5000]: the valid set is exactly the union of
            # the class tails, so N - 1 fails and everything >= N holds
            valid = [any(step_ok_int(n, q, a) for a in assigns) for n in range(0, 5001)]
            predicted = [n >= first[n % q] and n >= q for n in range(0, 5001)]
            audit.check(valid == predicted, f"part1: exact valid set of the {fam} step ({rule}) on [1,5000]")
            audit.check(not valid[N - 1] and all(valid[N:]), f"part1: {fam} {rule} step valid exactly from {N} on")
            out["thresholds"][f"{fam} {rule}"] = {"valid for all n >=": N,
                                                   "first valid n per residue": first}
    audit.check(out["thresholds"]["N3 fixed"]["valid for all n >="] == A_STEP,
                "part1: Theorem A's lanes need a >= 82 exactly (81 fails with r=2)")
    audit.check(out["thresholds"]["N3 any"]["valid for all n >="] == 81,
                "part1: with either N3 lane the step is valid for a >= 81")
    audit.check(out["thresholds"]["M3 fixed"]["valid for all n >="] == 325,
                "part1: Theorem B's own lanes are valid for every n >= 325 (not only >= 327)")
    audit.check(out["thresholds"]["M3 any"]["valid for all n >="] == 325,
                "part1: any M3 lane assignment is also valid exactly for n >= 325")

    # the lane triples at the boundary
    out["boundary lanes"] = {n: [ell(n, 3, r) for r in (1, 2, 3)] for n in (323, 324, 325, 326, 327)}
    out["boundary lanes"].update({f"a={a}": [ell(a, 2, 1), ell(a, 2, 2)] for a in (80, 81, 82)})
    audit.check(out["boundary lanes"][325] == [109, 108, 108] and out["boundary lanes"][326] == [109, 109, 108],
                "part1: lanes (109,108,108) at n=325 and (109,109,108) at n=326")
    audit.check(out["boundary lanes"]["a=81"] == [41, 40], "part1: a=81 has lanes (41, 40)")

    # Main Theorem split: [17,108] u [109, inf) = [17, inf); M3 moduli are multiples of 3 and
    # >= 2, hence >= 3 (the smallest positive multiple of 3 is 3)
    audit.check(min(m for m in range(2, 1000) if m % 3 == 0) == 3,
                "part1: every modulus >= 2 divisible by 3 is >= 3 (M3 subset of P)")
    audit.check(H_RANGES["P"][1] + 1 == K_M3 and H_RANGES["P"][0] == P_LO,
                "part1: P range [17,108] and M3 range from 109 are adjacent")
    return out


# ---------------------------------------------------------------------------------------
# part 2: length-only closures
# ---------------------------------------------------------------------------------------
def closure_ref(seeds, X, rule):
    """Least fixed point of the recursion on lengths 1..X (pure Python reference).
    seeds: {fam: set of lengths with a certificate}.  Returns {fam: bytearray(X+1)}."""
    sN, sM, sP = seeds["N3"], seeds["M3"], seeds["P"]
    N = bytearray(X + 1)
    M = bytearray(X + 1)
    P = bytearray(X + 1)
    for a in range(1, X + 1):
        l1, l2 = ell(a, 2, 1), ell(a, 2, 2)
        if rule == "literal":
            v = (a in sN) if a < A_STEP else (N[l2] and l1 >= 2)
        else:
            v = (a in sN) or (l2 < a and N[l2] and l1 >= 2)
            if rule == "any":
                v = v or (l1 < a and N[l1] and l2 >= 2)
        N[a] = 1 if v else 0
    for n in range(1, X + 1):
        L = (ell(n, 3, 1), ell(n, 3, 2), ell(n, 3, 3))
        if rule == "literal":
            v = (n in sM) if n < N_STEP else (M[L[0]] and N[L[1]] and L[2] >= 2)
        elif rule == "fixed":
            v = (n in sM) or (L[0] < n and M[L[0]] and N[L[1]] and L[2] >= 2)
        else:
            v = (n in sM) or any(L[iv] < n and M[L[iv]] and N[L[ii]] and L[is_] >= 2
                                 for iv, ii, is_ in permutations(range(3)))
        M[n] = 1 if v else 0
    for n in range(1, X + 1):
        if rule == "literal":
            v = (n in sP) if n < K_M3 else M[n]
        else:
            v = (n in sP) or M[n]
        P[n] = 1 if v else 0
    return {"N3": N, "M3": M, "P": P}


def closure_np(seeds, X, rule, prefix=4000, chunk=1 << 20):
    """Same closure, vectorised in blocks whose recursive lanes all lie below the block.
    Lengths <= prefix come from closure_ref; prefix >= 327 keeps the literal rule exact."""
    if prefix < N_STEP:
        raise ValueError("prefix must be >= 327")
    X0 = min(X, prefix)
    ref = closure_ref(seeds, X0, rule)
    arr = {}
    seed_mask = {}
    for fam in FAMS:
        arr[fam] = np.zeros(X + 1, dtype=bool)
        arr[fam][: X0 + 1] = np.frombuffer(bytes(ref[fam]), dtype=np.uint8).astype(bool)
        seed_mask[fam] = np.zeros(X + 1, dtype=bool)
        idx = [n for n in seeds[fam] if n <= X]
        seed_mask[fam][idx] = True
    N, M, P = arr["N3"], arr["M3"], arr["P"]
    lo = X0 + 1
    while lo <= X:                       # N3: for a in [lo, hi) both lanes are < lo
        hi = min(X + 1, 2 * lo - 1, lo + chunk)
        a = np.arange(lo, hi, dtype=np.int64)
        l1, l2 = ell(a, 2, 1), ell(a, 2, 2)
        v = N[l2] & (l2 < a) & (l1 >= 2)
        if rule == "any":
            v |= N[l1] & (l1 < a) & (l2 >= 2)
        if rule != "literal":
            v |= seed_mask["N3"][lo:hi]
        N[lo:hi] = v
        lo = hi
    lo = X0 + 1
    while lo <= X:                       # M3: for n in [lo, hi) every lane is < lo
        hi = min(X + 1, 3 * lo - 2, lo + chunk)
        n = np.arange(lo, hi, dtype=np.int64)
        L = [ell(n, 3, r) for r in (1, 2, 3)]
        if rule == "any":
            v = np.zeros(hi - lo, dtype=bool)
            for iv, ii, is_ in permutations(range(3)):
                v |= M[L[iv]] & (L[iv] < n) & N[L[ii]] & (L[is_] >= 2)
        else:
            v = M[L[0]] & (L[0] < n) & N[L[1]] & (L[2] >= 2)
        if rule != "literal":
            v |= seed_mask["M3"][lo:hi]
        M[lo:hi] = v
        lo = hi
    if X > X0:
        tail = M[X0 + 1:].copy()
        if rule != "literal":
            tail |= seed_mask["P"][X0 + 1:]
        P[X0 + 1:] = tail
    return arr


def intervals(mask, lo=1):
    """Maximal runs of True in mask[lo:], as [start, end] pairs."""
    m = np.asarray(mask, dtype=bool)[lo:]
    if m.size == 0:
        return []
    d = np.diff(np.concatenate(([0], m.view(np.int8), [0])))
    starts = np.flatnonzero(d == 1) + lo
    ends = np.flatnonzero(d == -1) + lo - 1
    return [[int(s), int(e)] for s, e in zip(starts, ends)]


def literal_usage(X):
    """Which (H) lengths does the literal recursion request when it builds P(n) for every
    n in [17, X]?  (Backward propagation of requests; lengths only.)"""
    reqN = np.zeros(X + 1, dtype=bool)
    n = np.arange(N_STEP, X + 1, dtype=np.int64)
    reqN[ell(n, 3, 2)] = True            # N3 lanes of every M3 step (M3 lanes are targets)
    hi = X + 1
    while hi > A_STEP:                   # N3 requests a >= 82 request l_2(a, 2) < lo
        lo = max(A_STEP, (hi + 1) // 2)
        a = np.arange(lo, hi, dtype=np.int64)
        a = a[reqN[lo:hi]]
        reqN[ell(a, 2, 2)] = True
        hi = lo
    used = {"N3": sorted(int(a) for a in np.flatnonzero(reqN[41:82]) + 41),
            "M3": list(range(109, min(326, X) + 1)),  # every M3 base length is itself a target
            "P": list(range(17, min(108, X) + 1))}
    return used


def descend_literal(n, seeds):
    """Third code path for part 2: follow the literal recursion for P(n) depth-first on
    lengths only (no closure arrays), asserting the step inequalities at every node.
    Returns the set of (family, length) leaves; raises KeyError on a missing base."""
    leaves = set()
    stack = [("P", n)]
    while stack:
        fam, m = stack.pop()
        if fam == "P":
            if m < K_M3:
                if m not in seeds["P"]:
                    raise KeyError(("P", m))
                leaves.add(("P", m))
            else:
                stack.append(("M3", m))
        elif fam == "M3":
            if m < N_STEP:
                if m not in seeds["M3"]:
                    raise KeyError(("M3", m))
                leaves.add(("M3", m))
            else:
                l1, l2, l3 = ell(m, 3, 1), ell(m, 3, 2), ell(m, 3, 3)
                if not (K_M3 <= l1 < m and l2 >= L_N3 and l3 >= 2):
                    raise AssertionError(("M3 step", m))
                stack.append(("M3", l1))
                stack.append(("N3", l2))
        else:
            if m < A_STEP:
                if m not in seeds["N3"]:
                    raise KeyError(("N3", m))
                leaves.add(("N3", m))
            else:
                l1, l2 = ell(m, 2, 1), ell(m, 2, 2)
                if not (L_N3 <= l2 < m and l1 >= 2):
                    raise AssertionError(("N3 step", m))
                stack.append(("N3", l2))
    return leaves


def boundary_lengths(X):
    pts = {17, 108, 109, 324, 325, 326, 327, 328, 329, 978, 979, 980, X - 1, X}
    for k in range(2, 40):
        for base in (2, 3):
            for d in (-2, -1, 0, 1, 2):
                pts.add(base ** k + d)
    for j in range(0, 12):
        for d in range(-3, 4):
            pts.add(327 * 3 ** j + d)
            pts.add(82 * 2 ** j * 3 + d)
    return sorted(p for p in pts if P_LO <= p <= X)


def part2(audit, disk, X, xcheck):
    out = {}
    seeds = h_seeds_on_disk(disk)
    counts = {fam: len(seeds[fam]) for fam in FAMS}
    out["(H) lengths on disk"] = {fam: [min(seeds[fam]), max(seeds[fam]), counts[fam]] for fam in FAMS}
    audit.check(sum(counts.values()) == H_COUNT and all(
        seeds[fam] == set(range(H_RANGES[fam][0], H_RANGES[fam][1] + 1)) for fam in FAMS),
        "part2: all 351 (H) files exist on disk")
    man = h_manifest(disk)
    out["(H) manifest sha256"] = man
    audit.check(man == H_MANIFEST_SHA256, "part2: (H) manifest equals the one recorded in section 11.2")

    # reference vs vectorised closure
    for rule in RULES:
        a = closure_ref(seeds, xcheck, rule)
        b = closure_np(seeds, xcheck, rule, prefix=500)
        same = all(np.array_equal(np.frombuffer(bytes(a[f]), dtype=np.uint8).astype(bool), b[f]) for f in FAMS)
        audit.check(same, f"part2: reference and vectorised closures agree ({rule}, X={xcheck})")

    out["closure from (H)"] = {}
    for rule in RULES:
        t = time.time()
        cl = closure_np(seeds, X, rule)
        res = {fam: intervals(cl[fam]) for fam in FAMS}
        res["seconds"] = round(time.time() - t, 2)
        out["closure from (H)"][rule] = res
        audit.check(res["P"] == [[P_LO, X]], f"part2: {rule} rule covers every n in [17, {X}] and nothing below 17")
        audit.check(res["M3"] == [[K_M3, X]], f"part2: {rule} rule: M3 domain is exactly [109, {X}]")
        audit.check(res["N3"] == [[L_N3, X]], f"part2: {rule} rule: N3 domain is exactly [41, {X}]")

    # third code path: depth-first descent for boundary lengths and random lengths
    import random
    rng = random.Random(20260924)
    sample = boundary_lengths(X) + [rng.randint(P_LO, X) for _ in range(20000)]
    leaves, bad = set(), []
    for n in sample:
        try:
            leaves |= descend_literal(n, seeds)
        except (KeyError, AssertionError) as e:
            bad.append((n, str(e)))
    audit.check(not bad, f"part2: literal descent reaches only (H) files for {len(sample)} boundary/random n <= {X}",
                bad[:5] or None)
    out["descent sample size"] = len(sample)
    out["descent: distinct (H) leaves reached"] = len(leaves)

    used = literal_usage(min(X, 10 ** 6))
    out["literal rule: (H) lengths requested for n in [17, min(X,1e6)]"] = {
        fam: [used[fam][0], used[fam][-1], len(used[fam])] for fam in FAMS}
    audit.check(used["N3"] == list(range(41, 82)), "part2: the literal rule requests every N3 base 41..81")

    # for comparison: the closure seeded by ALL files on disk (not only (H))
    allseeds = all_seeds_on_disk(disk)
    out["closure from all files on disk (comparison)"] = {}
    for rule in RULES:
        cl = closure_np(allseeds, min(X, 10 ** 6), rule)
        out["closure from all files on disk (comparison)"][rule] = {fam: intervals(cl[fam]) for fam in FAMS}
    return out


# ---------------------------------------------------------------------------------------
# part 3: moduli-only materialisation of the literal construction
# ---------------------------------------------------------------------------------------
def v3(m):
    v = 0
    while m % 3 == 0:
        m //= 3
        v += 1
    return v


class FixedRuleModuli:
    """Moduli (not residues) of the construction of sections 6-8, literal rule."""

    def __init__(self, base, memo_max):
        self.bN, self.bM = base["N3"], base["M3"]
        self.memoN, self.memoM = {}, {}
        self.memo_max = memo_max

    def n3(self, a):
        if a < L_N3:
            raise ValueError(a)
        if a < A_STEP:
            return self.bN[a]
        got = self.memoN.get(a)
        if got is None:                  # {(1,2)} u 2*N3(l_2(a,2)): moduli {2} u 2*D
            got = (2,) + tuple(2 * d for d in self.n3(ell(a, 2, 2)))
            self.memoN[a] = got
        return got

    def m3_lanes(self, n):
        """n >= 327: (D_N, D_M) = moduli of the N3 cover on lane 2 and the M3 cover on lane 1."""
        return self.n3(ell(n, 3, 2)), self.m3(ell(n, 3, 1))

    def m3(self, n):
        if n < K_M3:
            raise ValueError(n)
        if n < N_STEP:
            return self.bM[n]
        got = self.memoM.get(n)
        if got is None:                  # {(3,3)} u lift_{3,2}(N3) u lift_{3,1}(M3)
            dN, dM = self.m3_lanes(n)
            got = (3,) + tuple(3 * d for d in dN) + tuple(3 * d for d in dM)
            if n <= self.memo_max:
                self.memoM[n] = got
        return got


def lemma32_exact_criterion(audit, U=7):
    """Re-derivation of Lemma 3.2 in its sharp form: for finite sets D_N, D_M of positive
    integers, {3} u 3D_N u 3D_M has 1 + |D_N| + |D_M| elements iff 1 is in neither set
    and D_N, D_M are disjoint.  Exhaustive over all pairs of subsets of {1..U}; then the
    hypotheses of Lemma 3.2 (3 does not divide D_N >= 2, 3 divides D_M) imply the criterion."""
    bad = 0
    universe = range(1, U + 1)
    subsets = [frozenset(d for d in universe if mask >> (d - 1) & 1) for mask in range(1 << U)]
    for DN in subsets:
        for DM in subsets:
            distinct = len({3} | {3 * d for d in DN} | {3 * d for d in DM}) == 1 + len(DN) + len(DM)
            criterion = 1 not in DN and 1 not in DM and not (DN & DM)
            if distinct != criterion:
                bad += 1
            hyp = all(d >= 2 and d % 3 for d in DN) and all(d % 3 == 0 for d in DM)
            if hyp and not distinct:
                bad += 1
    audit.check(bad == 0, f"part3: Lemma 3.2 sharp criterion, all subset pairs of {{1..{U}}}")
    # element-level facts behind the valuation argument
    ok = all(v3(3 * d) == 1 and 3 * d >= 6 for d in range(2, 200001) if d % 3) and \
        all(v3(3 * d) >= 2 and 3 * d >= 9 for d in range(3, 200001, 3))
    audit.check(ok, "part3: v_3(3d)=1, 3d>=6 for 3 !| d >= 2; v_3(3d)>=2, 3d>=9 for 3 | d (d <= 2e5)")


def moduli_scan(base, NMAX):
    """Moduli checks of the literal construction built on `base` (real or mutated):
    N3 for a in [41, NMAX], M3 for n in [109, NMAX].  Returns ({kind: [lengths]}, stats);
    every list is empty iff the checks pass."""
    B = FixedRuleModuli(base, memo_max=-(-NMAX // 3))
    f = {"N3: not distinct": [], "N3: modulus < 2": [], "N3: multiple of 3": [],
         "N3 (a >= 82): 2 not exactly once": [], "N3 (a >= 82): section 9 closed form": [],
         "M3: not distinct": [], "M3: not divisible by 3": [], "M3: modulus 1 or 2": [],
         "M3: 3 not exactly once": [], "M3 step: Lemma 3.2 hypothesis on D_N": [],
         "M3 step: Lemma 3.2 hypothesis on D_M": [], "M3 step: v_3 of 3*D_N != 1 or < 6": [],
         "M3 step: v_3 of 3*D_M < 2 or < 9": [], "M3 step: groups {3}, 3D_N, 3D_M not disjoint": [],
         "M3 step: class count != 1 + |D_N| + |D_M|": []}
    two = {}
    for a in range(L_N3, NMAX + 1):
        ds = B.n3(a)
        if len(set(ds)) != len(ds):
            f["N3: not distinct"].append(a)
        if any(d < 2 for d in ds):
            f["N3: modulus < 2"].append(a)
        if any(d % 3 == 0 for d in ds):
            f["N3: multiple of 3"].append(a)
        two[a] = ds.count(2)
        if a >= A_STEP:
            if two[a] != 1:
                f["N3 (a >= 82): 2 not exactly once"].append(a)
            jj = 1                           # closed form of section 9
            while (a >> jj) > 81:
                jj += 1
            cf = sorted([2 ** i for i in range(1, jj + 1)] + [2 ** jj * d for d in base["N3"][a >> jj]])
            if cf != sorted(ds):
                f["N3 (a >= 82): section 9 closed form"].append(a)
    three = {}
    maxcls = (0, 0)
    for n in range(K_M3, NMAX + 1):
        ms = B.m3(n)
        maxcls = max(maxcls, (len(ms), n))
        if len(set(ms)) != len(ms):
            f["M3: not distinct"].append(n)
        if any(m % 3 for m in ms):
            f["M3: not divisible by 3"].append(n)
        if any(m in (1, 2) or m <= 0 for m in ms):
            f["M3: modulus 1 or 2"].append(n)
        three[n] = ms.count(3)
        if three[n] != 1:
            f["M3: 3 not exactly once"].append(n)
        if n >= N_STEP:
            dN, dM = B.m3_lanes(n)
            if len(set(dN)) != len(dN) or any(d < 2 or d % 3 == 0 for d in dN):
                f["M3 step: Lemma 3.2 hypothesis on D_N"].append(n)
            if len(set(dM)) != len(dM) or any(d < 2 or d % 3 for d in dM):
                f["M3 step: Lemma 3.2 hypothesis on D_M"].append(n)
            G1 = {3 * d for d in dN}
            G2 = {3 * d for d in dM}
            if any(v3(x) != 1 or x < 6 for x in G1):
                f["M3 step: v_3 of 3*D_N != 1 or < 6"].append(n)
            if any(v3(x) < 2 or x < 9 for x in G2):
                f["M3 step: v_3 of 3*D_M < 2 or < 9"].append(n)
            if 3 in G1 or 3 in G2 or G1 & G2:
                f["M3 step: groups {3}, 3D_N, 3D_M not disjoint"].append(n)
            if len(ms) != 1 + len(dN) + len(dM):
                f["M3 step: class count != 1 + |D_N| + |D_M|"].append(n)
    stats = {"N3 bases [41,81] by number of modulus-2 classes":
             {c: sum(1 for a in range(41, 82) if two[a] == c) for c in (0, 1)},
             "M3 lengths with modulus 3 exactly once": sum(1 for v in three.values() if v == 1),
             "largest M3 cover (classes, n)": list(maxcls), "builder": B}
    return f, stats


def _mutant(base, fam, n, fn):
    """Copy of `base` with the moduli tuple of fam/n replaced by fn(tuple)."""
    out = {f: dict(base[f]) for f in FAMS}
    out[fam][n] = tuple(fn(base[fam][n]))
    return out


def part3(audit, disk, NMAX, mut_nmax=3000):
    out = {}
    base = load_h_moduli(disk)
    # moduli-level checks of the (H) files themselves (family predicate, distinctness)
    pred = {"N3": lambda m: m >= 2 and m % 3 != 0, "M3": lambda m: m >= 3 and m % 3 == 0, "P": lambda m: m >= 3}
    for fam in FAMS:
        bad = [n for n, ms in base[fam].items() if len(set(ms)) != len(ms) or not all(pred[fam](m) for m in ms)]
        audit.check(not bad, f"part3: (H) {fam} moduli distinct and satisfy the family predicate", bad[:5] or None)
    out["(H) N3 bases containing modulus 2"] = sorted(n for n, ms in base["N3"].items() if 2 in ms)
    out["(H) M3 bases containing modulus 3"] = len([n for n, ms in base["M3"].items() if 3 in ms])
    out["(H) M3 bases lacking modulus 3"] = sorted(n for n, ms in base["M3"].items() if 3 not in ms)

    lemma32_exact_criterion(audit)

    fails, stats = moduli_scan(base, NMAX)
    for what, lst in fails.items():
        audit.check(not lst, f"part3: literal construction, lengths <= {NMAX}: {what} -> none", lst[:5] or None)
    base_two = stats["N3 bases [41,81] by number of modulus-2 classes"]
    out["N3 bases a in [41,81] by number of modulus-2 classes"] = base_two
    out["spec expectation 'exactly one 2 for every a in [41,NMAX]'"] = (
        "holds for every a >= 82; FALSE for all 41 base lengths 41..81 (no base certificate uses modulus 2; "
        "the proof never claims that one does)") if base_two[0] == 41 else f"base counts {base_two}"
    out["M3 lengths with modulus 3 exactly once"] = stats["M3 lengths with modulus 3 exactly once"]
    out["M3 lengths checked"] = NMAX - K_M3 + 1
    out["N3 lengths checked"] = NMAX - L_N3 + 1
    out["largest M3 cover (classes, n) in range"] = stats["largest M3 cover (classes, n)"]
    B = stats["builder"]

    # mutation self-test: the scan must catch violations of the lemma's hypotheses
    mutants = {
        "N3/41: first modulus -> 21 (multiple of 3)":
            (_mutant(base, "N3", 41, lambda ms: (21,) + ms[1:]),
             ["N3: multiple of 3", "M3 step: Lemma 3.2 hypothesis on D_N"]),
        "N3/50: first modulus -> 1":
            (_mutant(base, "N3", 50, lambda ms: (1,) + ms[1:]),
             ["N3: modulus < 2", "N3: not distinct", "M3 step: Lemma 3.2 hypothesis on D_N"]),
        "M3/110: a modulus -> 4 (not a multiple of 3)":
            (_mutant(base, "M3", 110, lambda ms: tuple(4 if m == max(ms) else m for m in ms)),
             ["M3: not divisible by 3", "M3 step: Lemma 3.2 hypothesis on D_M"]),
        "M3/200: modulus 3 removed":
            (_mutant(base, "M3", 200, lambda ms: tuple(m for m in ms if m != 3)),
             ["M3: 3 not exactly once"]),
    }
    mres = {}
    for name, (mb, expected) in mutants.items():
        mf, _ = moduli_scan(mb, mut_nmax)
        caught = {k: (v[0], len(v)) for k, v in mf.items() if v}
        mres[name] = caught
        audit.check(all(mf[e] for e in expected), f"part3 mutation self-test: {name} is caught", caught)
    # removing modulus 3 from an M3 base has no effect on n >= 327 (the step adds (3,3))
    audit.check(mres["M3/200: modulus 3 removed"].get("M3: 3 not exactly once", (0, 0)) == (200, 1),
                "part3 mutation self-test: a base without modulus 3 affects only its own length")
    out["mutation self-test (first failing length, count) per kind"] = mres

    # incidental: class counts of section 9 (count-only recursion, lengths only)
    cN_base = {a: len(ms) for a, ms in base["N3"].items()}
    cM_base = {n: len(ms) for n, ms in base["M3"].items()}

    def cN(a):
        c = 0
        while a > 81:
            a, c = ell(a, 2, 2), c + 1
        return c + cN_base[a]

    memo = {}

    def cM(n):
        if n <= 326:
            return cM_base[n]
        if n not in memo:
            memo[n] = 1 + cN(ell(n, 3, 2)) + cM(ell(n, 3, 1))
        return memo[n]
    table = {10 ** 3: 61, 10 ** 4: 122, 10 ** 5: 184, 10 ** 6: 255, 10 ** 9: 495, 10 ** 18: 1599, 10 ** 100: 37722}
    got = {e: cM(e) for e in table}
    audit.check(got == table, "part3 (incidental): class counts of the section 9 table", {str(k): v for k, v in got.items()})
    audit.check(len(B.m3(1000)) == 61 and len(B.m3(10000)) == 122, "part3 (incidental): materialised counts at 1e3, 1e4")
    return out


# ---------------------------------------------------------------------------------------
# part 4: sharpness remarks and minimal base sets
# ---------------------------------------------------------------------------------------
def covers_P(cl, X):
    """First n in [17, X] with no P cover, or None."""
    P = cl["P"]
    for n in range(P_LO, X + 1):
        if not P[n]:
            return n
    return None


def minimal_h_subset(seeds, rule, X, audit):
    """Every (H) file that is individually removable (closure still yields every P(n) and
    re-derives the file's own length) and, for the others, a witness n with no P cover.
    Then the complement of the removable files is shown to be sufficient."""
    full = closure_ref(seeds, X, rule)
    audit.check(covers_P(full, X) is None, f"part4: (H) covers [17,{X}] under the {rule} rule")
    removable, witness, undecided = [], {}, []
    for fam in FAMS:
        for b in sorted(seeds[fam]):
            s2 = {f: (seeds[f] - {b} if f == fam else seeds[f]) for f in FAMS}
            cl = closure_ref(s2, X, rule)
            miss = covers_P(cl, X)
            if miss is not None:
                witness[f"{fam}/{b}"] = miss
            elif cl[fam][b]:
                removable.append((fam, b))
            else:
                undecided.append((fam, b))
    audit.check(not undecided, f"part4 ({rule}): every (H) file is either re-derived or has a witness", undecided[:5] or None)
    s_min = {f: seeds[f] - {b for (g, b) in removable if g == f} for f in FAMS}
    cl = closure_ref(s_min, X, rule)
    rederived = all(cl[f][b] for f in FAMS for b in seeds[f])
    audit.check(rederived, f"part4 ({rule}): the minimal subset re-derives every (H) length (so it suffices for all n)")
    return {"removable": [f"{f}/{b}" for f, b in removable],
            "minimal size": sum(len(s_min[f]) for f in FAMS),
            "minimal set": {f: intervals(np.isin(np.arange(max(seeds[f]) + 1), sorted(s_min[f]))) for f in FAMS},
            "largest necessity witness n": max(witness.values()) if witness else None,
            "witness examples": {k: witness[k] for k in ("N3/41", "N3/80", "N3/81", "M3/109", "M3/324", "P/17")
                                 if k in witness}}


def forced_bases_contiguous(audit):
    """The 'lower end is forced' remarks: with a contiguous domain [L, inf) (N3) or
    [K, inf) (M3, N3 from Theorem A), the lengths >= L that no step reaches must all be
    bases; check that for every smaller threshold one of them has no cover (NO_N3/NO_M3)."""
    out = {}
    for rule in ("fixed", "any"):
        bad = []
        for L in range(1, L_N3 + 1):
            assigns = N3_ASSIGN[rule]
            forced = [a for a in range(L, 4 * L + 10)
                      if not any(step_ok_int(a, 2, {r: (lr, (L if r == "rec" else t)) for r, (lr, t) in asg.items()})
                                 for asg in assigns)]
            blocked = sorted(set(forced) & NO_N3)
            if (L <= 40 and not blocked) or (L == 41 and blocked):
                bad.append(L)
            if L in (34, 40, 41):
                out[f"N3 {rule} L={L}: forced bases"] = [forced[0], forced[-1], len(forced)]
                out[f"N3 {rule} L={L}: forced bases with no N3 cover"] = blocked
        audit.check(not bad, f"part4: N3 lower end ({rule} lanes): every L <= 40 is blocked, L = 41 is not", bad or None)
        bad = []
        for K in range(1, K_M3 + 1):
            assigns = [{"rec": (asg["rec"][0], K), "aux": asg["aux"], "single": asg["single"]} for asg in M3_ASSIGN[rule]]
            forced = [n for n in range(K, 3 * max(K, 41) + 10) if not any(step_ok_int(n, 3, asg) for asg in assigns)]
            blocked = sorted(set(forced) & NO_M3)
            if (K <= 108 and not blocked) or (K == 109 and blocked):
                bad.append(K)
            if K in (98, 108, 109):
                out[f"M3 {rule} K={K}: forced bases"] = [forced[0], forced[-1], len(forced)]
                out[f"M3 {rule} K={K}: forced bases with no M3 cover"] = blocked
        audit.check(not bad, f"part4: M3 lower end ({rule} lanes): every K <= 108 is blocked, K = 109 is not", bad or None)
    return out


def literal_check(n, classes, family):
    """Definition check of a cover of length n (used only in part 4 for the three covers that
    replace M3/325, M3/326 and N3/81): moduli >= 2 and distinct, the family predicate,
    every x in [1, n] in exactly one class, every class with >= 2 hits in [1, n]."""
    ms = [m for _, m in classes]
    if any(m < 2 for m in ms) or len(set(ms)) != len(ms):
        return False
    if family == "N3" and any(m % 3 == 0 for m in ms):
        return False
    if family == "M3" and any(m % 3 for m in ms):
        return False
    hits = [0] * (n + 1)
    for a, m in classes:
        h = 0
        for x in range(1, n + 1):
            if (x - a) % m == 0:
                hits[x] += 1
                h += 1
        if h < 2:
            return False
    return all(hits[x] == 1 for x in range(1, n + 1))


def concrete_replacements(audit, disk):
    """Build, with residues, the covers that make M3/325, M3/326 (Theorem B's own lanes) and
    N3/81 (Proposition 4.1 with r = 1, r_s = 2) redundant, from retained (H) bases only,
    and check them against the definition."""
    def load(fam, n):
        return [tuple(c) for c in json.loads(disk[fam][n].read_text())["classes"]]

    def lift(C, q, r):
        return [(r + q * (c - 1), q * d) for c, d in C]

    def n3_literal(a):                    # Theorem A's rule
        return load("N3", a) if a < A_STEP else [(1, 2)] + lift(n3_literal(ell(a, 2, 2)), 2, 2)
    built = {}
    for n in (325, 326):
        l1, l2, l3 = ell(n, 3, 1), ell(n, 3, 2), ell(n, 3, 3)
        built[f"M3/{n} from M3/{l1} + N3({l2}), lanes {(l1, l2, l3)}"] = (
            n, [(3, 3)] + lift(n3_literal(l2), 3, 2) + lift(load("M3", l1), 3, 1), "M3")
    built["N3/81 from N3/41 on lane 1, single class (2,2) on lane 2"] = (
        81, [(2, 2)] + lift(load("N3", 41), 2, 1), "N3")
    out = {}
    for name, (n, C, fam) in built.items():
        ok = literal_check(n, C, fam)
        out[name] = {"classes": len(C), "valid": ok}
        audit.check(ok, f"part4: concrete replacement {name} is a valid {fam} cover")
    # control: the checker rejects a broken variant (drop the single class)
    n, C, fam = built[next(iter(built))]
    audit.check(not literal_check(n, C[1:], fam), "part4: literal checker rejects the cover without its single class")
    return out


def section_10_3(audit, disk, X):
    """Section 10.3: M3 bases {98..107} u [109,291] u {324} (plus (H) N3 and P) suffice
    with some lane assignment.  Also: what the fixed lanes need with those files."""
    seeds = h_seeds_on_disk(disk)
    alt = set(range(98, 108)) | set(range(109, 292)) | {324}
    ok_disk = alt <= set(disk["M3"])
    audit.check(ok_disk, "part4: the section 10.3 M3 files exist on disk")
    s = {"N3": seeds["N3"], "M3": alt, "P": seeds["P"]}
    out = {}
    for rule in ("any", "fixed"):
        cl = closure_np(s, X, rule)
        out[rule] = {"P": intervals(cl["P"])[:4], "M3": intervals(cl["M3"])[:6]}
    audit.check(out["any"]["P"] == [[P_LO, X]], f"part4: section 10.3 set covers [17,{X}] with any lane assignment")
    # with the proof's fixed lanes, 322 and 323 are not reached from that set
    cl = closure_ref(s, 1200, "fixed")
    missing = [n for n in range(109, 1201) if not cl["M3"][n]]
    out["fixed lanes: M3 lengths in [109,1200] not reached"] = missing[:20]
    audit.check(missing[:2] == [322, 323], "part4: with the fixed lanes the section 10.3 set misses M3(322), M3(323)")
    s2 = {"N3": seeds["N3"], "M3": alt | {322, 323}, "P": seeds["P"]}
    cl2 = closure_np(s2, X, "fixed")
    audit.check(intervals(cl2["P"]) == [[P_LO, X]], "part4: with the fixed lanes the section 10.3 set needs 322, 323 added")
    return out


def disk_minimum(audit, disk, rule, X=1200, workers=2, time_limit=120.0):
    """Minimum number of certificate files (among ALL files on disk) whose closure yields
    every P(n), n in [17, X] (CP-SAT, exact on the window).  The optimum is a lower bound
    for the infinite problem; it is attained if the optimal set's closure contains
    N3 [51,101] and M3 [109,326] (then Theorem B's step, whose N3 lanes are >= 109,
    continues it for every n)."""
    try:
        from ortools.sat.python import cp_model
    except ImportError:
        return {"skipped": "ortools not available"}
    files = [(f, n) for f in FAMS for n in sorted(disk[f]) if n <= X]
    m = cp_model.CpModel()
    b = {fn: m.NewBoolVar(f"b_{fn[0]}_{fn[1]}") for fn in files}
    x = {(f, n): m.NewBoolVar(f"x_{f}_{n}") for f in FAMS for n in range(0, X + 1)}
    for f in FAMS:
        m.Add(x[(f, 0)] == 0)
    for a in range(1, X + 1):             # N3 support
        opts = []
        if ("N3", a) in b:
            opts.append(b[("N3", a)])
        l1, l2 = ell(a, 2, 1), ell(a, 2, 2)
        cand = [(l2, l1)] + ([(l1, l2)] if rule == "any" else [])
        for rec, single in cand:
            if 1 <= rec < a and single >= 2:
                opts.append(x[("N3", rec)])
        m.AddBoolOr(opts + [x[("N3", a)].Not()])
    for n in range(1, X + 1):             # M3 support
        opts = []
        if ("M3", n) in b:
            opts.append(b[("M3", n)])
        L = {r: ell(n, 3, r) for r in (1, 2, 3)}
        assigns = [(1, 2, 3)] if rule == "fixed" else list(permutations((1, 2, 3)))
        for rv, ri, rs in assigns:
            if 1 <= L[rv] < n and L[ri] >= 1 and L[rs] >= 2:
                y = m.NewBoolVar("")
                m.AddImplication(y, x[("M3", L[rv])])
                m.AddImplication(y, x[("N3", L[ri])])
                opts.append(y)
        m.AddBoolOr(opts + [x[("M3", n)].Not()])
    for n in range(1, X + 1):             # P support
        opts = [x[("M3", n)]]
        if ("P", n) in b:
            opts.append(b[("P", n)])
        m.AddBoolOr(opts + [x[("P", n)].Not()])
    for n in range(P_LO, X + 1):
        m.Add(x[("P", n)] == 1)
    m.Minimize(sum(b.values()))
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = workers
    solver.parameters.max_time_in_seconds = time_limit
    st = solver.Solve(m)
    status = solver.StatusName(st)
    res = {"status": status}
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return res
    chosen = {f: sorted(n for (g, n) in files if g == f and solver.Value(b[(g, n)])) for f in FAMS}
    res["minimum"] = int(round(solver.ObjectiveValue()))
    res["lower bound"] = int(round(solver.BestObjectiveBound()))
    res["one optimal set"] = {f: intervals(np.isin(np.arange(max(chosen[f] or [0]) + 1), chosen[f])) for f in FAMS}
    res["sizes"] = {f: len(chosen[f]) for f in FAMS}
    cl = closure_ref({f: set(chosen[f]) for f in FAMS}, 5000, rule)
    tail_ok = all(cl["N3"][a] for a in range(51, 102)) and all(cl["M3"][n] for n in range(109, 327))
    covers = covers_P(cl, 5000) is None
    res["closure of that set covers [17,5000] and contains N3[51,101], M3[109,326]"] = bool(tail_ok and covers)
    audit.check(status == "OPTIMAL" and tail_ok and covers, f"part4: disk-wide minimum ({rule}) is optimal and extends to all n")
    return res


def part4(audit, disk, X, minimal_X, do_disk_min):
    out = {}
    seeds = h_seeds_on_disk(disk)
    for rule in RULES:
        out[f"minimal subset of (H), {rule} rule"] = minimal_h_subset(seeds, rule, minimal_X, audit)
    lit = out["minimal subset of (H), literal rule"]
    fix = out["minimal subset of (H), fixed rule"]
    anyr = out["minimal subset of (H), any rule"]
    audit.check(lit["removable"] == [] and lit["minimal size"] == 351, "part4: literal rule needs all 351 (H) files")
    audit.check(fix["removable"] == ["M3/325", "M3/326"] and fix["minimal size"] == 349,
                "part4: fixed lanes: exactly M3/325 and M3/326 are removable (349 files remain)")
    audit.check(anyr["removable"] == ["N3/81", "M3/325", "M3/326"] and anyr["minimal size"] == 348,
                "part4: any lane: exactly N3/81, M3/325, M3/326 are removable (348 files remain)")
    out["concrete replacements for the removable files"] = concrete_replacements(audit, disk)
    out["lower-end remarks (sections 6, 7)"] = forced_bases_contiguous(audit)
    out["section 10.3 alternative"] = section_10_3(audit, disk, min(X, 10 ** 6))
    if do_disk_min:
        out["minimum over all files on disk"] = {rule: disk_minimum(audit, disk, rule) for rule in ("fixed", "any")}
    return out


# ---------------------------------------------------------------------------------------
def run_audit(X=10 ** 7, NMAX=30000, minimal_X=3000, xcheck=200000, brute_hi=300000, disk_min=True):
    audit = Audit()
    summary = {"repo": str(REPO), "X": X, "NMAX": NMAX}
    t0 = time.time()
    disk = scan_disk(audit)
    summary["files on disk"] = {fam: len(disk[fam]) for fam in FAMS}
    t = time.time()
    summary["part1"] = part1(audit, brute_hi)
    summary["part1"]["seconds"] = round(time.time() - t, 1)
    t = time.time()
    summary["part2"] = part2(audit, disk, X, xcheck)
    summary["part2"]["seconds"] = round(time.time() - t, 1)
    t = time.time()
    summary["part3"] = part3(audit, disk, NMAX)
    summary["part3"]["seconds"] = round(time.time() - t, 1)
    t = time.time()
    summary["part4"] = part4(audit, disk, X, minimal_X, disk_min)
    summary["part4"]["seconds"] = round(time.time() - t, 1)
    summary["checks"] = len(audit.checks)
    summary["failed"] = audit.failures()
    summary["all checks"] = [("PASS " if c["ok"] else "FAIL ") + c["check"] for c in audit.checks]
    summary["seconds"] = round(time.time() - t0, 1)
    return summary, audit


class AuditThresholdsTest(unittest.TestCase):
    def test_quick_audit(self):
        summary, audit = run_audit(X=10 ** 5, NMAX=3000, minimal_X=3000, xcheck=20000,
                                   brute_hi=20000, disk_min=False)
        self.assertEqual(audit.failures(), [])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quick", action="store_true", help="X = 10**5, NMAX = 3000, no disk-wide minimum")
    ap.add_argument("--X", type=int, default=None, help="closure range [17, X] (default 10**7)")
    ap.add_argument("--nmax", type=int, default=None, help="moduli materialisation up to NMAX (default 30000)")
    ap.add_argument("--no-disk-min", action="store_true", help="skip the CP-SAT disk-wide minimum")
    ap.add_argument("--json", default=None, help="write the JSON summary to this file")
    args = ap.parse_args()
    if args.quick:
        kw = dict(X=10 ** 5, NMAX=3000, xcheck=20000, brute_hi=20000, disk_min=False)
    else:
        kw = dict(X=10 ** 7, NMAX=30000, disk_min=not args.no_disk_min)
    if args.X is not None:
        kw["X"] = args.X
    if args.nmax is not None:
        kw["NMAX"] = args.nmax
    summary, audit = run_audit(**kw)
    text = json.dumps(summary, indent=1, default=str)
    if args.json:
        Path(args.json).write_text(text + "\n")
    print(text)
    print(f"{len(audit.checks)} checks, {len(audit.failures())} failed", file=sys.stderr)
    sys.exit(0 if not audit.failures() else 1)


if __name__ == "__main__":
    main()
