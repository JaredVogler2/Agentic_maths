# P05 autonomous handoff checklist

Goal: after all AUTONOMOUS items are PASS, the only substantive next step is independent human expert review.

## AUTONOMOUS
- [x] Freeze headline theorem: P(n) exists for every n>=17.
- [x] Separate optional stronger M3 characterization from headline dependency.
- [x] Identify exact finite dependency H: 351 certificates.
- [x] Provide verifier-independent specification/pseudocode for H.
- [x] SHA-256 manifest exists for base corpus; H is a documented subset.
- [x] Multiple verifier implementations exist (Python/C/Rust).
- [x] Clean-clone regeneration evidence exists.
- [x] Adversarial proof audits exist for lemmas, thresholds and hidden assumptions.
- [x] One-command publication verifier added.
- [x] One-command publication verifier green in GitHub Actions after clean checkout (run 36264678503 on main @ bf3db4a01358e14ed13df10e2532f21326a21a08, 2026-09-26).
- [x] Add a minimal H-only SHA-256 manifest (avoid requiring all 622 exploratory bases).
- [x] Make CI check exactly H separately from the larger 622-base corpus.
- [x] Final manuscript consistency pass for the headline theorem: remove stale candidate/conditional wording where H is verified; retain pending-human-review language.
- [x] Final prior-art matrix with closest theorem/result and exact delta.
- [x] Freeze repository commit/release identifier in expert packet (bf3db4a01358e14ed13df10e2532f21326a21a08; H351 manifest unchanged since).
- [x] Update expert packet with one-command command and CI run ID.
- [x] Final autonomous red-team: attempt to falsify proof from scratch without reading existing audits first.
- [x] (Optional, beyond the handoff condition) Lean 4 formal proof of the Main Theorem including H351, kernel-checked, standard axioms only (`lean/P05/`, `research/P05_LEAN_FORMALISATION_2026-09-26.md`).

## HUMAN / EXTERNAL ONLY
- [ ] Covering-systems/IRDCS expert reads proof and tries to falsify it.
- [ ] Expert checks MathSciNet/zbMATH or equivalent specialist bibliography for missed prior art.
- [ ] Ideally one human independently implements/checks H or samples certificates.
- [ ] Human decides authorship/AI disclosure, venue, and submission.

## Handoff condition
When every AUTONOMOUS box is checked, repository status becomes:
EXPERT_REVIEW_READY — not yet PUBLICLY ESTABLISHED and not yet priority-confirmed.

## Status (2026-09-26 scheduled run)
All AUTONOMOUS items are checked. Repository status: **EXPERT_REVIEW_READY** — not publicly established, not priority-confirmed. Only the HUMAN / EXTERNAL items remain.
