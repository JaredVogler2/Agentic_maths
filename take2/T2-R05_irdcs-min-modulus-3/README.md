# T2-R05 — IRDCS of every length n >= 17 with minimum modulus >= 3 (repository P05, MathOverflow Q2)

**take2 ID:** T2-R05 (= repository P05). **Queue:** `ACTIVE_PUBLICATION_WORKFLOW` (recommended by the audit of 2026-09-26).
take2 took over the publication workflow on 2026-09-26. The repository P05 session (branch
`claude/optimistic-euler-em45dv`) has been dormant since 2026-09-24, and its branch is merged. take2 does not edit
anything outside `take2/`.

## Frozen problem statement
An IRDCS of length n is a finite set of congruences x = a_i (mod m_i) with pairwise distinct moduli m_i >= 2 such that
every x in [1, n] satisfies exactly one congruence and every congruence is satisfied by at least two integers of
[1, n] (Myerson-Poon-Simpson, Discrete Math. 309 (2009)). **Q2** (G. Myerson, MathOverflow 462981, answer 499017): is
there, for every n >= 17, an IRDCS of length n with minimum modulus m_1 >= 3? The question was still open on
MathOverflow on 2026-09-26.

## Status and labels (details in `AUDIT.md`)
| result | label |
|---|---|
| Main Theorem (repository): yes for every n >= 17, conditional on 351 certificates (H) (`research/P05_PROOF.md`) | `PROOF_DRAFT`; take2 recommends `READY_FOR_EXPERT_REVIEW`. Novelty `NO_PRIOR_ART_FOUND` (2026-09-26), hence `NOVELTY_REQUIRES_EXPERT_REVIEW` |
| (H): 351 certificate files, manifest `f0768e6c...ee6f8b` | `VERIFIED_FINITE_RESULT`, re-verified 2026-09-26 by four checkers |
| Every modulus divisible by 3 for 98..107 and all n >= 109 | `PROOF_DRAFT`; partial prior art (n = 99, 129 were known) |
| Characterisation "every modulus divisible by 3 iff n >= 98, n != 108" | `CONJECTURE`-grade. n = 108 rests only on solver agreement, with no archived certificate |
| **take2 S11:** every modulus >= 4 for every n >= 17 (both lanes mod 2 lifted from the N3 and M3 families, plus 8 new certificates in `cert_m4/`) | `PROOF_DRAFT` (take2, needs an independent audit); `NOVELTY_REQUIRES_EXPERT_REVIEW` |

Bottleneck: human-gated publication steps. These are expert review (G. Myerson), the authorship and AI-disclosure
decision, and a real manuscript. Secondary: certification of the n = 108 non-existence.

## Files
| file | contents |
|---|---|
| `AUDIT.md` | full take2 audit (Prompt2 §21): file map, labels, reproducibility, issues, literature (dated URLs), publishable parts, bottleneck, expected return, next steps |
| `t2r05_independent_check.py` | take2's from-the-definition checker of all 622 certificates, the (H) and M3 manifests, and the fixed-rule construction from the (H) files only (standard library) |
| `t2r05_m3_lanes.c`, `t2r05_m3_lanes_L30.log` | SAT-free enumerator of all IRDCS of length L <= 30 (counts equal OEIS A123298) and the resulting M3(n) = empty decisions for n <= 90 |
| `t2r05_min_modulus4_pilot.py` | Lemma E construction check for n in [196, 3000] and the CP-SAT search that produced `cert_m4/` |
| `cert_m4/nNNNN.json` | 8 certificates (n = 20, 22, 37, 79, 98, 104, 133, 190) with every modulus >= 4, accepted by the repository's C, Python and Rust verifiers with `--min-modulus 4` |
