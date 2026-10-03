# PS-L056 lead record

* **Lead:** P03 sub-goal SG-B, the Earth–Moon problem at small order: every biplanar graph on 19 vertices is
  9-colourable (equivalently N10 >= 20, where N10 is the minimum order of a 10-chromatic biplanar graph).
* **Source of the question:** internal programme P03 (`research/P03_STATUS.md`). Related printed question: Gethner and
  Sulanke (2009) asked whether a biplanar graph on 19 vertices with independence number 2 exists (quoted in the
  abstract of Szeider, arXiv:2609.28102, read 2026-10-03); Szeider answers it in the negative. The full order-19
  statement (all α) is the natural next step after the n <= 18 claim (EpsilonPhoenix, unrefereed).
* **Created:** 2026-10-02 (folder), programme running since 2026-09-24. Lead class: finite structured enumeration.
* **Openness:** `OPEN_CONFIRMED_AS_OF_20261003` at search-engine level (`literature/novelty_refresh_20261003.md`).

## Comparative advantage (§5)
The order-19 question has been cut by hand arguments (Gallai's join theorem, edge counting from Euler's formula,
K9-freeness, criticality lemmas) into two finite leaves, each of which is a fixed small base plus a bounded attachment.
For such problems an agent's advantage is concrete: it can enumerate every case exactly (here 299 orbits of G[W u I]
under S5 x S3), encode "not 9-colourable" exactly through the rigid 9-colourings of the base K6 v C5 (5 colourings up
to colour names) instead of lazy colour cuts, run a second, unrelated algorithm (CEGAR with an exact DSATUR oracle)
and produce DRAT proofs checked by drat-trim. A human would not do 299 SAT refutations by hand; a generic SAT/SMS
attack without the structural reduction did not finish (5 h on leaf 11, 2026-10-02). What the agent cannot supply is
the human audit of the hand-proved reduction chain, which remains the binding constraint.
