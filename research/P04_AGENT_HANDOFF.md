# P04 Offline Agent Handoff

If your environment cannot access MathOverflow/arXiv/erdosproblems.com, **do not stall**.

Read:
- research/P04_SOURCE_DOSSIER.md
- research/P04_SOLVED_NEIGHBOR_Q3.md
- prompts/P04_EXACT_CONGRUENCE_COVER_3_HITS.md
- prompts/00_VERIFICATION_PROTOCOL.md

The exact P04 statement and current-status evidence needed to begin coding are preserved locally.

Treat current status as OPEN_CONFIRMED_FROM_CURRENT_MATHOVERFLOW_AS_OF_2026-09-23 for purposes of beginning computation. This is sufficient to start the verifier and search. Before making a public novelty/solution claim, perform another external prior-art check or flag that check for a web-enabled reviewer.

Proceed immediately:
1. implement exact verifier;
2. implement candidate-set generator;
3. implement CP-SAT;
4. implement independent exact-cover/DLX solver;
5. test on known/constructed ordinary IRDCS examples;
6. begin n sweep and structural search;
7. checkpoint every result.

Do not spend additional cycles repeatedly attempting blocked websites unless new information is actually required.
