# PS-L059 Structural identifiability of the hard cases of the Rey Barreiro-Villaverde (2023) benchmark

**Status:** parked (KEEP_SCOUTING) · **Track(s):** P, O · **Ladder level:** 1 · **Label:** `EXPERIMENTAL_SIGNAL` ·
**Portfolio role:** none · **Red team:** SURVIVES_WITH_CORRECTIONS (2026-10-03)

## The question
For the hard cases of the 25-case identifiability benchmark of Rey Barreiro & Villaverde (Bioinformatics 2023): JAK-STAT 2
and A. thaliana, where the tools disagreed, and NFkB 1, PK 2 and Competition, where tools ran out of time or memory or few
ran at all. For each, give per-parameter global structural identifiability verdicts, backed by two independent methods.
Also check whether 2023-2026 work already settled them. Every tool-input variant is treated as a separate question.

## Why it matters
Tool authors use the benchmark's consensus answers as ground truth (59 citing works). If different tools were given
different models, the tool comparison was partly comparing different questions.

## Where things stand (after the red-team corrections)
* **F02 (correction of a published claim, audit incomplete).** The tools did not all get the same model.
  * The SI.jl/SIAN/webapp text of JAK-STAT 2 differs from the STRIKE-GOLDD/RORC-DF text in x5', x9', x10' and in 6 of the 14 outputs.
  * The curated Bachmann 2011 SBML agrees with the STRIKE-GOLDD text on every disputed point.
  * PK 2 also exists in two variants: in 5 tools' inputs a2 is absent.
  * We have not shown that the mismatch caused the 2023 "no clear majority".
* **F01 (literature identification).** Only the 7-parameter SI.jl/"Pharm" variant of PK 2 is settled: all of its parameters are globally identifiable (Demin-Pogudin 2026, reproduced here).
* **F03.** Exact symmetries prove the non-identifiable sets for NFkB 1 and for both JAK-STAT 2 texts; the remaining parameters are locally identifiable.
  * The JAK-STAT 2 reference answer depends on the input assumption: {t8, t25} with time-varying inputs, {t8, t11, t14, t25, t26} with constant inputs (the constant-input set is probabilistic).
  * NFkB 1 is probably covered by the IEEE Access 2023 paper, which we could not read.
* **F04.** In Competition all 6 parameters are non-identifiable; this is probably a rediscovery.
* **F05.** In A. thaliana, 3 exact scalings make 16 of the 28 parameters non-identifiable, including in the STRIKE-GOLDD setting.
* **F06 (negative).** The SI.jl global step does not fit in about 14 GB for NFkB 1 or the JAK-STAT 2 reference.

Three agent-written implementations agree on every checked verdict, but they are correlated evidence (same model family).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `PRIOR_ART_COLLISION` | PK 2, Pharm 7-parameter variant: all globally identifiable (literature identification; reproduced) |
| F02 | `VERIFIED_FINITE_RESULT` | JAK-STAT 2 and PK 2 inputs differ across tools; the STRIKE-GOLDD JAK-STAT 2 text matches Bachmann SBML |
| F03 | `EXPERIMENTAL_SIGNAL` | Exact non-identifiable sets for NFkB 1 and JAK-STAT 2 (input assumption stated); complement locally identifiable |
| F04 | `PROOF_DRAFT` | Competition: all 6 non-identifiable; identifiable field Q(b11+b22, b11b22-b12b21, a1b22-a2b12); probable rediscovery |
| F05 | `EXPERIMENTAL_SIGNAL` | A. thaliana: 16 non-identifiable through 3 scalings; 12 locally identifiable |
| F06 | `INFEASIBLE_WITH_CURRENT_RESOURCES` | SI.jl global step OOM or timeout on this machine (negative) |

## Next gate
* Level 2 needs the IEEE Access 11:65457 (2023) full text (owner action: the PDF is blocked from this container) and a dated openness check for F02/F03 (K1).
* After that:
  * Global verdicts through SIAN-Julia or a runner with at least 32 GB (K4).
  * A symmetry proof or refutation for the constant-input JAK-STAT 2 set.
  * An input-variant audit of the other 23 cases (K3).

Details: `STATUS.md`, `deep_dive.md`, `red_team/RED_TEAM_2026-10-03.md`.
