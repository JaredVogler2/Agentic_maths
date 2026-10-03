# PS-L083 deep dive: Thomson problem N = 7 (high-ceiling probe, 2026-10-03)

## 1. Frozen statement
For x = (x_1, ..., x_7) with x_i distinct on S^2 ⊂ R^3, let E(x) = Σ_{i<j} |x_i − x_j|^{-1}. Let P be the regular
pentagonal bipyramid: (0, 0, ±1) and (cos 2πk/5, sin 2πk/5, 0), k = 0..4. The claim to prove is that
E(x) ≥ E(P) for all x, with equality only if x = g(P∘σ) for some g ∈ O(3) and some relabelling σ. A solution is a proof
with a checkable certificate. Partial results would be a certified reduction to a neighbourhood of P, or restricted
classes of configurations.

E(P) = 1/2 + (10√2 + √(50 − 10√5) + √(50 + 10√5))/2 = 14.452977414221342935... (`verification/energy_check.py`).

Verbatim sources: lead TCPE-13: "Prove rigorously (with a checkable certificate) that the pentagonal bipyramid
uniquely minimizes the Coulomb (1/r) energy of 7 points on the unit sphere."

Openness in print, implicit only:
- Schwartz, arXiv:1001.3702v5, p. 2: "There are certain values of n where the minimal configuration is rigorously
  known for all the power laws", followed by n = 2, 3, 4, 6, 12; and "The case n = 5 is conspicuously absent from the
  above list of known results."
- Schwartz, arXiv:2301.05090v4 (2026-09-28), p. 2: "The cases N = 4, 6, 12 are well understood ... The case N = 5 has
  been notoriously intractable."
- Kryvonos-Liehr-Taylor, arXiv:2609.22077v1, Table 1, "Known globally minimizing configurations on S2": N = 2, 3, 4,
  5, 6, 12.

No source we read poses N = 7 verbatim as an open problem. For the log energy, Armentano et al. (arXiv:2502.10152,
abstract) state it as a conjecture.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | Thomson 1904 and Melnyk-Knop-Smith 1977, as cited by S1/S2 (not read) | numerical PBP minimiser, long known |
| strongest current work | yes | S4 `huwngtran/thomson-n7-lean` README (raw, 2026-10-03); S5 Vals AI blog (summary) | **full Lean 4 proof of the frozen statement, snapshot 2026-09-27, unrefereed** |
| papers citing the strongest work | yes | Semantic Scholar citations of arXiv:2301.05090 (1: S3); OpenAlex blocked (rate limit) | S3 (N = 8) is the only citer |
| exact equations / distinctive numbers searched | yes | "14.452977414", "pentagonal bipyramid" on arXiv; Wikipedia table | values match; Wikipedia cites the S4 claim |
| equivalent formulations / older terminology | yes | "seven points" + sphere + energy (arXiv); log / Fekete version | S7 (log conjecture), S6 (log and s = 2 Lean proofs) |
| recent preprints (last 24 months) | yes | arXiv API title/abstract queries (2026-10-03) | S3 (2026-09-18); no arXiv preprint of S4 found |
| theses / dissertations | no | not searched (moot after the collision) | — |
| code and data repositories | yes | GitHub via web search (API blocked) | S4, S6, S9 (`Thomson-N-8-Warrant`) |
| author pages / errata | partly | arXiv v4 comment of S1 | S1 v4 (2026-09-28) is a referee revision; no N = 7 content |
| negative results that could rule out the idea | yes | own probe F03 | brute B&B for N = 7 needs at least about 2e13 boxes |
| source that poses the question verbatim (quote it) | yes | §1 above | implicit only (lists of known cases) |
| competition: forums, AI-contribution pages, AI-assisted preprints (date checked) | yes, 2026-10-03 | Vals AI blog; news (KuCoin, Startup Fortune, AlphaSignal, Digg); S6 | **AI-agent activity: S4 (Claude Sonnet 5.5 agents) and S6 (AI models directed by the owner); both public** |
| "assume it is already solved" | yes | S3 intro, S4 README, S6 README | it is claimed solved (S4), in Lean |

Openness label: `PRIOR_ART_COLLISION` (as of 2026-10-03).

Answers to the probe's specific questions:
- N = 6 Coulomb is rigorous: Yudin (1992) and Cohn-Kumar universal optimality (2007), as stated in S1-S3.
  Kolushov-Yudin (1997) treats the log octahedron. Andreev (1996) is the icosahedron (N = 12), not N = 6.
- N = 7 is claimed by S4 (Coulomb), and by S6 (log and s = 2).
- N = 8 log and Coulomb are proved by S3 (Lean-verified).

## 3. Feasibility pilot
- `verification/energy_check.py`: 41/41 checks pass in about 1 s. `verification/crosscheck_fd.py`: 2/2 pass. See F02.
- `work/A1_branch_and_bound/`: N = 4 closes at about 1e6 boxes; Knuth estimates give at least about 2e13 boxes for
  N = 7. See F03.
- `work/A2_local_convexity/`: certified convexity box r = 1.2e-5 around the PBP.

## 4. Scores (0–5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 0 | S4 claims a full machine-checked proof of the frozen statement (2026-09-27). |
| Significance / impact if correct | 4 | Classical open case (S1-S3 list only N ≤ 6, 12), but the value is now taken. |
| Agent comparative advantage | 0 | An agent team already used the decisive method (S3-style SDP certificates + Lean). |
| Verification strength | 5 | Lean kernel plus exact certificates (S4); our local checks are ball-arithmetic. |
| Compute feasibility | 1 (B&B) / 4 (SDP route, per S4's 15 h) | F03 estimate; S4 README. |
| Data accessibility | 5 | synthetic. |
| Time to first falsifiable result | 5 | the verifier ran in about 1 s. |
| Path to minimum publishable unit | 0 | every stepping stone is subsumed by S4/S6. |
| Prior-art saturation risk (5 = low) | 0 | three public AI-assisted N = 7 / N = 8 efforts in two weeks. |
| Venue fit | 1 | only as an independent verification note, which is not our result to publish. |
| Reproducibility | 5 | one-command scripts. |
| Human-expert dependency (5 = low) | 4 | — |

Lead class: exact finite determination by computer-assisted proof. Gates for track P fail (advantage 0).

## 5. Decision
Gates: safety pass; data ethics n/a; IP n/a; licenses n/a.
High-ceiling test: significance 4, but the problem is no longer open in practice. Remove it from the shortlist.
**KILL**: kill criterion (1) is triggered (a public proof exists), and so is criterion (2) (brute B&B floor above
1e12 boxes). Revive only if S4 is refuted.
Residual side question (needs its own §8.1 gate): for which Riesz s is the PBP the global N = 7 minimiser? It is a
saddle for s > 2 (F02), and S4/S6 cover s = 0, 1, 2. The tooling exists publicly, so competition would be high.
