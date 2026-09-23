# Research Status

**Initialized:** 2026-09-23

## Portfolio state
Framework and initial prompt portfolio created. No mathematical discovery is claimed.

## Seed status review
At initialization, FrontierMath/Open Problems publicly reported a large set of computationally verifiable open research problems and explicitly listed Baillie–PSW pseudoprime, rational Diophantine septuple, and Earth–Moon among unsolved entries. Its changelog also showed why every run must re-check status: multiple 2026 targets were solved or removed/reframed.

The MathOverflow computational-open-problems discussion still exposed two exact-congruence-cover questions after its August 2026 update solved a separate third question (all moduli divisible by 4), and suggested Gog/Magog bijection discovery as a computational target.

## Immediate recommended execution order
1. P04 exact congruence cover >=3 hits — compact CP-SAT/exact-cover target.
2. P02 rational Diophantine septuple — strong graph/clique + arithmetic structure, ultra-cheap verification.
3. P01 BPSW pseudoprime — extremely valuable certificate but potentially enormous search.
4. P03 Earth–Moon — excellent SAT/graph optimization target after exact current record is frozen.
5. P05 congruence-cover family — computational discovery plus proof extraction.
6. P06 Gog/Magog — program synthesis / bijection discovery.
7. P07–P12 continuously feed and improve the portfolio.

## Next action for an autonomous coding agent
Open `prompts/START_HERE_AGENT.md` and execute it. First produce the current-status/prior-art dossier for P04, then implement its exact verifier and a CP-SAT baseline.
