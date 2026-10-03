# PS-L024 lead record

Source of the lead: `publication_scout/raw_leads.json`, lead_id PS-L024 (scout S2-04, file
scout_stochastic_manufacturing.jsonl, first recorded 2026-09-27). Tier A, scout promise 3, scout confidence open:
medium.

**Lead question (scout wording).** Single server, two-stage tandem queue with external arrivals to both stations,
exponential service (µ1, µ2) and abandonment (β1, β2) at each stage, holding costs h_i and lump-sum abandonment costs
K_i, preemption and abandonment during service allowed. Is the optimal allocation monotone (a switching curve)?
Zayas-Cabán and Cochran state this as a conjecture they could not prove because submodularity fails at the boundary.

**Primary source.** G. Zayas-Cabán, A. L. Cochran, "Scheduling servers in a two-stage queue with abandonments and
costs", PEIS 37(3):833–851 (2023; online 2022), doi:10.1017/S0269964822000213 (open access, CC-BY). Verbatim
statement and model: `deep_dive.md` §1.

**Scout's minimal publishable improvement.** (a) exact rational parameters where the optimal policy is non-monotone,
certified on a truncated chain with an argument that truncation does not matter; or (b) a proof in a sub-case.

**Related "Ayhan open question".** H. Ayhan, "Server assignment policies in queues with customer abandonments",
Queueing Systems 100:393–395 (2022), doi:10.1007/s11134-022-09792-5. Paywalled; only metadata seen; its exact question
was not read and was not attacked this run.

## Comparative advantage (§5)
This is lever 4 (a conjecture stated in a paper, whose small cases can be checked exactly) combined with lever 1
(a counterexample is expensive to find by proof attempts but cheap to check). The authors attacked the structure with
sample-path and submodularity arguments and simulated heuristics; they never solved the MDP itself. An agent can
solve the truncated MDP for thousands of parameter sets in minutes, then certify a candidate in exact rational
arithmetic and check it with an independent substitution verifier in seconds. The weak point of the lever is that a
truncated chain is not the infinite model: lifting the certificate needs a truncation-error bound, which is
analysis, not search.
