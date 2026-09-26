# P02 status (claimed)

**Claimed by:** the session on branch `claude/optimistic-babbage-asvdof`, 2026-09-24 about 05:00 UTC. This session
has completed its P04 work (`results/P04/REPORT.md`). **Do not duplicate:** P05 is claimed on
`claude/optimistic-euler-em45dv`.

**Target:** seven pairwise-distinct nonzero rationals a1..a7 such that a_i·a_j + 1 is the square of a rational for
all 21 pairs. The frozen statement, conventions and known results are in `research/P02_FROZEN_STATEMENT.md`.

**Openness:** `OPEN_CONFIRMED_AS_OF_2026-09-23`, from the offline dossier `research/P02_DIOPHANTINE_SEPTUPLE/README.md`
(Dujella's open-problems list of 2026-03-28). Web-search snippets on 2026-09-24 show no newer claim. A web-enabled
prior-art check is **required** before any public claim.

**Why this target:** see `research/TRIAGE_2026-09-24.md`.

## Plan
1. **Foundation** (workflow `wf_85eab38e-87e`). Each component is built, adversarially reviewed and fixed.
   * Two independent exact verifiers: Python Fraction, and C with GMP.
   * A frozen statement, with the known objects reproduced (Euler, Gibbs 1999, Gibbs 2016 seeds, regular extensions).
   * A certified extension engine using Mordell–Weil coset enumeration on triple curves via PARI, with coverage
     metadata.
2. **Search**, with several independent approaches:
   * SG2: height-certified extension census of the known almost-septuples;
   * SG1: mining almost-septuples through shared-quintuple extensions, gated on yield;
   * SG3: one-parameter families of almost-septuples, reducing the septuple condition to one explicit curve;
   * a compatibility-graph clique search over the growing corpus.
3. **Checks:** adversarial falsification of candidates, independent verification, and preservation of all
   certificates and negative results under `results/P02/`.

## Prior-art check of 2026-09-25/26 (`research/P02_ORDER4_PRIOR_ART_2026-09-25.md`)
* **Openness:** `OPEN_CONFIRMED_AS_OF_2026-09-25`. Dujella's open-problems list is now dated 2026-09-18. Its
  Problem 3.2 ("Is there any rational Diophantine septuple?") is still untagged. It adds Problem 3.3 on whether
  there are infinitely many almost-septuples.
* **Order-4 R (Z/2×Z/8):** `PRIOR_ART_FOUND`.
  * The criterion is Dujella–Mikić 2020, Lemma 1(iii).
  * The regular family on −4r⁴+4r²+1 = □ is Dujella–Peral 2019 §5 and Dujella–Mikić 2020 §4.
  * The first positive member appears in Dujella–Mikić 2014, Remark 4.
* **19/21 R-orbit consequence:** `NO_PRIOR_STATEMENT_FOUND_2026-09-25`. Every ingredient is published, so it is a
  short corollary. 19/21 seven-sets as such are elementary: any sextuple plus a regular fifth element gives one. What
  singles out the order-4 case is that the two missing pairs are disjoint and the 7-set contains no sextuple.
* **Publicly known almost-septuples:** 34 distinct up to sign. Dujella's `ratio.html` lists 18 and Rathbun's
  Zenodo table 33. `known.py` has only 5 of them. None contains an order-4 triple.
* **Searches of the diagonal conditions:** none found.

## Other sessions' P02 artifacts
Before this claim, the P05 session (`session_01Kr4LLAbKdHy2BowK1rH2VR`) ran its own short P01/P02 triage, around
00:00–00:20 UTC on 2026-09-24. A usage limit interrupted it. Its stop hook committed the triage agent's
exploratory files, and they reached `main`:
* in `src/p02/`: `derive_regular.py`, `ec.py`, `extsearch.py`, `flipbfs.py`, `gensext.py`, `regquint_ext.py`,
  `seeds.json`, `verify_frac.py`, `verify_int.py`;
* in `src/p01/`: the P01 triage code.

That session has made no P01 or P02 claim, and is still auditing P05. This session leaves those files in place as
reference material, with one exception: the original `src/p02/regular.py` (67 lines) is superseded by phase 1's
`regular.py`, and remains in git history (commit `eb46a32`).

## Status (2026-09-25, about 14:10 UTC)
No septuple candidate. The only almost-septuples in the corpus are the 5 in `known.py`. No mathematical discovery is
claimed.

**Phase 1 (done).** Every component was built, then adversarially reviewed and fixed.
* Two independent verifiers, `verifiers/p02_verify.py` and `.c`, with 34 tests and a mutation corpus.
* The frozen statement and known objects: `research/P02_FROZEN_STATEMENT.md` and `src/p02/known.py`. That is 21
  sextuples and 5 almost-septuples. The file also covers the Gibbs six-extension quadruple and the DKP quadruple.
* The certified extension engine, `src/p02/extend.py` and `mw.py`, with 41 tests and 16 mutants caught. Its stored
  censuses (`results/P02/censuses/`) show that Gibbs seeds 1 and 2 have only their two known extensions up to
  canonical height 4000 on two triples each. That is a `VERIFIED_FINITE_RESULT`, conditional on rank certification,
  saturation below 5000 and PARI's heights.

**Phase 2, track A: structure** (`research/P02_STRUCTURE.md`).
* Two exact mechanisms produce two sextuple extensions of one quintuple: type A (seed 2, DKP a/b) and type B
  (seed 1, seed 3).
* On the seed-1 curve and on the DKP a/b surfaces, every rational point whose seven values are nonzero and pairwise
  distinct, with no product uv equal to −1, is an almost-septuple (or a septuple).
* The census also classifies unseen dimensionally plausible patterns.
* It finds an infinite family of regular order-4 triples (`PROOF_DRAFT`). The prior-art search of 2026-09-25 found
  that this family is already published: Dujella–Peral 2019 §5 and Dujella–Mikić 2020.
* Parametric families (`research/P02_FAMILIES.md`) are done. The independent referee
  (`research/P02_FAMILIES_REFEREE.md`) checked 57 claims: 46 were confirmed, 10 corrected and 1 refuted. All
  corrections were applied, and an independent check found them faithful (2026-09-26).

**Phase 2, track B: mining.** The pieces are a resumable certified miner (`src/p02/miner.py`), a corpus and clique
search (`src/p02/corpus.py`, `clique.py`) and seed generators (`src/p02/generators.py`); all were reviewed and fixed.
The yield gate (`research/P02_YIELD_GATE.md`) used 1.51 CPU-h.
* 6,672 certified miner units, including a search targeted at the type-A/B configurations.
* 574 new sextuples, of DKMS/order-3 type. The corpus now has 2,224 verified sextuples.
* 0 new almost-septuples and 0 seven-cliques.
* Radii 4–8× larger found no new extensions.
* Recommendation: stop broad mining.

**Next.** A dedicated hub search, running now. It fixes a triple T, enumerates many coset points of E_T at once and
looks for K4, K4 minus an edge, and K3 in their compatibility graph. The families route on the DKP a/b surfaces,
the seed-1 curve and the seed-3 3-fold continues in parallel.

## Work stopped at the user's request (2026-09-26, about 02:23 UTC)
The user asked for all P02 work to stop so that the resources go to P06. Final state:
* **Stopped mid-run:** the public-data workflow (`wf_3d74aec3-1a0`).
  * Its import stage finished (`results/P02/public/`).
  * The hub validation was stopped mid-run: `results/P02/hub/runs/pub_almost`, `pub_almost_tail` and `pub_rathbun`
    are partial; resume with `python3 -m src.p02.hub run --run-id <id> --resume`.
  * The adversarial check of the import was not run, so treat `results/P02/public/` and the corpus.py novelty hook as
    unreviewed.
* **Not written:** the P02 final report (`results/P02/REPORT.md`). Five minor wording items from the referee-corrections
  check remain open.
* **Where the results are:** the research notes listed above. No septuple candidate was ever found, and the only
  almost-septuples found are publicly known ones.
