# Scania audit sources and reproduction

## Original materials and attribution

Tony Lindgren, Olof Steinert, Oskar Andersson Reyna, Zahra Kharazian and Sindri Magnússon (2025), [SCANIA Component X Dataset, version 3](https://doi.org/10.5878/bnh5-ka77), Scania CV AB, [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). The source script selects six CSV files from the [versioned deposit](https://researchdata.se/catalogue/dataset/2024-34/3). The accompanying tables are adaptations made by selecting training landmarks, fitting predictions and aggregating outcomes by grade and rank band. The package includes no vehicle identifiers, specifications, raw telemetry or vehicle-level forecast-to-label links. No endorsement by the authors or manufacturer is implied.

* Kharazian et al. (2025), [Scientific Data 12, 493](https://doi.org/10.1038/s41597-025-04802-6), Figure 7 and Table 1. The article gives the anonymized time windows, evaluation populations and asymmetric costs. [Deposited PDF](https://api.researchdata.se/dataset/2024-34/3/file/documentation/Scania_Component_X.pdf).
* Lindgren, [IDA Industrial Challenge 2024 instructions](https://api.researchdata.se/dataset/2024-34/3/file/documentation/2024_IDA_challenge_v2.pdf), pp. 1–3, CC BY 4.0. The challenge warns about possible modifications to frequencies, explains the random truncation of validation and test histories and defines the whole-cohort cost. Participants did not originally receive test labels. Version 3 includes them. This study is a retrospective evaluation with publicly available labels.

## Forecast and validation details

The source replay checks all six official file sizes and SHA-256 digests, disjoint vehicle sets, identical readout headers and strict time ordering within each history. There are 1,516,819 readouts from 33,641 trucks.

| Split | Trucks | Readouts | Labeled examples used | Counts in classes 0 to 4 |
|---|---:|---:|---:|---|
| Train | 23,550 | 1,122,452 | 31,849 | 23,545 / 2,233 / 2,150 / 1,921 / 2,000 |
| Validation | 5,046 | 196,227 | 5,046 | 4,910 / 16 / 14 / 30 / 76 |
| Test | 5,045 | 198,140 | 5,045 | 4,903 / 26 / 15 / 41 / 60 |

For a training truck with a recorded first repair, take positive residual times in $(0,6],(6,12],(12,24],(24,48]$ as classes 4 through 1, and times above 48 as class 0. These endpoint conventions are ours. Censored vehicles contribute class 0 only when more than 48 observed units remain. This excludes 203,215 readouts close to censoring. Sample one eligible readout per vehicle and represented class, using Python's random generator with seed 19 in source order. One vehicle has no eligible example. For each evaluation truck use only the supplied final landmark and its archived label.

Inputs are elapsed time, 105 current counters or histogram entries and 105 rates since the immediately preceding observation. A missing value, missing prior measurement or negative increment makes the affected feature −1. The snapshot control omits rates. Vehicle identifiers, specifications, future readings, repair information and total sequence length are excluded from predictors. Both fits use scikit-learn's `ExtraTreesClassifier` with 96 trees, square-root feature sampling, 12 examples per leaf minimum, no bootstrap, seed 19, one worker and other defaults. See [Geurts, Ernst and Wehenkel](https://doi.org/10.1007/s10994-006-6226-1).

Add $10^{-6}$ to each estimated class probability. Starting with unit multipliers, row-normalize the adjusted scores times the multipliers, then multiply each class multiplier by its validation count divided by its predicted validation mass. Repeat until every absolute count discrepancy is below $10^{-8}$. Apply these same multipliers to test scores. Round normalized probabilities to billionths by largest remainder. Ties in priority use a fixed shuffled permutation with seed 20260619. Neither ordering has any test ties. Aligning class totals does not establish individual risk calibration. Validation also supplies the transferable cuts. It is a development set.

Both fits and all adjusted test probabilities are fixed before the source script opens test labels. The primary 5% comparison, four other staffing fractions and control recipe were specified internally before fitting. The original article already disclosed test class counts. The audit of score precision, exact trades and the discrete minimax designs was developed after examining results. There was no formal preregistration.

## Reproduce the checks

From the study root with Python 3.10 or later, use the standard library and keep assertions enabled.

    python -B scripts/scania.py
    python -B scripts/scania_stress.py

The [profile input](evidence/scania_profiles.json) stores a grade-by-truth matrix, positive grade schedules and sparse rank tables. For each priority, a count row gives band, nominal grade, truth class and count. Paired rows give G band, U band, grade and count, with no truth column. Bands 1–40 end at cumulative ceilings of half-percent increments of the full sample size. Band 41 is the remaining alert tail. The additional summary over every integral capacity uses the original order and requires the source replay for verification.

The [audit](scripts/scania.py) checks the [results](evidence/scania_results.json) from those profiles. The [independent checks](scripts/scania_stress.py) compare against exhaustive small assignments, index every feasible eligible nonzero histogram for 480 field support queries, verify 20,348 block histograms for the spacing rule, check 115,524 signed differences for the maximal trades, and compare the closed formula against 79,404 label placements across 575 parameter choices. A separate two-band allocation recurrence checks all 9,880 three-cut plans on the primary grid. See [counts](evidence/scania_stress.json) and the [offline transcript](evidence/scania_offline.txt).

### Optional fit from the original records

The tested versions are Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0, on Linux with one numerical worker. Use a separate environment for this optional fit. The six downloads total 1,650,123,132 bytes.

    python -m pip install numpy==2.3.5 scipy==1.17.0 scikit-learn==1.8.0
    python -B scripts/scania_source.py --data scania-v3 --download

For an existing folder containing the six CSVs, omit `--download`. [The source script](scripts/scania_source.py) verifies the digests and compares the full aggregate profiles, including all-capacity comparisons, without creating a vehicle-level output. Different numerical libraries or tree implementations can change fitted results. [Recorded source verification](evidence/scania_source.txt).

For a second fit check using the same CSV files, run

    python -B scripts/scania_source_check.py --data scania-v3

The [alternative implementation](scripts/scania_source_check.py) shares the pinned checksums, forecast recipe and tree library. It separately parses the CSV fields, assigns training windows by binary search, alternates row and column probability normalization, and reconstructs grades, priority tables and comparisons across every staffing level using array operations. [Recorded second check](evidence/scania_source_check.txt).

## Related work and scope

[Dimidov, Jafarnejad and Frank](https://arxiv.org/abs/2606.12486v1) use recent observations and boosted trees. We use the five counts from the final predicted column in their Table VI and the XGBoost test cost from Table III for a separate range calculation. Their lower uncapped cost shows why the simple forests here should be read as auditable examples. No individual predictions from that paper are required.

[Kim and Kim](https://doi.org/10.32604/cmc.2025.073492) study cost-sensitive prediction on Component X. [Mraihi et al.](https://doi.org/10.36001/phme.2026.v9i1.4963) describe binary risk prediction with asymmetric threshold optimization. [Hamasha](https://doi.org/10.1108/JQME-05-2026-0105) describes limited-capacity fleet prioritization in a synthetic deployment model. These are adjacent forecasting and decision studies. The proposed contribution concerns which coverage statements follow from those kinds of aggregate evaluation records.

Existing methods include averaging over permutations of tied ranks in [McSherry and Najork](https://doi.org/10.1007/978-3-540-78646-7_38), ordered histogram segmentation in [Wu and Rokne](https://doi.org/10.1145/75427.75472), concave interval optimization in [Wilber](https://doi.org/10.1016/0196-6774%2888%2990032-6), greedy resource allocation in [Federgruen and Groenevelt](https://doi.org/10.1287/opre.34.6.909) and minimizing sums of largest functions in [Ogryczak and Tamir](https://doi.org/10.1016/S0020-0190%2802%2900370-8). We adapt those ideas to the remaining uncertainty in urgent counts. Priority for this exact objective, its uniform-grid solution and the cost-specific constructions still merits independent review.
