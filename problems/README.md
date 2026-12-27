# Research problems

[Browse 78 established projects by field](PORTFOLIO.md) · [Research hub](../publication_scout/README.md) · [New problem template](TEMPLATE.md) · [JSON index](index.json)

## Research review

The [review guide](records/README.md) covers 08, 11, 09 and 12. It connects each proposed contribution to its evidence, known limitations and the next test. Start with the [related work](records/RELATED_WORK.md) or run the [offline checks](records/review.sh). The proofs and numerical results await external review.

The two manuscript drafts cover [periodic SrTiO₃](11-crystal-grid/MANUSCRIPT.md) and [the proposed exact threshold for phylogenetic characters](08-six-state-phylogenies/MANUSCRIPT.md). Both are open for review. The latest cycle also includes [separate statistical error limits](09-five-stage-designs/SEPARATE.md), [fixed-site exchange costs](11-crystal-grid/SHARP_EXCHANGE.md) and [pentagon paths in fullerenes](12-fullerene-clar-bound/PENTAGON_PATHS.md).

## Cross-disciplinary questions

Each folder includes the question, a dated progress log, evidence, limitations, code and the next test. The 27 December follow-up separates computational checks from broader claims that remain open. Project links connect narrower follow-ups to their longer research histories.

| Problem | Current evidence | Next step |
|---|---|---|
| [01 · Platelet inventory decisions](01-platelet-inventory/README.md) | 216 archived means matched. Corrected sampling lowered held-out cost in 86 of 108 paired runs | Validate external seeds |
| [02 · Metallic glass prediction](02-metallic-glass/README.md) | 120 fits. ExtraTrees led the MLP on all nine disjoint comparisons | Test CrabNet |
| [03 · Counting units in FAERS studies](03-faers-counting-units/README.md) | No common integer total fits five rows at N = 7,037,004 under the tested assumptions | Audit extraction |
| [04 · FreeSolv uncertainty estimates](04-freesolv-uncertainty/README.md) | Ranking flipped with weighting across 640 compounds | Resolve 105 records |
| [05 · Time-series classifier selection](05-classifier-selection/README.md) | Three fixed splits beat adaptive stopping in 95 of 100 reorderings | Match compute |
| [06 · Scheduling benchmark durations](06-scheduling-durations/README.md) | 150-task schedule attains 195.12 minutes under explicit rules | Confirm semantics |
| [07 · Battery terminal value](07-battery-terminal-value/README.md) | W7 loss persisted across the equal-charge extension range | Re-optimize |
| [08 · State-limited phylogenetic characters](08-six-state-phylogenies/README.md) | Proposed nᵣ = 3r+1 for all r ≥ 4, via a construction balancing the state counts for any 4 through n−3 characters | External review and priority check |
| [09 · Five-stage futility designs](09-five-stage-designs/README.md) | Four local optimality maps with 26 possible winning schedules and eight boundary points under separate error caps | Audit the model and horizon proof |
| [10 · Neural operators on real systems](10-neural-operator-transfer/README.md) | Real-test data identified in all training regimes. Five-system comparison complete | Get simulation scores |
| [11 · Crystal grid optimization](11-crystal-grid/README.md) | Proposed sharp exchange cost of 35.110124948… eV per pair, plus a boundary penalty, with oxygen and cation sites fixed | Review the sharp cost and mixed defects |
| [12 · Fullerene Clar numbers](12-fullerene-clar-bound/README.md) | All specified modified leapfrogs meet the target. A weighted pairing computes the exact bipartization cost for a fixed matching | Find matchings outside this family |

## Working on a problem

1. Open its README and check the next test. Follow the parent link for existing findings and formal status.
2. Start with the reproduction instructions if a baseline exists. Keep code under `scripts/` and saved outputs under `results/`.
3. Add dated evidence and limitations to the README. Update sources and record both failed and successful tests.
4. For a result worth circulating, complete the [research record](TEMPLATE.md#research-record) and link a pinned version of its evidence. Review public disclosure before posting new material.

The numbers are stable identifiers within this collection. The [dated review](../publication_scout/scouts/2026-12-27-cross-disciplinary/README.md) preserves the original snapshot. Update this table and [index.json](index.json) when the working folders change. Established PS-L projects keep their [existing layout](../publication_scout/opportunities/README.md).
