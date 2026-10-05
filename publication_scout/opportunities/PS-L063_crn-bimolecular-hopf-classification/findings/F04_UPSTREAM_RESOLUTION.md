# F04 — upstream supplement resolves the 19-network blocker
Direct inspection of balazsboros/reaction_networks/3species_4reactions shows its CSV is explicitly the 86 networks admitting nondegenerate Hopf plus the single exceptional degenerate-Hopf network. It is NOT the 19 Remark-4.8 networks where nondegenerate Hopf is ruled out but imaginary eigenvalues/degenerate periodic behavior remain possible.

Therefore the prior attempt to recover the 19 by filtering Hopf_86_plus_1.csv was structurally impossible. This is a category mismatch, not missing metadata.

New executable route: reconstruct the full Section-4 enumeration/classification from s3r4.nb or equivalent symbolic conditions, retain networks satisfying imaginary-pair feasibility while failing the nondegenerate-Hopf conditions, quotient by the paper's dynamic equivalence, and verify the resulting count is exactly 19 with 15 nondegenerate/4 degenerate. Only then analyze the residue.

This reopens PS-L063: source blocker -> reconstruction problem.