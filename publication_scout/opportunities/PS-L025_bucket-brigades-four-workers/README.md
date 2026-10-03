# PS-L025 Bucket brigades with four or more workers: asymptotic dynamics

> **2026-10-03 (run ajtslt): `EXPERT_REVIEW_READY` (level 11).** Start with [expert_review/AUTHOR_BRIEF.md](expert_review/AUTHOR_BRIEF.md) and [expert_review/EXPERT_REVIEW_PACKET.md](expert_review/EXPERT_REVIEW_PACKET.md). Earlier in the run: level 9. Statement fidelity FAITHFUL_WITH_QUALIFIERS; Theorem A′ refereed NO_GAP; novelty re-audit found no prior art; one-command gate `verification/verify_publication.sh` green in Actions (run 37140337785, commit fb14b7b). Scope: four workers, constant speeds, instantaneous walk-back, v1 > v2 ≥ v3 ≥ v4 with v2 > v4 (excludes v2 = v3 = v4 and v1 = v2). Next: expert-review package (Part C C10-C13).

> **2026-10-03 update (run v7iv3b): level 6, `INDEPENDENTLY_VERIFIED_CANDIDATE`; self-contained write-up in [manuscript/THEOREM_A_WRITEUP.md](manuscript/THEOREM_A_WRITEUP.md); Theorem A′ for weak ties ([F07](findings/F07_theorem-a-prime-weak-ties/FINDING.md)).** Blind C8 reconstruction and comparison found no gap in Theorem A (n = 4, v1>v2>v3>v4); all four exceptional orbits always exist ([F06](findings/F06_exactly-four-exceptional-orbits/FINDING.md)); no prior art among the forward citations. Next: a self-contained write-up (level 6).

**Status:** awaiting_human · **Track(s):** P · **Ladder level:** 11 · **Label:** `EXPERT_REVIEW_READY` · **Portfolio role:** none (awaiting_human)

## The question
For the Bartholdi-Eisenstein no-station bucket brigade (constant speeds v_1..v_n, blocking, instantaneous
walk-back), describe the asymptotic behaviour of the reset map for n >= 4 workers. Posed as "a challenging open
problem" by Alghouass-Driouch-Lagmah-Meunier (arXiv:2604.17127v1, April 2026, p. 9), who solved n = 3 for
fastest-to-slowest teams (their Theorem 1.3).

## Why it matters
Bucket brigades are used in apparel assembly and order picking; the dynamics decide whether a team self-balances,
locks into a slow cycle or behaves erratically. Mathematically it is a clean piecewise-affine dynamical system with a
documented open question in a small community.

## Why an agent can win here (§5)
The map is explicit: x'_{i+1} = min_{j>=i}(x_j + (v_j/v_n)(1 - x_n)). Exact rational iteration, exact cycle
certification, exhaustive enumeration of pattern words and symbolic face-map computations replace the "enormous
amounts of straightforward algebra" BBE99 mention.

## Where things stand
- F01 (REPRODUCED_BASELINE): closed-form map verified against an event-driven simulator; ADLM Lemma 2.1/Thm 1.3 and
  BBE99's 89 Region-k cycle lengths reproduced.
- F02 (VERIFIED_FINITE_RESULT): n = 4 attracting cycles certified exactly with periods 2, 5, 6, 8, 9, 14, 23, 39, 65,
  184; coexisting 8- and 9-cycles; the attractor is not determined by the speed order.
- F03 (PROOF_DRAFT): for v1 > v2 > v3 > v4, every orbit either reaches the standard 4-cycle in finitely many resets or
  lands exactly on one of at most four exceptional periodic orbits (fixed point, two 4-cycles, one 2-cycle). Key
  tools: the glue count never decreases; every rotating-face return map is expanding (Enestrom-Kakeya + sympy
  positivity certificate). For general n the same holds conditional on Lemma E_n (numerically true n <= 7).
- F04 (PROOF_DRAFT): local stability region of the balanced fixed point for n = 4 (Jury); the flip hyperplane
  v1+v3 = v2+v4 carries neutral families of 2-cycles.
- F05 (OBSERVED_PATTERN, red team): at tied speeds v = (2,1,1,1) a continuum of neutral 4-cycles captures half the
  exact orbits, so the strict inequalities in F03 are essential.
- Red team 2026-10-03 (red_team/REDTEAM_2026-10-03.md): every exact claim was replicated with independent code; no
  gap was found in F03; no finding was refuted. The generic outcome of F03 is informal folklore (Bartholdi-Eisenstein
  1998 teaching note); F03's contribution is the rigorous version with the full exception list. Significance
  score lowered from 4 to 3.
All proofs are single-agent drafts; all computational claims are exact and re-checked by `verification/verify_all.py`.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | REPRODUCED_BASELINE | exact reset map; ADLM and BBE99 baselines reproduced |
| F02 | VERIFIED_FINITE_RESULT | n = 4 certified attracting cycles of many periods; order pattern does not determine the attractor |
| F03 | PROOF_DRAFT | n = 4 fastest-to-slowest: standard 4-cycle or one of <= 4 exceptional orbits (analogue of ADLM Thm 1.3) |
| F04 | PROOF_DRAFT | n = 4 local stability region; neutral 2-cycle families on v1+v3 = v2+v4 |
| F05 | OBSERVED_PATTERN | tie case v = (2,1,1,1): neutral 4-cycle continuum; Theorem A needs strict speeds |

## Next gate
Red-team re-derivation of F03 and a citation-index forward-citation check of arXiv:2604.17127; then measure-zero
statement, tie cases, existence conditions of the exceptional orbits, and Lemma E_5.

## Existing material elsewhere in the repositories
None.
