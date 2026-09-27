# P05 autonomous handoff checklist

Goal: after all AUTONOMOUS items are PASS, the only substantive next step is independent human expert review.
Every checked box cites its evidence. Revised 2026-09-26 for the expert-review freeze (`p05-expert-review-v1`); the
earlier freeze at `bf3db4a` / run 36264678503 is superseded.

## AUTONOMOUS

### Theorem and dependency
- [x] Headline theorem frozen: for every n ≥ 17 an IRDCS of [1, n] with every modulus ≥ 3 (`research/P05_EXPERT_REVIEW_PACKET.md` §1; paper §8).
- [x] Optional M3 results separated from the headline: Theorem C is secondary; the characterisation is a candidate (paper front matter, §9).
- [x] Exact finite dependency H351: 41 N3 + 218 M3 + 92 P = 351 files, frozen in `results/P05/verification/H351_manifest.sha256` (manifest SHA-256 `9624d6642eb75141b62d075bc7dd7fdcc52de0fd5b04245a263ea579d824ea92`; aggregate `f0768e6c…ee6f8b`).
- [x] Verifier-independent specification with pseudocode: `research/P05_FINITE_LEMMA_SPEC.md`.

### Verification
- [x] Definition-level standard-library checker of exactly H351 (count, hashes, filename ↔ n, JSON, normalisation, distinct moduli, exact partition, ≥ 2 hits, family, ranges), with adversarial manifest/certificate mutations: `scripts/p05/check_h351.py`, `tests/p05/test_publication_gate.py` (gate step 2).
- [x] Python, C and Rust implementations re-check all 351 files; corrupted covers are rejected by all three (gate step 3). The C/Python verifiers check the definition with a minimum modulus only; the family predicates are checked by Rust `--family-check`, `check_h351.py`, gate step 10 and the Lean kernel. Described as algorithmic cross-checks, not independent human verification.
- [x] Structural lemma audit, threshold audit (N3 41/81/82, M3 109/326/327, lane sizes, strict decrease) and hidden-assumption audit run at full ranges; SymPy and Z3 are mandatory and pinned (gate steps 5–7).
- [x] Large-construction evidence built from the 351 H351 files only: every 17 ≤ n ≤ 100000 (C, Rust), n = 10^6 and 10^7 (Python, C, Rust), CRT-checked covers up to n = 10^15 (gate steps 3 and 10).
- [x] Independent reconstruction from the definitions, with no repository imports: Z3 proofs of every step inequality for all n, H351-only reachability to 10^6, endpoint sensitivity, negative controls (`tests/p05/reconstruct_independent.py`, `research/P05_INDEPENDENT_RECONSTRUCTION_2026-09-26.md`; gate step 10).
- [x] Reviewer-sized "two-minute" check made fail-closed and added to CI (`results/P05/verification/minimal_independent_check.py`; gate step 9).
- [x] Clean-clone regeneration evidence for all 351 certificates (`results/P05/reproduction/`).
- [x] One-command publication gate `bash scripts/p05/verify_publication.sh` with pinned dependencies (`scripts/p05/requirements-publication.txt`, Rust 1.85.1), enforced by `.github/workflows/p05-publication.yml` on a clean runner.
- [x] Lean 4 formal proof of the Main Theorem, including a kernel check of H351, with standard axioms only (`lean/P05/`, `research/P05_LEAN_FORMALISATION_2026-09-26.md`; CI `.github/workflows/p05-lean.yml`; merged in PR #95 after green Lean and publication runs).

### Proof review (autonomous; not a substitute for human review)
- [x] Adversarial proof audits A1–A5 (`research/P05_AUDIT_*.md`, `research/P05_M3_THEOREM.md`).
- [x] Final red-team from scratch (`research/P05_FINAL_AUTONOMOUS_REDTEAM_2026-09-26.md`).
- [x] Independent reconstruction of the lane lifting, N3/M3 recursions, 3-adic separation and final induction (`research/P05_INDEPENDENT_RECONSTRUCTION_2026-09-26.md`).
- [x] Two independent pre-freeze six-lens adversarial red-teams with skeptic verification (definition, proof, finite dependency, gate integrity, documentation consistency, prior art): A (`research/P05_PREFREEZE_REDTEAM_2026-09-26.md`) and B (`research/P05_PREFREEZE_REDTEAM_B_2026-09-27.md`). Neither found a mathematical error; every confirmed finding is fixed or dispositioned.

### Novelty and manuscript
- [x] Fresh prior-art search by substance (`research/P05_PRIOR_ART_SEARCH_2026-09-26.md`) and a claim-by-claim novelty matrix (`research/P05_NOVELTY_MATRIX_EXPERT_2026-09-26.md`). Wording: apparently new; specialist bibliographic confirmation required.
- [x] Manuscript consistency: no "candidate"/"conditional on (H)" wording for the headline; pending-human-review language kept; logical structure stated (`research/P05_PAPER_DRAFT.md` front matter, §1, §8).
- [x] Expert packet content complete: theorem (verbatim MathOverflow wording), novelty (including LMT 2012), proof skeleton, Lean section, exact dependency, reproduction, files to read, limitations, falsification request with the questions (`research/P05_EXPERT_REVIEW_PACKET.md`). The CI run and frozen commit (§6–§7) are the Freeze items below.

### Freeze
- [x] The exact theorem-artifact commit `a2b0b34` passes the complete 10-step publication gate (run 36286192721) and the Lean build and axiom check (run 36286198824) on a clean GitHub runner; SHA, run IDs and evidence artifact 10920133711 are recorded in packet §6–§7. (A first freeze at `becc2e9`, with runs 36282260436 and 36282260463, was superseded on 2026-09-27 after red-team B's prior-art and gate fixes.)
- [x] Tag `p05-expert-review-v1` prepared and pushed from the autonomous session: the annotated tag at `a2b0b34` was created, and the push was refused by the session's git proxy (HTTP 403, organisation policy). No GitHub tool available to the session creates tags or releases. Tag creation is therefore an owner action (HUMAN / EXTERNAL below); the exact one-line command is in packet §7.

## HUMAN / EXTERNAL ONLY
- [ ] Repository owner creates the immutable tag `p05-expert-review-v1` at `a2b0b34` (one command, packet §7). Bookkeeping only: the commit is already verified.
- [ ] Covering-systems/IRDCS expert reads the proof and tries to falsify it.
- [ ] Expert checks MathSciNet/zbMATH (and the published MPS text) for missed prior art or folklore.
- [ ] Ideally one human independently implements/checks H351 or samples certificates, and reads the Lean definitions.
- [ ] Human decides authorship/AI disclosure, venue, and submission.

## Handoff condition
When every AUTONOMOUS box is checked, repository status becomes:
EXPERT_REVIEW_READY — not solved, not published, not peer reviewed, not priority-confirmed.

## Status (2026-09-27)
Every AUTONOMOUS item is checked. Repository status: **EXPERT_REVIEW_READY** (frozen theorem-artifact commit
`a2b0b34e0e4da4fc1e6237d85ee386ab6fec6cd5`, publication run 36286192721, Lean run 36286198824). It is not solved, not published, not peer reviewed and
not priority-confirmed. Only the HUMAN / EXTERNAL items remain; the tag is one of them.

