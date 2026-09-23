#!/usr/bin/env python3
"""Lane lemma, the N3 / M3 recursions, domain closure and build_P(n) for P05.

Notation (src/p05/README.md has the full write-up).  A class is (a, m), 1 <= a <= m, standing
for S(a, m) = {a, a+m, ...} ∩ [1, n].  For q >= 2 and r in 1..q the *lane*
    Λ_r(n, q) = {x in [1, n] : x == r (mod q)} = {r + q(t - 1) : t = 1..ℓ_r},
    ℓ_r = floor((n - r) / q) + 1,
so ℓ_1 >= ℓ_2 >= ... >= ℓ_q.

Lane lemma.  If C is a cover of length ℓ_r then
    lift_{q,r}(C) = {(r + q(c - 1), q d) : (c, d) in C}
partitions Λ_r exactly, class by class with the same hit counts: the points of [1, n] in the
class (r + q(c-1), q d) are exactly r + q(t - 1) for the t in [1, ℓ_r] with t == c (mod d).
The single class (r, q) covers Λ_r with ℓ_r hits.  Residues stay normalized: 1 <= r + q(c-1) <= q d.

Recursions (moduli separated by 3-adic valuation, so they never collide):
    N3(a) = {(r_s, 2)} ∪ lift_{2,r}(N3(ℓ_r)),                     {r_s, r} = {1, 2},
            needs ℓ_{r_s} >= 2 and ℓ_r in dom(N3);
            moduli: 2 and 2·D (D ⊂ N3 moduli, all >= 2): no multiple of 3, and 2 != 2d.
    M3(n) = {(r_s, 3)} ∪ lift_{3,r_i}(N3(ℓ_{r_i})) ∪ lift_{3,r_v}(M3(ℓ_{r_v})),  {r_s, r_i, r_v} = {1, 2, 3},
            needs ℓ_{r_s} >= 2, ℓ_{r_i} in dom(N3), ℓ_{r_v} in dom(M3);
            moduli: 3 (v3 = 1), 3·D_N3 (v3 = 1, >= 6), 3·D_M3 (v3 >= 2): pairwise distinct.
    Every M3 cover has all moduli >= 3, hence is a P cover.

Deterministic rule (documented in the README):
    * prefer="base" (default): a base certificate for (family, n) is used whenever it exists;
      otherwise the recursion is applied with the FIRST admissible lane assignment in the order
          N3: (r, r_s) = (2, 1), (1, 2)        [recurse on the shorter lane 2 first]
          M3: (r_v, r_i, r_s) = (1,2,3), (1,3,2), (2,1,3), (2,3,1), (3,1,2), (3,2,1)
              [M3 on the longest lane, N3 on the middle one, single class on the shortest]
    * prefer="recursion": the same assignment order, but a base certificate is used only when
      no assignment is admissible (shows which base certificates the proof really needs).
    build_P(n) = M3(n) if n is in dom(M3), else the direct P base certificate, else error.

CLI:
    python3 -m src.p05.construct --n 1000                 # certificate JSON on stdout
    python3 -m src.p05.construct --range 17 100000 --check
    python3 -m src.p05.construct --domain --bound 5000
"""
from __future__ import annotations

import argparse
import functools
import json
import sys
import time
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from src.p05.families import definition_check, fast_check  # type: ignore
else:
    from .families import definition_check, fast_check

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BASE_DIR = REPO_ROOT / "results" / "P05" / "base"
DEFAULT_LEDGER = REPO_ROOT / "results" / "P05" / "ledger.jsonl"

Class = Tuple[int, int]
Cover = Tuple[Class, ...]

N3_ORDER: Tuple[Tuple[int, int], ...] = ((2, 1), (1, 2))                  # (r, r_s)
M3_ORDER: Tuple[Tuple[int, int, int], ...] = ((1, 2, 3), (1, 3, 2), (2, 1, 3),
                                              (2, 3, 1), (3, 1, 2), (3, 2, 1))  # (r_v, r_i, r_s)


class NotInDomain(ValueError):
    """Raised when the construction cannot produce a cover of the requested length."""


