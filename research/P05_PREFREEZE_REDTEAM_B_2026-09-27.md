# P05 pre-freeze adversarial red-team B (2026-09-26/27)

*Two red-teams ran in parallel sessions. Red-team A (session 017S5YGV…, on `d7653d1`) is
`research/P05_PREFREEZE_REDTEAM_2026-09-26.md`. This file is red-team B (session 0158NKC6…, on `e3997fa`). B found
two MAJOR issues that A did not: the missing Lyman–Morris–Toomey 2012 prior art, and a gate step whose covers used
non-H351 files. Because of them, the freeze recorded at `becc2e9` is superseded by a later freeze that includes these
fixes (packet §6–§7).*

**Why.** Before freezing the expert-review snapshot, the package at `main` @ `e3997fa` was attacked through six
independent lenses. The lenses were definition/interpretation, mathematical proof, finite dependency (with a checker
written from the spec before reading any repository checker), gate integrity (fail-open hunting), documentation
consistency and prior art (web).

**How.** Every non-info finding went to two independent skeptics (three for blockers) who tried to refute it. A finding
survived only if a majority reproduced it with their own evidence.

**Scale.** 78 agents, all instances of the same model family. They were told not to modify the repository.
Workflow run `wf_78fb1db2-3b3`.

**Result.**
* **No mathematical error.** The proof lens re-derived every step and checked the boundaries a ∈ {81, …, 164} and
  n ∈ {325, …, 982} by machine (PROOF-0).
* **No failing certificate.** The finite lens's own spec-based checker accepted all 351 files and both frozen digests,
  and confirmed reachability of every n ≤ 200000 from H351.
* **No collision.** The prior-art lens found no prior proof of the headline.
* **36 findings survived**, none of them a blocker. All concerned documentation, the prior-art record or hardening of
  the gate. **All were fixed before the freeze**, except as noted in the table.

## Findings and dispositions

