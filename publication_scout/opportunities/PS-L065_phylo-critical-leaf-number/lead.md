# PS-L065 lead record (copied from raw_leads.json on 2026-10-03)

- **title**: Phylogenetics: the critical leaf number n_r for defining every binary phylogenetic tree with ceil((n-3)/(r-1)) convex r-state characters, for r = 6, 7 (known: n_2=3, n_3=8, n_4=13, n_5=16)
- **field**: Mathematical phylogenetics (computational biology)
- **question**: Determine n_6 (and n_7): the least n such that every unrooted binary phylogenetic tree with n' >= n leaves is defined (uniquely displayed) by some set of ceil((n'-3)/(r-1)) convex r-state characters. Long and Wang (arXiv Aug 2025) settled n_5 = 16 and state minimal thresholds n_r 'remain largely unknown'. Computational targets: (i) find the largest n for which some tree is not definable with the minimum number of 6-state characters (explicit witness trees; lower bound on n_6); (ii) verify definability for all trees in the base-case window needed by an inductive argument (upper bound).
- **strongest_known_result**: n_2 = 3 (Buneman), n_3 = 8, n_4 = 13 (Bordewich-Semple 2015), n_5 = 16 (Long-Wang 2025, by induction with hand-verified base cases n = 16..19). General lower bound |C| >= ceil((n-3)/(r-1)) (Semple-Steel).
- **why_maybe_unresolved**: Proofs so far are hand case analyses with growing base cases; no computational search reported in the 2025 paper. The sequence 3, 8, 13, 16 suggests no obvious formula; r = 6 base cases probably exceed hand-checkable size.
- **agent_advantage**: Discovery expensive, verification cheap: a definability certificate for a tree is an explicit set of convex characters, and uniqueness can be checked by a SAT/ILP query 'is there another binary tree displaying all characters' (UNSAT certificate via DRAT) or by known characterizations (e.g., cluster/quartet closure). Non-definability witnesses need exhaustive search over character sets for one tree, which is a finite SAT problem. Exhaustive enumeration of trees up to symmetry for n ~ 20 is heavy but shardable; the 2025 Kelk et al. paper shows the community accepts computer-supported case analysis.
- **minimal_publishable_improvement**: Exact value of n_6 with computer-assisted proof (or tight bounds plus witnesses); Advances in Applied Mathematics / J. Math. Biol. / Bull. Math. Biol. / SIAM J. Discrete Math.
- **verification_route**: Definition-level checker of convexity and display; SAT encoding of 'unique tree' with DRAT certificates; second implementation via quartet-closure; negative controls on known n_5 = 16 boundary (must reproduce: some 15-leaf tree not definable by ceil(12/4) = 3 five-state characters).
- **compute_scale**: Medium: number of unrooted binary tree shapes up to ~20 leaves is modest (thousands-to-hundreds-of-thousands of shapes), but per-tree searches may be expensive.
- **literature_saturation**: Low: small community (Semple, Steel, Bordewich, Long, Wang).
- **competition_2024_2026**: Checked 2026-10-02: Long-Wang Aug 2025; no r = 6 paper found in a quick search.
- **reasons_to_reject_quickly**: Inductive step for r = 6 may need new insight beyond base cases; definability check may be computationally harder than expected; niche impact.
- **scout_promise**: 4

Sources listed by the scout:
- Long Y., Wang T. 'Defining a phylogenetic tree with the minimum number of small-state characters', arXiv:2508.15533 (Aug 2025), preprint (https://arxiv.org/html/2508.15533v1; full text (HTML; fetch summaries; conclusion section truncated in fetch); 2026-10-02)
- Bordewich M., Semple C. (2015) result n_4 = 13 and asymptotic tightness of the Semple-Steel bound, as cited in Long-Wang 2025 (original not opened: UNVERIFIED_FROM_MEMORY beyond the citation) (https://arxiv.org/html/2508.15533v1; citation only (secondary); 2026-10-02)
- Forte L., van Iersel L., Kelk S., Meuwese R. 'Computational support for case-heavy proofs in mathematical phylogenetics', arXiv:2512.16691 (Dec 2025), preprint (methodological precedent) (https://arxiv.org/abs/2512.16691v1; abstract; 2026-10-02)

Update 2026-10-03: the scout missed Li & Long, arXiv:2606.06905 (Jun 2026), which proves 3r+1 <= n_r <= O(r log r) and conjectures n_r = 3r+1 (see literature/SOURCES.md).
