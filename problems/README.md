# Research problems

[Browse 78 established projects by field](PORTFOLIO.md) · [Research hub](../publication_scout/README.md) · [New problem template](TEMPLATE.md) · [JSON index](index.json)

## Research review

The [28 December evidence package](records/README.md) covers all twelve folders. The [source comparison](records/RELATED_WORK.md) identifies earlier work and open priority questions. The [offline checks](records/review.sh) replay selected calculations. All mathematical and computational claims are subject to external review.

- **08** · [Nine-page manuscript](08-six-state-phylogenies/phylogenetics.pdf) · [SIAM submission packet and review checklist](08-six-state-phylogenies/SUBMISSION.md) · [Exact competitor count](08-six-state-phylogenies/CLADE_CHECK.md) · [Separate conditional result on quartet closure](08-six-state-phylogenies/QUARTET_CLOSURE.md)
- **11** · [Periodic SrTiO₃ manuscript](11-crystal-grid/MANUSCRIPT.md) · [Two unbounded periods](11-crystal-grid/PLANES.md) · [One unbounded period](11-crystal-grid/TUBES.md)
- **12** · [Chiral grids](12-fullerene-clar-bound/CHIRAL.md) · [Equivalent problem for all fullerenes](12-fullerene-clar-bound/FACE_COVERS.md) · [Triangular refinements](12-fullerene-clar-bound/REFINEMENTS.md) · [Capped tubes](12-fullerene-clar-bound/RINGS.md)
- **03** · [Reconstructing FAERS denominators from rounded statistics](03-faers-counting-units/LABELLED_CHECK.md) · [Source and figure audit](03-faers-counting-units/SOURCES.md)

## Cross-disciplinary questions

Each folder includes the question, a dated progress log, evidence, limitations, code and the next test. The 28 December update covers 01–08 and 10–12. The 09 entry retains its 27 December research result, with a fresh replay in the review record. Project links connect narrower follow-ups to their longer research histories.

| Problem | Current evidence | Next step |
|---|---|---|
| [01 · Platelet inventory decisions](01-platelet-inventory/README.md) | The repair lowered average cost in 30 of 36 settings. Nine improved in all six new comparisons | Compare an external baseline |
| [02 · Metallic glass prediction](02-metallic-glass/README.md) | ExtraTrees led the neural network under all three threshold rules on all three partitions, even with equal weight per system within class | Refit a composition model |
| [03 · Counting units in FAERS studies](03-faers-counting-units/README.md) | Tables in Li and Zhao imply 3,744 target events and 12 possible grand totals under the stated rounding and confidence model. The published reaction total fits | Validate on unseen studies |
| [04 · FreeSolv uncertainty estimates](04-freesolv-uncertainty/README.md) | Three individual weight changes reverse the paired ranking. It survives all 16 whole-source choices | Check the most influential records |
| [05 · Time-series classifier selection](05-classifier-selection/README.md) | At 336 evaluations of seven classifiers each, fixed three-split selection had the lowest average loss among the tested rules | Measure elapsed training time |
| [06 · Scheduling benchmark durations](06-scheduling-durations/README.md) | Of 30 successful solver rows, only the 150-task factory violates the tested capacity bound under the stated assumptions | Check solver conventions |
| [07 · Battery terminal value](07-battery-terminal-value/README.md) | W7 still loses at least $2,662 across three panels with arbitrary continuation prices from zero to twice each closing price | Optimize the original dispatch |
| [08 · State-limited phylogenetic characters](08-six-state-phylogenies/README.md) | Proposed exact threshold 3r+1 for r ≥ 4, plus a linked-quartet lower bound. A direct count gave one realization in each of 1,926 trials and three larger tests | Obtain human review |
| [09 · Five-stage futility designs](09-five-stage-designs/README.md) | Four local optimality maps with 26 possible winning schedules and eight boundary points under separate error caps | Audit the model and horizon proof |
| [10 · Neural operators on real systems](10-neural-operator-transfer/README.md) | Randomized selection reduces worst expected excess RMSE on the five known systems after tuning from 15.96% to 12.62% | Test external systems |
| [11 · Crystal grid optimization](11-crystal-grid/README.md) | Gap above 0.115 eV per cell in the fixed grid model on every 4 × 4m × 4n cell with m,n ≥ 2, allowing all species to move | Extend to arbitrary periods |
| [12 · Fullerene Clar numbers](12-fullerene-clar-bound/README.md) | Clar number at least v/10 for every (k,1) construction with k ≥ 4. Both smaller parameters met the rounded target on 1,829 tested parents | Prove the two smaller cases |

## Working on a problem

1. Open its README and check the next test. Follow the parent link for existing findings and formal status.
2. Start with the reproduction instructions if a baseline exists. Keep code under `scripts/` and saved outputs under `results/`.
3. Add dated evidence and limitations to the README. Update sources and record both failed and successful tests.
4. For a result worth circulating, complete the [research record](TEMPLATE.md#research-record) and link a pinned version of its evidence. Review public disclosure before posting new material.

The numbers are stable identifiers within this collection. The [dated review](../publication_scout/scouts/2026-12-27-cross-disciplinary/README.md) preserves the original snapshot. Update this table and [index.json](index.json) when the working folders change. Established PS-L projects keep their [existing layout](../publication_scout/opportunities/README.md).
