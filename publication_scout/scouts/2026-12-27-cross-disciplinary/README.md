# Cross-disciplinary research opportunities

> **27 December 2026 snapshot.** [Open the working problem folders](../../../problems/README.md) for current code, results and next steps. The original files here preserve the review and its links.

**27 December 2026** · [Evidence and queries](SOURCES.md) · [Reproduce eight pilots](pilots/README.md) · [Machine-readable index](index.json)

Start with **platelet ordering** for a reproducible change in decisions, **metallic glass** for a harder neural-network test, or **reporting statistics** for an exact calculation that can scale across papers. These have the clearest gap between a small result we can check today and a consequential unanswered question.

| Question | What this review added | Readiness |
|---|---|---|
| [01 · Do fresh shelf-life samples change the trained ordering policy?](../../../problems/01-platelet-inventory/README.md) | Replayed 36 baselines and changed 15 first orders | Retrain |
| [02 · Can glass models generalize to unseen alloy systems?](../../../problems/02-metallic-glass/README.md) | Constructed five disjoint folds and tested a baseline | Retrain |
| [03 · Can published ratios identify what was counted?](../../../problems/03-faers-counting-units/README.md) | Bounded two denominators from ten rows | Validate on new papers |
| [04 · How much does uncertainty metadata change a chemistry benchmark?](../../../problems/04-freesolv-uncertainty/README.md) | Measured three interpretations of the same annotations | Trace sources |
| [05 · How many splits are enough to select a classifier?](../../../problems/05-classifier-selection/README.md) | Compared seven models on 112 datasets | Test independent splits |
| [06 · Are scheduling times comparable?](../../../problems/06-scheduling-durations/README.md) | Checked 30 reported runs against a necessary bound | Resolve units first |
| [07 · Do battery results depend on the end of the week?](../../../problems/07-battery-terminal-value/README.md) | Reconciled two archives into operating and terminal values | Re-solve |
| [08 · Are six-state characters sufficient from 19 leaves?](../../../problems/08-six-state-phylogenies/README.md) | Counted the two outstanding base sizes by tree structure | Verify certificates |
| [09 · Can four five-stage searches be closed?](../../../problems/09-five-stage-designs/README.md) | Isolated the precise timeout cases | Exact search |
| [10 · Can simulated scores pick a real-world model?](../../../problems/10-neural-operator-transfer/README.md) | Separated metric selection from prior work on adaptation | Check overlap |
| [11 · Can an unrestricted crystal grid be certified?](../../../problems/11-crystal-grid/README.md) | Distinguished a feasible energy from a proven optimum | Parked |
| [12 · What remains of a fullerene lower bound?](../../../problems/12-fullerene-clar-bound/README.md) | Separated the apparent correction from a possible extension | Check source first |

### Scope and selection

