# Battery terminal value

[All problems](../README.md) · [Sources](SOURCES.md) · [Original lead SC-03](../../publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L57) · [Reproduce](REPRODUCE.md)

**Energy systems** · Pilot · 27 December 2026

## Research question

Does a forecast adjustment still lose value when policies end with equal stored energy? [SC-03](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L57-L71) concerns battery decisions in ERCOT. [End-of-horizon effects](https://scispace.com/papers/terminal-energy-valuation-and-end-of-horizon-effects-in-igjl6zy93upw?utm_source=chatgpt&utm_medium=tool) are established. The open comparison is the impact on the particular replication panels in this [benchmark](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/tree/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/data/audit).

## Evidence and limits

For the three W7 replication panels, the adjusted policy minus baseline totals **−$13,660.34**, including **−$10,423.32** from the assigned end value and −$3,237.01 from energy and ancillary services. One panel had a positive total. The earlier W5-R archive uses a different data vintage and fit. [Version correction](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/docs/decisions/0018-fern-sensitivity-corrections.md) · [Panel reconciliation](results/battery_results.txt)

## Next test

Re-optimize both policies using the same ending charge, then continuous multiweek windows. Compare panel signs and uncertainty. Subtracting the end value after the fact cannot simulate a different policy. If rankings persist, close the boundary-effect hypothesis. This is archival accounting for a retired technique.

## Files

- [Run instructions](REPRODUCE.md)
- Code — [check_battery.py](scripts/check_battery.py)
- Saved outputs — [battery_results.txt](results/battery_results.txt)