# ----------------------------------------------------------------------------
# lane lemma
# ----------------------------------------------------------------------------
def lane_length(n: int, q: int, r: int) -> int:
    """ℓ_r = #{x in [1, n] : x == r (mod q)} for 1 <= r <= q (0 if r > n)."""
    if not (q >= 1 and 1 <= r <= q):
        raise ValueError("need q >= 1 and 1 <= r <= q")
    return max(0, (n - r) // q + 1)


def lane_lengths(n: int, q: int) -> List[int]:
    """[ℓ_1, ..., ℓ_q] (non-increasing)."""
    return [lane_length(n, q, r) for r in range(1, q + 1)]


def lane_points(n: int, q: int, r: int) -> List[int]:
    """Λ_r = [r, r + q, ...] ∩ [1, n]."""
    return list(range(r, n + 1, q))


def lift(cover: Iterable[Class], q: int, r: int) -> List[Class]:
    """lift_{q,r}(C) = [(r + q(c - 1), q d) for (c, d) in C]."""
    return [(r + q * (c - 1), q * d) for (c, d) in cover]


# ----------------------------------------------------------------------------
# base certificates
# ----------------------------------------------------------------------------
def load_bases(base_dir: Path = DEFAULT_BASE_DIR, strict: bool = False) -> Dict[str, Dict[int, Cover]]:
    """Load results/P05/base/<family>/n*.json; every certificate is checked on load
    (fast_check always, definition_check too if strict).  A failing certificate raises."""
    out: Dict[str, Dict[int, Cover]] = {"P": {}, "N3": {}, "M3": {}}
    base_dir = Path(base_dir)
    for fam in out:
        d = base_dir / fam
        if not d.is_dir():
            continue
        for f in sorted(d.glob("n*.json")):
            with open(f) as fh:
                cert = json.load(fh)
            n = cert["n"]
            if f.name != f"n{n:04d}.json" or cert.get("family") != fam or cert.get("min_hits") != 2:
                raise ValueError(f"{f}: file name / family / min_hits mismatch")
            classes = tuple((int(a), int(m)) for a, m in cert["classes"])
            ok, reasons = fast_check(n, classes, fam, 2)
            if ok and strict:
                ok, reasons = definition_check(n, classes, fam, 2)
            if not ok:
                raise ValueError(f"{f}: base certificate fails the check: {reasons[:3]}")
            out[fam][n] = classes
    return out


# ----------------------------------------------------------------------------
# the construction
# ----------------------------------------------------------------------------
class Construction:
    """Deterministic N3 / M3 / P builder over a fixed set of base certificates."""

    def __init__(self, bases: Optional[Dict[str, Dict[int, Cover]]] = None, prefer: str = "base",
                 cache_size: int = 4096):
        if prefer not in ("base", "recursion"):
            raise ValueError("prefer must be 'base' or 'recursion'")
        self.bases = bases if bases is not None else load_bases()
        for fam in ("P", "N3", "M3"):
            self.bases.setdefault(fam, {})
        self.prefer = prefer
        self.in_N3 = functools.lru_cache(maxsize=None)(self._in_N3)
        self.in_M3 = functools.lru_cache(maxsize=None)(self._in_M3)
        self.N3 = functools.lru_cache(maxsize=cache_size)(self._N3)
        self.M3 = functools.lru_cache(maxsize=cache_size)(self._M3)

    # -- domain membership (same set for both preferences) --------------------
    def n3_choice(self, a: int) -> Optional[Tuple[int, int]]:
        """First admissible (r, r_s) for the N3 recursion at length a, or None."""
        L = lane_lengths(a, 2)
        for r, rs in N3_ORDER:
            if L[rs - 1] >= 2 and L[r - 1] < a and self.in_N3(L[r - 1]):
                return r, rs
        return None

    def m3_choice(self, n: int) -> Optional[Tuple[int, int, int]]:
        """First admissible (r_v, r_i, r_s) for the M3 recursion at length n, or None."""
        L = lane_lengths(n, 3)
        for rv, ri, rs in M3_ORDER:
            if (L[rs - 1] >= 2 and L[ri - 1] < n and L[rv - 1] < n
                    and self.in_N3(L[ri - 1]) and self.in_M3(L[rv - 1])):
                return rv, ri, rs
        return None

    def _in_N3(self, a: int) -> bool:
        if a < 2:
            return False
        return a in self.bases["N3"] or self.n3_choice(a) is not None

    def _in_M3(self, n: int) -> bool:
        if n < 2:
            return False
        return n in self.bases["M3"] or self.m3_choice(n) is not None

    def in_P(self, n: int) -> bool:
        return self.in_M3(n) or n in self.bases["P"]

    # -- builders ----------------------------------------------------------------
    def _N3(self, a: int) -> Cover:
        base = self.bases["N3"].get(a)
        if base is not None and self.prefer == "base":
            return base
        ch = self.n3_choice(a)
        if ch is None:
            if base is not None:
                return base
            raise NotInDomain(f"N3({a}) is not in the domain")
        r, rs = ch
        return ((rs, 2),) + tuple(lift(self.N3(lane_length(a, 2, r)), 2, r))

    def _M3(self, n: int) -> Cover:
        base = self.bases["M3"].get(n)
        if base is not None and self.prefer == "base":
            return base
        ch = self.m3_choice(n)
        if ch is None:
            if base is not None:
                return base
            raise NotInDomain(f"M3({n}) is not in the domain")
        rv, ri, rs = ch
        return (((rs, 3),)
                + tuple(lift(self.N3(lane_length(n, 3, ri)), 3, ri))
                + tuple(lift(self.M3(lane_length(n, 3, rv)), 3, rv)))

    def build(self, n: int, family: str = "P") -> Cover:
        if family == "N3":
            return self.N3(n)
        if family == "M3":
            return self.M3(n)
        if family != "P":
            raise ValueError(f"unknown family {family!r}")
        if self.in_M3(n):
            return self.M3(n)
        if n in self.bases["P"]:
            return self.bases["P"][n]
        raise NotInDomain(f"P({n}): not in dom(M3) and no direct P base certificate")

    def derivation(self, n: int, family: str = "P") -> str:
        """Human-readable derivation tree, e.g. M3(1000)=[single r=3] + N3(333)@r=2 + M3(334)@r=1."""
        if family == "P":
            if self.in_M3(n):
                return self.derivation(n, "M3")
            if n in self.bases["P"]:
                return f"P({n})=base"
            raise NotInDomain(f"P({n})")
        fam_bases = self.bases[family]
        choice = self.n3_choice(n) if family == "N3" else self.m3_choice(n)
        if n in fam_bases and (self.prefer == "base" or choice is None):
            return f"{family}({n})=base"
        if choice is None:
            raise NotInDomain(f"{family}({n})")
        if family == "N3":
            r, rs = choice
            return (f"N3({n})=[single ({rs},2)] + lift2@{r}("
                    f"{self.derivation(lane_length(n, 2, r), 'N3')})")
        rv, ri, rs = choice
        return (f"M3({n})=[single ({rs},3)] + lift3@{ri}({self.derivation(lane_length(n, 3, ri), 'N3')})"
                f" + lift3@{rv}({self.derivation(lane_length(n, 3, rv), 'M3')})")

    def bases_used(self, n: int, family: str = "P", acc: Optional[Set[Tuple[str, int]]] = None
                   ) -> Set[Tuple[str, int]]:
        """Set of (family, n') base certificates the build of (family, n) uses."""
        acc = set() if acc is None else acc
        if family == "P":
            if self.in_M3(n):
                return self.bases_used(n, "M3", acc)
            acc.add(("P", n))
            return acc
        choice = self.n3_choice(n) if family == "N3" else self.m3_choice(n)
        if n in self.bases[family] and (self.prefer == "base" or choice is None):
            acc.add((family, n))
            return acc
        if choice is None:
            raise NotInDomain(f"{family}({n})")
        if family == "N3":
            r, _ = choice
            return self.bases_used(lane_length(n, 2, r), "N3", acc)
        rv, ri, _ = choice
        self.bases_used(lane_length(n, 3, ri), "N3", acc)
        return self.bases_used(lane_length(n, 3, rv), "M3", acc)


# ----------------------------------------------------------------------------
# domain report
# ----------------------------------------------------------------------------
def ranges(ns: Iterable[int]) -> str:
    """Compress sorted integers into '1-3, 7, 9-12'."""
    ns = sorted(set(ns))
    if not ns:
        return "(none)"
    out, lo, prev = [], ns[0], ns[0]
    for x in ns[1:]:
        if x == prev + 1:
            prev = x
            continue
        out.append(f"{lo}" if lo == prev else f"{lo}-{prev}")
        lo = prev = x
    out.append(f"{lo}" if lo == prev else f"{lo}-{prev}")
    return ", ".join(out)


def ledger_status(ledger: Path = DEFAULT_LEDGER) -> Dict[Tuple[str, int], str]:
    """Latest status per (family, n) in the ledger (SAT/INFEASIBLE/UNKNOWN/...)."""
    st: Dict[Tuple[str, int], str] = {}
    if Path(ledger).exists():
        with open(ledger) as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                row = json.loads(line)
                if row.get("problem") == "P05":
                    key = (row["family"], row["n"])
                    # a SAT line is never overridden by a later UNKNOWN (a certificate exists)
                    if st.get(key) == "SAT" and row["status"] != "SAT":
                        continue
                    st[key] = row["status"]
    return st


def infinite_thresholds(c: Construction, bound: int) -> Tuple[Optional[int], Optional[int]]:
    """Return (L, K):
    L = least L >= 2 with [L, 2L] ⊆ dom(N3) (computed); then dom(N3) ⊇ [L, ∞), because for
        a >= 2L + 1 both lanes mod 2 have length >= floor(a/2) >= L (and < a), so the
        recursion applies with either lane (strong induction).
    K = least K >= max(L, 2) with [K, 3K - 1] ⊆ dom(M3); then dom(M3) ⊇ [K, ∞), because for
        n >= 3K every lane mod 3 has length >= floor(n/3) >= K >= L (and < n), so M3 on one lane,
        N3 on another and the single class on the third is admissible (strong induction).
    Each is None if not found below ``bound``."""
    L = next((L for L in range(2, bound // 2 + 1) if all(c.in_N3(a) for a in range(L, 2 * L + 1))), None)
    if L is None:
        return None, None
    K = next((K for K in range(max(L, 2), (bound + 1) // 3 + 1)
              if all(c.in_M3(n) for n in range(K, 3 * K))), None)
    return L, K


def domain_report(c: Construction, bound: int, ledger: Path = DEFAULT_LEDGER) -> dict:
    st = ledger_status(ledger)
    rep: dict = {"bound": bound, "prefer": c.prefer, "base_certificates": {}, "ledger": {}}
    for fam in ("P", "N3", "M3"):
        rep["base_certificates"][fam] = ranges(c.bases[fam])
        by = {}
        for (f, n), s in st.items():
            if f == fam:
                by.setdefault(s, []).append(n)
        rep["ledger"][fam] = {s: ranges(v) for s, v in sorted(by.items())}
    dN3 = [a for a in range(1, bound + 1) if c.in_N3(a)]
    dM3 = [n for n in range(1, bound + 1) if c.in_M3(n)]
    dP = [n for n in range(1, bound + 1) if c.in_P(n)]
    rep["dom_N3_up_to_bound"] = ranges(dN3)
    rep["dom_M3_up_to_bound"] = ranges(dM3)
    rep["dom_P_up_to_bound"] = ranges(dP)
    rep["P_gaps_in_[17,bound]"] = ranges(n for n in range(17, bound + 1) if not c.in_P(n))
    L, K = infinite_thresholds(c, bound)
    rep["N3_threshold_L"] = L
    rep["M3_threshold_K"] = K
    if K is None:
        rep["conclusion"] = (f"no threshold K with [K, 3K-1] ⊆ dom(M3) found below bound {bound}; "
                             "nothing is claimed beyond the finite domain listed above")
    else:
        gaps = [n for n in range(17, K) if not c.in_P(n)]
        rep["conclusion"] = (
            f"dom(N3) ⊇ [{L}, ∞) and dom(M3) ⊇ [{K}, ∞) by the induction in infinite_thresholds(); "
            f"P covers exist for every n >= 17 except possibly n in {{{ranges(gaps)}}}"
            if gaps else
            f"dom(N3) ⊇ [{L}, ∞), dom(M3) ⊇ [{K}, ∞) (induction), and [17, {K - 1}] ⊆ dom(P) "
            f"(M3 or direct P certificates): a P cover exists for EVERY n >= 17, "
            f"conditional on the lane lemma and the recursions (PROOF_DRAFT) and on the base "
            f"certificates (each checked by 4 checkers)")
    used: Set[Tuple[str, int]] = set()
    for n in range(17, bound + 1):
        if c.in_P(n):
            c.bases_used(n, "P", used)
    rep["bases_used_by_build_P_17_to_bound"] = {
        fam: ranges(n for f, n in used if f == fam) for fam in ("P", "N3", "M3")}
    return rep


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------
def check_range(c: Construction, lo: int, hi: int, family: str = "P", definition: bool = False,
                progress: int = 0) -> dict:
    t0 = time.time()
    fails: List[Tuple[int, str]] = []
    not_in_domain: List[int] = []
    max_classes = (0, None)
    checker = definition_check if definition else fast_check
    for n in range(lo, hi + 1):
        try:
            cov = c.build(n, family)
        except NotInDomain:
            not_in_domain.append(n)
            continue
        fam = family
        ok, reasons = checker(n, cov, fam, 2)
        if ok and family == "P" and c.in_M3(n):
            ok, reasons = checker(n, cov, "M3", 2)  # built by the M3 recursion: all moduli ≡ 0 (3)
        if not ok:
            fails.append((n, "; ".join(reasons[:3])))
        if len(cov) > max_classes[0]:
            max_classes = (len(cov), n)
        if progress and n % progress == 0:
            print(f"  ... n={n} ({time.time() - t0:.1f}s)", file=sys.stderr, flush=True)
    return {"family": family, "range": [lo, hi], "checker": checker.__name__,
            "checked": hi - lo + 1 - len(not_in_domain), "failures": len(fails), "first_failures": fails[:10],
            "not_in_domain": ranges(not_in_domain), "max_classes": max_classes[0],
            "max_classes_at_n": max_classes[1], "seconds": round(time.time() - t0, 2)}


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--n", type=int, help="print the certificate for this n as JSON")
    g.add_argument("--range", nargs=2, type=int, metavar=("LO", "HI"), help="build every n in [LO, HI]")
    g.add_argument("--domain", action="store_true", help="report base coverage, domain closure and gaps")
    ap.add_argument("--family", default="P", choices=("P", "N3", "M3"))
    ap.add_argument("--check", action="store_true", help="with --range: check each cover (fast_check)")
    ap.add_argument("--definition", action="store_true",
                    help="with --range --check: use the O(n * #classes) definition_check instead")
    ap.add_argument("--bound", type=int, default=3000, help="with --domain: report up to this n")
    ap.add_argument("--prefer", default="base", choices=("base", "recursion"))
    ap.add_argument("--base-dir", default=str(DEFAULT_BASE_DIR))
    ap.add_argument("--ledger", default=str(DEFAULT_LEDGER))
    ap.add_argument("--strict", action="store_true", help="definition_check every base certificate on load")
    ap.add_argument("--progress", type=int, default=0, help="with --range: progress line every N values")
    args = ap.parse_args(argv)

    c = Construction(load_bases(Path(args.base_dir), strict=args.strict), prefer=args.prefer)
    if args.n is not None:
        try:
            cov = c.build(args.n, args.family)
        except NotInDomain as e:
            print(json.dumps({"n": args.n, "family": args.family, "error": str(e)}))
            return 2
        ok, reasons = fast_check(args.n, cov, args.family, 2)
        cert = {"n": args.n, "family": args.family, "classes": [list(x) for x in cov], "min_hits": 2,
                "note": f"src/p05/construct.py prefer={args.prefer}; derivation: "
                        f"{c.derivation(args.n, args.family)}; fast_check={'ACCEPT' if ok else reasons[:3]}"}
        print(json.dumps(cert))
        return 0 if ok else 1
    if args.range:
        lo, hi = args.range
        if not args.check:
            for n in range(lo, hi + 1):
                try:
                    print(json.dumps({"n": n, "family": args.family,
                                      "classes": [list(x) for x in c.build(n, args.family)], "min_hits": 2}))
                except NotInDomain as e:
                    print(json.dumps({"n": n, "family": args.family, "error": str(e)}))
            return 0
        res = check_range(c, lo, hi, args.family, args.definition, args.progress)
        print(json.dumps(res, indent=1))
        return 0 if res["failures"] == 0 and res["not_in_domain"] == "(none)" else 1
    rep = domain_report(c, args.bound, Path(args.ledger))
    print(json.dumps(rep, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