| id | severity | finding (short) | disposition |
|---|---|---|---|
| PA-1 | major | Prior-art record misses **Lyman–Morris–Toomey 2012** (Cornell REU report): Conjecture 1 (9-6-3 IRDCS for all n ≥ 25) implies the headline for n ≥ 25; computations 19–23, 25–490; proposes the modulus-2/modulus-3 tripling | Verified independently by the session lead (PDF read, SHA-256 recorded). Cited in `P05_PRIOR_ART_SEARCH_2026-09-26.md` §3/§6/§7, the novelty matrix, packet §2, paper abstract/§3.2a/§3.5/Remark 9.7/§12/References, `P05_PROOF.md` §10.1/§12, `RESEARCH_STATUS.md`. Novelty wording: "no prior proof found; for n ≥ 25 implied by the unproved LMT conjecture" |
| PA-9 | info | The exact LMT threshold N = 25 looks within reach (the red-team found 9-6-3 covers by Z3 for 19–340 except 24) | Recorded as an optional strengthening, **not claimed**; scratch data not committed |
| PA-3 | minor | The "unidentified OpenAlex citer" is resolved: both are Manannikov's 2026 Zenodo deposit on Q1; Zenodo record misattributed | Fixed in the prior-art record, matrix, packet, paper |
| PA-4 | minor | "Unequal lane lengths" is not new ([Ema11] §2.4.0.3) | Credited; removed from the novelty list |
| PA-5, DOC-5 | minor | `P05_PROOF.md` §12 citation bullet and label stale | Updated; revision log added to §13 |
| PA-6 | minor | "The bibliographic review is complete" / "bibliographic blockers resolved" overclaim | Reworded to "AI searches found no prior proof; specialist confirmation is a human gate" |
| PA-7, DEF-2 | minor | Q2 was quoted as a paraphrase; access gaps were overstated as "not accessible" | Packet §1 and paper §1 now quote MO answer 499017 verbatim; gaps now read "not accessed by the agents"; the published MPS text is in Elsevier's open archive |
| PA-8 | info | Q1 frontier is stale (2026 work) | Paper §3.5 updated |
| DEF-3 | minor | "The published MPS version cannot contain a proof" overclaims | Now reads "is unlikely to contain" |
| DEF-4 | info | The MPS07 sequence formulation is looser as literally written | Sentence added to paper §2 |
| DEF-1, DOC-1, GATE-2, PA-2, DOC-2 | major | Status files claimed a frozen commit, CI run and tag that did not exist; checklist ticked the superseded `bf3db4a` freeze | Checklist rewritten with cited evidence and explicit unchecked Freeze items; the claims become true only in the freeze step (packet §6–§7, tag `p05-expert-review-v1`), which records the exact commit and runs |
| GATE-1, VER-3, DOC-4 | major | The gate's 17..100000 / 10^6 / 10^7 covers were built with all 622 files (base-first rule), yet were described next to "depends on exactly 351 files" | **Gate changed**: step 3 now copies exactly the 351 manifest files to `$W/h351_bases` and builds the sweep and the large-n covers from that directory only (`--base-dir`). Verified locally: 99,984 covers, all accepted; max 193 classes at n = 75655 |
| FD-1, GATE-3, DEF-5, INFO-6 | minor | `minimal_independent_check.py` relied on `assert` (stripped by `python -O`) and did not check hashes, filename/JSON n, directory family or normalisation | Rewritten without asserts (37 lines): SHA-256, headers, integer types, normalisation, definition, ranges, recursion replay; negative controls (residue shift, manifest edit) exit 1 even under `-O`. The gate also unsets `PYTHONOPTIMIZE` |
| FD-3, DOC-9 | minor | "40 lines" was wrong | Corrected |
| FD-2, GATE-7 | minor | Gate controls missed isolated type/normalisation/JSON-hygiene mutants, whole-tree hash tampering and N3/M3 predicate mutants | `tests/p05/test_publication_gate.py`: float/NaN/bool/negative/out-of-range/extra-class/duplicate-key mutants; whole-tree certificate-byte and manifest tampering; predicate-isolated N3↔M3 mutants |
| FD-4 | info | The quoted manifest hash was not enforced anywhere | `check_h351.py` now refuses any manifest other than SHA-256 `9624d664…4ea92`, and requires the aggregate `f0768e6c…ee6f8b`; the spec names both |
| GATE-4 | minor | cleanroom `text_claims` mismatch could not fail the gate | Added to `ALL_OK` |
| GATE-5, DOC-12 | minor | Lean workflow piped `lake build` to `tee` without pipefail | `shell: bash` (−eo pipefail) on the build and axiom steps. The elan installer is still fetched from `master`; the Lean toolchain itself is pinned by `lean-toolchain` (residual, noted) |
| GATE-6 | minor | Step 1 was described as testing the C verifier | Reworded (C verifier built; Rust verifier built and tested). `tests/p05/test_verifiers.py` needs OR-Tools for some tests and is not in the gate |
| GATE-8 | minor | Stale `PASS.txt`/evidence could survive in a reused evidence directory | The gate deletes previous evidence at start |
| GATE-9 | minor | `P05_REPO`, `P05_AUDIT_QUICK`, `PYTHONOPTIMIZE` could redirect or weaken audits | Unset at the top of the gate |
| GATE-10, DOC-8, INFO-7 | minor | Stale `P05_M3_THEOREM.md` hash in paper §11.3 | Row labelled as the 2026-09-24 revision |
| GATE-11, GATE-12 | info | Optional CP-SAT minimisation is skipped without OR-Tools (not in the gate); runner gcc not pinned (fail-closed via `-Werror`) | Noted; no change |
| DOC-3 | minor | "Three verifiers" hid that C/Python do not check the N3/M3 family predicates | Qualified in the packet, paper §11.2, checklist and readiness note |
| DOC-6 | minor | Stale novelty/blocker/"candidate" wording in `RESEARCH_STATUS.md` | Updated |
| DOC-7 | minor | `test_construct.py` needs OR-Tools | Marked in paper §11.2 |
| DOC-10 | minor | Stale re-read dates | Updated |
| DOC-11 | info | R6 is sensitivity for the fixed rule; R7 count is at 10^7 + 7 | Reconstruction report corrected |
| INFO-4 | info | Largest modulus 279 occurs in M3/296 and M3/297 | Corrected |
| INFO-5 | info | Remark 9.7's modulus-3 class justified only for base cases | One-line induction added (paper Remark 9.7, proof §10.1) |

## What the red-team checked and found correct (abridged)

* The MathOverflow definition and Q2 match the finite-lemma spec and all checkers: distinct moduli, exactness on
  [1, n] only, at least two hits, modulus ≥ 2, and m_1 ≥ 3 meaning all moduli ≥ 3. JSON pairs are [a, m] (checked by
  hand on P/17 and an M3 file).
* The lane lemma, the assembly lemma, the N3 step, the M3 step, the lane assignment, the residue formulas 3c − 2 and
  3c − 1, the 3-adic separation, strict decrease, non-circular use of Theorem A, and the final assembly all hold. So
  do the boundary cases at 81/82/83/162–164 and 325–329/980–982.
* A checker written only from `P05_FINITE_LEMMA_SPEC.md` accepts all 351 files and reproduces both frozen digests.
* A corrupted certificate (a shifted residue in M3/200) and an edited manifest make the relevant gate steps fail.

## Epistemic boundary

This red-team is AI-on-AI review with an independence protocol: separate lenses, and skeptics who had to reproduce
each finding. It found real documentation, gate and prior-art defects, all now addressed, and no mathematical defect.
It is not a substitute for independent human expert review.
