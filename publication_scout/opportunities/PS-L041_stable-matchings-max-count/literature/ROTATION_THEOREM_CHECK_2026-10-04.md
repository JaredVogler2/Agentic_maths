# PS-L041 rotation-theorem dependency check — 2026-10-04

Purpose: close the E1 bibliographic dependency left open by the 2026-10-03 red team for F06/F09. This memo does **not** claim novelty for rotation theory; it identifies the standard theorem used by the project-specific realisation proof.

## Dependency used

The proof in `findings/F09_swap-schedule-search/PROOF_realisation.md` uses one classical structural input:

> Starting from the man-optimal stable matching, every stable matching is obtainable by eliminating exposed rotations; equivalently, stable matchings are in bijection with closed/downward-closed subsets of the rotation poset.

## Source check

The exact dependency is independently identifiable in accessible literature:

1. **Gusfield and Irving (1989), The Stable Marriage Problem: Structure and Algorithms.** Later literature quotes its **Theorem 2.5.7** as giving a one-to-one correspondence between closed subsets of the rotation poset and stable matchings, and states that a stable matching is generated from the man-optimal matching by eliminating the rotations in any compatible order.
2. **Irving and Leather (1986), "The complexity of counting stable marriages", SIAM J. Comput. 15(3):655–667, DOI 10.1137/0215048.** Later sources identify the underlying result as the theorem that every stable matching is obtained by rotation elimination and that stable matchings correspond to downsets of the rotation poset.
3. Modern expositions independently restate the same theorem; e.g. the stable-matching literature uses it as the standard rotation-poset correspondence.

The primary 1986 paper's abstract and bibliographic metadata were located; the exact theorem wording above was verified through multiple later sources that explicitly attribute it to Irving–Leather / Gusfield–Irving. A human expert should still inspect the primary theorem during final bibliographic review.

## Effect on PS-L041

This closes the specific E1 ambiguity in the internal proof audit: the project does **not** need to prove the general rotation-poset correspondence. It is a published input. The new/project-specific burden is narrower:

- prove that for the canonical schedule instance, the only exposed rotations are the scheduled rotations whose steps are minimal outside the current ideal;
- prove the project's precedence poset is exactly the relevant rotation poset for those scheduled rotations;
- count the closed sets / stable matchings of the explicit instances.

Those project-specific statements are proved in `PROOF_realisation.md` and mechanically checked on all four F09 instances plus randomized small schedules. The F09 record lower bounds additionally do not depend on the general realisation theorem because the explicit instances were independently enumerated from the definition of stability.

## Publication wording

Safe:
- "By the classical Irving–Leather / Gusfield–Irving rotation-poset theorem, every stable matching is obtained from the man-optimal matching by eliminating a closed set of rotations."
- "Our contribution is an explicit schedule-to-instance construction and record lower-bound instances, not the general poset-realisation theorem."

Avoid:
- claiming the rotation/downset correspondence as new;
- claiming the exact theorem numbers in Irving–Leather 1986 unless the primary text is checked during final expert review.

**Verdict:** E1 is bibliographically identified and no longer an autonomous proof blocker. Primary-source inspection remains a level-8/human bibliographic task.
