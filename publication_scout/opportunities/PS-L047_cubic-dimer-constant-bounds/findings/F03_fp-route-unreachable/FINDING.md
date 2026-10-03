# F03 Heuristic: FP-type transfer-matrix lower bounds need slab thickness ≥ 7–9 to reach 0.441075

Opportunity: PS-L047 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
(Floating-point, heuristic.) As the second-direction sizes u, s, v → ∞, FP Theorem 6.6 tends to the family limit
L(p,q) = [h̆(p+2q) − h̆(2q)]/p, with h̆(k) the entropy per unit length of the periodic slab T(k)×Z cut by transfer.
From the certified β~ values: h̆(2) ≈ 1.02333 (converged to ~1e-3), h̆(4) ≈ 1.786 (even b = 4,6) to 1.821 (odd b = 5,7; differences still increasing),
L(2,1) ≈ 0.381–0.43; other families with p+2q ≤ 6 come out lower, though their h̆(k ≥ 5) estimates use b ≤ 5 and
are unreliable. Fitting h̆(k) ≈ kλ + c/k on k = 2, 4 gives c ≈ 0.23–0.35;
with λ ∈ {0.44715, 0.44988}, L(p,q) > 0.441075 first happens at slab thickness p+2q = 7–9, which needs β~(A,b) for
A ≥ 7 and b of comparable size: ≥ 2^49 transfer states before symmetry reduction, about 10^7 times the largest
computation in the literature (He 2026, (5,5), 16.5 h). The discriminating targets 0.44715 / 0.44988 are further out.

## Evidence
`work/A1_fp_transfer/extrapolate.py` → `work/A1_fp_transfer/extrapolate.out`.

## Verification
None beyond the certified inputs; the ansatz is unproved (it is the expected form for a critical-type surface free
energy, but the 3D dimer slab exponent is not established). Treat as an order-of-magnitude feasibility argument.

## Novelty
Novelty class (§10): none claimed (feasibility analysis). Consistent with FP 2005 §8 ("a weak lower bound") and He
2026 §1 ("further upscaling remains computationally prohibitive").

## Caveats and open questions
Symmetry compression (group order ≤ 8ab·2) gains at most ~2^10, not 2^24. A different comparison inequality (e.g.
lower bounds from He's diagonal layers) is not covered by this estimate.

## Provenance
PS-L047 deep-dive agent, run claude/jolly-faraday-hmxakl wave 2, 2026-10-03. Reproduce:
`cd work/A1_fp_transfer && python3 extrapolate.py`. Disclosure status: private.

## Promotion
Not promoted.
