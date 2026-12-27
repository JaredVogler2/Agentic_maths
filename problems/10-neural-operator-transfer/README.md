# Neural operators on real systems

[All problems](../README.md) · [Sources](SOURCES.md) · [Original lead SC-06](../../publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L105)

**Neural operators and physical simulation** · Literature review · 27 December 2026

## Research question

Can a score computed in simulation select a model that performs well on real measurements from a previously unseen system? This would reduce the need for expensive calibration measurements.

## Evidence and limits

[SC-06](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L105-L119) identified [RealPDEBench](https://scispace.com/papers/realpdebench-a-benchmark-for-complex-physical-systems-with-sws6icl9s40o?utm_source=chatgpt&utm_medium=tool), with five paired datasets. [Retain-and-Repair](https://scispace.com/papers/beyond-simulation-retain-and-repair-neural-operators-for-xlhmhgmlbg3n?utm_source=chatgpt&utm_medium=tool) addresses adaptation and [shared physics responses](https://scispace.com/papers/shared-physics-responses-recover-hidden-rankings-in-neural-2kdjgznlfjqg?utm_source=chatgpt&utm_medium=tool) address model ranking. The narrower test concerns transferring a metric-selection rule across physical systems before observing the held-out measurements. This is a competitive area with significant overlap risk.

## Next test

Check these papers' full protocols first. With common models, select a metric on four systems and freeze it for the fifth. Rotate the held-out system. Report excess real error over the best model and compare with selection by simulation error alone. Stop if protocols already match, common predictions are missing or improvements depend on one system. No models were run here.
