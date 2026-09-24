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

## Status
Phase 1 is in progress.
