#!/usr/bin/env python3
"""Seed file of the yield gate's targeted miner search `typeab` (read-only on the repository; writes
results/P02/yield_gate/seeds_typeab.jsonl, seeds_typeab_manifest.json and the marker seeds_typeab.READY).

Why a targeted search: research/P02_STRUCTURE.md shows that all five known almost-septuples are of
type A (seed 2, DKP a, DKP b) or type B (seed 1, seed 3), and that each contains a twin-d quintuple
T' + {d+(T'), d-(T')} (section 0, (1)). The `main` search is dominated by DKMS/order3 seeds, whose
3-cycle returns an element already present (frozen statement section 4; GENERATORS_README section 7),
and it processes everything at level 0 (radius 150 / 120) first. This file seeds a separate search with
the type-A/B configurations only, to be run at larger radii:

  1. the 5 known almost-septuples (known.py), as `almost_septuple` seeds (their 2 sextuples each);
  2. the P4 sextuples: the six-element core shared by seeds 1 and 2 (research/P02_FAMILIES.md section 0,
     item 1; census section 3.4). The census output is read from the families step's scratch files
     (path and SHA-256 recorded; every set is re-checked exactly here and by the miner);
  3. the other sextuples of the regular "pattern" family of P02_STRUCTURE.md section 3.1 in known.py:
     Gibbs 1999 (matching pattern, DKP 2019 type) and Gibbs-6 + {e1, e2};
  4. the two quadruples with several quintuple extensions (Gibbs-6, DKP-5), as `quadruple` seeds;
  5. the sextuple the miner itself found in the smoke run (4 regular quadruples + 1 regular quintuple);
  6. twin-d quintuples T' + {d+, d-}: every Diophantine triple T' with elements of naive height
     <= TWIN_H (generators.triples_by_height) whose two regular extensions d+, d- are nonzero, distinct,
     outside T' and compatible (d+ d- + 1 a square), as `quintuple` seeds.
"""
import hashlib
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

GATE = Path(__file__).resolve().parent
REPO = GATE.parents[2]
sys.path.insert(0, str(REPO))
from src.p02 import known, regular, generators as G   # noqa: E402

TWIN_H = 60
SCR = Path("/tmp/claude-0/-home-user-Agentic-maths/6d094af6-1599-512e-8419-5ec7224c083d/scratchpad/p02_families")
P4_FILES = [SCR / "census" / "p4_H60_B100000.json", SCR / "fam" / "p4_hyp_H90_B100000.json"]
OUT = GATE / "seeds_typeab.jsonl"


