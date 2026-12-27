# Scheduling benchmark durations

[All problems](../README.md) · [Sources](SOURCES.md) · [Original lead SC-10](../../publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L169) · [Reproduce](REPRODUCE.md)

**Scheduling and computer science** · Pilot · 27 December 2026

## Research question

Can the reported completion times be reconstructed from the released tasks? [SC-10](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L169) proposed comparing calendars. A basic consistency check should precede algorithm comparison on this [12-instance benchmark](https://scispace.com/papers/an-expert-informed-multi-scale-synthetic-benchmark-dataset-kcv52leep5f6?utm_source=chatgpt&utm_medium=tool).

## Evidence and limits

In [the release](https://github.com/aftab-fr/carm-plus-dataset/tree/0f821688f5067e7fa55d26167d9b110803c048bc/data), **30 of 30** successful results have a makespan in hours smaller than the largest numeric task duration. Six unsuccessful runs were excluded. In [tiny assembly](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/data/scenarios/tiny/tiny_assembly_demo.json#L17-L19), task T001 has duration 5.87 and the [three results](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/data/results/per_scenario_results.csv#L5-L7) are 2.62, 3.86 and 3.35 hours. [All comparisons](results/schedule_results.txt)

## Next test

Verify units, mandatory status, processing speeds and instance versions. The lower bound applies only if a required task really takes the listed number of hours. Reconstruct one timestamped schedule before interpreting the discrepancy. Close the issue if the documented conversion explains it.

## Files

- [Run instructions](REPRODUCE.md)
- Code — [check_schedule.py](scripts/check_schedule.py)
- Saved outputs — [schedule_results.txt](results/schedule_results.txt)
