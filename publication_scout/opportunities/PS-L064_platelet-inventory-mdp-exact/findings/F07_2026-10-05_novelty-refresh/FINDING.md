# F07 — 2026-10-05 competition / novelty refresh

**Opportunity:** PS-L064 platelet-inventory exact MDP optima  
**Run:** 2026-10-05 07:08 UTC  
**Evidence label:** OPEN_CONFIRMED_AS_OF_20261005 (bounded web audit; not a substitute for owner-only T1–T4)  
**Safety:** methods/benchmark analysis only; no clinical recommendation.

## Selection record

Seed material: `2026-10-05T07:08:48Z|daily-rotation-6`.

Complete draw set: **PS-L124, PS-L115, PS-L064**.

- PS-L124 was excluded on redraw because its current main-branch README explicitly says PARK / sharply narrowed after the 2026-10-04 deep dive.
- PS-L115 was excluded on redraw because open PR #205 contains unmerged same-opportunity advancement work, creating an integration/conflict risk under Step 0.
- **PS-L064 selected.** It is active, Level 4, GO (narrow), with an executable falsifiable gate.

## Falsifiable milestone

Before spending the larger compute budget on the remaining m=8 instances, refresh the competition gate: search current 2025–2026 literature for an exact solution of the Abouee-Mehrizi–Mirjalili–Sarhangian coded model at m=5/m=8, or true ADP/Myopic gaps for a substantial subset of the 36 settings. K2 would kill track P if a 2024–2026 publication/thesis reports exact values or true gaps for >=10 of the 36 m=5 settings under the coded model.

## Sources checked

1. Abouee-Mehrizi, Mirjalili, Sarhangian, *INFORMS Journal on Computing* 38(1), 207–231 (2026), DOI 10.1287/ijoc.2023.0245; arXiv:2307.09395. Current metadata/abstract still describes ADP and comparison against an exact policy that becomes hard for larger instances; it does not report the 36 coded-model exact m=5 optima or m=8 exact table.
2. Farrington, Wong, Li, Utley, *Annals of Operations Research* 349, 1609–1638 (2025), DOI 10.1007/s10479-025-06551-6. This is the GPU value-iteration prior art already tracked by F01.
3. Farrington, “Effective Integration of OR and Machine Learning at a Hospital Blood Bank,” *Impact* (published 2026-06-15), DOI 10.1080/2058802X.2026.2651649. The accessible current article is an application/overview item and does not expose a competing exact 36-setting coded-model table.
4. Fresh searches on 2026-10-05 for combinations of the S1 title/authors with “exact optimal”, “m=5”, “m=8”, “value iteration”, and platelet inventory returned S1, Farrington et al., and adjacent platelet-inventory work, but no new source matching K2.

## Result

**K2 does not fire at this audit depth.** No current accessible source found in this bounded refresh reports exact optimal values or true ADP/Myopic gaps for >=10 of S1's 36 m=5 settings under the authors' coded model. The PS-L064 exact-table contribution therefore remains plausibly open.

This is deliberately a narrow claim. Owner-only tasks T1–T4 remain required before publication-level novelty confidence because they include the Mirjalili thesis chapter, citation bodies, and other sources that may not be fully exposed by web indexing.

## Negative result / blocker

This connector-only run cannot execute the repository's 6.2M-state m=8 solver or independently rebuild all 32 remaining m=5 red-team settings without a checkout/runtime containing the opportunity's code and data. Therefore no ladder promotion is claimed from F07.

## Next falsifiable step

1. Run the independent red-team solver over the remaining 32 m=5 settings, especially all kappa=100 cases, and require |V*_independent - V*_A1| <= 1e-6 in every setting (K1).
2. Independently verify F06 on at least one endogenous m=8 setting.
3. If those survive, solve the remaining 27 m=8 settings; K3 requires each endogenous setting <=1 core-hour and a publication story beyond m=5 (otherwise narrow to track O).
4. Complete owner T1–T4 before any publication novelty claim.

## Disposition

**KEEP / Level 4 unchanged.** This run strengthens freshness of the novelty gate but does not add independent computational evidence.
