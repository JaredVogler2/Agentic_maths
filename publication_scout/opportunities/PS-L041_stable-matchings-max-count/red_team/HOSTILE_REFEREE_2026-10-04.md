# PS-L041 hostile referee — F09/F06 realisation and record lower bounds

Date: 2026-10-04  
Target: `F09_swap-schedule-search/PROOF_realisation.md`, `F06_helix-family-odd-orders/PROOF_helix_family.md`, and the certified record instances.  
Stance: assume the construction is wrong until every logical dependency is isolated.  
Verdict: **SURVIVES_WITH_FIXES.** No theorem-breaking flaw found. The main unresolved item from the prior red team (E1, the rotation reachability theorem) is now identified as a standard published input; wording is tightened below. Human mathematical review remains required.

## Attack ledger

| # | attack | verdict | resolution |
|---|---|---|---|
| R1 | Does the schedule direction for a 3-cycle match the generated instance? | resolved | F09 fixes the convention (m_i) receives the current partner of (m_{i+1}); reverse orientation fails H0 for the n=9 and n=13 files, giving a strong negative control. |
| R2 | Can a man or woman see the same partner twice, breaking strict-list construction? | resolved | H0 forbids any couple from being formed twice, including initial couples. This makes every schedule partner unique for each person. |
| R3 | Are the precedence relations really the union of person chains? | resolved | Lemma 2 proves creator→consumer relations are exactly consecutive steps on both the men's and women's slot chains. |
| R4 | Does every ideal define a perfect matching? | resolved | Lemma 4 gives exactly one alive slot per person because each person's included steps form a chain prefix. |
| R5 | Could an unmatched/non-schedule pair block (M_I)? | resolved | All schedule partners are ranked before all non-partners. If a man prefers (w) to his alive partner, (w) must be an earlier schedule partner; the woman then has moved to a later-created slot and prefers her current partner. |
| R6 | Is the candidate "next woman" in the rotation definition really the first acceptable woman after the man's current partner? | resolved | Consecutive schedule partners are consecutive inside the partner block of the man's list. Lemma 6 proves the next schedule partner prefers him to her current match whenever her first non-eliminated step is the same scheduled rotation. |
| R7 | Can an exposed `next` cycle mix different schedule times? | resolved | The consumer-time function is non-increasing around a `next` cycle. On a directed cycle it must be constant, forcing the full scheduled rotation at one time (u). |
| R8 | Conversely, is every minimal excluded scheduled step exposed? | resolved | Minimality places all creators of its input slots in the ideal; therefore every input slot is alive and Lemma 6 gives exactly the scheduled successor map. |
| R9 | Does the proof show all stable matchings, rather than only the constructed (M_I)'s, are reached? | resolved by published dependency | Classical Irving–Leather / Gusfield–Irving rotation theory gives that every stable matching is reached from the man-optimal matching by eliminating exposed rotations. The dependency is documented in `literature/ROTATION_THEOREM_CHECK_2026-10-04.md`. |
| R10 | Could the proof be circular because the rotation poset is defined using the stable matchings it is trying to characterize? | resolved | Proposition 7 first characterizes exposure directly from preference lists and (M_I). The classical reachability theorem is applied only after that characterization; the poset identity follows from which scheduled rotations must precede which. |
| R11 | Is the map (I\mapsto M_I) injective? | resolved | A man's alive partner identifies his chain position; chain-prefix membership then recovers every scheduled step because each step contains at least two men. |
| R12 | Are the F09 counts dependent on the realisation proof? | no | The four explicit instances were counted directly using independent stability encodings/counters. The proof explains the mechanism and search correctness but is not needed for the lower-bound certificates. |
| R13 | Are the record comparisons against the right published model? | resolved with caveat | Fidelity checks confirm complete strict preference lists and the standard blocking-pair definition, calibrated against the published Ong et al. instances. Primary Knuth/Gusfield-Irving wording remains a final bibliography check. |
| R14 | Could the record counts be search-code artifacts? | resolved | Counts were reproduced by definition-level enumerators and third-party solver engines (clingo, PySAT/CaDiCaL, Glucose), not only by the annealer/DP that found them. |
| R15 | Does the note accidentally claim exact (M(n)) values? | fix required | Publication text must say **lower bounds** (M(9)\ge420), (M(11)\ge1855), (M(13)\ge9936), (M(15)\ge37622). Exact maxima are not claimed. |
| R16 | Is the helix-family asymptotic significance overstated? | fix required | The helix family is structurally useful and sets some finite-order records, but its observed growth is below the best asymptotic lower-bound base; frame it as an explicit finite-order family/mechanism, not an asymptotic advance. |
| R17 | Could unpublished/private results already beat these values? | not autonomously closable | This is priority risk, not a mathematical flaw. Public novelty searches found no collision. Human/specialist check is the next bibliography gate. |

## Reconstruction

For a schedule satisfying H1 (each rotation has distinct men and size at least two) and H0 (no couple is ever formed twice), construct complete strict lists by putting each man's schedule partners in formation order, each woman's schedule partners in reverse formation order, and all non-partners afterward.

The internal proof establishes directly that:
1. every ideal of the creator→consumer precedence poset yields one stable matching;
2. a minimal step outside an ideal is exactly an exposed scheduled rotation;
3. eliminating that rotation adds exactly that step to the ideal.

The classical rotation theorem then implies no additional stable matchings exist. Therefore the stable matchings are in bijection with the ideals. For the four F09 schedule files, the resulting preference instances are independently enumerated and contain exactly 420, 1855, 9936 and 37622 stable matchings.

## Level-7 verdict

The level-7 standard is met internally:
- the project-specific mechanism has a complete written proof;
- the one classical reachability dependency is identified and no longer merely memory-based;
- explicit record instances have independent definition-level recounts;
- a hostile proof review found only wording/scope fixes.

This is **not** EXPERT_REVIEW_READY. Before level 8+ the owner/human reviewer should inspect the primary Irving–Leather / Gusfield–Irving theorem, the strongest recent lower-bound literature/Thurber context, and venue/priority questions.
