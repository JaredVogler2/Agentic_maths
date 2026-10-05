# PS-L111 contribution harvest — 2026-10-05

Status: **proposed result pending independent human proof review and bibliographic confirmation.** Nothing in this file claims publication, peer review, or public priority.

The goal is to prevent salami-slicing and keep the strongest publishable unit centered on the current canonical F04 result.

| # | Contribution | Evidence | Internal label | Standalone? | Disposition |
|---|---|---|---|---|---|
| H1 | **Unrestricted SUBSET-ATOMIC is NP-complete.** Direct reduction from MONOTONE-1-IN-3-SAT; unintended atom sets are excluded by twin isomerizations. | `findings/F04_monotone_1in3_np_completeness/THEOREM.md`, `RED_TEAM.md`, `STATEMENT_FIDELITY.md`, `verification/`, `manuscript/MANUSCRIPT.md` | candidate theorem, internally proof-adequate / novelty re-audited | **Yes** | **Headline.** This is the paper thesis. |
| S1 | **Strong NP-completeness strengthening** under the same concise numeric-encoding convention used by Doty–Zhu. All reduction coefficients are bounded by 7. | F04 theorem + source encoding discussion | strengthening of H1 | **No** | State as a corollary/strengthening of H1, with conservative wording until a specialist checks the encoding convention. |
| S2 | **Atom-set contraction / singleton-collapse theorem:** a valid subset-atomic witness can be contracted to every nonempty subset of its atom set. | `findings/F01_singleton-collapse/THEOREM.md`, red team, random check | separate structural theorem | Maybe | Include as an optional structural section/appendix if it improves the paper. Do not let it obscure the direct F04 hardness proof, which is independent of S2. |
| S3 | **Fixed-parameter tractability by number of species** from singleton collapse plus fixed-dimensional ILP. | `findings/F03_species_parameter_fpt.md`, hostile audit | consequence of S2 | No for this package | Mention only if concise and fully sourced. A separate paper would require its own novelty case; do not split merely to multiply publications. |

## Canonical paper shape

1. Doty–Zhu definitions and Conjecture 26.
2. Twin-exclusion lemma.
3. Direct MONOTONE-1-IN-3-SAT reduction.
4. NP-completeness theorem.
5. Strong-NP-completeness strengthening, explicitly tied to the source encoding convention.
6. Optional short structural section on singleton collapse/FPT only if the expert thinks it improves the note.
7. Verification/reproducibility statement and limitations.
8. AI/provenance disclosure consistent with the target venue.

## Not part of the headline

- The superseded X3C/RX3C reduction route.
- A claim that the singleton-collapse theorem itself resolves Conjecture 26.
- Any statement that this result is already known to be the first proof.
- Any claim of peer review or independent human verification.
- Any patent/invention claim; this is Track P pure/theoretical research.

## Promotion rule

The publication unit is H1 plus its direct strengthening S1. S2/S3 are supporting or optional material. External wording remains “proposed result pending independent review” until a specialist has checked both the proof and the post-2018 citation graph.
