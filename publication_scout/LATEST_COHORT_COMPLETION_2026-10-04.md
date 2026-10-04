# Latest discovery cohort completion sweep — 2026-10-04

Scope: PS-L108 through PS-L119. This intentionally covers more than ten IDs because PS-L109/110 are intake/feeders without full opportunity cards; it guarantees the user's "most recently added 10" are all covered.

## Decisions

| ID | outcome this sweep | terminal? | next falsifiable gate |
|---|---|---:|---|
| PS-L108 | PRIOR-ART UPDATE: September 2026 Shou–Gorshkov gives an explicit finite-dimensional constructive von Neumann MOE violation, invalidating the recorded "no practical explicit pair" premise. Retain only the smallest-output-dimension target, which QIQCOP still records open. | original target killed | derive exact output dimension of the new construction and compare to 183 threshold; only continue if it improves/bounds d_min |
| PS-L109 | feeder remains parked pending audit of claimed 2026 universal parent result | yes for current formulation | revive only after primary-source contradiction/gap |
| PS-L110 | feeder only; no source-backed finite theorem target was promoted | yes | require primary-source finite CMT benchmark theorem with exact validation |
| PS-L111 | singleton-collapse proof independently re-read/rederived; proof is internally valid under the stated Doty–Zhu subset-atomic axioms. Promote proof evidence, but novelty still needs specialist forward-citation audit. | no | forward-citation audit + independent human/specialist proof review; then complexity classification |
| PS-L112 | GAD baseline remains valid; random two-copy negatives cannot prove additivity. QIQCOP still records general qubit-channel MOE additivity open. | no | interval-certified global two-copy optimization on a nonunital low-Kraus family |
| PS-L113 | exact-rank target remains [21,26] per recorded audit; heuristic failure at rank 25 is non-evidence. | no | reproduce published rank-26 decomposition exactly before rank-25 search |
| PS-L114 | prior-art collision (<32 AND target already beaten by 28/29-AND circuits). | yes: KILL | none unless a fresh exact lower-bound question is sourced |
| PS-L115 | baseline valid, but July/September 2026 DNR theory now proves strong approximation hardness for general/1-source settings; do not frame generic hardness as novel. | no | restrict to exact integrality-gap extremizers for the specific relaxation; enumerate small graphs |
| PS-L116 | no theorem yet; finite-dimensional counterexample route cannot be claimed until Appendix A hypotheses are reconstructed exactly. | parked | exact hypothesis import, then symbolic 2x2/4x4 classification |
| PS-L117 | prior-art saturation already established. | yes: PARK | explicit source-stated finite unsolved classification only |
| PS-L118 | empirical engineering gap, not theorem-shaped. | yes: PARK | finite minimax/identifiability statement + public benchmark |
| PS-L119 | standard 2x2 non-Hermitian laser algebra saturated; no sharp >=3-mode open statement found in current record. | yes: PARK | explicit primary-source >=3-mode classification problem |

## Independent proof reproduction: PS-L111 F01
Re-derived the collapse map without relying on the existing prose. Given a subset-atomic witness D over atom set Delta and nonempty Delta' subset Delta, choose A0 in Delta'. Define T on atom basis vectors by T(e_A)=e_A for retained A and T(e_B)=2e_A0 for omitted B. For every species composition d_S set d'_S=T(d_S). Reaction conservation is preserved by linearity. Retained atomic species remain unit vectors; omitted atomic species become size-2 molecules; old molecules cannot decrease total atom count; and each retained atom's required occurrence survives. Thus every nonempty subset Delta' is a valid atom set. Taking a singleton gives the claimed collapse. Conversely a singleton witness is already a subset-atomic witness.

The singleton characterization follows: for candidate atom A, a one-column integer composition vector d must satisfy M d=0, d_A=1 and d_S>=2 for S!=A. When there is at least one nonatom species, its coefficient >=2 supplies the required occurrence of A.

Verdict: **independent proof reproduction PASS** for the structural theorem as stated. This does not establish literature novelty or NP-hardness.

## Freshness corrections
- QIQCOP (Sep 2026) still lists minimum-output-entropy additivity for arbitrary qubit channels as unsolved.
- QIQCOP (Sep 2026) lists smallest output dimension for von Neumann MOE nonadditivity as unsolved, with historical ensemble threshold <=183.
- Shou–Gorshkov (arXiv:2609.23946, Sep 20 2026) supplies an explicit finite-dimensional constructive von Neumann MOE violation, colliding with PS-L108's companion constructive target.
- Wallisch et al. (arXiv:2607.07600, Jul 2026) prove APX-hardness for 1-DNR and O(sqrt(n)) approximation for uniform resistances; generic DNR hardness is not available novelty for PS-L115.

## Portfolio conclusion
Three routes are terminal for their present statements (PS-L114 kill; PS-L117/118 park), PS-L108's original constructive target is killed by new prior art but its dimension-threshold subproblem survives, PS-L109/110 remain unpromoted feeders, PS-L116/119 should not consume compute without source-fidelity gates, and PS-L111/112/113/115 remain the executable research core.

No external contact. No invention disclosure.
