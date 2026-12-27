# Platelet inventory decisions

[All problems](../README.md) · [Sources](SOURCES.md) · [Parent project PS-L064](../../publication_scout/opportunities/PS-L064_platelet-inventory-mdp-exact/README.md) · [Reproduce](REPRODUCE.md)

**Operations research and learning** · Pilot · 27 December 2026

## Research question

Does correcting shelf-life sampling change which policy is best after training? Hospitals care about waste and shortages, but this question concerns a published simulation only.

## Evidence and limits

[PS-L064](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L064_platelet-inventory-mdp-exact/STATUS.md) identified the estimator issue. In the [eight-period shelf-life implementation](https://github.com/INFORMSJoC/2023.0245/blob/b9c4b01ccfda3b0832c6741fe824b3c580edf3b1/src/m%20%3D%208/ADP.py#L114-L154), the inner loop reuses the replication variable. The resulting decision rule uses row 7 of the random array each time. The [paper](https://scispace.com/papers/platelet-inventory-management-with-approximate-dynamic-uea089yb1wzi?utm_source=chatgpt&utm_medium=tool) studies policy performance. I found no separate evaluation of this exact change.

**Pilot.** A separate zero-continuation implementation matched all 36 published iteration-zero mean costs. Using each replication's own shelf-life row changed 15 initial actions. On the original evaluation paths cost fell in 24 settings, rose in 7 and tied in 5. On 1,000 fresh paired paths per setting the counts were **23, 8 and 5**. Only 16 settings improved in every new batch. [Original comparison](results/inventory_m8.csv) · [Fresh paths](results/inventory_repeat.csv)

## Next test

Reproduce the training curves in both versions, vary training seeds and reserve untouched evaluation paths. Report paired uncertainty and rank reversals against the same baselines. If the trained differences disappear, retain the implementation finding alone.

## Files

- [Run instructions](REPRODUCE.md)
- Code — [inventory_m8.py](scripts/inventory_m8.py) · [inventory_repeat.py](scripts/inventory_repeat.py)
- Saved outputs — [inventory_m8.csv](results/inventory_m8.csv) · [inventory_repeat.csv](results/inventory_repeat.csv)
