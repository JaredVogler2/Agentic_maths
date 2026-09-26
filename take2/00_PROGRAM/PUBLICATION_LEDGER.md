# take2 publication ledger (Prompt2 §14)

**Last updated:** 2026-09-26, about 11:45 UTC. One row per result that might be publishable, even if not on its own.
Labels follow Prompt2 §12–13.

| # | result | take2 ID | novelty | verification | significance | paper potential | missing work |
|---|---|---|---|---|---|---|---|
| L1 | An IRDCS of length n with every modulus >= 4 exists iff n >= 17 (S11); hence Q2 (minimum modulus >= 3 for every n >= 17; iff n = 11 or n >= 17) | T2-R05 | `NOVELTY_REQUIRES_EXPERT_REVIEW` (no prior statement found) | `PROOF_DRAFT` + (H4) `VERIFIED_FINITE_RESULT`; hostile referee: no error | complete answer to a posed MathOverflow question (Tier A for Q2) | short paper (6–10 pp.) | expert review; authorship and AI disclosure; LaTeX manuscript (in progress); DOI certificate archive; optional Lean |
| L2 | Every modulus divisible by 3 for 98 <= n <= 107 and every n >= 109; characterisation "iff n >= 98, n != 108" | T2-R05 | `PARTIAL_PRIOR_ART` (n = 99, 129 and the one-step construction known) | "if": `PROOF_DRAFT`; "only if": solver agreement, DRAT proofs lost | answers MPS Open Problem (3) for k = 3 for all large n | a section of L1's paper | DRAT/LRAT for M3(108) = ∅, or state it as computational |
| L3 | N3 existence set {34, 36..39} ∪ [41, ∞) (no modulus divisible by 3) | T2-R05 | `NOVELTY_REQUIRES_EXPERT_REVIEW` | "if": `PROOF_DRAFT`; "only if": uncertified | Tier E | remark in L1's paper | certificates for non-existence at 11..33, 35, 40 |
| L4 | Runs 9, 6, 3 of consecutive moduli for every n >= 327 (Emanuel's 2011 thesis question §2.4.0.2) | T2-R05 | `NOVELTY_REQUIRES_EXPERT_REVIEW` | `PROOF_DRAFT` | answers a thesis question | remark in L1's paper | confirm the thesis wording |
| L5 | An IRDCS of length 320 with every modulus divisible by 4 | T2-N01 | `POTENTIALLY_NOVEL` (MathOverflow knows only 344) | `VERIFIED_FINITE_RESULT` (2 checkers) | smaller example for MO Q3 | MathOverflow update or remark; stronger if part of an all-n theorem | smaller lengths; minimality would need exhaustive methods |
| L6 | Theorems B, B6, C and the finite range (no three-hit IRDCS for n <= 108/114) of repository P04 | T2-R04 | B, B6, C: `NOVELTY_REQUIRES_EXPERT_REVIEW`; n <= 105 is prior art (Emanuel 2011) | `PROOF_DRAFT` (B6, C computer-assisted); finite range: two MRV implementations | modest (Tier C/E) | Part II of a joint IRDCS paper (human decision) | paper-grade write-up of the B6 certificate; certificates for 106..108 |
| L7 | Repository P03 leaves t = 12 and t = 15 at n = 19 | T2-R03 | technique known (EpsilonPhoenix) | `PROOF_DRAFT`; t = 15 corroborated by SAT (no DRAT) | low alone | only inside a complete n = 19 result (parked) | leaf 11; leaf 16 with alpha(F+) = 3; certificates |
| L8 | New OEIS sequence: number of IRDCS of length n with least modulus >= 3 (n <= 24: 0×10, 2, 0×5, 4, 6, 18, 14, 24, 80, 86, 46) | T2-R05 | no OEIS match (audit, 2026-09-26) | two independent enumerations agree | minor | OEIS submission (human account) | more terms |

Rows for scouted targets (T2-N02 onwards) will be added when they produce results.
