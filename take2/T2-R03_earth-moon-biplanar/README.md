# T2-R03 — Earth–Moon: 10-chromatic biplanar graphs (repository P03 + `got-p03/`)

**take2 ID:** T2-R03 (= repository P03, plus the independent GPT track in `got-p03/`).
**Queue:** `PARKED`. The audit of 2026-09-26 (`AUDIT.md`) recommends this. The repository P03 claim (branch
`claude/practical-noether-655iz3`) has had no push since 2026-09-24. take2 does not edit anything outside `take2/`.

## Frozen problem statement
* **Headline problem.** A graph is *biplanar* if its edge set is the union of two planar graphs on the same vertex
  set. Is there a biplanar graph with chromatic number 10 (or more)? Known: 9 <= max chi <= 12. The lower bound is
  Sulanke's K6 ∨ C5; the upper bound is Ringel's. The problem was open on 2026-09-26 (Epoch AI FrontierMath page).
* **Repository sub-goal SG-B.** Every biplanar graph on 19 vertices is 9-colourable. With the unrefereed external
  claim that every biplanar graph on at most 18 vertices is 9-colourable (EpsilonPhoenix/earth_moon_small_order,
  commit 47c8a9b), this would give N10 >= 20, where N10 is the least order of a 10-chromatic biplanar graph. SG-B is a
  Tier C "minimal counterexample must exceed a threshold" statement. It cannot resolve the headline problem.

## Status (details and dated sources in `AUDIT.md`)
| item | label |
|---|---|
| SG-B | **not achieved**. Leaf t = 11, and leaf t = 16 with alpha(F+) = 3, are open |
| leaf t = 12 (diamond argument) | `PROOF_DRAFT`, passes the audit |
| leaf t = 15 | `PROOF_DRAFT` (hand) plus a SAT closure. The audit confirms that the SAT closure covers all 10 stored bases. No DRAT/LRAT certificates |
| leaf 16, sub-case alpha(F+) = 2 (1522 candidates "refuted") | candidate count reproduced. The refutation is `EXPERIMENTAL_OBSERVATION` and **cannot be reproduced from the repository**: no script, log or candidate file |
| alpha(G) <= 2 | covered by Szeider, arXiv:2609.28102 (2026-09-23): `PRIOR_ART_FOUND` |
| `got-p03` degree-sum lemma (T16_DEGREE_SUM_LEMMA.md) | inequality correct under the leaf-16 hypotheses; **its Lemma 1 is overclaimed** (see below); not novel |

### Correction to `got-p03/research/T16_DEGREE_SUM_LEMMA.md` (recorded here; `got-p03/` is not edited)
Lemma 1 claims that J − T is **8-critical** for every independent triple T. The argument proves less. J − T is
8-vertex-critical, i.e. deleting any vertex lowers the chromatic number, and it contains a spanning 8-critical
subgraph. It does **not** show edge-criticality. The degree-sum bound d_J(x) + d_J(y) + d_J(z) <= 29 still holds:
e(G − T) >= f_9(16) = 70 gives e(J − T) >= 55 directly, and Gallai's bound f_8(15) = 55 is applied correctly.
**Never encode edge-criticality of J − T in a search.** It is not implied, so encoding it would wrongly prune graphs.
Two more facts hold in leaf 16: alpha(J) = 3 once leaf 11 is excluded, and 79 <= e(J) <= 84.

## Why parked
* **Scoop risk.** Two groups with stronger tooling posted at this frontier within 8 days: EpsilonPhoenix (<= 18) and
  Szeider (alpha <= 2).
* **Where the method stops.** The remaining leaves (slack 5) are exactly where the colour-cut CEGAR did not converge.
* **Value.** Modest: it does not touch the 9..12 gap.
* **Tools.** SMS cannot be built here (no Boost).

Re-activation triggers:
* a new structural idea for leaf 11 (H = K6 ∨ C5 has exactly 5 colour partitions, so singleton-colouring counting may
  apply);
* EpsilonPhoenix's <= 18 claim being refereed;
* a free, SMS-capable environment.

## Cheap follow-ups if ever resumed (from `AUDIT.md` §10)
1. Reproduce the leaf-16 alpha(F+) = 2 refutation in slices with `audit_scripts/leaf16a2.py` (it logs progress) and
   certify it with DRAT.
2. Re-run the 15 `endtoend_t15.py` instances with `--proof` and check the proofs with drat-trim.
3. Watch EpsilonPhoenix HEAD, arXiv:2609.28102 versions and the Epoch page. Retire SG-B if anyone posts a 19-vertex
   alpha >= 3 result.

## Files
| file | contents |
|---|---|
| `AUDIT.md` | full take2 audit: file map, labels, reproducibility (15 checks), issues I-1 … I-7, literature, publishable parts PR-1 … PR-4, bottleneck, next steps |
| `audit_scripts/cover15.py`, `cover15b.py` | check that the t = 15 SAT closure covers every stored base |
| `audit_scripts/leaf16a2.py` | independent re-implementation of the leaf-16 alpha(F+) = 2 attachment SAT; UNSAT on the first 20 of 1522 candidates |
