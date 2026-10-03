# F03 For n = 1 the ordering holds for every k >= 2 and every G (proof sketch); failures start at n = 2

Opportunity: PS-L021 · Date found: 2026-10-02 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
For W_1 = (W_0 + V − U)^+ with any W_0 >= 0 independent of (U, V) (in particular W_0 = 0), any service law G with
finite k-th moment, k >= 2, and every F in P_2(1, c², [0, M]) with M > 1 + c²:
E[W_1(F_u,G)^k] <= E[W_1(F,G)^k] <= E[W_1(F_0,G)^k]. Consequently, replacing the law of the *last* interarrival time
alone by F_0 (F_u) can only increase (decrease) E[W_n^k] for every n. Status: written proof sketch (agent), not
expert-checked.

## Evidence
Proof in `../../work/A3_theory/NOTES.md` §1: φ(u) = E[((W_0+V−u)^+)^k] has φ'' = k(k−1)E[((W_0+V−u)^+)^{k−2}]
nonincreasing, so φ − q (q the quadratic touching φ at the support of F_0, resp. F_u) has a fixed sign on [0, M] by
Rolle plus concavity of φ'. Consistent with computation: 0 violations at n = 1 in ~12 000 random float instances
(`work/A1_exact_lindley/screen*.txt`) and the exact n = 1 negative controls in `verification/verify_transient.out`.

## Verification
Only the agent's own reasoning plus the numerical consistency above. Needs a human check.

## Novelty
Almost certainly classical (Tchebycheff-system / 3-convex-order arguments, Karlin & Studden 1966 — exact reference
UNVERIFIED_FROM_MEMORY); recorded here because it pins down where display (1) breaks (n = 2, first-step coordinate).

## Caveats and open questions
The "last coordinate" monotonicity does not extend to earlier coordinates (see F01 and A3 §2); this is precisely the
Lemma 5 defect named in the 2022 correction.

## Provenance
Agent session 2026-10-02 (PS-L021).

## Promotion
Not promoted.
