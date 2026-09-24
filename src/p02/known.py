#!/usr/bin/env python3
"""Known rational Diophantine tuples (P02 boundary objects) as exact data with provenance.

Every object here is re-verified exactly by tests/p02/test_known.py (``Fraction`` and
``isqrt`` only).  An object is kept only if it verifies.  Provenance tags say where OUR
copy of the numbers came from.  They make no claim about the published source:

    DOSSIER             research/P02_DIOPHANTINE_SEPTUPLE/README.md (dated 2026-09-23).  Every
                        number of a DOSSIER object occurs in that file (tested)
    BRIEF               the workflow task brief of 2026-09-24 (triage output).  Its numbers
                        were recalled by an agent and verified exactly during triage; they
                        were not copied from a source document
    WEB_SNIPPET         a search-engine snippet of a published page (2026-09-24);
                        the page itself could not be fetched (egress blocked).
                        Snippets are summaries by the search engine, not quotations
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
  (WEB_SNIPPET), and two implied by the three sextuples over the
  Dujella-Kazalicki-Petricevic quadruple (the sextuples are WEB_SNIPPET; that they chain
  into two almost-septuples was noticed here).
* Gibbs 2016's quadruple with six quintuple extensions (all six WEB_SNIPPET; three of
  them were first RECONSTRUCTED_HERE by a coset search, and the snippet later confirmed
  them exactly), plus one sextuple over it (compatibility checked here).
* Dujella-Kazalicki-Petricevic 2018: a quadruple with three sextuple extensions
  (WEB_SNIPPET; first RECONSTRUCTED_HERE, then confirmed exactly by a snippet).
* a one-parameter family of triples T(t) (DERIVED_HERE, of DKMS type) with infinitely
  many sextuples over each rank-1 instance t = 3/2, 4/3, 3, 5/2, 4, and over every
  positive-rank t outside a finite set (research/P02_FROZEN_STATEMENT.md, section 4).
* coset_extensions / reconstruct / family_ranks: PARI reproductions of the coset
  searches and of the rank claims (optional; need cypari2).
* septuples_from_sextuples: two known sextuples that share five elements and whose
  other elements x, y have x*y+1 a square would form a septuple.  main() reports such
  a pair as a SEPTUPLE CANDIDATE and exits with status 2 (none is known).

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
under the strict convention, no product of two of them is -1: e.g. d = 1/(C + 3A) makes
e_+ e_- = -1).  The torsion value d = x(3S) = -1/a gives e_+ = e_- = 0 (family_sextuple).
Proved (symbolic_checks in regular.py): on the curve of ANY regular triple,
y(3S) = (C+3A)^2 - (A^2+1), so S = (0,1) has exact order 6 on E_T(t) and the torsion
is Z/2 x Z/6 (Mazur; PARI agrees).  On T(t), 3S = (-1/a, 0): a 2-torsion point of the
coset S + 2E(Q) whose x gives the zero square a*x + 1 = 0 (tested).  Conversely every
regular triple with (C+3A)^2 = A^2 + 1 is T(t) as a set, apart from finitely many
degenerate points (the condition factors into three rational curves, each parametrized
by t).  S' = 2S has order 3, and {d, e_+, e_-} =
{x(T), x(T+S'), x(T+2S')}.  So the regular extensions of {a,b,c,e_+} are d and e_-.  This
"natural" 3-cycle cannot give a seventh element.  That matches the dossier's remark
on the 2026 paper (the point S' must have order 3).  From memory, DKMS 2017 used
triples with torsion Z/2 x Z/6.  This family is a reconstruction of that mechanism and
is NOT claimed to be new.

Usage (from the repository root):
    python3 -m src.p02.known                 # verify everything, print a summary (~0.1 s)
    python3 -m src.p02.known --list          # also print every sextuple / almost-septuple
    python3 -m src.p02.known --reconstruct   # also re-run the PARI coset searches behind the
                                             # RECONSTRUCTED_HERE extension lists and the family
                                             # rank claims (needs cypari2; ~10 s)
Exit status: 0 = everything verifies and no septuple candidate; 1 = some check failed;
2 = everything verifies and a SEPTUPLE CANDIDATE was found (check it with both verifiers).
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations
from typing import Dict, FrozenSet, List, Optional, Sequence, Tuple

try:
    from .regular import InducedCurve, is_diophantine_tuple, monic_model, quad_ext, rational_sqrt
except ImportError:  # executed as a plain script from src/p02
    from regular import InducedCurve, is_diophantine_tuple, monic_model, quad_ext, rational_sqrt

DOSSIER = "DOSSIER"
BRIEF = "BRIEF"
WEB_SNIPPET = "WEB_SNIPPET"
MEMORY = "MEMORY"
RECONSTRUCTED_HERE = "RECONSTRUCTED_HERE"
DERIVED_HERE = "DERIVED_HERE"
PROVENANCES = (DOSSIER, BRIEF, WEB_SNIPPET, MEMORY, RECONSTRUCTED_HERE, DERIVED_HERE)

DOSSIER_PATH = "research/P02_DIOPHANTINE_SEPTUPLE/README.md"  # relative to the repository root

_Q_RE = re.compile(r"[+-]?[0-9]+(?:/[0-9]+)?")


def Q(s) -> Fraction:
    """Parse 'p/q' or 'p' (or an int / Fraction) into a reduced Fraction.

    Strings must match the ASCII pattern [+-]?[0-9]+(/[0-9]+)? after stripping
    surrounding whitespace, and q must be nonzero.  Anything else (other Unicode digits,
    underscores, '1.5', '3/-4', '0x10'; bools, floats, None) raises ValueError.
    """
    if isinstance(s, bool):
        raise ValueError("not a rational: %r" % (s,))
    if isinstance(s, (int, Fraction)):
        return Fraction(s)
    if not isinstance(s, str):
        raise ValueError("not a rational (only int, Fraction or str accepted): %r" % (s,))
    t = s.strip()
    if not _Q_RE.fullmatch(t):
        raise ValueError("not a rational of the form p or p/q: %r" % (s,))
    n, _, d = t.partition("/")
    if d and int(d) == 0:
        raise ValueError("zero denominator: %r" % (s,))
    return Fraction(int(n), int(d) if d else 1)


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
    sextuple_pair_provenance: Tuple[str, ...] = ()  # parallel to sextuple_pairs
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
    attribution="Euler (attribution from memory); 777480/8288641 is the nonzero regular "
                "extension of {1,3,8,120}",
    provenance=BRIEF,
    confidence="high: workflow task brief + memory; reproduced HERE by "
               "regular.euler_quintuple(1, 3); verifies exactly.  (It is NOT in the dossier.)")

GIBBS_1999_SEXTUPLE = KnownObject(
    name="Gibbs 1999 sextuple", kind="sextuple",
    elements=_q("11/192", "35/192", "155/27", "512/27", "1235/48", "180873/16"),
    attribution="P. Gibbs 1999, first rational Diophantine sextuple",
    provenance=BRIEF, confidence="high (workflow task brief + memory; verifies exactly)",
    notes="Contains the regular quintuple {a1,a2,a3,a4,a6} and two regular quadruples "
          "{a1,a2,a4,a5}, {a3,a4,a6,a5} (the DKP 'two regular quadruples + one regular "
          "quintuple' type).")

GIBBS_2016_SEED1 = KnownObject(
    name="Gibbs 2016 almost-septuple (seed 1)", kind="almost_septuple",
    elements=_q("243/560", "1147/5040", "1100/63", "7820/567", "95/112"),
    extensions=_q("38269/6480", "196/45"),
    attribution="P. Gibbs 2016 (listed on Dujella's rational m-tuple page ratio.html as an "
                "'almost septuple').  Early snippets credited Gibbs explicitly only with "
                "seeds 2 and 3; a search summary of 2026-09-24 (about 13:30 UTC; sources "
                "dujella.github.io/ratio.html and sabanci-diophantine2019.pdf) reads 'In 2016, "
                "Gibbs found examples of \"almost\" septuples ... One such quintuple is "
                "{243/560, 1147/5040, 1100/63, 7820/567, 95/112}', and a second one (about "
                "19:00 UTC; sources include ratio.html and bilecik2026.pdf) reads 'Gibbs (2016) "
                "found examples of \"almost\" septuples ... A specific example is {243/560, "
                "1147/5040, 1100/63, 7820/567, 95/112} which can be extended with 38269/6480 or "
                "196/45'",
    provenance=DOSSIER, confidence="high for the numbers (dossier + web snippet agree; "
                                   "verifies exactly); medium-high for the attribution "
                                   "(search summaries only; the page itself was not read)",
    notes="196/45 is the regular extension of {a1..a4}; 38269/6480 = d(a1,a2,a4) = "
          "d(a2,a3,a5).  x*y+1 = 1948081/72900.")

GIBBS_2016_SEED2 = KnownObject(
    name="Gibbs 2016 almost-septuple (seed 2)", kind="almost_septuple",
    elements=_q("7657/420", "480/91", "441/260", "425/1092", "191840/273"),
    extensions=_q("13/105", "43953/39605"),
    attribution="P. Gibbs 2016 (listed on Dujella's rational m-tuple page)",
    provenance=DOSSIER, confidence="high (dossier + web snippet agree; verifies exactly)",
    notes="43953/39605 is regular over {a1,a2,a3,a4}; 13/105 is regular over "
          "{a1,a3,a4,a5}.  x*y+1 = 225234/198025.")

GIBBS_2016_SEED3 = KnownObject(
    name="Gibbs 2016 almost-septuple (seed 3)", kind="almost_septuple",
    elements=_q("518/45", "7344/185", "4004/1665", "25900/690561", "216/185"),
    extensions=_q("100/333", "166600/37"),
    attribution="P. Gibbs 2016 (listed on Dujella's rational m-tuple page; the snippet "
                "says 'In 2016, Gibbs found examples of almost septuples' and lists this "
                "one together with seed 2)",
    provenance=WEB_SNIPPET,
    confidence="high for the numbers (two snippets of ratio.html, 2026-09-24, agree; "
               "verifies exactly); medium-high for the attribution",
    notes="166600/37 is regular over {a1,a3,a4,a5}; 100/333 = d(a1,a2,a5) = d(a1,a3,a5).")

GIBBS_2016_QUADRUPLE_SIX = KnownObject(
    name="Gibbs 2016 quadruple with six quintuple extensions", kind="multi_extension",
    elements=_q("81/1400", "5696/4725", "2875/168", "4928/3"),
    extensions=_q("98/27", "104/525", "96849/350", "1549429/1376646",
                  "3714303488/6103383075", "7694337252154322/1857424629984075"),
    sextuple_pairs=((Q("98/27"), Q("104/525")),),
    sextuple_pair_provenance=(RECONSTRUCTED_HERE,),
    attribution="P. Gibbs 2016 (quadruple extendable to a quintuple in six ways; "
                "probably from Gibbs, 'A survey of rational Diophantine sextuples of low "
                "height', viXra 1610.0016)",
    provenance=WEB_SNIPPET,
    extension_provenance={fmt(x): WEB_SNIPPET for x in _q(
        "98/27", "104/525", "96849/350", "1549429/1376646", "3714303488/6103383075",
        "7694337252154322/1857424629984075")},
    confidence="high: the quadruple and all six extensions appear in a web snippet of "
               "2026-09-24 (12:30 UTC).  Before that snippet was seen, the last three "
               "had been RECONSTRUCTED_HERE by the coset search below; the match is exact",
    notes="Reconstruction (python3 -m src.p02.known --reconstruct): the coset "
          "S + 2*sum m_i G_i on the monic model of E_{a1a2a3} (ellrank [5,5], "
          "ellsaturation at 100; torsion Z/2 x Z/2, so 2T = O for every torsion T), "
          "|m_i| <= 4, keeping x with a4*x+1 a square.  Exactly 6 "
          "x are found, all already at max|m_i| = 1 (box 6, 371293 points: still 6).  Two "
          "are the regular extensions of the quadruple, and 96849/350 = d_-(a1,a3,a4).  "
          "The quadruple plus {98/27, 104/525} is a sextuple (compatibility checked "
          "here); no other pair of the six is compatible.")

DKP_2018_QUADRUPLE = KnownObject(
    name="Dujella-Kazalicki-Petricevic quadruple with three sextuple extensions",
    kind="multi_extension",
    elements=_q("11825/2016", "51200/693", "9163/92160", "497/990"),
    extensions=_q("19035/9856", "10989/280", "551/3080", "17577/1760",
                  "40014926235/38308421536"),
    sextuple_pairs=((Q("17577/1760"), Q("551/3080")),
                    (Q("551/3080"), Q("10989/280")),
                    (Q("19035/9856"), Q("10989/280"))),
    sextuple_pair_provenance=(WEB_SNIPPET, WEB_SNIPPET, WEB_SNIPPET),
    attribution="Dujella, Kazalicki, Petricevic 2018 (quadruple extendable to a sextuple "
                "in three different ways; attribution from an earlier snippet)",
    provenance=WEB_SNIPPET,
    extension_provenance={"19035/9856": WEB_SNIPPET, "10989/280": WEB_SNIPPET,
                          "551/3080": WEB_SNIPPET, "17577/1760": WEB_SNIPPET,
                          "40014926235/38308421536": RECONSTRUCTED_HERE},
    confidence="high: a web snippet of 2026-09-24 (12:30 UTC) lists this quadruple with "
               "exactly the three pairs {10989/280, 551/3080}, {10989/280, 19035/9856}, "
               "{551/3080, 17577/1760}.  Before that snippet was seen, all five quintuple "
               "extensions and the three pairs had been RECONSTRUCTED_HERE by the coset "
               "search below; the match is exact",
    notes="Reconstruction (python3 -m src.p02.known --reconstruct): coset box "
          "|m_i| <= 5 on E_{a1a2a3} (ellrank [4,4]), all five found at max|m_i| = 1 (box "
          "8, 83521 points: still 5).  17577/1760 and 40014926235/38308421536 are the "
          "regular extensions.  The sextuples chain as {17577/1760, 551/3080}, "
          "{551/3080, 10989/280}, {10989/280, 19035/9856}, so the quintuples Q+551/3080 "
          "and Q+10989/280 are almost-septuples.")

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

    Also None unless the six numbers are distinct and nonzero and no product of two of
    them is -1.  A product of -1 gives a zero square, which the strict convention rejects.
    For the pair (e_+, e_-): e_+ e_- = -1 iff d = 1/(C + 3A), because
    e_+ e_- + 1 = G/(abcd-1)^2 and G = ((C+3A)d - 1)^2 on T(t).  Other products of -1 are
    possible too (e.g. d = x(3S) = -1/a extends T(t) with a*d = -1, and then
    e_+ = e_- = 0 for every t: e_+ + e_- = e_+ e_- = 0 is an identity in t, checked in
    regular.symbolic_checks ("family_identities") and exactly for many t by the tests); no
    characterization of them is claimed.  All are rejected by the explicit checks below.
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
# PARI reproduction of the RECONSTRUCTED_HERE extension lists (needs cypari2)
# ----------------------------------------------------------------------------
# The box half-widths used for the claims in research/P02_FROZEN_STATEMENT.md.
RECONSTRUCTION_BOXES = {"Gibbs 2016 quadruple with six quintuple extensions": 4,
                        "Dujella-Kazalicki-Petricevic quadruple with three sextuple extensions": 5}


def new_pari(max_stack: int = 10 ** 9):
    """A cypari2.Pari() whose stack may grow on demand up to ``max_stack`` bytes.

    PARI prints one "new maximum stack size" warning to stderr.
    """
    import cypari2

    pari = cypari2.Pari()
    pari.default("parisizemax", str(max_stack))
    return pari


def torsion_points(pari, E) -> list:
    """Every point of E(Q)_tors (PARI points; [0] is O), from elltors(E) = [n, [d_1, ...], [g_1, ...]].

    elltors lists the GENERATORS g_i of orders d_i; the group is the direct sum of the
    <g_i>, so the points are sum k_i g_i with 0 <= k_i < d_i.  Returns n points.
    """
    tors = pari.elltors(E)
    orders = [int(v) for v in tors[1]]
    pts = [pari("[0]")]
    for g, d in zip(tors[2], orders):
        pts = [pari.elladd(E, P, pari.ellmul(E, g, kk)) for P in pts for kk in range(d)]
    if len(pts) != int(tors[0]) or len({str(P) for P in pts}) != len(pts):
        raise AssertionError("torsion enumeration failed: %s" % tors)
    return pts


def coset_extensions(elements: Sequence, box: int, triple: Tuple[int, int, int] = (0, 1, 2),
                     saturation: int = 100, pari=None) -> dict:
    """All x in a box of the coset S + 2E(Q) on E_abc that extend the whole tuple.

    {a, b, c} = the elements at the indices ``triple``.  E_abc is the integral monic
    model of regular.monic_model.  ``ellrank`` gives independent points, and
    ``ellsaturation(., saturation)`` saturates them at every prime <= ``saturation``.
    Call the result G_1..G_r.  The box is

        { S + 2T + 2 sum m_i G_i :  |m_i| <= box,  T in E(Q)_tors }.

    T runs over EVERY torsion point (torsion_points), not only over PARI's torsion
    generators.  Only 2T matters, so the base points are S + 2T for the distinct 2T.
    E_abc has full rational 2-torsion, so there are |E(Q)_tors|/4 of them (asserted):
    1 for Z/2 x Z/2, 3 for Z/2 x Z/6 (S, 3S, 5S = -S), 4 for Z/2 x Z/8.

    By the 2-descent criterion, x(P) extends {a, b, c} for every P in the box, with 0
    counted as a square (asserted for every point).  This includes the 2-torsion point
    x = -1/a when it lies in the coset, e.g. 3S on the family curves of section 4.  A
    value x is kept iff x != 0, x is not an element, and v*x + 1 is a rational square
    (0 included) for every other element v.

    Zero squares.  Every kept x with v*x = -1 for some element v is also listed in
    "zero_square".  Such x extend the tuple under the literal convention only (ZERO_SQUARE
    flag, as in the verifiers); the strict convention rejects them.

    Completeness.  The search is COMPLETE ONLY FOR THE BOX, and only if G_1..G_r
    generate E(Q) modulo torsion.  That needs (i) rank_bounds[0] == rank_bounds[1]
    (recorded as "rank_certified"), and (ii) the index of <G_1..G_r> in E(Q)/E(Q)_tors
    to have no prime factor above ``saturation`` (the bound is recorded as "saturation").
    Condition (ii) is NOT checked here: no index bound is computed.  The function makes
    no claim about x outside the box.

    Returns {"rank_bounds": (r, R), "rank_certified": r == R, "saturation": saturation,
    "torsion": [orders], "torsion_size": |E(Q)_tors|, "n_bases": number of base points
    S + 2T, "generators": [(X, Y) on the monic model], "n_generators": r, "D": D,
    "box": box, "points": number of coset points examined, "extensions": {x: smallest
    max|m_i| at which x occurs}, "zero_square": sorted list of the x in "extensions"
    with v*x = -1 for some element v}.  Deterministic.
    Command: python3 -m src.p02.known --reconstruct
    """
    if pari is None:
        pari = new_pari()
    xs = [Fraction(v) for v in elements]
    a, b, c = (xs[i] for i in triple)
    others = [v for i, v in enumerate(xs) if i not in triple]
    ainvs, D, to_m, _ = monic_model(a, b, c)
    E = pari.ellinit([str(v) for v in ainvs])
    k = D * D * a * b * c                      # x = X / k
    rk = pari.ellrank(E)
    gens = list(pari.ellsaturation(E, rk[3], saturation)) if len(rk[3]) else []
    if len(gens) != int(rk[0]):
        raise AssertionError("ellrank returned %d points for rank lower bound %d" % (len(gens), int(rk[0])))
    tors = pari.elltors(E)
    Sm = to_m((Fraction(0), Fraction(1)))
    S = pari("[%s, %s]" % (Sm[0], Sm[1]))
    bases, seen_b = [], set()
    for T in torsion_points(pari, E):
        B = pari.elladd(E, S, pari.ellmul(E, T, 2))
        key = str(B)
        if key not in seen_b:
            seen_b.add(key)
            bases.append(B)
    if 4 * len(bases) != int(tors[0]):
        raise AssertionError("expected |E(Q)_tors|/4 base points, got %d for torsion %s" % (len(bases), tors[1]))
    mults = [[pari.ellmul(E, G, 2 * m) for m in range(-box, box + 1)] for G in gens]
    found: Dict[Fraction, int] = {}
    count = 0

    def leaf(P, norm):
        nonlocal count
        for B in bases:
            Q_ = pari.elladd(E, B, P)
            count += 1
            if len(Q_) != 2:                    # point at infinity
                continue
            x = Fraction(str(Q_[0])) / k
            if not all(rational_sqrt(v * x + 1) is not None for v in (a, b, c)):
                raise AssertionError("2-descent criterion violated at x = %s" % x)
            if x == 0 or x in xs:
                continue
            if all(rational_sqrt(v * x + 1) is not None for v in others):
                if x not in found or norm < found[x]:
                    found[x] = norm

    def rec(j, P, norm):
        if j == len(gens):
            leaf(P, norm)
            return
        for idx, m in enumerate(range(-box, box + 1)):
            rec(j + 1, pari.elladd(E, P, mults[j][idx]), max(norm, abs(m)))

    rec(0, [0], 0)
    return {"rank_bounds": (int(rk[0]), int(rk[1])),
            "rank_certified": int(rk[0]) == int(rk[1]),
            "saturation": saturation,
            "torsion": [int(v) for v in tors[1]],
            "torsion_size": int(tors[0]),
            "n_bases": len(bases),
            "generators": [(Fraction(str(G[0])), Fraction(str(G[1]))) for G in gens],
            "n_generators": len(gens),
            "D": D, "box": box, "points": count, "extensions": found,
            "zero_square": sorted(x for x in found if any(v * x == -1 for v in xs))}


def reconstruct(boxes: Optional[Dict[str, int]] = None) -> List[Tuple[KnownObject, dict, bool]]:
    """Re-run the coset searches behind the RECONSTRUCTED_HERE extension lists.

    Returns (object, coset_extensions result, matches) triples.  ``matches`` is True
    iff the set found equals the stored ``extensions`` and the rank bounds are equal.
    Completeness for the box is still conditional on the saturation index (see
    coset_extensions).
    """
    pari = new_pari()
    boxes = dict(RECONSTRUCTION_BOXES if boxes is None else boxes)
    out = []
    for o in MULTI_EXTENSIONS:
        if o.name not in boxes:
            continue
        res = coset_extensions(o.elements, boxes[o.name], pari=pari)
        out.append((o, res, set(res["extensions"]) == set(o.extensions) and res["rank_certified"]))
    return out


def family_ranks(ts: Optional[Sequence] = None) -> Dict[Fraction, Tuple[int, int, List[int]]]:
    """{t: (lower, upper, torsion orders)} for E_T(t) from PARI's ellrank / elltors (needs cypari2).

    Defaults to the t of FAMILY_GENERATORS (claimed rank 1) and FAMILY_RANK0_EXAMPLES
    (claimed rank 0).  The torsion should be [6, 2] (Z/2 x Z/6) for every t.
    """
    pari = new_pari()
    ts = list(FAMILY_GENERATORS) + list(FAMILY_RANK0_EXAMPLES) if ts is None else [Fraction(t) for t in ts]
    out = {}
    for t in ts:
        ainvs, _, _, _ = monic_model(*family_triple(t))
        E = pari.ellinit([str(v) for v in ainvs])
        rk = pari.ellrank(E)
        out[t] = (int(rk[0]), int(rk[1]), [int(v) for v in pari.elltors(E)[1]])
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
        for k, (x, y) in enumerate(o.sextuple_pairs):
            prov = o.sextuple_pair_provenance[k] if k < len(o.sextuple_pair_provenance) \
                else RECONSTRUCTED_HERE
            add(o.elements + (x, y), "%s + {%s, %s}" % (o.name, fmt(x), fmt(y)), prov)
    for s in family_sextuples(family_ks):
        add(s, "family T(t=%s), d=%s" % (_family_t_of(s), fmt(s[3])), DERIVED_HERE)
    return list(seen.values())


def _family_t_of(s) -> str:
    for t in FAMILY_GENERATORS:
        if tuple(family_triple(t)) == tuple(s[:3]):
            return fmt(t)
    return "?"


def sextuple_pairs(sextuples: Sequence[Sextuple]) -> List[AlmostSeptuple]:
    """Every pair of sextuples that share exactly five elements, as (quintuple, x, y).

    x and y are the elements outside the shared quintuple (x < y).  The pair is an
    almost-septuple if x*y+1 is not a square, and a SEPTUPLE if it is (0 included).
    The AlmostSeptuple record is used for both.
    """
    by_quint: Dict[FrozenSet[Fraction], List[Tuple[Fraction, Sextuple]]] = {}
    for s in sextuples:
        for x in s.elements:
            by_quint.setdefault(frozenset(s.elements) - {x}, []).append((x, s))
    out = []
    for quint, lst in by_quint.items():
        for (x, s1), (y, s2) in combinations(lst, 2):
            if x != y:
                x0, y0 = sorted((x, y))
                out.append(AlmostSeptuple(tuple(sorted(quint)), x0, y0,
                                          "derived from sextuples [%s] and [%s]" % (s1.source, s2.source),
                                          s1.provenance if s1.provenance == s2.provenance
                                          else s1.provenance + "+" + s2.provenance))
    return out


def almost_septuples_from_sextuples(sextuples: Sequence[Sextuple]) -> List[AlmostSeptuple]:
    """Pairs of sextuples that share five elements with x*y+1 NOT a square.

    Pairs with x*y+1 a square are septuples; they are returned by
    septuples_from_sextuples, never dropped silently.
    """
    return [p for p in sextuple_pairs(sextuples) if rational_sqrt(p.x * p.y + 1) is None]


def septuples_from_sextuples(sextuples: Sequence[Sextuple]) -> List[AlmostSeptuple]:
    """Pairs of sextuples that share five elements with x*y+1 a square: SEPTUPLE CANDIDATES.

    Each returned 7-set (``.seven()``) is re-checked with is_diophantine_tuple by main();
    any hit must then be checked with both repository verifiers.  Empty for the known data.
    """
    return [p for p in sextuple_pairs(sextuples) if rational_sqrt(p.x * p.y + 1) is not None]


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


def almost_septuple_problems(quintuple: Sequence, x, y) -> List[str]:
    """Problems with (quintuple, x, y) as an almost-septuple; empty iff it is one.

    Requires: a quintuple of 5 values; x, y nonzero, distinct from each other and from
    the quintuple (so the 7 values are pairwise distinct); quintuple + {x} and
    quintuple + {y} sextuples; and x*y+1 NOT a square, which is then the only failing
    pair of the seven.
    """
    base = [Fraction(v) for v in quintuple]
    x, y = Fraction(x), Fraction(y)
    probs = []
    if len(base) != 5:
        probs.append("base has %d elements, not 5" % len(base))
    if x == y:
        probs.append("x == y == %s: not two different extensions" % fmt(x))
    for z in (x, y):
        if z == 0 or z in base or not is_diophantine_tuple(base + [z]):
            probs.append("extension %s fails" % fmt(z))
    if len(set(base + [x, y])) != len(base) + 2:
        probs.append("the seven values are not pairwise distinct")
    if rational_sqrt(x * y + 1) is not None:
        probs.append("x*y+1 IS a square: this would be a septuple!")
    if pair_failures(base + [x, y]) != [(len(base), len(base) + 1)]:
        probs.append("seven-set does not fail exactly on (x, y)")
    return probs


def verify_object(o: KnownObject) -> List[str]:
    """Return a list of problems (empty iff the object verifies exactly)."""
    probs = []
    base = list(o.elements)
    if not is_diophantine_tuple(base):
        probs.append("base tuple fails")
    if o.kind == "almost_septuple":
        if len(o.extensions) != 2:
            probs.append("an almost-septuple needs exactly 2 extensions, got %d" % len(o.extensions))
        else:
            probs += almost_septuple_problems(base, *o.extensions)
    elif o.kind == "multi_extension":
        if len(base) != 4:
            probs.append("base has %d elements, not 4" % len(base))
        if len(set(o.extensions)) != len(o.extensions):
            probs.append("repeated extension")
        for z in o.extensions:
            if not is_diophantine_tuple(base + [z]):
                probs.append("extension %s fails" % fmt(z))
        for x, y in o.sextuple_pairs:
            if x not in o.extensions or y not in o.extensions:
                probs.append("sextuple pair %s, %s is not a pair of listed extensions" % (fmt(x), fmt(y)))
            if not is_diophantine_tuple(base + [x, y]):
                probs.append("sextuple pair %s, %s fails" % (fmt(x), fmt(y)))
    elif o.kind in ("quadruple", "quintuple", "sextuple"):
        want = {"quadruple": 4, "quintuple": 5, "sextuple": 6}[o.kind]
        if len(base) != want:
            probs.append("wrong size")
    else:
        probs.append("unknown kind %r" % (o.kind,))
    if o.provenance not in PROVENANCES:
        probs.append("unknown provenance tag %r" % (o.provenance,))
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
    ok_as = sum(not almost_septuple_problems(a.quintuple, a.x, a.y) for a in ass)
    print("sextuples known to the repository: %d (verified %d)" % (len(sx), ok_sx))
    print("almost-septuples known to the repository: %d (verified %d)" % (len(ass), ok_as))
    # A septuple hidden in the corpus would show up as two known sextuples sharing five
    # elements with x*y+1 a square.  This is a real check, not a filter of `ass`.
    septs = septuples_from_sextuples(sx)
    print("septuple candidates (pairs of known sextuples sharing five elements, x*y+1 a square): %d"
          % len(septs))
    for a in septs:
        print("SEPTUPLE CANDIDATE {%s}  is_diophantine_tuple: %s  (check with both verifiers)"
              % (", ".join(fmt(v) for v in a.seven()), is_diophantine_tuple(a.seven())))
        print("         from %s" % a.source)
    if "--list" in argv:
        for s in sx:
            print("SEXTUPLE [%s] {%s}" % (s.provenance, ", ".join(fmt(x) for x in s.elements)))
            print("         from %s" % s.source)
        for a in ass:
            print("ALMOST   [%s] {%s} + %s | %s   x*y+1 = %s" % (
                a.provenance, ", ".join(fmt(x) for x in a.quintuple), fmt(a.x), fmt(a.y),
                fmt(a.x * a.y + 1)))
            print("         from %s" % a.source)
    ok_rec = True
    if "--reconstruct" in argv:
        for o, res, match in reconstruct():
            ok_rec &= match
            print("%-4s coset search: %s" % ("OK" if match else "FAIL", o.name))
            print("     rank bounds %s, torsion %s (%d base point(s) S+2T), saturated at primes <= %d,"
                  % (res["rank_bounds"], res["torsion"], res["n_bases"], res["saturation"]))
            print("     box |m_i| <= %d, %d coset points, %d extensions (%d with a zero square):"
                  % (res["box"], res["points"], len(res["extensions"]), len(res["zero_square"])))
            for x, norm in sorted(res["extensions"].items()):
                print("       %s   (first at max|m_i| = %d)" % (fmt(x), norm))
        for t, (lo, hi, tors) in family_ranks().items():
            want = 1 if t in FAMILY_GENERATORS else 0
            ok = lo == hi == want and tors == [6, 2]
            ok_rec &= ok
            print("%-4s family T(%s): ellrank bounds [%d, %d], torsion %s"
                  % ("OK" if ok else "FAIL", fmt(t), lo, hi, tors))
    if not (bad == 0 and ok_sx == len(sx) and ok_as == len(ass) and ok_rec):
        return 1
    return 2 if septs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
