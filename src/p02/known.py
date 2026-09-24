#!/usr/bin/env python3
"""Known rational Diophantine tuples (P02 boundary objects) as exact data with provenance.

Every object here is re-verified exactly by tests/p02/test_known.py (``Fraction`` and
``isqrt`` only).  An object is kept only if it verifies.  Provenance tags say where OUR
copy of the numbers came from.  They make no claim about the published source:

    DOSSIER             research/P02_DIOPHANTINE_SEPTUPLE/README.md (dated 2026-09-23)
    WEB_SNIPPET         a search-engine snippet of a published page (2026-09-24);
                        the page itself could not be fetched (egress blocked)
    MEMORY              recalled by an agent; exact data trusted only because it verifies
    RECONSTRUCTED_HERE  a partial published description (e.g. "this quadruple extends in
                        three ways") completed by our own exact search in this repository
    DERIVED_HERE        derived in this repository (2026-09-24).  Any match with a
                        published construction is from memory and unverified offline.

Contents
--------
* classical: Diophantus's quadruple, Fermat's {1,3,8,120}, Euler's quintuple.
* Gibbs 1999, the first rational sextuple.
* almost-septuples (a quintuple with two sextuple extensions x, y; only x*y+1 fails, so
  20 of the 21 conditions hold): Gibbs 2016 seeds 1 and 2 (DOSSIER), seed 3
  (WEB_SNIPPET), and two from the Dujella-Kazalicki-Petricevic quadruple
  (RECONSTRUCTED_HERE).
* Gibbs 2016's quadruple with six quintuple extensions (three values WEB_SNIPPET, three
  RECONSTRUCTED_HERE), plus one sextuple over it.
* Dujella-Kazalicki-Petricevic 2018: a quadruple with three sextuple extensions
  (quadruple WEB_SNIPPET, extensions RECONSTRUCTED_HERE).
* a one-parameter family of triples T(t), each with infinitely many sextuples when
  E_T(t) has positive rank (DERIVED_HERE, of DKMS type), with instances for
  t = 3/2, 4/3, 3, 5/2, 4.

The family T(t) (DERIVED_HERE)
------------------------------
    a = (1 - 2t^2)/(2t),   b = 2t(t^2 - 1)/(1 - 2t^2),   c = (1 - 4t^2)/(2t(1 - 2t^2)),
    ab + 1 = t^2,   ac + 1 = (1/(2t))^2,   bc + 1 = (t/(1 - 2t^2))^2,   c = a + b + 2t,
    and (C + 3A)^2 = A^2 + 1   (A = abc, B = ab+ac+bc, C = a+b+c).
Theorem (proof in src/p02/regular.py).  For any quadruple {a,b,c,d} with abcd != 1, the
two regular extensions e_+- satisfy e_+ e_- + 1 = G/(abcd-1)^2, where
G = (A^2+1)d^2 - 2(C+3A)d + (C^2-4B-3).  On T(t), G = ((C + 3A)d - 1)^2.  Hence
{a, b, c, d, e_+, e_-} is a rational Diophantine sextuple for EVERY d extending T(t)
(d = x(T), T in S + 2E(Q)), whenever the six numbers are distinct and nonzero (and,
under the strict convention, d != 1/(C + 3A), which would make e_+ e_- = -1).
Observed (PARI, and exact group law in the tests): S = (0,1) has exact order 6 on E_T(t),
so the torsion is Z/2 x Z/6.  S' = 2S has order 3, and {d, e_+, e_-} =
{x(T), x(T+S'), x(T+2S')}.  So the regular extensions of {a,b,c,e_+} are d and e_-.  This
"natural" 3-cycle cannot give a seventh element.  That matches the dossier's remark
on the 2026 paper (the point S' must have order 3).  From memory, DKMS 2017 used
triples with torsion Z/2 x Z/6.  This family is a reconstruction of that mechanism and
is NOT claimed to be new.

Usage:
    python3 -m src.p02.known            # verify everything, print a summary
    python3 -m src.p02.known --list     # also print every sextuple / almost-septuple
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations
from typing import Dict, FrozenSet, List, Optional, Sequence, Tuple

try:
    from .regular import InducedCurve, is_diophantine_tuple, quad_ext, rational_sqrt
except ImportError:  # executed as a plain script from src/p02
    from regular import InducedCurve, is_diophantine_tuple, quad_ext, rational_sqrt

DOSSIER = "DOSSIER"
WEB_SNIPPET = "WEB_SNIPPET"
MEMORY = "MEMORY"
RECONSTRUCTED_HERE = "RECONSTRUCTED_HERE"
DERIVED_HERE = "DERIVED_HERE"
PROVENANCES = (DOSSIER, WEB_SNIPPET, MEMORY, RECONSTRUCTED_HERE, DERIVED_HERE)


def Q(s) -> Fraction:
    """Parse 'p/q' or 'p' (or an int / Fraction) into a reduced Fraction."""
    if isinstance(s, (int, Fraction)):
        return Fraction(s)
    s = s.strip()
    if "/" in s:
        n, d = s.split("/")
        return Fraction(int(n), int(d))
    return Fraction(int(s))


def fmt(x: Fraction) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


@dataclass(frozen=True)
class KnownObject:
    """A known object.

    kind:
      'quadruple' / 'quintuple' / 'sextuple' : ``elements`` is the tuple itself;
      'almost_septuple' : ``elements`` is the quintuple, ``extensions`` = (x, y), each
                          giving a sextuple, with x*y + 1 NOT a square;
      'multi_extension' : ``elements`` is a quadruple, ``extensions`` its quintuple
                          extensions, and ``sextuple_pairs`` the pairs {x, y} among them
                          with quadruple + {x, y} a sextuple.
    """
    name: str
    kind: str
    elements: Tuple[Fraction, ...]
    attribution: str
    provenance: str
    confidence: str
    extensions: Tuple[Fraction, ...] = ()
    sextuple_pairs: Tuple[Tuple[Fraction, Fraction], ...] = ()
    extension_provenance: Dict[str, str] = field(default_factory=dict, compare=False, hash=False)
    notes: str = ""


def _q(*xs) -> Tuple[Fraction, ...]:
    return tuple(Q(x) for x in xs)


# ----------------------------------------------------------------------------
# data
# ----------------------------------------------------------------------------
DIOPHANTUS_QUADRUPLE = KnownObject(
    name="Diophantus quadruple", kind="quadruple",
    elements=_q("1/16", "33/16", "17/4", "105/16"),
    attribution="Diophantus (Arithmetica); first rational Diophantine quadruple",
    provenance=MEMORY, confidence="high (verifies exactly)")

FERMAT_QUADRUPLE = KnownObject(
    name="Fermat quadruple", kind="quadruple", elements=_q(1, 3, 8, 120),
    attribution="Fermat; = euler_quadruple(1, 3); regular (120 = d_+ of {1,3,8})",
    provenance=MEMORY, confidence="high (verifies exactly)")

EULER_QUINTUPLE = KnownObject(
    name="Euler quintuple", kind="quintuple",
    elements=_q(1, 3, 8, 120, "777480/8288641"),
    attribution="Euler; 777480/8288641 is the nonzero regular extension of {1,3,8,120}",
    provenance=DOSSIER, confidence="high (dossier brief + verifies exactly)")

GIBBS_1999_SEXTUPLE = KnownObject(
    name="Gibbs 1999 sextuple", kind="sextuple",
    elements=_q("11/192", "35/192", "155/27", "512/27", "1235/48", "180873/16"),
    attribution="P. Gibbs 1999, first rational Diophantine sextuple",
    provenance=MEMORY, confidence="high (triage brief + memory; verifies exactly)",
    notes="Contains the regular quintuple {a1,a2,a3,a4,a6} and two regular quadruples "
          "{a1,a2,a4,a5}, {a3,a4,a6,a5} (the DKP 'two regular quadruples + one regular "
          "quintuple' type).")

GIBBS_2016_SEED1 = KnownObject(
    name="Gibbs 2016 almost-septuple (seed 1)", kind="almost_septuple",
    elements=_q("243/560", "1147/5040", "1100/63", "7820/567", "95/112"),
    extensions=_q("38269/6480", "196/45"),
    attribution="P. Gibbs 2016 (listed on Dujella's rational m-tuple page)",
    provenance=DOSSIER, confidence="high (dossier + web snippet agree; verifies exactly)",
    notes="196/45 is the regular extension of {a1..a4}; 38269/6480 = d(a1,a2,a4) = "
          "d(a2,a3,a5).  x*y+1 = 1948081/72900.")

GIBBS_2016_SEED2 = KnownObject(
    name="Gibbs 2016 almost-septuple (seed 2)", kind="almost_septuple",
    elements=_q("7657/420", "480/91", "441/260", "425/1092", "191840/273"),
    extensions=_q("13/105", "43953/39605"),
    attribution="P. Gibbs 2016 (listed on Dujella's rational m-tuple page)",
    provenance=DOSSIER, confidence="high (dossier; verifies exactly)",
    notes="43953/39605 is regular over {a1,a2,a3,a4}; 13/105 is regular over "
          "{a1,a3,a4,a5}.  x*y+1 = 225234/198025.")

GIBBS_2016_SEED3 = KnownObject(
    name="almost-septuple (seed 3, web snippet)", kind="almost_septuple",
    elements=_q("518/45", "7344/185", "4004/1665", "25900/690561", "216/185"),
    extensions=_q("100/333", "166600/37"),
    attribution="listed on Dujella's rational m-tuple page (Gibbs 2016 or DKP 2018; "
                "the attribution is not visible in the snippet)",
    provenance=WEB_SNIPPET,
    confidence="medium (snippet of dujella.github.io/ratio.html seen by the triage agent "
               "2026-09-24; verifies exactly)",
    notes="166600/37 is regular over {a1,a3,a4,a5}; 100/333 = d(a1,a2,a5) = d(a1,a3,a5).")

GIBBS_2016_QUADRUPLE_SIX = KnownObject(
    name="Gibbs 2016 quadruple with six quintuple extensions", kind="multi_extension",
    elements=_q("81/1400", "5696/4725", "2875/168", "4928/3"),
    extensions=_q("98/27", "104/525", "96849/350", "1549429/1376646",
                  "3714303488/6103383075", "7694337252154322/1857424629984075"),
    sextuple_pairs=((Q("98/27"), Q("104/525")),),
    attribution="P. Gibbs 2016 (quadruple extendable to a quintuple in six ways)",
    provenance=WEB_SNIPPET,
    extension_provenance={"98/27": WEB_SNIPPET, "104/525": WEB_SNIPPET,
                          "96849/350": WEB_SNIPPET,
                          "1549429/1376646": RECONSTRUCTED_HERE,
                          "3714303488/6103383075": RECONSTRUCTED_HERE,
                          "7694337252154322/1857424629984075": RECONSTRUCTED_HERE},
    confidence="quadruple and three extensions from a web snippet (2026-09-24); the "
               "other three found here and exactly verified.  They are presumably "
               "Gibbs's six but this cannot be checked offline",
    notes="Reconstruction: coset P + 2*sum m_i G_i on the monic model of E_{a1a2a3} "
          "(rank 5 by ellrank, saturated at 100), |m_i| <= 4, keep x with a4*x+1 "
          "square.  Exactly 6 x found.  Two are the regular extensions of the "
          "quadruple and 96849/350 = d_-(a1,a3,a4).  The quadruple plus {98/27, 104/525} "
          "is a sextuple (found here); no other pair of the six is compatible.")

DKP_2018_QUADRUPLE = KnownObject(
    name="Dujella-Kazalicki-Petricevic quadruple with three sextuple extensions",
    kind="multi_extension",
    elements=_q("11825/2016", "51200/693", "9163/92160", "497/990"),
    extensions=_q("19035/9856", "10989/280", "551/3080", "17577/1760",
                  "40014926235/38308421536"),
    sextuple_pairs=((Q("17577/1760"), Q("551/3080")),
                    (Q("551/3080"), Q("10989/280")),
                    (Q("19035/9856"), Q("10989/280"))),
    attribution="Dujella, Kazalicki, Petricevic 2018 (quadruple extendable to a sextuple "
                "in three different ways)",
    provenance=WEB_SNIPPET,
    extension_provenance={fmt(x): RECONSTRUCTED_HERE for x in _q(
        "19035/9856", "10989/280", "551/3080", "17577/1760", "40014926235/38308421536")},
    confidence="quadruple from a web snippet (2026-09-24); the five quintuple extensions "
               "and three sextuples were found here and verified exactly; the count of "
               "three matches the snippet",
    notes="Coset box |m_i| <= 5 on E_{a1a2a3} (rank 4).  17577/1760 and "
          "40014926235/38308421536 are the regular extensions.  The sextuples chain as "
          "{17577/1760, 551/3080}, {551/3080, 10989/280}, {10989/280, 19035/9856}, so "
          "the quintuples Q+551/3080 and Q+10989/280 are almost-septuples.")

# t -> generator (x, y) of E_T(t)(Q) in the original coordinates y^2 = (ax+1)(bx+1)(cx+1).
# From PARI 2.15.4: ellrank gives rank bounds [1, 1]; ellsaturation(., 100).  Sextuple
# validity does not depend on these being generators: every point is re-checked exactly.
FAMILY_GENERATORS: Dict[Fraction, Tuple[Fraction, Fraction]] = {
    Q("3/2"): (Q("-6/5"), Q("24/35")),
    Q("4/3"): (Q("-23/35"), Q("851/840")),
    Q("3"): (Q("930/2527"), Q("35424/816221")),
    Q("5/2"): (Q("14927/33708"), Q("91719/5955080")),
    Q("4"): (Q("286936/1082109"), Q("2281400/81879581")),
}
FAMILY_RANK0_EXAMPLES = (Q(2), Q("5/3"), Q("5/4"), Q("7/2"))  # ellrank [0, 0]

CLASSICAL = (DIOPHANTUS_QUADRUPLE, FERMAT_QUADRUPLE, EULER_QUINTUPLE)
SEXTUPLES = (GIBBS_1999_SEXTUPLE,)
ALMOST_SEPTUPLES = (GIBBS_2016_SEED1, GIBBS_2016_SEED2, GIBBS_2016_SEED3)
MULTI_EXTENSIONS = (GIBBS_2016_QUADRUPLE_SIX, DKP_2018_QUADRUPLE)
KNOWN: Tuple[KnownObject, ...] = CLASSICAL + SEXTUPLES + ALMOST_SEPTUPLES + MULTI_EXTENSIONS


# ----------------------------------------------------------------------------
# the DERIVED_HERE family
# ----------------------------------------------------------------------------
FAMILY_EXCLUDED_T = (Fraction(0), Fraction(1), Fraction(-1), Fraction(1, 2), Fraction(-1, 2))


def family_triple(t) -> Tuple[Fraction, Fraction, Fraction]:
    """T(t) = (a, b, c); requires t not in {0, +-1, +-1/2}."""
    t = Fraction(t)
    if t in FAMILY_EXCLUDED_T:
        raise ValueError("degenerate parameter t = %s" % t)
    a = (1 - 2 * t * t) / (2 * t)
    b = 2 * t * (t * t - 1) / (1 - 2 * t * t)
    c = (1 - 4 * t * t) / (2 * t * (1 - 2 * t * t))
    return a, b, c


def family_sextuple(t, d) -> Optional[Tuple[Fraction, ...]]:
    """(a, b, c, d, e_+, e_-) if d extends T(t), else None.

    Also None unless the six numbers are distinct and nonzero and no product is -1.  A
    product of -1 gives a zero square, which the strict convention rejects; this happens
    iff d = 1/(C + 3A), because then e_+ e_- = -1.
    """
    a, b, c = family_triple(t)
    d = Fraction(d)
    if d == 0 or d in (a, b, c) or a * b * c * d == 1:
        return None
    if not InducedCurve(a, b, c).extends_triple(d):
        return None
    e, f = quad_ext(a, b, c, d)
    s = (a, b, c, d, e, f)
    if 0 in s or len(set(s)) != 6 or any(x * y == -1 for x, y in combinations(s, 2)):
        return None
    return s


def family_points(t, ks: Sequence[int] = (1, 2)) -> List[Fraction]:
    """d_k = x(S + 2k G) for the stored generator G of E_T(t).  Each d_k extends T(t) (2-descent)."""
    t = Fraction(t)
    E = InducedCurve(*family_triple(t))
    G = FAMILY_GENERATORS[t]
    if not E.contains(G):
        raise ValueError("stored generator is not on the curve")
    out = []
    for k in ks:
        P = E.add(E.S, E.mul(2 * k, G))
        if P is not None:
            out.append(P[0])
    return out


def family_sextuples(ks: Sequence[int] = (1, 2)) -> List[Tuple[Fraction, ...]]:
    out = []
    for t in FAMILY_GENERATORS:
        for d in family_points(t, ks):
            s = family_sextuple(t, d)
            if s is not None:
                out.append(s)
    return out


# ----------------------------------------------------------------------------
# listing functions
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Sextuple:
    elements: Tuple[Fraction, ...]  # sorted
    source: str
    provenance: str


@dataclass(frozen=True)
class AlmostSeptuple:
    quintuple: Tuple[Fraction, ...]  # sorted
    x: Fraction
    y: Fraction
    source: str
    provenance: str

    def seven(self) -> Tuple[Fraction, ...]:
        return self.quintuple + (self.x, self.y)


def known_sextuples(family_ks: Sequence[int] = (1, 2)) -> List[Sextuple]:
    """Every sextuple known to the repository, de-duplicated as sets.  The first source wins."""
    seen: Dict[FrozenSet[Fraction], Sextuple] = {}

    def add(elems, source, prov):
        key = frozenset(elems)
        if len(key) == 6 and key not in seen:
            seen[key] = Sextuple(tuple(sorted(key)), source, prov)

    for o in SEXTUPLES:
        add(o.elements, o.name, o.provenance)
    for o in ALMOST_SEPTUPLES:
        for x in o.extensions:
            add(o.elements + (x,), o.name + " + " + fmt(x), o.provenance)
    for o in MULTI_EXTENSIONS:
        for x, y in o.sextuple_pairs:
            add(o.elements + (x, y), "%s + {%s, %s}" % (o.name, fmt(x), fmt(y)),
                RECONSTRUCTED_HERE)
    for s in family_sextuples(family_ks):
        add(s, "family T(t=%s), d=%s" % (_family_t_of(s), fmt(s[3])), DERIVED_HERE)
    return list(seen.values())


def _family_t_of(s) -> str:
    for t in FAMILY_GENERATORS:
        if tuple(family_triple(t)) == tuple(s[:3]):
            return fmt(t)
    return "?"


def almost_septuples_from_sextuples(sextuples: Sequence[Sextuple]) -> List[AlmostSeptuple]:
    """Pairs of sextuples that share five elements.  Only pairs where x*y+1 is not a square are kept."""
    by_quint: Dict[FrozenSet[Fraction], List[Tuple[Fraction, Sextuple]]] = {}
    for s in sextuples:
        for x in s.elements:
            by_quint.setdefault(frozenset(s.elements) - {x}, []).append((x, s))
    out = []
    for quint, lst in by_quint.items():
        for (x, s1), (y, s2) in combinations(lst, 2):
            if x != y and rational_sqrt(x * y + 1) is None:
                x0, y0 = sorted((x, y))
                out.append(AlmostSeptuple(tuple(sorted(quint)), x0, y0,
                                          "derived from sextuples [%s] and [%s]" % (s1.source, s2.source),
                                          s1.provenance if s1.provenance == s2.provenance
                                          else s1.provenance + "+" + s2.provenance))
    return out


def known_almost_septuples() -> List[AlmostSeptuple]:
    """Every almost-septuple known to the repository: the listed ones plus those implied by known sextuples."""
    seen: Dict[Tuple[FrozenSet[Fraction], FrozenSet[Fraction]], AlmostSeptuple] = {}
    for o in ALMOST_SEPTUPLES:
        x, y = sorted(o.extensions)
        a = AlmostSeptuple(tuple(sorted(o.elements)), x, y, o.name, o.provenance)
        seen.setdefault((frozenset(a.quintuple), frozenset((x, y))), a)
    for a in almost_septuples_from_sextuples(known_sextuples()):
        seen.setdefault((frozenset(a.quintuple), frozenset((a.x, a.y))), a)
    return list(seen.values())


# ----------------------------------------------------------------------------
# self-check
# ----------------------------------------------------------------------------
def pair_failures(elems) -> List[Tuple[int, int]]:
    xs = [Fraction(x) for x in elems]
    return [(i, j) for i, j in combinations(range(len(xs)), 2)
            if rational_sqrt(xs[i] * xs[j] + 1) is None]


def verify_object(o: KnownObject) -> List[str]:
    """Return a list of problems (empty iff the object verifies exactly)."""
    probs = []
    base = list(o.elements)
    if not is_diophantine_tuple(base):
        probs.append("base tuple fails")
    if o.kind == "almost_septuple":
        x, y = o.extensions
        for z in (x, y):
            if z in base or not is_diophantine_tuple(base + [z]):
                probs.append("extension %s fails" % fmt(z))
        if rational_sqrt(x * y + 1) is not None:
            probs.append("x*y+1 IS a square: this would be a septuple!")
        if pair_failures(base + [x, y]) != [(5, 6)]:
            probs.append("seven-set does not fail exactly on (x, y)")
    elif o.kind == "multi_extension":
        for z in o.extensions:
            if not is_diophantine_tuple(base + [z]):
                probs.append("extension %s fails" % fmt(z))
        for x, y in o.sextuple_pairs:
            if not is_diophantine_tuple(base + [x, y]):
                probs.append("sextuple pair %s, %s fails" % (fmt(x), fmt(y)))
    else:
        want = {"quadruple": 4, "quintuple": 5, "sextuple": 6}[o.kind]
        if len(base) != want:
            probs.append("wrong size")
    return probs


def main(argv: Sequence[str]) -> int:
    bad = 0
    for o in KNOWN:
        p = verify_object(o)
        bad += bool(p)
        print("%-4s %-70s %s" % ("OK" if not p else "FAIL", o.name, "; ".join(p)))
    sx = known_sextuples()
    ok_sx = sum(is_diophantine_tuple(s.elements) for s in sx)
    ass = known_almost_septuples()
    ok_as = sum(is_diophantine_tuple(a.quintuple + (a.x,)) and is_diophantine_tuple(a.quintuple + (a.y,))
                and rational_sqrt(a.x * a.y + 1) is None for a in ass)
    print("sextuples known to the repository: %d (verified %d)" % (len(sx), ok_sx))
    print("almost-septuples known to the repository: %d (verified %d)" % (len(ass), ok_as))
    septs = [a for a in ass if rational_sqrt(a.x * a.y + 1) is not None]
    print("septuples: %d" % len(septs))
    if "--list" in argv:
        for s in sx:
            print("SEXTUPLE [%s] {%s}" % (s.provenance, ", ".join(fmt(x) for x in s.elements)))
            print("         from %s" % s.source)
        for a in ass:
            print("ALMOST   [%s] {%s} + %s | %s   x*y+1 = %s" % (
                a.provenance, ", ".join(fmt(x) for x in a.quintuple), fmt(a.x), fmt(a.y),
                fmt(a.x * a.y + 1)))
            print("         from %s" % a.source)
    return 0 if (bad == 0 and ok_sx == len(sx) and ok_as == len(ass)) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
