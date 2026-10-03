# F02 van den Berg–Ermakov 1996 bound reproduced exactly: their method gives p_c^site(Z^2) ≥ 0.5560829132

Opportunity: PS-L046 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
The finite computation behind van den Berg & Ermakov (Random Struct. Alg. 8 (1996) 199–212, Theorem 2.1) has been
reproduced in exact rational arithmetic:
* Their mixture μ̂ (Prop. 2.10), at p = 0.444, reproduces all 13 table entries (μ̂(A) and π_0.556(A)) to the 6
  printed digits. Example: A1∪A2 gives 0.803026 against 0.802864.
* An independent brute force of their Prop. 2.6 covers both local configurations (Fig. 2a/2b), all 48 conditioning
  events E ∈ M and all 18 non-trivial up-sets, which is 1728 inequalities. It enumerates the 4^8 ε-assignments
  exactly. The critical p is the same as for μ̂: **p* ∈ [0.4439170867, 0.4439170868]**, so their method yields
  exactly **p_c ≥ 0.5560829132**. This confirms their Remark (ii) that checking the 1248 inequalities cannot beat
  μ̂. The worst case is configuration I, E = {ε(d) = lo, η(b1) = η(b3) = 0}, with up-set A1∪A2.

## Evidence
`work/A0_reproduce_vdbe.py` → `work/A0_reproduce_vdbe.out` (runtime about 1 min). `work/common.py` holds the
ε-adjacency derived from the edge list of L in S1 §2.2. The formulas in eq. (2.6)–(2.10) were reconstructed because
the OCR'd thesis text garbles the column-vector notation, and were re-derived from the definitions.

## Verification
The two computations share only `common.eta`; one uses the closed-form mixture, the other a brute-force enumeration.
The grid scan for p in [0.400, 0.500] confirms that the success set is the interval p ≥ p*, so the bisection is
valid. Negative control: deleting L's diagonals makes the check fail at p = 0.444, with slack −0.0657
(`work/neg_control_eta.out`).

## Novelty
Novelty class: reproduction (baseline), not a new result.

## Caveats and open questions
The ε-labelling conventions ('lo' = only the lower copy open) were reconstructed from the figures. Their consistency
is confirmed by the exact match of all 13 table entries.

## Provenance
PS-L046 session, 2026-10-03. Run `cd work && python3 A0_reproduce_vdbe.py`. Private.

## Promotion
Not promoted.
