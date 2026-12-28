# Sources for Scheduling benchmark durations

[Problem](README.md) · [Screening method](../../publication_scout/scouts/2026-12-27-cross-disciplinary/SOURCES.md)

## Research and data links

- [SC-10](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L169)
- [12-instance benchmark](https://scispace.com/papers/an-expert-informed-multi-scale-synthetic-benchmark-dataset-kcv52leep5f6?utm_source=chatgpt&utm_medium=tool)
- [the release](https://github.com/aftab-fr/carm-plus-dataset/tree/0f821688f5067e7fa55d26167d9b110803c048bc/data)
- [tiny assembly](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/data/scenarios/tiny/tiny_assembly_demo.json#L17-L19)
- [three results](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/data/results/per_scenario_results.csv#L5-L7)

## Literature search

SciSpace, 27 December 2026. Each query returned 20 records. Screening used titles and selected abstract excerpts. Publication status and priority need confirmation.

- Do CARM+ calendar aware project scheduling benchmarks document task duration units and independently verified makespans?

### Selected records

- [An expert-informed multi-scale synthetic benchmark dataset for calendar-aware resource-constrained project scheduling (CA-RCPSP)](https://scispace.com/papers/an-expert-informed-multi-scale-synthetic-benchmark-dataset-kcv52leep5f6?utm_source=chatgpt&utm_medium=tool) — 2026 · Md. Aftab Uddin, Jaafar Gaber, Pierre Petitjean · Data in Brief · Journal Article

## 27 December 2026 · Follow-up evidence

- [150-task factory](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/data/scenarios/medium/medium_multi_shift_factory_150.json#L2140-L2149)
- [reported Max-Plus value](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/data/results/per_scenario_results.csv#L23-L25)
- [Uddin et al., CA-RCPSP](https://doi.org/10.5281/zenodo.20553817)
- [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## 28 December 2026 UTC · Staffing and utilization

The [CA-RCPSP release](https://doi.org/10.5281/zenodo.20553817) by Uddin et al. is used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [input records](https://github.com/aftab-fr/carm-plus-dataset/tree/0f821688f5067e7fa55d26167d9b110803c048bc/data/scenarios) and [results table](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/data/results/per_scenario_results.csv) supply the printed values, tasks, dependencies, skills and shifts. We derived the bounds and created the two witness templates for this audit.

- The [standalone scenario generator](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/code/generate_all_scenarios.py#L36-L96) uses `required_skills`. It defines the [skill pools, efficiency ranges and calendars](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/code/generate_all_scenarios.py#L130-L205). Its [coverage check](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/code/generate_all_scenarios.py#L437-L444) and the [separate validator](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/code/validate_dataset.py#L158-L165) check individual skills.
- The library specifies [default capacity one](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/code/calendar_maxplus/cmpl/resources.py#L51-L68) and [checks overlaps](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/code/calendar_maxplus/cmpl/resources.py#L119-L149). Its [single-resource search](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/code/calendar_maxplus/cmpl/resources.py#L395-L449) checks all requested skills if supplied through the `skills` argument of the task requirements dictionary.
- The [elapsed-time calculation](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/code/calendar_maxplus/cmpl/resources.py#L193-L208) feeds a [per-resource report](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/code/calendar_maxplus/cmpl/resources.py#L501-L523). Our audit assumes an arithmetic mean over that report. A [pool summary](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/code/calendar_maxplus/cmpl/resources.py#L550-L586) instead uses current available capacity. Neither source establishes which aggregation produced the published scores.
