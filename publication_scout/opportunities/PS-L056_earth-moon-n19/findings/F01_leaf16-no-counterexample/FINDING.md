# F01 Leaf 16 of the order-19 Earth–Moon programme has no counterexample

Opportunity: PS-L056 · Date found: 2026-10-02 · Label: `VERIFIED_FINITE_RESULT` (conditional) · Track(s): P

## Claim
Let G be a 10-critical biplanar graph on 19 vertices with α(G) ≥ 3, such that for every independent triple T every
9-critical subgraph of G − T spans G − T (leaf 16). Then no such G exists.

Conditional on the reduction chain:
* the unrefereed n ≤ 18 claim;
* the t = 12/15 `PROOF_DRAFT`s;
* Szeider's α ≤ 2 result.

## Evidence
`research/P03_LEAF16_ALPHA3_2026-10-02.md`:
* Lemmas A–C;
* bases from geng (α = 2) and from 500,000 SMS cores (α = 3);
* exact attachment SAT.

Artifacts are in `results/P03/leaf16/` and code in `src/p03/leaf16/`.

## Verification
* Two code bases enumerate the cores: SMS, and geng + `rbar_filter.c`. They give the same 500,000-element set.
* An independent referee agent:
  * re-implemented the attachment by CEGAR and by CP-SAT, covering all 1,564 bases;
  * re-derived the α = 2 bases;
  * re-ran `attach_R` on 2,324 cores;
  * ran positive controls and a sensitivity check.
* `research/P03_LEAF16_REFEREE_2026-10-02.md`: no blocking issue.
* Correlated-verification caveat: every check was done by agents of the same model family.

## Novelty
Web checks on 2026-09-24 and 2026-10-02 found no 19-vertex claim; leaf 16 is internal to this programme.

## Caveats and open questions
* Leaf 11 is open, so N10 ≥ 20 is not yet proved.
* The `attach_R` run on about 497,700 cores with α(R) = 3 has one implementation; the referee checked a sample of
  1,600.

## Provenance
Session `claude/admiring-einstein-q6xsvj`, 2026-10-02. To reproduce, see `src/p03/leaf16/README.md`.

## Promotion
Not promoted.
