#!/usr/bin/env python3
"""P02 public (third-party) data: published rational Diophantine sextuples and almost-septuples.

Everything listed here was published by others.  What is ours is only the parsing, the canonical
keys, the verification records and the derived statistics.  Every object carries the source that
states or implies it, and the published orientation of its numbers.  Nothing here is presented
as a result of this repository.

Sources
-------
Citations, URLs, fetch times, SHA-256 and licence notes: results/P02/public/sources/SOURCES.md.

  [ratio]    A. Dujella, "Rational Diophantine m-tuples" (web page; section 5.2 "Rational
             Diophantine sextuples"), https://web.math.pmf.unizg.hr/~duje/ratio.html,
             Last-Modified 2024-08-20.  It states 18 quintuples with two sextuple extensions
             (credited on the page to Gibbs 2016: 3; Dujella, Kazalicki & Petricevic 2018: 12
             with mixed signs and 3 with positive elements), a quadruple with three sextuple
             extensions (DKP 2018), 13 sextuples, and Gibbs's two quadruples with six quintuple
             extensions.
  [rathbun]  R. Rathbun, "2001 Diophantine Sextuples of Low Height", dataset, Zenodo, 2024-08-22,
             doi:10.5281/zenodo.13362704, file 2001.sextuples.txt (header: "2001 Diophantine
             Sextuples of small height", table created 2024-08-20).  The record states no licence.

Derived lists (results/P02/public/, written by ``build``)
---------------------------------------------------------
  almost_septuples_public.jsonl   almost-septuples (Q; x, y): a quintuple Q with two sextuple
                                  extensions x, y and x*y+1 not a square (20 of the 21
                                  conditions).  One record per object up to global sign, with
                                  every source that states or implies it:
                                    ratio_stated    one of the 18 "Q can be extended with x or y"
                                                    statements of ratio.html;
                                    ratio_implied   a quintuple with two extensions among the
                                                    sextuples of ratio.html (this adds the two
                                                    sets of the DKP quadruple's three sextuples);
                                    rathbun_implied a quintuple with two extensions among
                                                    Rathbun's 2001 sextuples;
                                    union_implied   the same over the union of both sextuple lists.
  sextuples_rathbun.jsonl         Rathbun's sextuples, one record per sextuple up to sign (with
                                  his row numbers and author codes).
  sextuples_ratio.jsonl           the sextuples of ratio.html: the 13 it lists, the Q + x and
                                  Q + y of its almost-septuples, the three of the DKP quadruple,
                                  and Q4 + {x, y} for compatible pairs of Gibbs's six-extension
                                  quadruples.
  quadruples_multi_public.jsonl   ratio.html's quadruples with several (quintuple or sextuple)
                                  extensions.
  verification/                   the certificates of every object and the raw ``--stream --quiet``
                                  output of both verifiers, default and ``--strict``.
  summary.json                    counts per source, overlaps, comparisons with known.py and the
                                  corpus, heights, the order-4 check, the comparison with the
                                  prior-art verifier's scripts.
  MANIFEST.json                   SHA-256 of the data files; the loader refuses files that differ.
  hubs_public_almost.jsonl        hub list for src/p02/hub.py (``hubs``; see write_hub_list).

Canonical keys (the corpus.py convention)
-----------------------------------------
{a_i} is a Diophantine tuple iff {-a_i} is one, so a set and its negation are the same object:
key = corpus.key_of(S) = min(sorted(S), sorted(-S)) written "p/q,...".  An almost-septuple is keyed
by its 7-set (corpus.canonical_almost: Q, x, y are stored in the orientation of the canonical
7-set, x < y; the 7-set determines {x, y} as its only non-square pair).  A sextuple is keyed by
its 6-set.  A quadruple with extension set X: key = key_of(Q4) + "|" + X in the orientation of the
canonical Q4 (corpus.canonical_with_extensions).  Implied almost-septuples are found by grouping
the 5-subsets of the sextuples by key_of, with each sixth element taken in the orientation of the
canonical quintuple, so sextuples that share a quintuple only up to sign are grouped too.

Counts (build of 2026-09-26; summary.json).  ratio.html: 18 stated almost-septuples, 20 with the
two implied by the DKP quadruple.  Rathbun: 2001 sextuples (2001 up to sign), 37 quintuples with
two extensions, hence 37 almost-septuples.  Matching quintuples as exactly equal sorted sets gives
33 (the prior-art verifier's count, and Rathbun's own "33 pairs"); the other 4 pairs of rows share
the quintuple only up to global sign (rows 462/1746, 1955/174, 1649/1073, 152/1675), and rows
1955/174 give ratio.html's DKP almost-septuple 10.  Union: 37 (the prior-art report's 34, plus the
3 cross-sign sets that ratio.html does not state).  Every set is a consequence of published data.

Verification
------------
Every object is checked by BOTH repository verifiers (verifiers/p02_verify.py and the C+GMP
verifiers/p02_verify.c, the latter built by corpus.c_verifier_binary), in ``--stream --quiet``
mode, default and ``--strict``:
  sextuple         6-set: ACCEPT (ACCEPT_ZERO_SQUARE would be recorded as a zero square);
  almost-septuple  Q + [x, y]: REJECT, reason NOT_SQUARE, at exactly the pair (6, 7);
  quadruple        Q4 accepted, Q4 + [x] accepted for every x, and every pair [x, y] of X accepted
                   iff x*y+1 is a square, else REJECT at exactly (1, 2).
A record's verification.ok is True iff both verifiers give every certificate its expected verdict.
Two sextuples of the public lists sharing a quintuple with x*y+1 a square would be a SEPTUPLE
CANDIDATE: ``build`` then saves it with corpus.Corpus.save_septuple_candidate and exits with 2.

Novelty hook
------------
``public_index()`` loads the lists (checked against MANIFEST.json) and answers membership by
canonical key: ``has(type, key)`` and ``source_of(type, key)`` for type "sextuple",
"almost_septuple", "quintuple" (5-subsets of public sextuples), "quadruple_graph" (public
multi-extension quadruples, by quadruple key).  corpus.KnownIndex holds it as ``.public``, and
corpus.Corpus sets ``novel`` only for objects that are neither in known.py nor public (a stored
record is also not in the corpus, since the corpus deduplicates by key).

Usage (repository root)
-----------------------
    python3 -m src.p02.public_known build      # parse the sources, verify, write the lists (~1 min)
    python3 -m src.p02.public_known hubs       # (re)write hubs_public_almost.jsonl
    python3 -m src.p02.public_known check      # re-verify every stored object with both verifiers
    python3 -m src.p02.public_known summary    # counts of the loaded lists
Exit status: 0 ok; 1 a check failed; 2 SEPTUPLE CANDIDATE (build).
"""
from __future__ import annotations

import argparse
import datetime
import gzip
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
from collections import defaultdict
from fractions import Fraction
from html.parser import HTMLParser
from itertools import combinations
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

try:
    from . import corpus as C
except ImportError:  # executed as a plain script from src/p02
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import corpus as C  # type: ignore

REPO = C.REPO
PUBLIC_DIR = REPO / "results" / "P02" / "public"
SOURCES_SUBDIR = "sources"
VERIF_SUBDIR = "verification"
DATA_FILES = {
    "almost_septuple": "almost_septuples_public.jsonl",
    "sextuple_rathbun": "sextuples_rathbun.jsonl",
    "sextuple_ratio": "sextuples_ratio.jsonl",
    "quadruple_multi": "quadruples_multi_public.jsonl",
}
MANIFEST_FILE = "MANIFEST.json"
SUMMARY_FILE = "summary.json"
HUB_LIST_FILE = "hubs_public_almost.jsonl"
FMT_VERSION = 1

# ----------------------------------------------------------------------------
# the sources (checked by build against the files in results/P02/public/sources/)
# ----------------------------------------------------------------------------
SOURCES = {
    "ratio": {
        "file": "ratio.html",
        "sha256": "d642042e3a1cc5ee06745e36521434065cc15636929e8aa1f913b0c1d2e86d9b",
        "citation": "A. Dujella, \"Rational Diophantine m-tuples\", web page (section 5.2 \"Rational "
                    "Diophantine sextuples\"), part of his pages on Diophantine m-tuples",
        "short": "Dujella, ratio.html",
        "url": "https://web.math.pmf.unizg.hr/~duje/ratio.html",
        "last_modified": "Tue, 20 Aug 2024 08:49:52 GMT",
        "licence": "no licence or copyright statement on the page",
    },
    "rathbun": {
        "file": "zen_sext.txt",
        "sha256": "426551f283946c238e0b2ff54b8d2c1454b1717f701dca7862fd8c98892af933",
        "md5_zenodo": "b9ca181619ea9dc6517f10e20a44a14e",
        "citation": "R. Rathbun, \"2001 Diophantine Sextuples of Low Height\", dataset, Zenodo, "
                    "published 2024-08-22, version v0, doi:10.5281/zenodo.13362704, file "
                    "2001.sextuples.txt",
        "short": "Rathbun 2024, Zenodo 10.5281/zenodo.13362704",
        "url": "https://zenodo.org/records/13362704",
        "doi": "10.5281/zenodo.13362704",
        "file_url": "https://zenodo.org/api/records/13362704/files/2001.sextuples.txt/content",
        "licence": "none stated on the Zenodo record (no rights/licence field; access 'open')",
    },
}
ZENODO_RECORD_FILES = ("zen.json", "zen_rdm.json")