def fmt(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def sq(v):
    return regular.rational_sqrt(Fraction(v)) is not None


def dioph(xs):
    xs = [Fraction(x) for x in xs]
    return len(set(xs)) == len(xs) and all(x != 0 for x in xs) and all(
        sq(xs[i] * xs[j] + 1) for i in range(len(xs)) for j in range(i + 1, len(xs)))


def main():
    t0 = time.time()
    lines, manifest, seen = [], {"groups": {}}, set()

    def emit(group, rec, key_elems):
        k = G.key_of([Fraction(x) for x in key_elems])
        if (rec["type"], k) in seen:
            return False
        seen.add((rec["type"], k))
        rec.setdefault("provenance", {})["group"] = group
        lines.append(json.dumps(rec, separators=(",", ":")))
        manifest["groups"][group] = manifest["groups"].get(group, 0) + 1
        return True

    # 1. known almost-septuples
    types = {"seed 1": "B", "seed 2": "A", "seed 3": "B"}
    for a in known.known_almost_septuples():
        q, x, y = list(a.quintuple), a.x, a.y
        assert dioph(q + [x]) and dioph(q + [y]) and not sq(x * y + 1)
        t = next((v for k, v in types.items() if k in a.source), None)
        if t is None:     # the two DKP almost-septuples: DKP a has x = 17577/1760, DKP b has x = 551/3080
            t = "A"
        name = a.source if "Gibbs" in a.source else ("DKP a" if x == Fraction(17577, 1760) else "DKP b")
        emit("known_almost_septuple", {"type": "almost_septuple", "quintuple": [fmt(v) for v in q], "x": fmt(x),
                                       "y": fmt(y), "provenance": {"source": "known.py", "name": name,
                                                                   "structure_type": t}}, q + [x, y])
    # 2. P4 sextuples (families census)
    p4_src = []
    for f in P4_FILES:
        if not f.exists():
            continue
        d = json.loads(f.read_text())
        p4_src.append({"file": str(f), "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
                       "hits": len(d.get("hits", []))})
        for h in d.get("hits", []):
            el = [Fraction(v) for v in h["elements"]]
            if len(el) == 6 and dioph(el):
                emit("p4_sextuple", {"type": "sextuple", "elements": [fmt(v) for v in el],
                                     "provenance": {"source": "families.p4_census (scratch)", "file": f.name,
                                                    "rho": h.get("rho", h.get("r")), "u": h.get("u")}}, el)
            else:
                manifest.setdefault("p4_rejected", []).append(h)
    manifest["p4_sources"] = p4_src
    # 3. pattern-family sextuples of known.py
    for s in known.known_sextuples():
        if s.source.startswith("Gibbs 1999") or s.source.startswith("Gibbs 2016 quadruple with six"):
            assert dioph(s.elements)
            emit("known_pattern_sextuple", {"type": "sextuple", "elements": [fmt(v) for v in s.elements],
                                            "provenance": {"source": "known.py", "name": s.source}}, s.elements)
    # 4. multi-extension quadruples
    for o in (known.GIBBS_2016_QUADRUPLE_SIX, known.DKP_2018_QUADRUPLE):
        assert dioph(o.elements)
        emit("known_multi_extension_quadruple", {"type": "quadruple", "elements": [fmt(v) for v in o.elements],
                                                 "provenance": {"source": "known.py", "name": o.name}}, o.elements)
    # 5. the miner-found sextuple of the smoke run (main:1874)
    for line in open(REPO / "results" / "P02" / "corpus" / "sextuples.jsonl"):
        r = json.loads(line)
        if r["provenance"].get("source", "").startswith("miner:"):
            el = [Fraction(v) for v in r["elements"]]
            assert dioph(el)
            emit("miner_found_sextuple", {"type": "sextuple", "elements": r["elements"],
                                          "provenance": {"source": "corpus", "key": r["key"],
                                                         "found_by": r["provenance"].get("source"),
                                                         "unit_index": r["provenance"].get("unit_index"),
                                                         "structure": r.get("structure")}}, el)
    # 6. twin-d quintuples
    n_tr = n_twin = 0
    for T in G.triples_by_height(TWIN_H):
        n_tr += 1
        ds = regular.triple_ext(*T)
        if len(ds) != 2:
            continue
        dp, dm = ds
        if 0 in (dp, dm) or dp == dm or dp in T or dm in T:
            continue
        if not sq(dp * dm + 1):
            continue
        Q = list(T) + [dp, dm]
        if not dioph(Q):
            continue
        n_twin += 1
        emit("twin_d_quintuple", {"type": "quintuple", "elements": [fmt(v) for v in Q],
                                  "provenance": {"source": "twin-d: T' + d+-(T')", "triple": [fmt(v) for v in T],
                                                 "triple_height": max(G.naive_height(v) for v in T)}}, Q)
    manifest["twin_d"] = {"triple_height_max": TWIN_H, "triples": n_tr, "twin_d_quintuples": n_twin}
    OUT.write_text("".join(l + "\n" for l in lines))
    manifest.update({"file": str(OUT.relative_to(REPO)), "lines": len(lines),
                     "sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
                     "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "seconds": round(time.time() - t0, 1)})
    (GATE / "seeds_typeab_manifest.json").write_text(json.dumps(manifest, indent=1))
    print(json.dumps({k: v for k, v in manifest.items() if k != "p4_rejected"}, indent=1))


if __name__ == "__main__":
    main()
