# P03 status (claimed)

**Claimed by:** the session on branch `claude/practical-noether-655iz3`, 2026-09-24 about 12:40 UTC.
**Do not duplicate.** Other claims: P02 is claimed on `claude/optimistic-babbage-asvdof` (`research/P02_STATUS.md`),
and P05 on `claude/optimistic-euler-em45dv` (`research/P05_STATUS.md`). P04's final report is `results/P04/REPORT.md`.

## Frozen target
**Earth–Moon (thickness two).** A graph is *biplanar* if its edge set is the union of two planar graphs on the same
vertex set. The main problem is whether some biplanar graph has chromatic number at least 10. The known bounds are
9 <= chi <= 12: 9 comes from Sulanke's K6 ∨ C5, and 12 from Ringel.

**This session's sub-goal (SG-B).** Let N10 be the minimum order of a 10-chromatic biplanar graph. The goal is to
prove that **every biplanar graph on 19 vertices is 9-colourable**, so that N10 >= 20.

## Baseline (dated 2026-09-24; the dossier's "n <= 13" is stale)
* Kirchweger–Scheucher–Szeider (SAT 2023) prove that every biplanar graph on <= 13 vertices is 9-colourable. This
  session reproduced n = 12 with their SMS code.
* EpsilonPhoenix/earth_moon_small_order (GitHub, commit 47c8a9b, 2026-09-18) claims the same for <= 18 vertices. The
  claim is unrefereed. The proof uses only counting (6m−12, 4m−8 for triangle-free subgraphs, K9-freeness), Gallai
  theory, and finite classifications.
* Szeider, arXiv:2609.28102 (2026-09-23), proves that biplanar graphs with independence number <= 2 are
  9-colourable. It uses SMS and SAT and is checked in Lean. Only snippets have been read, since arXiv is blocked here.
* Zenodo 22074335 (Aug 2026), as reported by another session's triage, proves that biplanar clique blow-ups of C5
  are 9-colourable.

A minimal counterexample on 19 vertices is 10-critical, K9-free, has min degree >= 9 and at most 102 = 6n−12 edges.
**Plan:**
* **alpha <= 2:** covered by Szeider. As an independent check, this session enumerated 353 maximal triangle-free
  complements with SMS.
* **alpha >= 3:** EpsilonPhoenix's independent-triple lemma leaves t = |Q| in {11, 12, 15, 16}, with edge slack
  5, 1, 1, 5.
  * Classify the bases H = G[V(Q)] exhaustively.
  * Settle each attachment problem by SAT with lazy colouring and counting cuts.
  * Refute any survivor by a thickness-2 SAT test.
* **Independent cross-check of the n <= 18 claim:** Gallai join reduction plus SMS chromatic enumerations. The
  (16, 3) case is already reproduced as empty.

Code: `src/p03/`. Results: `results/P03/`. Notes: `research/P03_SMALL_ORDER_NOTES.md`.