The [solver survey](https://github.com/JaredVogler2/Agentic_solvers/blob/7513bd71c74510613c01542546aeb055fad6b7f1/agentic_science/SCOUTING_2026-10-03.md) points to the [October shortlist](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md). I checked that handoff, the [research hub](https://github.com/JaredVogler2/Agentic_maths/tree/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout), its status notes, actual opportunity directories and selected findings. The generated index at that revision lists 57 entries while the directory contains 78 PS-L folders. This companion preserves the generated files and existing statuses. Entries 02, 04 and 05 are external additions. The rest resume or narrow repository leads. Numbers here are local reading order.

I prioritized an explicit residual case, a reproducible discrepancy or a missing evaluation that could change a decision. A large field can contain a small neglected question. **Underexplored is a screening judgment** based on the closest work found and what it leaves untested. It is weakest where the search missed the original paper or where a related study is underway. These are exploratory results, without a claim of priority, expert review or general solutions.

For an LLM-assisted run, use one agent to reconstruct the source assumptions and write tests, another to check the result from definitions. Preserve failed cases. A proof, execution trace or independent prediction file should decide the outcome. No particular model version is required or benchmarked here.

## Inventory

**01 · Operations research and learning.** Does correcting shelf-life sampling change which policy is best after training? Hospitals care about waste and shortages, but this question concerns a published simulation only.

[PS-L064](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L064_platelet-inventory-mdp-exact/STATUS.md) identified the estimator issue. In the [eight-period shelf-life implementation](https://github.com/INFORMSJoC/2023.0245/blob/b9c4b01ccfda3b0832c6741fe824b3c580edf3b1/src/m%20%3D%208/ADP.py#L114-L154), the inner loop reuses the replication variable. The resulting decision rule uses row 7 of the random array each time. The [paper](https://scispace.com/papers/platelet-inventory-management-with-approximate-dynamic-uea089yb1wzi?utm_source=chatgpt&utm_medium=tool) studies policy performance. I found no separate evaluation of this exact change.

**Pilot.** A separate zero-continuation implementation matched all 36 published iteration-zero mean costs. Using each replication's own shelf-life row changed 15 initial actions. On the original evaluation paths cost fell in 24 settings, rose in 7 and tied in 5. On 1,000 fresh paired paths per setting the counts were **23, 8 and 5**. Only 16 settings improved in every new batch. [Original comparison](pilots/inventory_m8.csv) · [Fresh paths](pilots/inventory_repeat.csv)

**Next test.** Reproduce the training curves in both versions, vary training seeds and reserve untouched evaluation paths. Report paired uncertainty and rank reversals against the same baselines. If the trained differences disappear, retain the implementation finding alone.

## Glass

**02 · Materials and neural networks.** Do model rankings survive when every composition containing the same set of elements stays in one partition? This matters when screening an unfamiliar alloy family. [Imbalance is known](https://scispace.com/papers/efficient-learning-strategy-for-predicting-glass-forming-3xb35g2d21?utm_source=chatgpt&utm_medium=tool). The narrow question is whether the [CrabNet archive](https://github.com/anthony-wang/CrabNet/tree/457b4d4835737ecbe4dd33e53174bd818bd82143/publication_predictions) supports that transfer claim. [Wang et al.](https://scispace.com/papers/compositionally-restricted-attention-based-network-for-1gvm5fy83f?utm_source=chatgpt&utm_medium=tool)

**Pilot.** Four prediction archives cover 5,675 alloys, omitting five single elements. Just 101 scored rows had element sets absent from both training and validation. Of those 101, 96 were positive. Always predicting positive beat all four on raw accuracy at an analyst-chosen 0.5 threshold. With only five negatives the comparison is fragile. [Counts](pilots/glass.txt)

A [deterministic split](pilots/glass_folds.py) keeps all 393 element sets disjoint across five folds, each with 807 positives and 328 negatives. With the same alloys, a simple nearest-neighbor model fell from **79.64% to 68.11% balanced accuracy**. [Baseline](pilots/glass_baseline.txt)

**Next test.** Refit neural and tree baselines with disjoint validation groups, several group assignments and matched tuning budgets. Report both class recalls and resample whole systems for intervals. Withhold a model ranking if it changes across assignments. The measured drop belongs to the simple baseline.

## Margins

**03 · Statistics and pharmacovigilance.** Can we flag ambiguous counting units from a published table alone? A [100-study preregistration](https://scispace.com/papers/how-reproducible-and-how-robust-are-published-faers-8rrz019iifpj?utm_source=chatgpt&utm_medium=tool) overlaps the broad [PS-L068 audit](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/STATUS.md). Treat it as planned work. Check for results before starting another broad replication.

**Pilot.** [F07](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/findings/F07_m5-internal-consistency/FINDING.md) tested specified totals. We instead bounded **every** possible common first-row total D under a simple unadjusted table. If a is the first cell, R the reporting odds ratio and P the proportional reporting ratio, then D = a(R−1)/(R−P). The overall database size cancels. Intersecting five rows per paper with ±0.005 rounding gives necessary ranges.

| Paper | Integer range | What survives |
|---|---:|---|
| [40773444](https://pubmed.ncbi.nlm.nih.gov/40773444/) | 3,740–3,784 | Includes 3,744 events, excludes 1,078 reports |
| [40008128](https://pubmed.ncbi.nlm.nih.gov/40008128/) | 4,858–4,991 | Excludes both 1,917 and 37,822 |

These exclusions persist at ±0.01. [Bounds and sensitivity](pilots/margins.txt) · [Assumptions](pilots/README.md#margins). Calculations use the repository extraction. Compatibility alone cannot identify the authors’ actual counting process.

**Next test.** Recheck source precision and labels, then blind-test the rule on papers with known counting units. Exclude adjusted ratios, continuity corrections and changing populations. Stop if known tables are falsely excluded. This is a reporting audit only.

## FreeSolv

**04 · Computational chemistry.** How sensitive are hydration-energy comparisons to uncertainty provenance? [FreeSolv](https://scispace.com/papers/freesolv-a-database-of-experimental-and-calculated-hydration-f2z0kn89zl?utm_source=chatgpt&utm_medium=tool) and its [update](https://scispace.com/papers/approaches-for-calculating-solvation-free-energies-and-2jftdr0p2l?utm_source=chatgpt&utm_medium=tool) document the dataset. The narrow issue is how an automated evaluator interprets a recurring note.

**Pilot.** In [v0.52](https://github.com/MobleyLab/FreeSolv/blob/6c7d19b4b565537365ffd22006aa2cd4643200c6/database.txt), 538 of 642 rows carry exactly the same default-only note yet contain 39 distinct experimental uncertainties. Of these, 431 use 0.60 kcal/mol. The inverse-variance-weighted signed error of GAFF minus experiment is **+0.176** as recorded, **+0.117** if those 538 uncertainties are set to 0.60, and **+0.262** if that substitution covers all 583 notes containing “default”. [Results](pilots/freesolv.txt)

**Next test.** Trace the 107 nonmodal exact-note values to primary sources, retaining documented overrides. Compare two prediction methods on identical compounds with source-level resampling. Close the ranking question if results are insensitive. Identical wording need not imply identical uncertainty.

## Series

**05 · Machine learning and algorithm selection.** Can a cheap stopping rule pick a time-series classifier nearly as well as evaluating a large set of splits? [Bake off redux](https://scispace.com/papers/bake-off-redux-a-review-and-experimental-evaluation-of-x2n82tkl?utm_source=chatgpt&utm_medium=tool) compares algorithms. Our narrower target is the cost of deciding early on a given dataset.

**Pilot.** On the 112 datasets shared by seven [archived classifiers](https://github.com/time-series-machine-learning/tsml-eval/tree/c3eeddb10224710d30cf511c24b3863881f39e7a/results/classification/Univariate), choose the winner on the first 1, 3, 5 or 10 result columns. Against the best mean score on fixed columns 10–29, the average shortfalls were **0.775, 0.308, 0.259 and 0.202 percentage points** with uniform tie breaking. [Tie sensitivity](pilots/timeseries.txt)

**Next test.** Train a stopping rule on other dataset families, then compare to fixed budgets using matched validation resamples and an untouched test set. Require equal accuracy within a prespecified tolerance at lower compute. Archived resamples can overlap or differ across sources. These comparisons are descriptive. Use separate validation data to select models in practice.

## Scheduling

**06 · Scheduling and computer science.** Can the reported completion times be reconstructed from the released tasks? [SC-10](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L169) proposed comparing calendars. A basic consistency check should precede algorithm comparison on this [12-instance benchmark](https://scispace.com/papers/an-expert-informed-multi-scale-synthetic-benchmark-dataset-kcv52leep5f6?utm_source=chatgpt&utm_medium=tool).

**Pilot.** In [the release](https://github.com/aftab-fr/carm-plus-dataset/tree/0f821688f5067e7fa55d26167d9b110803c048bc/data), **30 of 30** successful results have a makespan in hours smaller than the largest numeric task duration. Six unsuccessful runs were excluded. In [tiny assembly](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/data/scenarios/tiny/tiny_assembly_demo.json#L17-L19), task T001 has duration 5.87 and the [three results](https://github.com/aftab-fr/carm-plus-dataset/blob/0f821688f5067e7fa55d26167d9b110803c048bc/data/results/per_scenario_results.csv#L5-L7) are 2.62, 3.86 and 3.35 hours. [All comparisons](pilots/schedule_results.txt)

**Next test.** Verify units, mandatory status, processing speeds and instance versions. The lower bound applies only if a required task really takes the listed number of hours. Reconstruct one timestamped schedule before interpreting the discrepancy. Close the issue if the documented conversion explains it.

## Battery

**07 · Energy systems.** Does a forecast adjustment still lose value when policies end with equal stored energy? [SC-03](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L57-L71) concerns battery decisions in ERCOT. [End-of-horizon effects](https://scispace.com/papers/terminal-energy-valuation-and-end-of-horizon-effects-in-igjl6zy93upw?utm_source=chatgpt&utm_medium=tool) are established. The open comparison is the impact on the particular replication panels in this [benchmark](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/tree/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/data/audit).

**Pilot.** For the three W7 replication panels, the adjusted policy minus baseline totals **−$13,660.34**, including **−$10,423.32** from the assigned end value and −$3,237.01 from energy and ancillary services. One panel had a positive total. The earlier W5-R archive uses a different data vintage and fit. [Version correction](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/docs/decisions/0018-fern-sensitivity-corrections.md) · [Panel reconciliation](pilots/battery_results.txt)

**Next test.** Re-optimize both policies using the same ending charge, then continuous multiweek windows. Compare panel signs and uncertainty. Subtracting the end value after the fact cannot simulate a different policy. If rankings persist, close the boundary-effect hypothesis. This is archival accounting for a retired technique.

## Trees

**08 · Evolutionary biology.** Can every unrooted binary tree with n ≥ 19 leaves be uniquely specified by just ⌈(n−3)/5⌉ convex characters using at most six states each? A character groups leaves so the connecting subtrees of different states are disjoint. This is the r = 6 case of [Li and Long's conjecture](https://scispace.com/papers/an-explicit-o-r-log-r-threshold-for-attaining-the-semple-k5i1j6480ft5?utm_source=chatgpt&utm_medium=tool) about how much character information suffices in principle.

**Pilot.** [PS-L065](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/STATUS.md) reports certificates through 21 leaves and a partial second check at 21. Our [independent shape count](pilots/tree_counts.txt) matched those census sizes and counted **52,233** shapes at 22 leaves and **114,796** at 23. Of these, 46,515 and 94,308 respectively have at most eight cherries (pairs of leaves sharing a neighbor). The [12 reduced families](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/findings/F07_bounded-cherry-skeleton-compression/FINDING.md) describe this class.

**Next test.** Verify the full 21-leaf certificates, then partition both new sizes by cherry count. The proposed induction removes five leaves, so the 22 and 23 bases still need full coverage. For larger sizes, try a uniform construction on each remaining family. A failed heuristic does not certify an obstruction. Counts alone say nothing about definability.

## Designs

**09 · Computational statistics.** Which five-stage futility designs minimize sample size under the published constraints? Exact values would distinguish a heuristic's performance from the true limits of the model. The [paper](https://doi.org/10.1080/10618600.2025.2612633) and [supplement](https://doi.org/10.6084/m9.figshare.31062046.v1) are identified in the repository. The literature search returned mostly two-stage work, so external coverage here is weak.

**Review.** [PS-L066](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L066_k-stage-phase2-designs/STATUS.md) reports 108 of 112 benchmark rows and agreement on a 52-row second search. The [four timed-out jobs](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L066_k-stage-phase2-designs/work/A1_exact_bnb/timeouts_C.jsonl) all have K = 5, α = β = 0.10 and p₁ = p₀ + 0.15. At p₀ = 0.30 and 0.50 minimize maximum sample size, then expected size under the null. At p₀ = 0.40 and 0.50 minimize expected size under the null.

**Next test.** Partition by first-stage size, log every pruned range and check binomial probabilities with independent integer arithmetic. Require exhaustive bounds and a feasible witness before declaring an optimum. A timeout is inconclusive. This is a numerical benchmark only.

## Transfer

**10 · Neural operators and physical simulation.** Can a score computed in simulation select a model that performs well on real measurements from a previously unseen system? This would reduce the need for expensive calibration measurements.

**Review.** [SC-06](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L105-L119) identified [RealPDEBench](https://scispace.com/papers/realpdebench-a-benchmark-for-complex-physical-systems-with-sws6icl9s40o?utm_source=chatgpt&utm_medium=tool), with five paired datasets. [Retain-and-Repair](https://scispace.com/papers/beyond-simulation-retain-and-repair-neural-operators-for-xlhmhgmlbg3n?utm_source=chatgpt&utm_medium=tool) addresses adaptation and [shared physics responses](https://scispace.com/papers/shared-physics-responses-recover-hidden-rankings-in-neural-2kdjgznlfjqg?utm_source=chatgpt&utm_medium=tool) address model ranking. The narrower test concerns transferring a metric-selection rule across physical systems before observing the held-out measurements. This is a competitive area with significant overlap risk.

**Next test.** Check these papers' full protocols first. With common models, select a metric on four systems and freeze it for the fifth. Rotate the held-out system. Report excess real error over the best model and compare with selection by simulation error alone. Stop if protocols already match, common predictions are missing or improvements depend on one system. No models were run here.

## Crystal

**11 · Solid-state chemistry.** Can the lowest energy for SrTiO₃ with eight formula units on an 8³ grid be certified without an imposed space-group symmetry? This would give a trustworthy target for approximate crystal search.

**Review.** [PS-L081](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L081_certified-crystal-structure-prediction/STATUS.md) reproduced symmetric cases. In P1 the 40 atoms can occupy 512 candidate sites. The P23 solution at −1267.3573 eV gives a feasible upper bound only. Check [Gusev et al.](https://doi.org/10.1038/s41586-023-06071-y), [the implementation](https://github.com/lrcfmd/ipcsp) and [the neural optimization study](https://scispace.com/papers/crystal-structure-prediction-using-graph-neural-l0469xw4wsr5?utm_source=chatgpt&utm_medium=tool) for identical energy conventions. The missing object is a certificate on this exact instance.

**Next test.** Keep parked pending a search for a superseding certificate. If reopened, fix a translation, check the objective independently and follow the repository's two-core, 25-minute pilot. Require matching bounds. A grid certificate would not settle unconstrained continuous crystal prediction.

## Fullerenes

**12 · Chemical graph theory.** Does the proposed lower bound on disjoint resonant hexagons hold beyond the known small exceptions? Identifying an exact range would clarify which carbon-cage structures the bound describes.

**Review.** [PS-L077](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/STATUS.md) reports eight counterexamples to the quoted bound C ≥ (v−20)/10. For icosahedral C₈₀ the reported value is 4 versus 6 required. Earlier tables already contain conflicting minima. [Statement audit](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/literature/CWY_STATEMENT_RECHECK_2026-10-05.md) · [Original article](https://doi.org/10.1016/j.disopt.2014.05.002). The original conjecture's exact qualifications still need checking. The similarly titled [Clar chains counterexample](https://scispace.com/papers/clar-chains-and-a-counterexample-nyqzzx9bow?utm_source=chatgpt&utm_medium=tool) concerns a different question.

**Next test.** Verify the original statement and subsequent corrections, then independently check the reported 82–112 sweep before extending it. Only if that survives, ask whether C ≥ (v−20)/10 holds for every fullerene with v ≥ 82. This is a proposed restriction. The finite evidence neither proves it nor establishes priority.
