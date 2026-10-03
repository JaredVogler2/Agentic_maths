# PS-L075 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (run claude/jolly-faraday-7qhvlh, deep-dive agent)
- Did: created the folder; read S1 (SoCG 2023), S2 (arXiv full version), S3 (Pchelina thesis: Ch. 3, Sec. 3.6, App.
  3.B, Sec. 5.1), S4 (2026 survey), S5 (Fernique 2022 + ancillary lower_bound.sage), S7 (Fernique 2025 survey); forward
  citations (Semantic Scholar, OpenAlex), arXiv-by-date and extended web searches; wrote the novelty gate before compute.
  Cloned the authors' repository (commit 9c0e7249; not copied, fetch script + hashes). Ported the binary flows to
  mpmath; recomputed δ_T for all 164 cases; swept binary flows over all cases; built exact certificates for the two
  hits; wrote two verifiers, negative controls, a corona enumeration and bundle upper bound; ran a weak small-cell
  SLSQP search on 17 near-miss open cases. Total compute well under 1 CPU-hour.
- Found: F01: cases 78 and 123 (open) refuted by binary packings from the b2 flows (densities >= 0.9115878 and
  >= 0.9113578 vs bounds 0.9109483 and 0.9094549 on all triangulated packings). Diagnosis: the authors' b2 deformation
  formula evaluates b2 at 0.5999 (true 0.9116). F02: baseline reproduced (case 53 0.909307, case 73 0.924545 >
  0.920565). F03: no further open case beaten; cases 16-18 are dominated by triangulated b4/b5 (not counterexamples).
  The implicit r6<->1 flow port failed (overlapping reading).
- Commits / CI: none by this agent (orchestrator commits).
- Next: red team + statement fidelity for F01; implicit flows; ternary flip-and-flow on near-miss cases 67, 87, 90, 82, 127.

## 2026-10-03 (red team)
- Did: independent replication of F01 from the definitions (red_team/replication/: exact Fraction verifier with sympy root
  isolation and Gauss-reduced translate range; 28 negative/boundary controls; triangulated-density bound via LP over corona
  count vectors with arb-checked rational dual certificates, plus control s := r2); statement-fidelity check against thesis
  Sec. 3.6, Thm 3.2, Sec. 5.1; re-evaluated the authors' b2 formulas; ~25 min novelty attack (web extended, arXiv API,
  Semantic Scholar, git ls-remote); recomputed delta_T for all 164 rows by a sector formula; csv incidence consistency check.
  Re-ran verification/verify_all.sh: passes; manifest OK.
- Found: F01 SURVIVES (densities >= 0.9115878300 / 0.9113578433 reproduced; bounds 0.9109483069 / 0.9094548637 reproduced,
  case 78 tightens to 0.9102079225 with unit-disc coronas; control reproduces delta(b2) = 0.9116274775). Label raised to
  INDEPENDENTLY_VERIFIED_CANDIDATE, ladder 3 -> 4 -> 5. No downgrades. Missing source added: journal version Computational
  Geometry 115 (2023) 102032 (metadata only). csv rows 49, 147, 152 have inconsistent triangle counts (caveat on F02/F03).
  Significance score 4 -> 3 suggested. All evidence is AI-only and correlated.
- Next: exact algebraic form of competitor densities; written averaging proof; read the CG 2023 journal version.
