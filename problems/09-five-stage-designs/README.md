# Five-stage futility designs

[All problems](../README.md) · [Sources](SOURCES.md) · [Parent project PS-L066](../../publication_scout/opportunities/PS-L066_k-stage-phase2-designs/README.md)

**Computational statistics** · Literature review · 27 December 2026

## Research question

Which five-stage futility designs minimize sample size under the published constraints? Exact values would distinguish a heuristic's performance from the true limits of the model. The [paper](https://doi.org/10.1080/10618600.2025.2612633) and [supplement](https://doi.org/10.6084/m9.figshare.31062046.v1) are identified in the repository. The literature search returned mostly two-stage work, so external coverage here is weak.

## Evidence and limits

[PS-L066](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L066_k-stage-phase2-designs/STATUS.md) reports 108 of 112 benchmark rows and agreement on a 52-row second search. The [four timed-out jobs](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L066_k-stage-phase2-designs/work/A1_exact_bnb/timeouts_C.jsonl) all have K = 5, α = β = 0.10 and p₁ = p₀ + 0.15. At p₀ = 0.30 and 0.50 minimize maximum sample size, then expected size under the null. At p₀ = 0.40 and 0.50 minimize expected size under the null.

## Next test

Partition by first-stage size, log every pruned range and check binomial probabilities with independent integer arithmetic. Require exhaustive bounds and a feasible witness before declaring an optimum. A timeout is inconclusive. This is a numerical benchmark only.
