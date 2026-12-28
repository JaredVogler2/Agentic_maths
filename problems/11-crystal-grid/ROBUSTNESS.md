# Stability under a bounded local energy correction

**28 December 2026 UTC · Proposed corollary.** See [Section 8 of the review draft](crystal.pdf) for the proof, [the program](scripts/blocks.py) and [its output](results/blocks.txt) for the finite checks. The argument depends on the [all-period certificate](GLOBAL.md).

For the same feasible configurations, add an energy at each grid site including vacancies. Use the same function everywhere, with inputs the species or vacancy labels within 16 grid steps in maximum norm. If its range has width at most **10⁻¹⁰ eV**, the periodic minimizers remain exactly the translates of the reference. Their advantage over every other placement still exceeds **0.0037125 eV per period cell**.

The issue is that a fixed change at each site could overwhelm a fixed gap as the period grows. Here the terms cancel on every block that sees just one translate. Let Δ be the original total energy excess in eV and D the failed signed shifts in the paper. Partition into four-step cubes, counting their origins modulo the period subgroup.

1. There are at most D adjacent pairs of different block patterns, counting each positive direction once. At most 125D blocks see such a difference within two blocks. Everywhere else the comparison of range seven folds exactly by residue.
2. The folded costs charge over 0.01 eV for each disallowed residue pair that survives hard exclusions. For identical species the two ordered starts each carry half the charge. Reference pairs have been removed from this test. At most K = 125D + 100Δ blocks can be irregular or contain a charged pair.
3. Give cations weight two and oxygen weight one. Uncharged regular blocks have score at most seven. Only translates attain seven. The mean is seven by stoichiometry and the absolute maximum is 128, so at most 121K other blocks can have a deficit. This leaves at most 122K possible failures in total.
4. Remove also the at most 729D blocks with a nonconstant radius-four neighborhood. The remaining block sums are unchanged relative to the reference, even when the local function distinguishes orientations. The change in the energy difference is at most 64 × 10⁻¹⁰ (122K + 729D) eV. Using D ≤ 12Δ/0.00495 makes this less than a quarter of Δ for every nontranslate.

The bound is sufficient. It gives no tolerance for changing the exclusion rules, continuous motion, or the infinite-range Coulomb interaction. Its small magnitude prevents a claim of empirical parameter stability.
