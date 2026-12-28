# Scheduling benchmark durations

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Original lead SC-10](../../publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L169) · [Reproduce](REPRODUCE.md)

**Scheduling and computer science** · Computational follow-up · 28 December 2026

## Research question

Can the reported completion times be reconstructed from the released tasks? [SC-10](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L169) proposed comparing calendars. A basic consistency check should precede algorithm comparison on this [12-instance benchmark](https://scispace.com/papers/an-expert-informed-multi-scale-synthetic-benchmark-dataset-kcv52leep5f6?utm_source=chatgpt&utm_medium=tool).

**Current result.** Of 30 successful solver rows, only the 150-task factory violates the tested capacity bound under the stated assumptions.

## Next test

Confirm units, capacity and skill semantics against the code that produced the results. Test precedence and shift calendars where the bound is inconclusive.

## Progress log

### 2026-12-28 · Capacity certificates for every scenario

The [audit](results/team_bounds.csv) now covers all 12 scenario files through 1,000 tasks. Assume durations in minutes, simultaneous coverage of every required skill throughout each task and one task at a time per worker. One worker can cover both skills. Reported solver times are converted from hours, with 0.30 minutes of upward tolerance for rounding to the nearest 0.01 hour.

Assign each worker a nonnegative weight. Over T minutes, total available weighted worker time is at most T times the sum of weights. Each task consumes at least its duration times the minimum total weight of any team covering its skills. Summing and dividing by total weight gives a lower bound even before imposing precedence or calendar restrictions. A linear program maximizes this bound at unit total weight using one variable per skill set constrained by all covering teams. Since each task needs at most two skills, nonnegative weights make singles and pairs sufficient.

The [checker](scripts/team_bounds.py) reconstructs integer weights from the floating solution, independently enumerates unordered teams and evaluates the bound as a rational number. W006 alone certifies **195.12 minutes** versus 180 reported for Max-Plus. The other 29 rows pass this necessary test, which cannot establish schedule feasibility. The [scenario generator](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/code/calendar_maxplus/cmpl/scenarios.py#L259-L284) supplies duration ranges. It does not resolve the solver interpretation.

Use SciPy 1.17 and the [pinned dataset](REPRODUCE.md) under `d`. Equivalent LP optima may yield different integer weights across solver versions.

```bash
python3 -B scripts/team_bounds.py "$d/carm-plus-dataset" | diff -u results/team_bounds.csv -
```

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
