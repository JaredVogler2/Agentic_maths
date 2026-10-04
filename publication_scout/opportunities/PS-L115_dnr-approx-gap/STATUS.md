# STATUS
Level 2. REPRODUCED_BASELINE / active.

Exact integer spanning-tree evaluator implemented. Cycle family closed form proved and independently reproduced n=3..10. Next: enumerate nonisomorphic small graphs, solve splittable quadratic relaxation, mine exact integrality-gap extremizers, then infer/prove a parametric family.


## 2026-10-04 freshness correction
Wallisch et al. (arXiv:2607.07600) now prove APX-hardness for 1-DNR and an O(sqrt(n)) approximation for uniform resistances; September 2026 grid work also closes generic grid NP-hardness. Therefore generic 1-DNR/grid hardness is excluded from novelty. The surviving target is specifically **exact extremal integrality gaps for the chosen splittable quadratic relaxation**, with a certified parametric family if one exists.


## 2026-10-04 F02 — explicit gap family
Exact rational graph mining found a K_{2,2}-core family G_k with k leaves attached to the nonroot core vertex. A direct proof gives
OPT_tree=(k+2)(2k+3), OPT_split=k^2+5k+5,
so the splittable quadratic/electrical-flow relaxation has integrality gap tending to **2** from below. Exact checks k=0..8 agree. Promote to Level 3 PROOF_DRAFT, conditional on a full-text novelty check against Wallisch et al. 2026 and Gupta et al. 2022; abstract/search-level checks found their approximation/hardness results but did not expose this explicit gap-2 family.


## 2026-10-04 constraint-for-constraint audit — broad gap target COLLIDES
Full formulation comparison with Gupta et al. establishes that our exact rational `OPT_split` is their P2 flow relaxation exactly: minimize f^T R f subject to Bf=b after dropping P0's acyclic-support constraint. Our unit instances simply set R=I and nonroot demands to one.

Gupta et al. already state a Theta(Delta) separation between optimal tree energy and P2 on general graphs, with Delta potentially linear in n. Therefore neither the gap-2 family nor a generalized Omega(n) family is novel in asymptotic order. Preserve them as exact verification/examples, but **withdraw the broad integrality-gap novelty promotion**.

Wallisch et al.'s 2026 O(sqrt(n)) result concerns approximating the 1-DNR/confluent-flow problem itself for uniform resistances. It does not upper-bound the P2 integrality gap and is compatible with Gupta's linear general-graph separation.

Status returns to Level 2 REPRODUCED_BASELINE for the broad claim. Surviving research target: exact extremal characterization on a sharply restricted graph family, only after reconstructing Gupta's original Theta(Delta) example side-by-side.


## 2026-10-04 fixed-(n,Delta) completion
Exact enumeration through n=6 plus a complete 31,744-graph n=7 degree-(n-2)-hub slice was performed. The initial H(1,m) extremal conjecture is falsified at n=7. The maximizing n=7 slice graph is nevertheless H(k,m) with k=2,m=3, ratio 29/17. General exact formulas are T=2k^2+7k+m+4 and P2=3k+2+m+2(k+1)^2/m. Optimizing within H at fixed n favors balanced k,m and gives Theta(n), matching Gupta's known Theta(Delta) order. Verdict: no publication-grade novelty established; keep PS-L115 at Level 2 only for the narrower exact fixed-(n,Delta) extremal characterization. Broad gap target closed by prior art.
