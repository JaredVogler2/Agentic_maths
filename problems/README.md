# Research problems

[Browse 78 established projects by field](PORTFOLIO.md) · [Research hub](../publication_scout/README.md) · [New problem template](TEMPLATE.md) · [JSON index](index.json)

## Research review

The [28 December evidence package](records/README.md) covers all twelve folders. The [source comparison](records/RELATED_WORK.md) identifies earlier work and open priority questions. The [offline checks](records/review.sh) replay selected calculations. All mathematical and computational claims are subject to external review.

- **08** · [Nine-page manuscript](08-six-state-phylogenies/phylogenetics.pdf) · [SIAM submission packet and review checklist](08-six-state-phylogenies/SUBMISSION.md) · [Exact competitor count](08-six-state-phylogenies/CLADE_CHECK.md) · [Separate conditional result on quartet closure](08-six-state-phylogenies/QUARTET_CLOSURE.md)
- **09** · [Ten-page manuscript on five-look trials](09-five-stage-designs/calendars.pdf) · [Review and replay](09-five-stage-designs/CALENDAR_REVIEW.md) · [Three necessary calendars](09-five-stage-designs/MIXTURES.md)
- **10** · [Eight-page manuscript on model selection](10-neural-operator-transfer/selection.pdf) · [Review and replay](10-neural-operator-transfer/REVIEW.md) · [Interval certificates](10-neural-operator-transfer/UNCERTAINTY.md)
- **11** · [Five frequency planes](11-crystal-grid/SLABS.md) · [Periodic SrTiO₃ manuscript](11-crystal-grid/MANUSCRIPT.md) · [Two unbounded periods](11-crystal-grid/PLANES.md) · [One unbounded period](11-crystal-grid/TUBES.md)
- **12** · [One matching for three constructions](12-fullerene-clar-bound/RUNS.md) · [Chiral grids](12-fullerene-clar-bound/CHIRAL.md) · [Equivalent problem for all fullerenes](12-fullerene-clar-bound/FACE_COVERS.md) · [Triangular refinements](12-fullerene-clar-bound/REFINEMENTS.md) · [Capped tubes](12-fullerene-clar-bound/RINGS.md)
- **03** · [Reconstructing FAERS denominators from rounded statistics](03-faers-counting-units/LABELLED_CHECK.md) · [Source and figure audit](03-faers-counting-units/SOURCES.md)

### Further results from 28 December

- **07** · [When reserves reverse the battery comparison](07-battery-terminal-value/RESERVES.md)
- **06** · [Utilization bounds independent of time units](06-scheduling-durations/OCCUPANCY.md)
- **04** · [One experimental uncertainty that protects a ranking](04-freesolv-uncertainty/PIVOT.md)

## Cross-disciplinary questions

Each folder includes the question, a dated progress log, evidence, limitations, code and the next test. The 28 December series covers all twelve questions. The most recent parallel work advances 09, 10, 11 and 12. Project links connect narrower follow-ups to their longer research histories.

| Problem | Current evidence | Next step |
|---|---|---|
| [01 · Platelet inventory decisions](01-platelet-inventory/README.md) | The repair lowered average cost in 30 of 36 settings. Nine improved in all six new comparisons | Compare an external baseline |
| [02 · Metallic glass prediction](02-metallic-glass/README.md) | ExtraTrees led the neural network under all three threshold rules on all three partitions, even with equal weight per system within class | Refit a composition model |
| [03 · Counting units in FAERS studies](03-faers-counting-units/README.md) | Tables in Li and Zhao imply 3,744 target events and 12 possible grand totals under the stated rounding and confidence model. The published reaction total fits | Validate on unseen studies |
| [04 · FreeSolv uncertainty estimates](04-freesolv-uncertainty/README.md) | An uncertainty below 0.114670691040 kcal/mol for SAMPL4_035 preserves the weighted v0.31 lead under all 102 other allowed changes | Verify experimental uncertainty |
| [05 · Time-series classifier selection](05-classifier-selection/README.md) | At 336 evaluations of seven classifiers each, fixed three-split selection had the lowest average loss among the tested rules | Measure elapsed training time |
| [06 · Scheduling benchmark durations](06-scheduling-durations/README.md) | The tested staffing model excludes 26 of 30 rows at any time scale. The other four require disjoint duration conversions | Verify utilization semantics |
| [07 · Battery terminal value](07-battery-terminal-value/README.md) | With fixed archived weeks, W7 loses at least $74.12 at a 23% reserve cap. At 25% a continuation can gain at least $80.31 | Check the June closing price |
| [08 · State-limited phylogenetic characters](08-six-state-phylogenies/README.md) | Proposed exact threshold 3r+1 for r ≥ 4, plus a linked-quartet lower bound. A direct count gave one realization in each of 1,926 trials and three larger tests | Obtain human review |
| [09 · Five-stage futility designs](09-five-stage-designs/README.md) | All four optima need three calendars. At p₀ = .50 and cap 71, increasing both error limits by about 0.00000136216445 permits two | Review error control and uncapped designs |
| [10 · Neural operators on real systems](10-neural-operator-transfer/README.md) | Two endpoint tables suffice for two models. A single uncertain score can defeat endpoint testing with two systems and three models. The finite game needs at most nm(3m−1)/2 rows | Test joint errors on new systems |
| [11 · Crystal grid optimization](11-crystal-grid/README.md) | Gap above 0.00368 eV per cell in the fixed SrTiO₃ model on every 8 × 4m × 4n grid with m,n ≥ 2. Necessary conditions also hold for arbitrary periods | Control the negative residual |
| [12 · Fullerene Clar numbers](12-fullerene-clar-bound/README.md) | A matching without opposite pairs certifies both small chiral targets and straight frequency two from parent order 40. All 1,456,598 generated parents through order 100 have one | Prove or refute matching existence |

## Working on a problem

1. Open its README and check the next test. Follow the parent link for existing findings and formal status.
2. Start with the reproduction instructions if a baseline exists. Keep code under `scripts/` and saved outputs under `results/`.
3. Add dated evidence and limitations to the README. Update sources and record both failed and successful tests.
4. For a result worth circulating, complete the [research record](TEMPLATE.md#research-record) and link a pinned version of its evidence. Review public disclosure before posting new material.

The numbers are stable identifiers within this collection. The [dated review](../publication_scout/scouts/2026-12-27-cross-disciplinary/README.md) preserves the original snapshot. Update this table and [index.json](index.json) when the working folders change. Established PS-L projects keep their [existing layout](../publication_scout/opportunities/README.md).
