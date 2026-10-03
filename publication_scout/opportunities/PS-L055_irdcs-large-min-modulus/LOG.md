# PS-L055 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-02 (claude/admiring-einstein-lp41gq)
- Did: block blow-up construction; coarse planning by CP-SAT; explicit run absorber; proof; verification; red-team.
- Found: Theorem M (F01). Negative: many coarse models infeasible (exploration §6).
- Commits / CI: 44cf2ca … aa1ff33 (Agentic_maths PR #131).
- Next: citation search, Lean formalisation, lengths not of the form 45t.


## 2026-10-02 (Codex, research/2026-10-02-mps-extension)
- Reviewed latest main in both repositories (353305b / 335b629). No mathematical-project PR was open; governance PR #134 remains separate.
- Found explicit 61t and 65t families using the existing gadget method (F02). No improved asymptotic constant.
- Verified all finite plan inequalities, 102 t values per family, four negative controls per plan, and ten checks with the existing P05 verifier. Original Theorem M also independently rechecked at 100 t values.
- Six stronger-ratio searches timed out at 40 seconds each. Archived UNKNOWN without turning it into INFEASIBLE.
- Retrieved Myerson's direct MathOverflow answer, overcoming the earlier parent-URL failure. Novelty audit still incomplete.
- Next: full citation audit and formalization of the core gadget lemmas; do not treat further easy plan/table extensions as separate publications.
