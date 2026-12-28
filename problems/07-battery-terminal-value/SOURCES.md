# Sources for Battery terminal value

[Problem](README.md) · [Screening method](../../publication_scout/scouts/2026-12-27-cross-disciplinary/SOURCES.md)

## Research and data links

- [SC-03](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L57-L71)
- [End-of-horizon effects](https://scispace.com/papers/terminal-energy-valuation-and-end-of-horizon-effects-in-igjl6zy93upw?utm_source=chatgpt&utm_medium=tool)
- [benchmark](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/tree/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/data/audit)
- [Version correction](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/docs/decisions/0018-fern-sensitivity-corrections.md)

## Literature search

SciSpace, 27 December 2026. Each query returned 20 records. Screening used titles and selected abstract excerpts. Publication status and priority need confirmation.

- Has ERCOT RTC+B benchmark forecast correction sensitivity to terminal state of charge or liquidation value been quantified?

### Selected records

- [Terminal energy valuation and end-of-horizon effects in battery arbitrage scheduling](https://scispace.com/papers/terminal-energy-valuation-and-end-of-horizon-effects-in-igjl6zy93upw?utm_source=chatgpt&utm_medium=tool) — 2026 · Juan Manuel Alemany · Academia green energy. · Journal Article

## 27 December 2026 · Follow-up evidence

- [W7](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/data/audit/w7_fern.json)
- [W5-R](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/data/audit/w5r_run.json)
- [benchmark battery](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/src/ercot_rtcb_bench/methods/battery.py)
- [settlement rule](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/src/ercot_rtcb_bench/methods/rolling_lp.py#L109-L138)

## 28 December 2026 · Continuation audit

The [benchmark data guide](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/data/README.md) directs reproduction to [Zenodo v0.2](https://doi.org/10.5281/zenodo.21178739). A retrieval attempt returned HTTP 403. The audit therefore uses the two [archived summaries](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/tree/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/data/audit) only. The new argument is a sensitivity calculation with hypothetical future energy prices.