class PublicDataError(RuntimeError):
    """The public lists are missing, or differ from MANIFEST.json."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path) -> str:
    with open(path, "rb") as fh:
        return sha256_bytes(fh.read())


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


fmt = C.fmt


def fmts(xs: Iterable) -> List[str]:
    return [fmt(x) for x in xs]


# ----------------------------------------------------------------------------
# ratio.html: an independent parser (HTML -> text -> statements)
# ----------------------------------------------------------------------------
class _Text(HTMLParser):
    """HTML to plain text: <sup>k</sup> -> "^k", <sub>k</sub> -> "_k", block tags -> newline,
    <a name="X"> -> a marker line "[[ANCHOR X]]"; character references are decoded."""

    BLOCK = {"br", "p", "tr", "td", "table", "h1", "h2", "h3", "h4", "li", "ul", "ol", "div"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out: List[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "sup":
            self.out.append("^")
        elif tag == "sub":
            self.out.append("_")
        elif tag in self.BLOCK:
            self.out.append("\n")
        if tag == "a":
            name = dict(attrs).get("name")
            if name:
                self.out.append("\n[[ANCHOR %s]]\n" % name)

    def handle_endtag(self, tag):
        if tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        self.out.append(data)


def html_to_text(raw: bytes) -> str:
    p = _Text()
    p.feed(raw.decode("utf-8"))
    p.close()
    return "".join(p.out)


def ratio_section(raw: bytes, start: str = "5.2", end: str = "5.3") -> str:
    """The text of section 5.2 (between the anchors 5.2 and 5.3), whitespace collapsed."""
    t = html_to_text(raw)
    i, j = t.find("[[ANCHOR %s]]" % start), t.find("[[ANCHOR %s]]" % end)
    if i < 0 or j < 0 or j <= i:
        raise ValueError("section anchors %s / %s not found" % (start, end))
    return re.sub(r"\s+", " ", t[i + len("[[ANCHOR %s]]" % start):j]).strip()


_RAT = r"[+-]?\d+(?:/\d+(?:\^\d+)?)?"
_RAT_FULL = re.compile(r"([+-]?)(\d+)(?:/(\d+)(?:\^(\d+))?)?")


def parse_page_rational(tok: str) -> Fraction:
    """p, p/q, or p/q^e (the page writes squared denominators as q<sup>2</sup>)."""
    m = _RAT_FULL.fullmatch(tok.strip())
    if not m:
        raise ValueError("not a rational: %r" % tok)
    sign, p, q, e = m.groups()
    den = 1 if q is None else int(q) ** (1 if e is None else int(e))
    if den == 0:
        raise ValueError("zero denominator: %r" % tok)
    return Fraction(-int(p) if sign == "-" else int(p), den)


def _parse_set(body: str) -> Optional[List[Fraction]]:
    try:
        return [parse_page_rational(t) for t in body.split(",")]
    except ValueError:
        return None


# Phrases that introduce each list on the page (quoted from the page after whitespace collapse).
RATIO_CONTEXTS = (
    ("There exist Diophantine sextuples with mixed signs", "sextuples with mixed signs (page cites its ref. [187])"),
    ("infinitely many rational Diophantine sextuples contaning the triple",
     "sextuples containing the triple {15/14, -16/21, 7/6} ('some of them are')"),
    ("The same result holds also for some other triples", "other triples with infinitely many sextuples"),
    ("Their motivating example was",
     "Dujella, Kazalicki & Petricevic (page ref. [406]): sextuple whose denominators are squares"),
    ("In 2024, Rathbun found two pairs of such sextuples sharing a common triple",
     "Rathbun 2024: two pairs of square-denominator sextuples sharing a common triple"),
    ('In 2016, Gibbs [349] found examples of "almost" septuples', "Gibbs 2016 (page ref. [349])"),
    ("In 2018, Dujella, Kazalicki & Petricevic found many examples with mixed signs",
     "Dujella, Kazalicki & Petricevic 2018, mixed signs"),
    ("and also three examples with positive elements", "Dujella, Kazalicki & Petricevic 2018, positive elements"),
    ("They also found an example of rational Diophantine quadruple",
     "Dujella, Kazalicki & Petricevic 2018: quadruple with three sextuple extensions"),
    ("Gibbs [349] found two rational Diophantine quadruples",
     "Gibbs (page ref. [349]): quadruples with six quintuple extensions"),
)

_ALMOST_AFTER = re.compile(r"\s*can be extended with\s*(%s)\s*or\s*(%s)\s*(?=[;.,]|$)" % (_RAT, _RAT))
_PAIRS_AFTER = re.compile(r"\s*can be extended with\s*(?=\{)")
_MULTI_AFTER = re.compile(r"\s*can be extended (?:to a quintuple using any one of these rationals:|with any of)"
                          r"\s*((?:%s\s*,\s*)*%s)\s*[;.]" % (_RAT, _RAT))
_BRACES = re.compile(r"\{([^{}]*)\}")


def parse_ratio_html(raw: bytes) -> dict:
    """Every numeric statement of section 5.2 of ratio.html.

    Returns {"almost": [...], "quad_pairs": [...], "quad_multi": [...], "sets": [...],
    "nonnumeric_sets": n, "contexts_found": [...]}:
      almost      "{Q} can be extended with x or y" (Q of 5 elements), in page order;
      quad_pairs  "{Q4} can be extended with {x1, y1}, {x2, y2} or {x3, y3}" (sextuple pairs);
      quad_multi  "{Q4} can be extended to a quintuple using any one of these rationals: ..." and
                  "{Q4} can be extended with any of ...";
      sets        every other numeric set on its own (sextuples, triples), with its size.
    Each item has "ordinal" (1-based, per kind), "context" (the label of the last introducing
    phrase before it, RATIO_CONTEXTS) and "as_published" (strings, page order and signs).
    """
    sec = ratio_section(raw)
    ctx_pos = []
    found = []
    for phrase, label in RATIO_CONTEXTS:
        k = sec.find(phrase)
        if k >= 0:
            ctx_pos.append((k, label))
            found.append(label)
    ctx_pos.sort()

    def context(pos: int) -> Optional[str]:
        lab = None
        for k, label in ctx_pos:
            if k <= pos:
                lab = label
        return lab

    groups = [(m.start(), m.end(), m.group(1)) for m in _BRACES.finditer(sec)]
    consumed = set()
    out = {"almost": [], "quad_pairs": [], "quad_multi": [], "sets": [], "nonnumeric_sets": 0,
           "contexts_found": found, "section_chars": len(sec)}
    for gi, (s, e, body) in enumerate(groups):
        if gi in consumed:
            continue
        elems = _parse_set(body)
        if elems is None:
            out["nonnumeric_sets"] += 1
            continue
        after = sec[e:]
        m = _ALMOST_AFTER.match(after)
        if m:
            out["almost"].append({"ordinal": len(out["almost"]) + 1, "context": context(s),
                                  "quintuple": elems, "x": parse_page_rational(m.group(1)),
                                  "y": parse_page_rational(m.group(2)),
                                  "as_published": {"quintuple": [t.strip() for t in body.split(",")],
                                                   "x": m.group(1), "y": m.group(2)}})
            continue
        m = _MULTI_AFTER.match(after)
        if m:
            toks = [t.strip() for t in m.group(1).split(",")]
            out["quad_multi"].append({"ordinal": len(out["quad_multi"]) + 1, "context": context(s),
                                      "quadruple": elems, "extensions": [parse_page_rational(t) for t in toks],
                                      "as_published": {"quadruple": [t.strip() for t in body.split(",")],
                                                       "extensions": toks}})
            continue
        m = _PAIRS_AFTER.match(after)
        if m:
            pairs, pub = [], []
            j = gi + 1
            pos = e + m.end()
            while j < len(groups) and groups[j][0] == pos:
                p = _parse_set(groups[j][2])
                if p is None or len(p) != 2:
                    break
                pairs.append(tuple(p))
                pub.append([t.strip() for t in groups[j][2].split(",")])
                consumed.add(j)
                sep = re.match(r"\s*(?:,\s*or|,|or)\s*", sec[groups[j][1]:])
                pos = groups[j][1] + (sep.end() if sep else 0)
                j += 1
            if pairs:
                out["quad_pairs"].append({"ordinal": len(out["quad_pairs"]) + 1, "context": context(s),
                                          "quadruple": elems, "pairs": pairs,
                                          "as_published": {"quadruple": [t.strip() for t in body.split(",")],
                                                           "pairs": pub}})
                continue
        out["sets"].append({"ordinal": len(out["sets"]) + 1, "context": context(s), "elements": elems,
                            "size": len(elems), "as_published": [t.strip() for t in body.split(",")]})
    return out


# ----------------------------------------------------------------------------
# Rathbun's table: an independent parser
# ----------------------------------------------------------------------------
_ROW = re.compile(r"\((\d+)\)\t\[([^\]]*)\]\t(.*)\t\{([0-9,]+)\}")
_AUTHOR = re.compile(r"\{(\d+)\} (.+)")


def parse_rathbun(text: str) -> dict:
    """Rows "(n)<TAB>[a, b, c, d, e, f]<TAB>annotations<TAB>{author codes}" and the author key
    "{k} name - link" at the end.  Returns {"rows": [{"row", "elements", "as_published",
    "authors", "z6x2", "z4x2"}], "authors": {code: text}, "header": {...}}.  Raises ValueError on
    any line that starts like a row but does not parse, and on non-consecutive row numbers."""
    rows, authors = [], {}
    for line in text.split("\n"):
        if line.startswith("("):
            m = _ROW.fullmatch(line)
            if not m:
                raise ValueError("unparsable row: %r" % line[:120])
            n, body, ann, auth = m.groups()
            toks = [t.strip() for t in body.split(",")]
            rows.append({"row": int(n), "elements": [C.to_fraction(t) for t in toks], "as_published": toks,
                         "authors": [int(a) for a in auth.split(",")],
                         "z6x2": len(re.findall(r"Z6x2<<", ann)), "z4x2": len(re.findall(r"Z4x2\{\{", ann))})
        else:
            m = _AUTHOR.fullmatch(line.strip())
            if m:
                authors[int(m.group(1))] = m.group(2).strip()
    if [r["row"] for r in rows] != list(range(1, len(rows) + 1)):
        raise ValueError("row numbers are not 1..%d" % len(rows))
    hdr = {}
    m = re.search(r"There are (\d[\d,]*) triples inducing a Z6 x Z2 torsion group and (\d+) triples inducing a "
                  r"Z4 x Z2 torsion group for a total of ([\d,]+) triples", text)
    if m:
        hdr = {"z6x2_triples": int(m.group(1).replace(",", "")), "z4x2_triples": int(m.group(2)),
               "triples_total": int(m.group(3).replace(",", ""))}
    m = re.search(r"Creation date of table\s*-+\s*(.+)", text)
    if m:
        hdr["created"] = m.group(1).strip()
    hdr["title_line"] = text.split("\n", 1)[0].strip()
    return {"rows": rows, "authors": authors, "header": hdr}


# ----------------------------------------------------------------------------
# derivations
# ----------------------------------------------------------------------------
def quintuple_extensions(sextuples: Sequence[Sequence[Fraction]]) -> Dict[str, Dict[Fraction, List[int]]]:
    """{key(Q): {x: [indices of the sextuples Q + x]}} over all 5-subsets Q, with x in the
    orientation of the canonical Q (so a quintuple shared only up to sign is grouped)."""
    out: Dict[str, Dict[Fraction, List[int]]] = defaultdict(dict)
    for idx, S in enumerate(sextuples):
        S = list(S)
        for i in range(len(S)):
            q = S[:i] + S[i + 1:]
            s = C.canonical_sign(q)
            out[C.key_of(q)].setdefault(s * S[i], []).append(idx)
    return out


def implied_pairs(sextuples: Sequence[Sequence[Fraction]]) -> List[dict]:
    """Every quintuple with >= 2 extensions among the sextuples, as (Q, x, y) pairs (x < y, in the
    orientation of the canonical Q), with the indices of the two sextuples and square = x*y+1 a
    square (a septuple: never expected)."""
    out = []
    for qk, ext in quintuple_extensions(sextuples).items():
        if len(ext) < 2:
            continue
        Q = C.parse_key(qk)
        for x, y in combinations(sorted(ext), 2):
            out.append({"quintuple": Q, "x": x, "y": y, "sextuples_x": ext[x], "sextuples_y": ext[y],
                        "n_extensions": len(ext), "square": C.pair_ok(x, y)})
    return out


def order4_labellings(T: Sequence[Fraction]) -> List[Fraction]:
    """The A of every labelling (A; B, C) of T with (1 + BC)^2 = BC (A - B)(A - C)
    (Dujella-Mikic 2020, Lemma 1(iii): R = (1/abc, rst/abc) has order 4)."""
    a, b, c = (Fraction(v) for v in T)
    return [A for A, B, Cc in ((a, b, c), (b, a, c), (c, a, b))
            if (1 + B * Cc) ** 2 == B * Cc * (A - B) * (A - Cc)]


def r_order_at_most_4(T: Sequence[Fraction]) -> Optional[int]:
    """Independent group-law check: the order of R = (1/abc, rst/abc) on y^2 = (ax+1)(bx+1)(cx+1)
    if it is 2 or 4, else None (regular.InducedCurve; r, s, t >= 0).  Requires a Diophantine triple."""
    try:
        from .regular import InducedCurve, rational_sqrt
    except ImportError:  # pragma: no cover
        from regular import InducedCurve, rational_sqrt  # type: ignore
    a, b, c = (Fraction(v) for v in T)
    r, s, t = (rational_sqrt(u * v + 1) for u, v in ((a, b), (a, c), (b, c)))
    if None in (r, s, t):
        raise ValueError("not a Diophantine triple")
    R = (1 / (a * b * c), r * s * t / (a * b * c))
    if R[1] == 0:
        return 2
    E = InducedCurve(a, b, c)
    R2 = E.add(R, R)
    return 4 if (R2 is not None and R2[1] == 0) else None


def order4_scan(objects: Iterable[Sequence[Fraction]], group_law: bool = True) -> dict:
    """Order-4 test on every Diophantine sub-triple of every object (criterion and, optionally,
    the group law); also the criterion on non-Diophantine sub-triples (reported separately)."""
    seen = set()
    n_obj = n_trip = n_nondioph = 0
    hits, hits_gl, hits_nd, zs = [], [], [], 0
    for S in objects:
        n_obj += 1
        for T in combinations(list(S), 3):
            k = C.key_of(T)
            if k in seen:
                continue
            seen.add(k)
            if not C.is_diophantine(T):
                n_nondioph += 1
                if order4_labellings(T):
                    hits_nd.append(k)
                continue
            n_trip += 1
            if order4_labellings(T):
                hits.append(k)
            if group_law:
                o = r_order_at_most_4(T)
                if o == 4:
                    hits_gl.append(k)
                elif o == 2:
                    zs += 1
    return {"objects": n_obj, "distinct_diophantine_subtriples": n_trip, "criterion_hits": hits,
            "group_law_checked": group_law, "group_law_order4": hits_gl if group_law else None,
            "r_order2_zero_square_triples": zs if group_law else None,
            "distinct_non_diophantine_subtriples": n_nondioph, "criterion_hits_non_diophantine": hits_nd}


# ----------------------------------------------------------------------------
# both verifiers in stream mode
# ----------------------------------------------------------------------------
def run_stream(which: str, certs: Sequence[Sequence[Fraction]], size: str, strict: bool,
               quiet: bool = True) -> Tuple[bytes, List[dict]]:
    """One ``--stream [--quiet]`` call of verifier A (python) or B (C+GMP) on the certificates.
    Returns (raw stdout, one P02_SUMMARY dict per certificate, in order)."""
    cmd = ([sys.executable, str(C.PY_VERIFIER)] if which == "A" else [C.c_verifier_binary()])
    cmd += ["--stream", "--size", size] + (["--quiet"] if quiet else []) + (["--strict"] if strict else []) + ["-"]
    data = b"".join(C.cert_bytes(c) + b"\n" for c in certs)
    p = subprocess.run(cmd, input=data, capture_output=True, timeout=3600)
    if p.returncode not in (0, 1, 3):
        raise RuntimeError("verifier %s exit %d: %s" % (which, p.returncode, p.stderr[-2000:]))
    got: Dict[int, dict] = {}
    cur = None
    stream = None
    for line in p.stdout.decode().splitlines():
        if line.startswith("=== certificate "):
            cur = int(line.split()[2])
        elif line.startswith("P02_SUMMARY ") and cur is not None:
            got[cur] = json.loads(line[len("P02_SUMMARY "):])
            cur = None
        elif line.startswith("P02_STREAM_SUMMARY "):
            stream = json.loads(line[len("P02_STREAM_SUMMARY "):])
    if stream is None or stream.get("certificates") != len(certs) or sorted(got) != list(range(1, len(certs) + 1)):
        raise RuntimeError("verifier %s: output does not match its %d certificates" % (which, len(certs)))
    return p.stdout, [got[i] for i in range(1, len(certs) + 1)]


def expectation_met(s: dict, exp: dict, strict: bool) -> bool:
    """exp: {"kind": "accept"|"reject_pairs", "m": m, "pairs": [[i, j], ...]}.  Under --strict a
    zero square (if any) adds the reason ZERO_SQUARE_STRICT and turns an accept into a REJECT."""
    if s.get("m") != exp["m"]:
        return False
    zs = bool(s.get("zero_square_list"))
    if exp["kind"] == "accept":
        if not strict:
            return s.get("verdict") in C.ACCEPTS and (s.get("verdict") == "ACCEPT_ZERO_SQUARE") == zs
        return (s.get("verdict") == "ACCEPT") if not zs else \
            (s.get("verdict") == "REJECT" and s.get("reasons") == ["ZERO_SQUARE_STRICT"])
    if exp["kind"] == "reject_pairs":
        reasons = ["NOT_SQUARE", "ZERO_SQUARE_STRICT"] if (strict and zs) else ["NOT_SQUARE"]
        return (s.get("verdict") == "REJECT" and s.get("reasons") == reasons
                and s.get("nonsquare_list") == exp["pairs"])
    raise ValueError(exp["kind"])


def _slim(s: dict) -> dict:
    return {k: s[k] for k in ("verdict", "m", "reasons", "nonsquare_list", "zero_square_list") if k in s}


def verify_group(name: str, items: List[Tuple[list, dict]], size: str, outdir: Optional[Path],
                 full: bool = False) -> dict:
    """Both verifiers, default and --strict, on the certificates of a group.  items: [(elements,
    expectation)].  Writes <outdir>/<name>.certs.jsonl and <name>.<A|B>.<default|strict>.out.gz
    (``--quiet`` output); with ``full`` also the complete output (every element and every pair
    with its exact root) as <name>.<A|B>.<default|strict>.full.out.gz, checked the same way.
    Returns {"results": [per certificate: {mode_verifier: slim summary, "ok": bool, "zero_square":
    bool}], "files": {...}, "all_ok": bool}."""
    certs = [e for e, _ in items]
    res = [{"ok": True, "zero_square": False} for _ in items]
    files = {}
    if outdir is not None:
        outdir.mkdir(parents=True, exist_ok=True)
        cf = outdir / ("%s.certs.jsonl" % name)
        C.atomic_write(cf, b"".join(C.cert_bytes(c) + b"\n" for c in certs))
        files["certificates"] = cf.name
    for quiet in ((True, False) if full else (True,)):
        for which in ("A", "B"):
            for strict in (False, True):
                raw, sums = run_stream(which, certs, size, strict, quiet=quiet)
                tag = "%s%s" % (which, "_strict" if strict else "")
                if outdir is not None:
                    of = outdir / ("%s.%s.%s.%sout.gz" % (name, which, "strict" if strict else "default",
                                                          "" if quiet else "full."))
                    C.atomic_write(of, gzip.compress(raw, mtime=0))
                    files[tag + ("" if quiet else "_full")] = of.name
                for r, s, (_, exp) in zip(res, sums, items):
                    if quiet:
                        r[tag] = _slim(s)
                    elif _slim(s) != r[tag]:
                        r["ok"] = False          # the full run must give the same verdict data
                    r["ok"] = r["ok"] and expectation_met(s, exp, strict)
                    r["zero_square"] = r["zero_square"] or bool(s.get("zero_square_list"))
    return {"results": res, "files": files, "all_ok": all(r["ok"] for r in res), "certificates": len(items)}


# ----------------------------------------------------------------------------
# records
# ----------------------------------------------------------------------------
def _signs(xs: Sequence[Fraction]) -> dict:
    pos = sum(1 for x in xs if x > 0)
    return {"positive": pos, "negative": len(xs) - pos, "same_sign": pos in (0, len(xs))}


def _height(xs: Sequence[Fraction]) -> float:
    return round(C.max_naive_height(xs), 6)


def _src_label(src: dict) -> str:
    """A short label of one source statement."""
    if src["source"] == "rathbun":
        return "%s, row %d" % (SOURCES["rathbun"]["short"], src["row"])
    if src["source"] == "rathbun_implied":
        return "%s: implied by rows %s and %s%s" % (
            SOURCES["rathbun"]["short"], "+".join(map(str, src["rows_x"])), "+".join(map(str, src["rows_y"])),
            " (they share the quintuple only up to global sign)" if src.get("cross_sign") else "")
    if src["source"] == "ratio_stated":
        return "%s section 5.2, almost-septuple %d (%s)" % (SOURCES["ratio"]["short"], src["ordinal"], src["context"])
    if src["source"] == "ratio_implied":
        return "%s section 5.2: implied by two of its sextuples" % SOURCES["ratio"]["short"]
    if src["source"] == "union_implied":
        return "implied by the union of the public sextuple lists"
    if src["source"].startswith("ratio"):
        return "%s section 5.2 (%s)" % (SOURCES["ratio"]["short"], src.get("how", src["source"]))
    return src["source"]


def _ratio_sextuples(rp: dict) -> List[Tuple[List[Fraction], dict]]:
    """The sextuples of ratio.html with their statement: listed sets of six elements, Q + x and
    Q + y of the almost-septuple statements, Q4 + pair of the DKP statement, and Q4 + {x, y} for
    the compatible pairs of the quintuple extensions of a quadruple."""
    out = []
    for s in rp["sets"]:
        if s["size"] == 6:
            out.append((s["elements"], {"source": "ratio_listed", "how": "listed sextuple %d: %s"
                                        % (s["ordinal"], s["context"]), "as_published": s["as_published"]}))
    for a in rp["almost"]:
        for z, zp in ((a["x"], a["as_published"]["x"]), (a["y"], a["as_published"]["y"])):
            out.append((list(a["quintuple"]) + [z],
                        {"source": "ratio_almost_extension", "how": "almost-septuple %d (%s): its quintuple + %s"
                         % (a["ordinal"], a["context"], zp),
                         "as_published": a["as_published"]["quintuple"] + [zp]}))
    for q in rp["quad_pairs"]:
        for k, (x, y) in enumerate(q["pairs"]):
            out.append((list(q["quadruple"]) + [x, y],
                        {"source": "ratio_quadruple_pair", "how": "%s: its quadruple + {%s}"
                         % (q["context"], ", ".join(q["as_published"]["pairs"][k])),
                         "as_published": q["as_published"]["quadruple"] + q["as_published"]["pairs"][k]}))
    for q in rp["quad_multi"]:
        X = q["extensions"]
        for i, j in combinations(range(len(X)), 2):
            if C.pair_ok(X[i], X[j]):
                out.append((list(q["quadruple"]) + [X[i], X[j]],
                            {"source": "ratio_quadruple_compatible_pair",
                             "how": "%s: quadruple %d + the compatible pair {%s, %s} of its listed extensions"
                             " (compatibility checked here)" % (q["context"], q["ordinal"],
                                                               q["as_published"]["extensions"][i],
                                                               q["as_published"]["extensions"][j]),
                             "as_published": q["as_published"]["quadruple"] + [q["as_published"]["extensions"][i],
                                                                               q["as_published"]["extensions"][j]]}))
    return out


def _sextuple_records(entries: List[Tuple[List[Fraction], dict]], kind: str) -> Tuple[List[dict], dict]:
    """Group sextuple statements by canonical key; one record per key."""
    by: Dict[str, dict] = {}
    order: List[str] = []
    bad = []
    for elems, src in entries:
        xs = [Fraction(v) for v in elems]
        if len(xs) != 6 or len(set(xs)) != 6 or 0 in xs:
            bad.append({"elements": fmts(xs), "source": src})
            continue
        key = C.key_of(xs)
        src = dict(src)
        src["sign_flipped"] = C.canonical_sign(xs) < 0
        if key not in by:
            can = C.canonical(xs)
            by[key] = {"type": "public_sextuple", "list": kind, "id": C.short_id(key), "key": key,
                       "elements": fmts(can), "signs": _signs(can), "max_naive_height": _height(can),
                       "sources": []}
            order.append(key)
        by[key]["sources"].append(src)
    recs = [by[k] for k in order]
    for r in recs:
        r["labels"] = sorted({_src_label(s) for s in r["sources"]})
    return recs, {"statements": len(entries), "distinct_up_to_sign": len(recs), "degenerate": bad}


def _almost_record(Q: Sequence[Fraction], x: Fraction, y: Fraction) -> dict:
    Qc, xc, yc, key = C.canonical_almost(Q, x, y)
    seven = list(Qc) + [xc, yc]
    return {"type": "public_almost_septuple", "id": C.short_id(key), "key": key,
            "quintuple": fmts(Qc), "x": fmt(xc), "y": fmt(yc), "xy_plus_1": fmt(xc * yc + 1),
            "elements": fmts(seven), "signs": _signs(seven), "max_naive_height": _height(seven),
            "quintuple_key": C.key_of(Qc), "sources": []}


# ----------------------------------------------------------------------------
# the prior-art verifier's scripts (2026-09-26), for comparison
# ----------------------------------------------------------------------------
PRIOR_ART_SCRIPTS = ("ratio_check.py", "zen_check.py", "union_check.py")


def prior_art_comparison(almost_recs: List[dict], rath_recs: List[dict], scripts_dir: Path,
                         sources_dir: Path) -> dict:
    """Run the prior-art verifier's three scripts (copied unchanged to ``scripts_dir``) in a
    temporary directory holding the two sources, keep their stdout, re-run their parsing code
    (zen_check.py's prefix, as union_check.py does, and union_check.py's ratio.html regex) to get
    their sets, and compare them with ours key by key."""
    import contextlib
    import html as _html
    import io
    import shutil
    import tempfile
    scripts_dir, sources_dir = Path(scripts_dir), Path(sources_dir)
    rep: dict = {"scripts": {}, "stdout": {}}
    with tempfile.TemporaryDirectory() as td:
        for f in PRIOR_ART_SCRIPTS:
            shutil.copy(scripts_dir / f, Path(td) / f)
            rep["scripts"][f] = sha256_file(scripts_dir / f)
        for f in (SOURCES["ratio"]["file"], SOURCES["rathbun"]["file"]):
            shutil.copy(sources_dir / f, Path(td) / f)
        for f in PRIOR_ART_SCRIPTS:
            p = subprocess.run([sys.executable, f], cwd=td, capture_output=True, text=True, timeout=3600)
            rep["stdout"][f] = {"exit": p.returncode, "stdout": p.stdout, "stderr": p.stderr[-2000:]}
        ns: dict = {}
        cwd = os.getcwd()
        try:
            os.chdir(td)
            with contextlib.redirect_stdout(io.StringIO()):
                exec((Path(td) / "zen_check.py").read_text().split("print('rows parsed'")[0], ns)
            t = open("ratio.html", encoding="latin-1").read()
        finally:
            os.chdir(cwd)
    sext = ns["sext"]
    q5 = defaultdict(list)
    for _, S in sext:
        for Q in combinations(sorted(S), 5):
            q5[Q].append([x for x in S if x not in Q][0])
    zen = {frozenset(list(Q) + [e1, e2]) for Q, L in q5.items() if len(L) >= 2 for e1, e2 in combinations(L, 2)}
    s = re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", t)))
    i = s.find("In 2016, Gibbs [ 349 ]")
    seg = s[i:s.find("Herrmann, Pethoe", i)]
    pat = re.compile(r"\{([^{}]*)\}\s*can be extended with\s*([-\d/ ]+?)\s*or\s*([-\d/ ]+?)\s*[;.,]")
    rat = {frozenset([Fraction(x.replace(" ", "")) for x in m.group(1).split(",")]
                     + [Fraction(m.group(2).replace(" ", "")), Fraction(m.group(3).replace(" ", ""))])
           for m in pat.finditer(seg)}
    tz, tr = {C.key_of(S) for S in zen}, {C.key_of(S) for S in rat}
    ts = {C.key_of(S) for _, S in sext}
    mine_rath = {r["key"] for r in almost_recs if r["in_rathbun"]}
    mine_stated = {r["key"] for r in almost_recs if r["in_ratio_html_stated"]}
    mine_all = {r["key"] for r in almost_recs}
    by = {r["key"]: r for r in almost_recs}

    def brief(k):
        r = by[k]
        src = [x for x in r["sources"] if x["source"] == "rathbun_implied"]
        return {"id": r["id"], "key": k, "rows": [src[0]["rows_x"], src[0]["rows_y"]] if src else None,
                "cross_sign": bool(src and src[0].get("cross_sign")), "in_ratio_html": r["in_ratio_html"],
                "in_known_py": r.get("in_known_py"), "in_corpus": r.get("in_corpus")}
    rep.update({
        "theirs": {"rathbun_rows": len(sext), "rathbun_sextuples_up_to_sign": len(ts),
                   "rathbun_almost_septuples": len(tz), "ratio_almost_septuples": len(tr),
                   "overlap": len(tz & tr), "union": len(tz | tr),
                   "rule": "quintuples grouped as exact sorted 5-sets (no sign normalisation)"},
        "mine": {"rathbun_sextuples_up_to_sign": len({r["key"] for r in rath_recs}),
                 "rathbun_almost_septuples": len(mine_rath), "ratio_stated": len(mine_stated),
                 "ratio_stated_or_implied": sum(1 for r in almost_recs if r["in_ratio_html"]),
                 "union": len(mine_all),
                 "rule": "quintuples grouped by corpus.key_of (up to global sign)"},
        "same_rathbun_sextuples": ts == {r["key"] for r in rath_recs},
        "same_ratio_stated_sets": tr == mine_stated,
        "theirs_contained_in_mine": (tz | tr) <= mine_all,
        "rathbun_mine_not_theirs": [brief(k) for k in sorted(mine_rath - tz)],
        "union_mine_not_theirs": [brief(k) for k in sorted(mine_all - (tz | tr))],
        "ratio_stated_not_in_their_rathbun": sorted(tr - tz),
    })
    return rep


# ----------------------------------------------------------------------------
# our data (for the comparisons): known.py and the verified corpus stores
# ----------------------------------------------------------------------------
def _known():
    try:
        from . import known as K
    except ImportError:  # pragma: no cover
        import known as K  # type: ignore
    sx = {C.key_of(s.elements): s.source for s in K.known_sextuples()}
    al = {C.key_of(a.seven()): a.source for a in K.known_almost_septuples()}
    return K, sx, al


def _corpus_records(root: Path, type_: str) -> List[dict]:
    return [r for _, r in C.read_jsonl(Path(root) / C.CORPUS_DIR / C.STORE_FILES[type_]) if C.verified_ok(r)]


def _quantiles(vals: Sequence[float]) -> Optional[dict]:
    if not vals:
        return None
    v = sorted(vals)

    def q(p):
        return round(v[min(len(v) - 1, int(p * (len(v) - 1) + 0.5))], 3)
    return {"n": len(v), "min": round(v[0], 3), "p10": q(0.1), "median": round(statistics.median(v), 3),
            "p90": q(0.9), "max": round(v[-1], 3)}


# ----------------------------------------------------------------------------
# build
# ----------------------------------------------------------------------------
def build(out: Path = PUBLIC_DIR, sources: Optional[Path] = None, corpus_root: Path = C.DEFAULT_ROOT,
          verify: bool = True, prior_art_dir: Optional[Path] = None, log=print) -> Tuple[int, dict]:
    """Parse the two sources, derive, canonicalise, verify and write the lists.  Returns (exit, summary).
    ``prior_art_dir`` (default <out>/prior_art_scripts, if it exists): the prior-art verifier's
    scripts, run and compared (prior_art_comparison)."""
    out = Path(out)
    sources = Path(sources) if sources else out / SOURCES_SUBDIR
    prior_art_dir = Path(prior_art_dir) if prior_art_dir else out / "prior_art_scripts"
    t0 = datetime.datetime.now(datetime.timezone.utc)
    raw_ratio = (sources / SOURCES["ratio"]["file"]).read_bytes()
    raw_rath = (sources / SOURCES["rathbun"]["file"]).read_bytes()
    src_check = {"ratio": sha256_bytes(raw_ratio), "rathbun": sha256_bytes(raw_rath)}
    for k, h in src_check.items():
        if h != SOURCES[k]["sha256"]:
            raise PublicDataError("source %s has SHA-256 %s, not the recorded %s: review the new version first"
                                  % (SOURCES[k]["file"], h, SOURCES[k]["sha256"]))
    md5 = hashlib.md5(raw_rath).hexdigest()
    if md5 != SOURCES["rathbun"]["md5_zenodo"]:
        raise PublicDataError("Rathbun file MD5 %s differs from the Zenodo checksum" % md5)

    # ---- parse
    rp = parse_ratio_html(raw_ratio)
    zp = parse_rathbun(raw_rath.decode("utf-8"))
    log("ratio.html: %d almost-septuple statements, %d quadruple(s) with sextuple pairs, %d quadruple(s) with "
        "quintuple extensions, %d other sets" % (len(rp["almost"]), len(rp["quad_pairs"]), len(rp["quad_multi"]),
                                                 len(rp["sets"])))
    log("Rathbun: %d rows, %d author codes" % (len(zp["rows"]), len(zp["authors"])))

    # ---- sextuples
    rath_entries = [(r["elements"], {"source": "rathbun", "row": r["row"], "as_published": r["as_published"],
                                     "authors": r["authors"],
                                     "author_names": [zp["authors"].get(a, "?").split(" - ")[0] for a in r["authors"]]})
                    for r in zp["rows"]]
    rath_recs, rath_stats = _sextuple_records(rath_entries, "rathbun")
    ratio_recs, ratio_stats = _sextuple_records(_ratio_sextuples(rp), "ratio")
    rath_sets = [C.fracs(r["elements"]) for r in rath_recs]
    ratio_sets = [C.fracs(r["elements"]) for r in ratio_recs]
    rath_keys = {r["key"] for r in rath_recs}
    ratio_keys = {r["key"] for r in ratio_recs}
    log("sextuples: Rathbun %d rows -> %d distinct up to sign; ratio.html %d statements -> %d distinct"
        % (len(zp["rows"]), len(rath_recs), ratio_stats["statements"], len(ratio_recs)))

    # ---- almost-septuples
    almost: Dict[str, dict] = {}
    order: List[str] = []
    septuple_candidates = []

    def add_almost(Q, x, y, src):
        rec = _almost_record(Q, x, y)
        k = rec["key"]
        if k not in almost:
            almost[k] = rec
            order.append(k)
        src = dict(src)
        if "as_published" in src:
            # the published orientation, relative to the canonical record
            src["sign_flipped"] = C.canonical_sign(list(Q) + [x, y]) < 0
        almost[k]["sources"].append(src)

    stated_bad = []
    for a in rp["almost"]:
        Q, x, y = a["quintuple"], a["x"], a["y"]
        if len(Q) != 5 or len(set(list(Q) + [x, y])) != 7:
            stated_bad.append(a["ordinal"])
            continue
        add_almost(Q, x, y, {"source": "ratio_stated", "ordinal": a["ordinal"], "context": a["context"],
                             "as_published": a["as_published"]})

    def implied(sets, recs, tag):
        n = 0
        for p in implied_pairs(sets):
            if p["square"]:
                septuple_candidates.append({"seven": list(p["quintuple"]) + [p["x"], p["y"]], "how": tag})
                continue
            n += 1
            sx = [recs[i]["id"] for i in p["sextuples_x"]]
            sy = [recs[i]["id"] for i in p["sextuples_y"]]
            src = {"source": tag, "n_extensions_of_quintuple": p["n_extensions"],
                   "sextuple_ids_x": sx, "sextuple_ids_y": sy}
            if tag == "rathbun_implied":
                src["rows_x"] = sorted(s["row"] for i in p["sextuples_x"] for s in recs[i]["sources"])
                src["rows_y"] = sorted(s["row"] for i in p["sextuples_y"] for s in recs[i]["sources"])
                # do the two rows, as published, contain the same quintuple, or Q and -Q?  (+1: the
                # row contains Q in the orientation of key_of(Q); -1: it contains -Q; x side first)
                qset = sorted(p["quintuple"])
                orient = []
                for i in p["sextuples_x"] + p["sextuples_y"]:
                    pub = [C.to_fraction(v) for v in recs[i]["sources"][0]["as_published"]]
                    orient.append(1 if any(sorted(q) == qset for q in combinations(pub, 5)) else -1)
                src["published_orientation_of_Q"] = orient
                src["cross_sign"] = len(set(orient)) > 1
            if tag == "ratio_implied":
                src["from_x"] = "; ".join(sorted({s.get("how", "") for i in p["sextuples_x"] for s in recs[i]["sources"]}))
                src["from_y"] = "; ".join(sorted({s.get("how", "") for i in p["sextuples_y"] for s in recs[i]["sources"]}))
            add_almost(p["quintuple"], p["x"], p["y"], src)
        return n

    n_ratio_implied = implied(ratio_sets, ratio_recs, "ratio_implied")
    n_rath_implied = implied(rath_sets, rath_recs, "rathbun_implied")
    union_recs = rath_recs + [r for r in ratio_recs if r["key"] not in rath_keys]
    n_union_implied = implied([C.fracs(r["elements"]) for r in union_recs], union_recs, "union_implied")
    almost_recs = [almost[k] for k in order]
    for r in almost_recs:
        kinds = sorted({s["source"] for s in r["sources"]})
        r["source_kinds"] = kinds
        r["in_ratio_html"] = any(k.startswith("ratio") for k in kinds)
        r["in_ratio_html_stated"] = "ratio_stated" in kinds
        r["in_rathbun"] = "rathbun_implied" in kinds
        r["labels"] = sorted({_src_label(s) for s in r["sources"] if s["source"] != "union_implied"}) or \
            [_src_label({"source": "union_implied"})]
    log("almost-septuples: %d stated on ratio.html, %d pairs implied by ratio.html, %d by Rathbun, %d by the "
        "union -> %d distinct up to sign" % (len(rp["almost"]), n_ratio_implied, n_rath_implied, n_union_implied,
                                             len(almost_recs)))

    # ---- multi-extension quadruples
    quad_recs = []
    for q in rp["quad_multi"] + rp["quad_pairs"]:
        X = q["extensions"] if "extensions" in q else sorted({v for p in q["pairs"] for v in p})
        B, Xc, s, key = C.canonical_with_extensions(q["quadruple"], X)
        pairs = []
        for i, j in combinations(range(len(Xc)), 2):
            if C.pair_ok(Xc[i], Xc[j]):
                pairs.append([i, j])
        rec = {"type": "public_quadruple_multi", "id": C.short_id(key), "key": key, "quadruple_key": C.key_of(B),
               "quadruple": fmts(B), "extensions": fmts(Xc), "n_extensions": len(Xc),
               "compatible_pairs": pairs, "max_naive_height": _height(list(B) + list(Xc)),
               "sources": [{"source": "ratio_quadruple", "context": q["context"],
                            "statement": ("quintuple extensions" if "extensions" in q else "sextuple extensions"),
                            "as_published": q["as_published"], "sign_flipped": s < 0}]}
        if "pairs" in q:
            rec["stated_sextuple_pairs"] = [[fmt(s * v) for v in p] for p in q["pairs"]]
        rec["labels"] = [_src_label({"source": "ratio_quadruple", "how": q["context"]})]
        quad_recs.append(rec)

    # ---- a septuple would stop everything
    if septuple_candidates:
        log("SEPTUPLE CANDIDATE among the public sextuples: %s" % septuple_candidates)
        corp = C.Corpus(corpus_root, run_id=C.new_run_id("public_known"))
        saved = [corp.save_septuple_candidate(c["seven"], {"source": "public_known", "how": c["how"]},
                                              how="public sextuples sharing a quintuple, x*y+1 square")
                 for c in septuple_candidates]
        return 2, {"SEPTUPLE_CANDIDATES": saved}

    # ---- verification
    vres = {}
    if verify:
        vdir = out / VERIF_SUBDIR
        log("verifying %d almost-septuples, %d + %d sextuples, %d quadruples with both verifiers ..."
            % (len(almost_recs), len(rath_recs), len(ratio_recs), len(quad_recs)))
        vres["almost_septuples_public"] = verify_group(
            "almost_septuples_public",
            [(C.fracs(r["elements"]), {"kind": "reject_pairs", "m": 7, "pairs": [[6, 7]]}) for r in almost_recs],
            "7", vdir, full=True)
        vres["sextuples_rathbun"] = verify_group(
            "sextuples_rathbun", [(C.fracs(r["elements"]), {"kind": "accept", "m": 6}) for r in rath_recs], "6", vdir)
        vres["sextuples_ratio"] = verify_group(
            "sextuples_ratio", [(C.fracs(r["elements"]), {"kind": "accept", "m": 6}) for r in ratio_recs], "6", vdir)
        qitems, qowner = [], []
        for qi, r in enumerate(quad_recs):
            B, X = C.fracs(r["quadruple"]), C.fracs(r["extensions"])
            qitems.append((B, {"kind": "accept", "m": 4}))
            qowner.append(qi)
            for x in X:
                qitems.append((B + [x], {"kind": "accept", "m": 5}))
                qowner.append(qi)
            for i, j in combinations(range(len(X)), 2):
                ok = C.pair_ok(X[i], X[j])
                qitems.append(([X[i], X[j]], {"kind": "accept", "m": 2} if ok else
                               {"kind": "reject_pairs", "m": 2, "pairs": [[1, 2]]}))
                qowner.append(qi)
            for p in r.get("stated_sextuple_pairs", []):
                qitems.append((B + C.fracs(p), {"kind": "accept", "m": 6}))
                qowner.append(qi)
        vres["quadruples_multi_public"] = verify_group("quadruples_multi_public", qitems, "any", vdir)
        for name, recs in (("almost_septuples_public", almost_recs), ("sextuples_rathbun", rath_recs),
                           ("sextuples_ratio", ratio_recs)):
            for r, v in zip(recs, vres[name]["results"]):
                r["verification"] = dict(v, expectation=("Q+[x,y]: REJECT, NOT_SQUARE at exactly (6,7), both "
                                                         "verifiers, default and --strict"
                                                         if name.startswith("almost") else
                                                         "6-set: ACCEPT from both verifiers, default and --strict"))
        for qi, r in enumerate(quad_recs):
            vs = [v for o, v in zip(qowner, vres["quadruples_multi_public"]["results"]) if o == qi]
            r["verification"] = {"ok": all(v["ok"] for v in vs), "certificates": len(vs),
                                 "zero_square": any(v["zero_square"] for v in vs),
                                 "expectation": "Q4, Q4+[x] ACCEPT; every pair [x,y] of X ACCEPT iff x*y+1 is a "
                                                "square, else REJECT at (1,2); stated sextuples ACCEPT; both "
                                                "verifiers, default and --strict"}
        bad = {k: sum(1 for v in g["results"] if not v["ok"]) for k, g in vres.items()}
        log("verification: %s certificates not as expected: %s"
            % (sum(g["certificates"] for g in vres.values()), bad))

    # ---- our data
    K, known_sx, known_al = _known()
    corp_sx = {r["key"]: r for r in _corpus_records(corpus_root, "sextuple")}
    corp_al = {r["key"]: r for r in _corpus_records(corpus_root, "almost_septuple")}
    corp_qg = {C.key_of(C.fracs(r["quadruple"])): r for r in _corpus_records(corpus_root, "quadruple_graph")}
    for r in almost_recs:
        r["in_known_py"] = r["key"] in known_al
        r["known_as"] = known_al.get(r["key"])
        r["in_corpus"] = r["key"] in corp_al
    for recs in (rath_recs, ratio_recs):
        for r in recs:
            r["in_known_py"] = r["key"] in known_sx
            r["known_as"] = known_sx.get(r["key"])
            r["in_corpus"] = r["key"] in corp_sx
            r["in_rathbun"] = r["key"] in rath_keys
            r["in_ratio_html"] = r["key"] in ratio_keys
    for r in quad_recs:
        r["in_known_py"] = r["quadruple_key"] in {C.key_of(o.elements) for o in K.MULTI_EXTENSIONS}
        r["in_corpus_quadruple_graphs"] = r["quadruple_key"] in corp_qg

    # ---- order-4 sub-triples
    o4_almost = order4_scan([C.fracs(r["elements"]) for r in almost_recs])
    o4_sext = order4_scan([C.fracs(r["elements"]) for r in rath_recs + ratio_recs])
    o4_sext["rathbun_only_distinct_subtriples_up_to_sign"] = len({C.key_of(T) for r in rath_recs
                                                                  for T in combinations(C.fracs(r["elements"]), 3)})
    o4_sext["rathbun_only_distinct_subtriples_as_sorted_sets"] = len({tuple(sorted(T)) for r in rath_recs for s in
                                                                      r["sources"] for T in combinations(
                                                                          [C.to_fraction(v) for v in s["as_published"]], 3)})
    for r in almost_recs:
        r["order4_subtriples"] = [C.key_of(T) for T in combinations(C.fracs(r["elements"]), 3)
                                  if C.is_diophantine(T) and order4_labellings(T)]

    # ---- cross-union with our data: any almost-septuple (or septuple) not seen before?
    ours = {**{k: C.parse_key(k) for k in corp_sx}, **{k: C.parse_key(k) for k in known_sx}}
    pub = {r["key"]: C.fracs(r["elements"]) for r in rath_recs + ratio_recs}
    allkeys = sorted(set(ours) | set(pub))
    allsets = [ours.get(k) or pub[k] for k in allkeys]
    cross = []
    for p in implied_pairs(allsets):
        seven = list(p["quintuple"]) + [p["x"], p["y"]]
        k = C.key_of(seven)
        if p["square"]:
            septuple_candidates.append({"seven": seven, "how": "cross_union"})
            continue
        if k not in almost and k not in known_al and k not in corp_al:
            cross.append({"key": k, "quintuple": fmts(p["quintuple"]), "x": fmt(p["x"]), "y": fmt(p["y"]),
                          "from": [allkeys[i] for i in p["sextuples_x"] + p["sextuples_y"]]})
    if septuple_candidates:
        corp = C.Corpus(corpus_root, run_id=C.new_run_id("public_known"))
        saved = [corp.save_septuple_candidate(c["seven"], {"source": "public_known", "how": c["how"]},
                                              how="sextuples sharing a quintuple, x*y+1 square")
                 for c in septuple_candidates]
        return 2, {"SEPTUPLE_CANDIDATES": saved}

    # ---- heights: Rathbun vs our corpus
    h_r = {r["key"]: r["max_naive_height"] for r in rath_recs}
    h_c = {k: round(C.max_naive_height(C.parse_key(k)), 6) for k in corp_sx}
    rmax = max(h_r.values())
    only_c = [h for k, h in h_c.items() if k not in h_r]
    heights = {
        "measure": "max over the elements of log max(|numerator|, denominator) (natural log; corpus.naive_height)",
        "rathbun_all": _quantiles(list(h_r.values())),
        "corpus_all": _quantiles(list(h_c.values())),
        "corpus_not_in_rathbun": _quantiles(only_c),
        "corpus_in_rathbun": _quantiles([h for k, h in h_c.items() if k in h_r]),
        "rathbun_not_in_corpus": _quantiles([h for k, h in h_r.items() if k not in h_c]),
        "corpus_not_in_rathbun_at_or_below_rathbun_max": sum(1 for h in only_c if h <= rmax),
        "corpus_not_in_rathbun_above_rathbun_max": sum(1 for h in only_c if h > rmax),
        "rathbun_max": rmax,
    }
    qr = heights["rathbun_all"]
    bands = [("<= Rathbun p10", qr["p10"]), ("<= Rathbun median", qr["median"]), ("<= Rathbun p90", qr["p90"]),
             ("<= Rathbun max", rmax)]
    cnt, lo = {}, None
    for name, hi in bands:
        cnt[name] = sum(1 for h in only_c if (lo is None or h > lo) and h <= hi)
        lo = hi
    cnt["> Rathbun max"] = sum(1 for h in only_c if h > rmax)
    heights["corpus_not_in_rathbun_by_band"] = cnt
    heights["corpus_not_in_rathbun_by_band_note"] = "bands are disjoint: (previous bound, bound]"
    heights["corpus_not_in_rathbun_at_or_below_rathbun_max_by_source"] = _count_by(
        (corp_sx[k].get("provenance", {}).get("source"),
         os.path.basename(corp_sx[k].get("provenance", {}).get("seed_file") or ""))
        for k, h in h_c.items() if k not in h_r and h <= rmax)
    low_missing = sorted(((h, k) for k, h in h_c.items() if k not in h_r and h <= rmax))[:25]
    heights["corpus_not_in_rathbun_lowest"] = [{"key": k, "max_naive_height": h,
                                                "source": corp_sx[k].get("provenance", {}).get("source"),
                                                "seed_file": corp_sx[k].get("provenance", {}).get("seed_file")}
                                               for h, k in low_missing]

    # ---- the known.py almost-septuples and corpus almost-septuples
    comparisons = {
        "known_py_almost_septuples": len(known_al),
        "known_py_almost_in_public": sorted(v for k, v in known_al.items() if k in almost),
        "known_py_almost_not_in_public": sorted(v for k, v in known_al.items() if k not in almost),
        "public_almost_in_known_py": sum(1 for r in almost_recs if r["in_known_py"]),
        "corpus_almost_septuples": len(corp_al),
        "corpus_almost_in_public": sum(1 for k in corp_al if k in almost),
        "public_almost_in_corpus": sum(1 for r in almost_recs if r["in_corpus"]),
        "known_py_sextuples": len(known_sx),
        "known_py_sextuples_in_rathbun": sorted(v for k, v in known_sx.items() if k in rath_keys),
        "known_py_sextuples_in_ratio_html": sorted(v for k, v in known_sx.items() if k in ratio_keys),
        "corpus_sextuples": len(corp_sx),
        "corpus_sextuples_in_rathbun": sum(1 for k in corp_sx if k in rath_keys),
        "corpus_sextuples_not_in_rathbun": sum(1 for k in corp_sx if k not in rath_keys),
        "rathbun_sextuples_in_corpus": sum(1 for k in rath_keys if k in corp_sx),
        "rathbun_sextuples_not_in_corpus": sum(1 for k in rath_keys if k not in corp_sx),
        "corpus_sextuples_in_ratio_html": sum(1 for k in corp_sx if k in ratio_keys),
        "corpus_sextuples_in_any_public_list": sum(1 for k in corp_sx if k in rath_keys or k in ratio_keys),
        "corpus_sextuples_flagged_novel_but_public": sum(1 for k, r in corp_sx.items()
                                                         if r.get("novel") and (k in rath_keys or k in ratio_keys)),
        "corpus_sextuples_public_only_via_ratio_html": [
            {"key": k, "novel_flag_in_corpus": corp_sx[k].get("novel"),
             "corpus_source": corp_sx[k].get("provenance", {}).get("source"),
             "ratio_labels": next(r["labels"] for r in ratio_recs if r["key"] == k)}
            for k in sorted(corp_sx) if k in ratio_keys and k not in rath_keys],
        "corpus_sextuples_in_rathbun_by_source": _count_by(
            (corp_sx[k].get("provenance", {}).get("source"), os.path.basename(
                corp_sx[k].get("provenance", {}).get("seed_file") or "")) for k in corp_sx if k in rath_keys),
        "corpus_quadruple_graphs_public": sorted(r["quadruple_key"] for r in quad_recs if r["in_corpus_quadruple_graphs"]),
        "cross_union_new_almost_septuples": cross,
        "cross_union_note": "quintuples with two extensions over (corpus sextuples U known.py sextuples U public "
                            "sextuples) that are neither public, nor in known.py, nor in the corpus almost store",
    }
    comparisons["heights"] = heights

    # ---- write
    for name, recs in (("almost_septuple", almost_recs), ("sextuple_rathbun", rath_recs),
                       ("sextuple_ratio", ratio_recs), ("quadruple_multi", quad_recs)):
        C.atomic_write(out / DATA_FILES[name],
                       b"".join(json.dumps(r, separators=(",", ":")).encode() + b"\n" for r in recs))
    manifest = {"format_version": FMT_VERSION, "created_utc": utc_now(),
                "files": {f: sha256_file(out / f) for f in DATA_FILES.values()},
                "sources_sha256": src_check}
    C.atomic_write(out / MANIFEST_FILE, (json.dumps(manifest, indent=1) + "\n").encode())

    per_source = {
        "ratio_html": {
            "almost_septuple_statements": len(rp["almost"]),
            "almost_septuple_statements_by_context": _count_by(a["context"] for a in rp["almost"]),
            "almost_septuples_stated_distinct": len({r["key"] for r in almost_recs if r["in_ratio_html_stated"]}),
            "almost_septuples_implied_by_its_sextuples": n_ratio_implied,
            "almost_septuples_total_distinct": sum(1 for r in almost_recs if r["in_ratio_html"]),
            "quadruples_with_sextuple_pairs": len(rp["quad_pairs"]),
            "quadruples_with_quintuple_extensions": len(rp["quad_multi"]),
            "sets_listed": _count_by(s["size"] for s in rp["sets"]),
            "sextuple_statements": ratio_stats["statements"],
            "sextuples_distinct": len(ratio_recs),
            "contexts_found": len(rp["contexts_found"]), "contexts_expected": len(RATIO_CONTEXTS),
            "nonnumeric_sets_in_section": rp["nonnumeric_sets"],
        },
        "rathbun": {
            "rows": len(zp["rows"]), "sextuples_distinct_as_sets": len({frozenset(r["elements"]) for r in zp["rows"]}),
            "sextuples_distinct_up_to_sign": len(rath_recs),
            "quintuples_with_2_or_more_extensions": sum(1 for e in quintuple_extensions(rath_sets).values()
                                                        if len(e) >= 2),
            "max_extensions_of_one_quintuple": max(len(e) for e in quintuple_extensions(rath_sets).values()),
            "almost_septuples_implied": n_rath_implied,
            "same_sign_almost_septuples": sum(1 for r in almost_recs if r["in_rathbun"] and r["signs"]["same_sign"]),
            "author_codes": zp["authors"],
            "rows_per_author_code": _count_by(a for r in zp["rows"] for a in r["authors"]),
            "header": zp["header"],
            "z6x2_annotations": sum(r["z6x2"] for r in zp["rows"]),
            "z4x2_annotations": sum(r["z4x2"] for r in zp["rows"]),
        },
        "union": {
            "almost_septuples_distinct_up_to_sign": len(almost_recs),
            "ratio_html_and_rathbun": sum(1 for r in almost_recs if r["in_ratio_html"] and r["in_rathbun"]),
            "ratio_html_only": sum(1 for r in almost_recs if r["in_ratio_html"] and not r["in_rathbun"]),
            "rathbun_only": sum(1 for r in almost_recs if r["in_rathbun"] and not r["in_ratio_html"]),
            "only_by_union": sum(1 for r in almost_recs if r["source_kinds"] == ["union_implied"]),
            "stated_ratio_in_rathbun": sum(1 for r in almost_recs if r["in_ratio_html_stated"] and r["in_rathbun"]),
            "same_sign": sum(1 for r in almost_recs if r["signs"]["same_sign"]),
            "sextuples_distinct_up_to_sign": len(rath_keys | ratio_keys),
            "sextuples_ratio_html_in_rathbun": len(ratio_keys & rath_keys),
            "sextuples_ratio_html_not_in_rathbun": len(ratio_keys - rath_keys),
        },
    }
    prior = None
    if all((prior_art_dir / f).exists() for f in PRIOR_ART_SCRIPTS):
        log("running the prior-art verifier's scripts from %s for comparison ..." % prior_art_dir)
        prior = prior_art_comparison(almost_recs, rath_recs, prior_art_dir, sources)
        C.atomic_write(prior_art_dir / "comparison.json", (json.dumps(prior, indent=1) + "\n").encode())
        log("prior-art scripts: theirs %s; mine %s" % (prior["theirs"], prior["mine"]))
    per_source["union"]["not_in_prior_art_union_of_34"] = (
        [{"id": b["id"], "key": b["key"], "rows": b["rows"], "cross_sign": b["cross_sign"]}
         for b in prior["union_mine_not_theirs"]] if prior else "prior-art scripts not available")
    summary = {
        "created_utc": utc_now(), "started_utc": t0.isoformat(timespec="seconds"),
        "format_version": FMT_VERSION, "sources": SOURCES, "sources_sha256_checked": src_check,
        "convention": "keys are corpus.key_of: a set and its negation are one object; almost-septuples keyed "
                      "by the 7-set (corpus.canonical_almost), sextuples by the 6-set; implied almost-septuples "
                      "group 5-subsets by key_of, i.e. up to global sign",
        "per_source": per_source,
        "prior_art_verifier_comparison": ({k: v for k, v in prior.items() if k != "stdout"}
                                          if prior else "not run (scripts not found)"),
        "verification": {k: {"certificates": g["certificates"], "all_ok": g["all_ok"],
                             "not_as_expected": sum(1 for v in g["results"] if not v["ok"]),
                             "zero_square": sum(1 for v in g["results"] if v["zero_square"]), "files": g["files"]}
                         for k, g in vres.items()} if verify else "NOT RUN",
        "verifiers": {"A": str(C.PY_VERIFIER.relative_to(REPO)), "A_sha256": sha256_file(C.PY_VERIFIER),
                      "B_source": str(C.C_VERIFIER_SRC.relative_to(REPO)), "B_source_sha256": sha256_file(C.C_VERIFIER_SRC),
                      "B_binary_sha256": sha256_file(C.c_verifier_binary()) if verify else None},
        "comparisons": comparisons,
        "order4": {"criterion": "(1+BC)^2 = BC(A-B)(A-C) for some labelling (Dujella-Mikic 2020, Lemma 1(iii)); "
                                "group law: 2R is 2-torsion for R = (1/abc, rst/abc)",
                   "almost_septuples": o4_almost, "sextuples": o4_sext},
        "degenerate_statements": {"ratio_almost": stated_bad, "rathbun": rath_stats["degenerate"],
                                  "ratio": ratio_stats["degenerate"]},
        "manifest": manifest,
    }
    C.atomic_write(out / SUMMARY_FILE, (json.dumps(summary, indent=1, default=str) + "\n").encode())
    ok = (not verify or all(g["all_ok"] for g in vres.values()))
    log("wrote %s (%d almost-septuples, %d Rathbun sextuples, %d ratio.html sextuples, %d quadruples)"
        % (out, len(almost_recs), len(rath_recs), len(ratio_recs), len(quad_recs)))
    return (0 if ok else 1), summary


def _count_by(items: Iterable) -> Dict[str, int]:
    d: Dict[str, int] = defaultdict(int)
    for x in items:
        d[str(x)] += 1
    return dict(sorted(d.items()))


# ----------------------------------------------------------------------------
# loading and membership (the novelty hook)
# ----------------------------------------------------------------------------
def read_records(name: str, root: Path = PUBLIC_DIR) -> List[dict]:
    return [r for _, r in C.read_jsonl(Path(root) / DATA_FILES[name])]


class PublicIndex:
    """Canonical keys of the public lists, with a short attribution label per key.

    has(type, key) / source_of(type, key) for type in "sextuple", "almost_septuple",
    "quadruple_graph" (key = the quadruple's key_of, as corpus.KnownIndex.multi_extensions) and
    "quintuple" (5-subsets of public sextuples, including the Q of every public almost-septuple;
    built on first use).  The data files must match MANIFEST.json (PublicDataError otherwise)."""

    TYPES = ("sextuple", "almost_septuple", "quadruple_graph", "quintuple")

    def __init__(self, root: Path = PUBLIC_DIR, check_manifest: bool = True):
        self.root = Path(root)
        man_path = self.root / MANIFEST_FILE
        try:
            self.manifest = json.loads(man_path.read_text())
        except FileNotFoundError:
            raise PublicDataError("%s is missing: run python3 -m src.p02.public_known build" % man_path) from None
        if check_manifest:
            for f, h in self.manifest["files"].items():
                p = self.root / f
                if not p.exists():
                    raise PublicDataError("public list %s is missing" % p)
                if sha256_file(p) != h:
                    raise PublicDataError("public list %s differs from %s" % (p, MANIFEST_FILE))
        self.sextuples: Dict[str, List[str]] = {}
        self.almost: Dict[str, List[str]] = {}
        self.quadruples: Dict[str, Tuple[List[str], Tuple[Fraction, ...]]] = {}
        self._quintuples: Optional[Dict[str, str]] = None
        self.counts: Dict[str, int] = {}
        for name in ("sextuple_rathbun", "sextuple_ratio"):
            recs = read_records(name, self.root)
            self.counts[name] = len(recs)
            for r in recs:
                self.sextuples.setdefault(r["key"], []).extend(r.get("labels", []))
        recs = read_records("almost_septuple", self.root)
        self.counts["almost_septuple"] = len(recs)
        for r in recs:
            self.almost.setdefault(r["key"], []).extend(r.get("labels", []))
        recs = read_records("quadruple_multi", self.root)
        self.counts["quadruple_multi"] = len(recs)
        for r in recs:
            old = self.quadruples.get(r["quadruple_key"])
            X = tuple(C.fracs(r["extensions"]))
            if old:
                X = tuple(sorted(set(old[1]) | set(X)))
            self.quadruples[r["quadruple_key"]] = ((old[0] if old else []) + r.get("labels", []), X)

    def quintuples(self) -> Dict[str, str]:
        if self._quintuples is None:
            q: Dict[str, str] = {}
            for k, labs in self.sextuples.items():
                xs = C.parse_key(k)
                for i in range(6):
                    q.setdefault(C.key_of(xs[:i] + xs[i + 1:]), "5-subset of the public sextuple %s (%s)"
                                 % (C.short_id(k), labs[0] if labs else "?"))
            self._quintuples = q
        return self._quintuples

    def _table(self, type_: str) -> dict:
        if type_ == "sextuple":
            return self.sextuples
        if type_ == "almost_septuple":
            return self.almost
        if type_ == "quadruple_graph":
            return self.quadruples
        if type_ == "quintuple":
            return self.quintuples()
        raise ValueError("unknown public type %r (one of %s)" % (type_, ", ".join(self.TYPES)))

    def has(self, type_: str, key: str) -> bool:
        return key in self._table(type_)

    def source_of(self, type_: str, key: str) -> Optional[str]:
        v = self._table(type_).get(key)
        if v is None:
            return None
        if type_ == "quadruple_graph":
            v = v[0]
        return "public: " + ("; ".join(v) if isinstance(v, list) else v)

    def quadruple_extensions(self, qkey: str) -> Optional[Tuple[Fraction, ...]]:
        v = self.quadruples.get(qkey)
        return None if v is None else v[1]

    def contains_elements(self, type_: str, elements: Sequence) -> bool:
        return self.has(type_, C.key_of(elements))


_INDEX: Optional[PublicIndex] = None


def public_index() -> PublicIndex:
    """The PublicIndex of results/P02/public (loaded once per process)."""
    global _INDEX
    if _INDEX is None:
        _INDEX = PublicIndex()
    return _INDEX


def is_public(type_: str, elements_or_key) -> bool:
    key = elements_or_key if isinstance(elements_or_key, str) else C.key_of(elements_or_key)
    return public_index().has(type_, key)


def is_public_almost(quintuple: Sequence, x, y) -> bool:
    return public_index().has("almost_septuple", C.canonical_almost(quintuple, x, y)[3])


# ----------------------------------------------------------------------------
# re-verification of the stored lists (check)
# ----------------------------------------------------------------------------
def check(root: Path = PUBLIC_DIR, log=print) -> Tuple[int, dict]:
    """Re-verify every stored object from the stored lists alone (both verifiers, default and
    --strict), and re-check the stored canonical keys; no output files."""
    idx = PublicIndex(root)
    rep = {"manifest_ok": True}
    bad = 0
    al = read_records("almost_septuple", root)
    for r in al:
        Q, x, y, key = C.canonical_almost(C.fracs(r["quintuple"]), C.to_fraction(r["x"]), C.to_fraction(r["y"]))
        bad += key != r["key"] or fmts(list(Q) + [x, y]) != r["elements"]
    g = verify_group("almost", [(C.fracs(r["elements"]), {"kind": "reject_pairs", "m": 7, "pairs": [[6, 7]]})
                                for r in al], "7", None)
    rep["almost_septuple"] = {"n": len(al), "not_as_expected": sum(1 for v in g["results"] if not v["ok"])}
    for name in ("sextuple_rathbun", "sextuple_ratio"):
        recs = read_records(name, root)
        bad += sum(1 for r in recs if C.key_of(C.fracs(r["elements"])) != r["key"])
        g = verify_group(name, [(C.fracs(r["elements"]), {"kind": "accept", "m": 6}) for r in recs], "6", None)
        rep[name] = {"n": len(recs), "not_as_expected": sum(1 for v in g["results"] if not v["ok"])}
    rep["key_mismatches"] = bad
    rep["counts"] = idx.counts
    fails = bad + sum(v["not_as_expected"] for k, v in rep.items() if isinstance(v, dict) and "not_as_expected" in v)
    log(json.dumps(rep, indent=1))
    return (0 if fails == 0 else 1), rep


# ----------------------------------------------------------------------------
# hub list (step 5)
# ----------------------------------------------------------------------------
def hubs_already_run(runs_dir: Path) -> Dict[str, dict]:
    """{hub key: {"runs": [...], "certified": bool}} for every per-hub record under runs_dir/*/hubs/."""
    out: Dict[str, dict] = {}
    for f in sorted(Path(runs_dir).glob("*/hubs/*.json")):
        try:
            rec = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        k = rec.get("hub_key") or (C.key_of(C.fracs(rec["hub"])) if rec.get("hub") else None)
        if not k:
            continue
        d = out.setdefault(k, {"runs": [], "certified": False, "best_radius": None})
        d["runs"].append(f.parent.parent.name)
        if rec.get("certified"):
            d["certified"] = True
            rad = rec.get("coverage_radius")
            if isinstance(rad, (int, float)) and (d["best_radius"] is None or rad > d["best_radius"]):
                d["best_radius"] = rad
    return out


def attempted_without_record(runs_dir: Path) -> Dict[str, List[str]]:
    """{hub_id: [runs]} for hubs a driver tried (status timeout/error) without a per-hub record."""
    out: Dict[str, List[str]] = {}
    for sp in sorted(Path(runs_dir).glob("*/state.json")):
        try:
            st = json.loads(sp.read_text())
        except (OSError, ValueError):
            continue
        for hid, v in st.get("status", {}).items():
            if v.get("status") in ("timeout", "error") and not (sp.parent / "hubs" / ("%s.json" % hid)).exists():
                out.setdefault(hid, []).append(sp.parent.name)
    return out


def write_hub_list(out_path: Path = PUBLIC_DIR / HUB_LIST_FILE, root: Path = PUBLIC_DIR,
                   runs_dir: Path = REPO / "results" / "P02" / "hub" / "runs", log=print) -> dict:
    """The sub-triples of every public almost-septuple, as a hub list for src/p02/hub.py.

    Per almost-septuple (Q; x, y) the 30 sub-triples that do not contain both x and y (the other 5
    are not Diophantine: x*y+1 is not a square).  role "Q": T inside Q; all four other elements
    extend T, so the hub sees the almost-septuple itself (a K4 minus the edge {x, y}).  role
    "Q+x" / "Q+y": T meets {x, y} in one element; three of the other four extend T (the other of x,
    y does not), so the hub sees the sextuple Q+x or Q+y (a K3).  Deduplicated up to sign
    (hub.hub_key), with every parent (object id and role).  Hubs with a per-hub record under
    runs_dir/*/hubs/ (any run, certified or not) are excluded and counted.  Order: inside some Q
    first, then more parents, then lower max naive height.  No rank data (the driver does not need
    it; hub.py select can add it)."""
    al = read_records("almost_septuple", root)
    cands: Dict[str, dict] = {}
    for r in al:
        Q = C.fracs(r["quintuple"])
        x, y = C.to_fraction(r["x"]), C.to_fraction(r["y"])
        seven = Q + [x, y]
        for T in combinations(seven, 3):
            if x in T and y in T:
                continue
            role = "Q" if (x not in T and y not in T) else ("Q+x" if x in T else "Q+y")
            k = C.key_of(T)
            c = cands.get(k)
            if c is None:
                can = C.canonical(T)
                c = cands[k] = {"hub": fmts(can), "key": k, "hub_id": C.short_id(k), "tier": 0,
                                "inside_Q": False, "parents": [], "sources": [],
                                "max_naive_height": _height(can),
                                "zero_square": any(u * v == -1 for u, v in combinations(can, 2))}
            c["inside_Q"] = c["inside_Q"] or role == "Q"
            c["parents"].append({"id": r["id"], "role": role})
            tag = "public_almost:%s:%s" % (r["id"], role)
            if tag not in c["sources"]:
                c["sources"].append(tag)
    done = hubs_already_run(runs_dir)
    tried = attempted_without_record(runs_dir)
    excluded = {k: done[k] for k in cands if k in done}
    rows = [c for k, c in cands.items() if k not in done]
    for c in rows:
        c["n_parents"] = len(c["parents"])
        if c["hub_id"] in tried:
            c["earlier_attempts_without_record"] = tried[c["hub_id"]]
    rows.sort(key=lambda c: (not c["inside_Q"], -c["n_parents"], c["max_naive_height"], c["key"]))
    def rel(p: Path) -> str:
        try:
            return str(Path(p).resolve().relative_to(REPO))
        except ValueError:
            return str(p)
    meta = {"type": "hub_list_meta", "created_utc": utc_now(), "sources": ["public_almost"],
            "public_lists": rel(Path(root) / DATA_FILES["almost_septuple"]),
            "public_manifest_sha256": sha256_file(Path(root) / MANIFEST_FILE),
            "parents": {r["id"]: {"key": r["key"], "labels": r.get("labels", []),
                                  "in_known_py": r.get("in_known_py"), "in_corpus": r.get("in_corpus")}
                        for r in al},
            "almost_septuples": len(al), "candidates": len(cands),
            "candidates_inside_Q": sum(1 for c in cands.values() if c["inside_Q"]),
            "excluded_already_run": len(excluded),
            "excluded_certified": sum(1 for v in excluded.values() if v["certified"]),
            "excluded_uncertified_only": sum(1 for v in excluded.values() if not v["certified"]),
            "excluded_inside_Q": sum(1 for k in excluded if cands[k]["inside_Q"]),
            "excluded_by_run": _count_by(run for v in excluded.values() for run in sorted(set(v["runs"]))),
            "runs_dir": rel(Path(runs_dir)),
            "runs_scanned": sorted({p.parent.parent.name for p in Path(runs_dir).glob("*/hubs/*.json")}),
            "hubs_in_runs": len(done), "written": len(rows),
            "written_inside_Q": sum(1 for c in rows if c["inside_Q"]),
            "tier": "0 for all (sub-triples of almost-septuples, as hub.TIER_ORDER['almost'])",
            "rule": write_hub_list.__doc__.split("\n\n")[1].strip()}
    lines = [json.dumps(meta, separators=(",", ":"))] + [json.dumps(c, separators=(",", ":")) for c in rows]
    C.atomic_write(Path(out_path), ("\n".join(lines) + "\n").encode())
    log("hub list: %d candidates (%d inside Q), %d excluded as already run (%d certified), %d written to %s"
        % (len(cands), meta["candidates_inside_Q"], len(excluded), meta["excluded_certified"], len(rows), out_path))
    return meta


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------
def _record_hub_list(out: Path, meta: dict) -> None:
    """Copy the hub-list counts into summary.json (key "hub_list")."""
    p = Path(out) / SUMMARY_FILE
    if not p.exists():
        return
    s = json.loads(p.read_text())
    s["hub_list"] = {k: v for k, v in meta.items() if k not in ("parents", "rule", "type")}
    s["hub_list"]["file"] = HUB_LIST_FILE
    C.atomic_write(p, (json.dumps(s, indent=1, default=str) + "\n").encode())


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="P02 public (third-party) lists: build, check, hub list")
    ap.add_argument("command", choices=("build", "hubs", "check", "summary"))
    ap.add_argument("--out", default=str(PUBLIC_DIR))
    ap.add_argument("--sources", default=None, help="directory with ratio.html and zen_sext.txt "
                                                    "(default: <out>/sources)")
    ap.add_argument("--corpus-root", default=str(C.DEFAULT_ROOT))
    ap.add_argument("--runs", default=str(REPO / "results" / "P02" / "hub" / "runs"))
    ap.add_argument("--no-verify", action="store_true", help="skip the verifiers (testing only)")
    args = ap.parse_args(argv)
    out = Path(args.out)
    if args.command == "build":
        rc, summ = build(out, args.sources, Path(args.corpus_root), verify=not args.no_verify)
        if rc == 2:
            print("SEPTUPLE CANDIDATE: %s" % json.dumps(summ, default=str)[:4000])
            return 2
        _record_hub_list(out, write_hub_list(out / HUB_LIST_FILE, out, Path(args.runs)))
        return rc
    if args.command == "hubs":
        _record_hub_list(out, write_hub_list(out / HUB_LIST_FILE, out, Path(args.runs)))
        return 0
    if args.command == "check":
        return check(out)[0]
    idx = PublicIndex(out)
    print(json.dumps({"counts": idx.counts, "sextuple_keys": len(idx.sextuples), "almost_keys": len(idx.almost),
                      "quadruple_keys": len(idx.quadruples), "manifest": idx.manifest}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
