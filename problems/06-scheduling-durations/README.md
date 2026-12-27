# Scheduling benchmark durations

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Original lead SC-10](../../publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L169) · [Reproduce](REPRODUCE.md)

**Scheduling and computer science** · Computational follow-up · 27 December 2026

## Research question

Can the reported completion times be reconstructed from the released tasks? [SC-10](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L169) proposed comparing calendars. A basic consistency check should precede algorithm comparison on this [12-instance benchmark](https://scispace.com/papers/an-expert-informed-multi-scale-synthetic-benchmark-dataset-kcv52leep5f6?utm_source=chatgpt&utm_medium=tool).

**Current result.** 150-task schedule attains 195.12 minutes under explicit rules.

## Next test

Reconcile the original resource model and units with the W006 capacity bound, then check timestamped assignments under those rules.

## Progress log

### A conditional optimum for the 150-task factory · 2026-12-27

**Reading the durations as minutes still leaves a 15.12-minute gap** under a specific resource model. In the [150-task factory](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/data/scenarios/medium/medium_multi_shift_factory_150.json#L2140-L2149), W006 is the only resource with `cnc_operation`. The 49 tasks needing this skill sum to **195.12 minutes**. The [reported Max-Plus value](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/data/results/per_scenario_results.csv#L23-L25) is 3 hours, or 180 minutes.

We required every task and every listed skill throughout processing. A team may jointly cover the skills. Each resource handles at most one task at a time. Durations are fixed, uninterrupted minutes, without efficiency scaling, optional disruptions or extra machine requirements. Under these assumptions W006 must work for at least 195.12 minutes.

A [complete schedule](results/factory_schedule.csv) attains this lower bound. It starts Monday 6 January 2025 at 08:00 and finishes at 11:15:07.2, before lunch. The generator prioritizes long chains of dependent tasks and reserves W006 for CNC work. A separate verification function checks all 150 tasks, 67 precedence constraints, skill coverage, resource conflicts and working hours from the saved CSV. [Verification output](results/factory_check.txt) · [Code](scripts/schedule_certificate.py)

The optimum applies only to this model. The data alone do not establish the original solver's units or assignment rules. The next check is to trace W006 on the original run and determine how the solver treats overlapping assignments, processing speed and multi-skill requirements. If the rules differ, repeat the bound under the documented rules before comparing algorithms.

Run from this folder after the [pinned checkout](REPRODUCE.md), with `d` set as in those instructions.

```bash
python3 scripts/schedule_certificate.py "$d/carm-plus-dataset" "$d/factory.csv" > "$d/factory.txt"
diff -u results/factory_schedule.csv "$d/factory.csv"
diff -u results/factory_check.txt "$d/factory.txt"
python3 scripts/schedule_certificate.py "$d/carm-plus-dataset" results/factory_schedule.csv --verify-only
```

The schedule and checks derive from [Uddin et al., CA-RCPSP](https://doi.org/10.5281/zenodo.20553817), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

### 2026-12-27 · Initial pilot

In [the release](https://github.com/aftab-fr/carm-plus-dataset/tree/0f821688f5067e7fa55d26167d9b110803c048bc/data), **30 of 30** successful results have a makespan in hours smaller than the largest numeric task duration. Six unsuccessful runs were excluded. In [tiny assembly](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/data/scenarios/tiny/tiny_assembly_demo.json#L17-L19), task T001 has duration 5.87 and the [three results](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/data/results/per_scenario_results.csv#L5-L7) are 2.62, 3.86 and 3.35 hours. [All comparisons](results/schedule_results.txt)

#### Original pilot files

- [Run instructions](REPRODUCE.md)
- Code — [check_schedule.py](scripts/check_schedule.py)
- Saved outputs — [schedule_results.txt](results/schedule_results.txt)
