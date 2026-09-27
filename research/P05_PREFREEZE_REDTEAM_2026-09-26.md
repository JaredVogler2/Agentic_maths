# P05 pre-freeze six-lens adversarial red-team — 2026-09-26/27

**Scope.** The theorem artifact on `main` at `d7653d1` (P05: for every n ≥ 17 an IRDCS of [1, n] with every modulus
≥ 3). Six independent reviewers, one per lens, each working read-only from a fresh reading of the repository; each
was told to confirm any BLOCKER/MAJOR concretely before reporting it (skeptic verification). The coordinating session
re-checked every finding reported below before acting on it.

**Verdict: no BLOCKER, no MAJOR mathematical or artifact finding.** Documentation findings (four MAJOR wording
issues about freeze/status, no mathematical content) and one MINOR CI finding were confirmed and fixed in this
commit series. This is an autonomous (AI) review and is **not** a substitute for independent human expert review.

## Lens results

| lens | result | what was actually run |
|---|---|---|
| 1. Definition fidelity | no issue; 3 NITs | Compared the MathOverflow Q2 wording (via `research/P04_SOURCE_DOSSIER.md`) with the paper, `P05_FINITE_LEMMA_SPEC.md`, all Python verifiers and `lean/P05/P05/Core.lean` (`IsCover`, `HasP`, `main`). Own checker from the definition accepted all 622 base certificates and the 351 lists parsed out of `Certs.lean` (0 mismatches vs H351). Independent exact-cover search with moduli ≥ 3: none for n = 2..10, 12..16; exactly two at n = 11; 4, 6, 18, 14 at n = 17..20 — consistent with the packet's "iff n = 11 or n ≥ 17" side remark. |
| 2. Proof correctness | no issue; 2 NITs | Hand check of the lane lemma, lane lengths for all residues, distinctness of moduli after lifting (3-adic separation), minimum modulus after lifting, induction ranges (A: 41..81, step ⌊a/2⌋; B: 109..326, step ⌈n/3⌉; Main: P 17..108 ∪ M3 ⊆ P). Own reconstruction of N(a), M(n), P(n) from the paper's fixed rule, checked from the definition for every n ≤ 3000, fast-checked for every 3000 ≤ n ≤ 40000 and 200 random n in [10^5, 10^6]: 0 failures. |
| 3. Finite dependency | no issue; 1 NIT | Own checker (no repo imports): manifest = exactly N3 41–81, M3 109–326, P 17–108; all 351 hashes match; 0 failures on normalisation, distinct moduli, exact partition, ≥ 2 hits, family predicate. Paper aggregate hashes (H, H-N, H-M, H-P) recomputed and equal. `gen_certs.py` regenerates `Certs.lean`/`Checks.lean`/`Check/*.lean` byte-identically; all 351 Lean lists equal the JSON classes in order. |
| 4. Gate integrity | 1 MINOR (fixed); 3 NITs | Full `bash scripts/p05/verify_publication.sh` with the pinned environment: `P05_PUBLICATION_VERIFY_PASS`. `lake build` of `lean/P05` (v4.24.0): success; `#print axioms P05.main` = `[propext, Classical.choice, Quot.sound]`. Seven mutations (corrupt certificate; corrupt + rehash manifest; construct.py gap at n = 54321; corrupt Lean certificate; `axiom baseP`; `baseP := sorry`; regenerate Lean) — every mutation made the gate or Lean CI fail. |
| 5. Documentation consistency | 4 MAJOR + 7 MINOR wording (fixed or triaged); numbers all consistent | Manifest hash, aggregate hashes, counts and ranges agree across packet, paper, STATUS, Lean doc and checklist; every cited repo path exists except the ones listed below. |
| 6. Prior art | no collision; 2 MINOR citations | MathOverflow answer 499017 (question 462981) fetched directly: 4 revisions (2025-08-11, 2026-08-09, 2026-08-16, 2026-08-17), none touches Q2; Q2 still open. Fresh Web/arXiv/Zenodo/Crossref/Semantic Scholar queries (listed in the reviewer's notes) found no statement of the theorem. |

## Findings and disposition

### Fixed
* **Docs M1** — `RESEARCH_STATUS.md` said the frozen commit, CI run and tag were "recorded" before they existed. Now
  points to packet §7.
* **Docs M2** — status docs said "all autonomous gates closed" while this red-team and the freeze were open. This
  report closes the red-team item; the freeze is recorded in packet §7 after the frozen commit is green and tagged.
* **Docs M3** — `research/P05_PROOF.md` carried `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM` as the current status in §12;
  now marked historical, with the current status `EXPERT_REVIEW_READY`.
* **Docs M4** — `results/P05/{verification,reproduction,2026-09-24_candidate}/README.md` and `src/p05/README.md`
  still called the headline a "candidate theorem … conditional on (H)". Each now opens with a dated
  superseded-status banner; the historical text is kept.
* **Docs minor** — paper abstract now says "separately implemented (AI-written) verifiers" (the packet already says
  they are not independent human verification); paper §11.1 points to packet §7; packet's minimal-check line count
  corrected; `RESEARCH_STATUS.md` "candidate result" cross-references fixed; `P05_PROOF.md` notes the 2026-09-26
  zbMATH search.
* **Gate MINOR** — `.github/workflows/p05-lean.yml` ran `lake build 2>&1 | tee build.log` under GitHub's default
  `bash -e` without `pipefail`, so a failed build did not fail its own step (it was still caught by the next step,
  because a failed build prints no axiom line). The job now uses `shell: bash` (`-eo pipefail`). While fixing this, the
  coordinating session noticed that a `! grep …` line only fails a `bash -e` step when it is the last command; the
  negative greps are now explicit `if … then exit 1`. The axiom check also now requires **every** printed
  `depends on axioms` line (including `P05.m3_from_109`) to list only `propext`, `Classical.choice`, `Quot.sound`
  (gate NIT 1). Checked locally against a clean build log (pass), a `sorryAx` build log (fail) and a log with a
  custom axiom on a side theorem (fail).
* **Prior-art MINOR** — Manannikov (Zenodo 10.5281/zenodo.22946024, 2026-09-25; Q1 only) and Wilson (Zenodo
  10.5281/zenodo.21865132, 2026-07-21; Q3 only) recorded in `research/P05_PRIOR_ART_SEARCH_2026-09-26.md` as
  contemporaneous work on the other MathOverflow questions. Neither concerns Q2.

### Not changed (NITs, recorded for the expert)
* `minimal_independent_check.py`'s closure check lets any mod-3 lane take any role; the Lean/paper step uses fixed
  roles. The looser check is still sufficient for what it claims (reachability) and the Lean proof checks the fixed
  step.
* The formal side requires distinct moduli; MathOverflow writes m_1 < … < m_r. Equivalent.
* N3/81 and M3/325–326 are logically redundant (the step already reaches them); disclosed in the paper.
* Paper Lemma 4.5: "its trace has at least two points" — non-empty suffices.
* Python requirements are version-pinned but not hash-pinned; the gate checks installed versions exactly.
* The Lean and publication workflows trigger on different path sets; each covers its own inputs.
* Scratch paths (`/tmp/...`, `a4/run3/`) cited in the paper/proof as provenance of audit runs are not archived in the
  repository; they are provenance notes, not dependencies of the theorem.
* One OpenAlex citing work of MPS 2009 remains unidentified (rate limit); Semantic Scholar and Crossref show only
  Emanuel 2012. Left for the human bibliographic check (already a HUMAN item in the checklist).

## Residual risks for the human reviewer
* An informal, unindexed answer to Q2 (GitHub/Zenodo) — three people published on the sibling MathOverflow
  questions in 2026. Re-check immediately before any public claim.
* The published MPS 2009 text and MathSciNet were not accessed.
* All reviewers here are AI agents; none replaces the HUMAN items of `research/P05_AUTONOMOUS_HANDOFF_CHECKLIST.md`.

## Addendum (2026-09-27): a second, independent red-team (B)

A parallel red-team B (`research/P05_PREFREEZE_REDTEAM_B_2026-09-27.md`; 78 agents, skeptic-verified, on `e3997fa`)
also found no mathematical error, but it confirmed two MAJOR findings that this report did not have:
* **Prior art.** It found Lyman, Morris and Toomey (2012, Cornell REU report). Their unproved Conjecture 1 (9-6-3 IRDCS
  for every n ≥ 25) implies the headline for n ≥ 25; their computations cover 19–23 and 25–490; and they propose the
  modulus-2/modulus-3 tripling that the N3/M3 recursion realises. It also identified the "unidentified" OpenAlex
  citers as versions of Manannikov's Zenodo deposit.
* **Gate.** Gate step 3 built its 17..100000 and 10^6/10^7 covers from all 622 certificate files. It now builds them
  from the 351 H351 files only.

B also hardened several checkers. For these reasons the freeze recorded at `becc2e9` was superseded; the current
freeze is in `research/P05_EXPERT_REVIEW_PACKET.md` §6–§7.

