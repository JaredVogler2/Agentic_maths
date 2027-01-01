[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 19 · Industrial engineering

# Which urgent engines can a good forecast miss?

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/triage/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

In a 5,045-truck maintenance benchmark, a model flags 37 urgent trucks but the first 253 inspections include six. The same confusion matrix and 80 improved loss scores still allow every count from zero through 37.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md) · [Scania queue](scania.pdf) · [Score constraints](scania_scores.pdf) · [Reporting design](scania_design.pdf) · [Linked engines](linked.pdf) · [Certificates](groups.pdf) · [Rank movement](displacement.pdf) · [Full-precision verification](evidence/precision-source.txt)

## First questions for review

Test the truck loss and label certificates. Check why equality and improvement differ. Which capacity-specific counts would the intended user have chosen before seeing outcomes?

## Study guide

An inspection team has room for the lowest fifth of predicted remaining lives, rounded up. A simulated engine with at most 15 cycles left is urgent. What follows from a model's published error scores?

**How many digits matter?** Five fitted predictors from a July 2026 release miss 52 of 510 urgent predictor–engine cases. The same 102 urgent engines appear under each model. First treating each model separately and holding each forecast and target list fixed, we vary the assignment and compare reports for RMSE and mean asymmetric error on each model and cohort.

| Information retained | Maximum misses | With true-life histograms by forecast quartile |
|:--|--:|--:|
| Both scores no worse than recorded | 488 | 192 |
| Both match their three-decimal reports | 487 | 192 |
| Both equal as exact real numbers | 52 | 52 |

The three-decimal rule is a hypothetical disclosure. Each of the 40 reassignment witnesses also strictly improves both unrounded scores. The one-miss difference comes from the base Transformer on FD003. Exact equality identifies the true **values** paired with these fitted forecasts. That conclusion depends on the forecast lists and would be unwarranted from a numerical display.

**One life per engine.** Linking the five forecasts on the same row changes the sharp set under score ceilings to 11–401. Adding urgent counts by forecast quartile gives 27–101. Full life histograms in those quartiles give 27–99. All intermediate totals are witnessed. The [linked analysis](LINKED.md) covers the score limits, a hardness result with two predictors and an algorithm for near agreement. A ceiling permits score improvements. It differs from matching an exact display.

**Synthetic counterexample.** On the same NASA C-MAPSS cohorts, two deliberately constructed assignments have identical prediction and signed-error histograms. Both have zero bias and correlations above 0.91. One misses all 102 urgent engines and the other misses none. [The FD002 example](figures/coverage.pdf) shows where the lead changes when capacity varies with the service horizon. These are offline comparisons using known targets and simulated engines.

Start with the [paper and precision appendix](paper.md), [source ledger](SOURCES.md), [offline transcript](evidence/replay.txt), [original-precision checks](evidence/precision-source.txt) and [machine-readable results](evidence/report.json).

## A workshop with limited staffing

[Scania Component X](SCANIA.md) supplies a separate check on real vehicle records. We model a hypothetical assessment queue on 5,045 test trucks whose histories were randomly truncated. The primary classifier alerted on 37 of 60 urgent cases. The first 253 assessments reach six. With the ordinary confusion matrix fixed, even improving **all 80** benchmark losses simultaneously allows any count from 0 to 37. Matching the actual losses to three decimals as a group identifies all the measured urgent counts on the fitted lists.

The [score analysis](SCANIA_SCORES.md) explains why another exact loss curve with the same nominal matrix can still hide a 16-truck gap. The [reporting design](SCANIA_DESIGN.md) shows which extra counts a workshop could request when staffing varies. The benchmark uses a repair label. These results do not estimate the effect of intervening. See the [source, limitations and refit instructions](SCANIA_SOURCE.md).

## Offline verification

Use Python 3.10 or later without optimization. Both checks use only the standard library.

    python -B quickcheck.py
    python -B replay.py

The short script checks the equal-error constructions from [the distributions](evidence/distributions.json) and [the pairings](evidence/trades.json). The full replay checks 216 cohort-policy cases, enumerates 229,376 small assignments and capacity choices and uses 55 independent dynamic programs. It verifies the three-decimal maxima of 487 and 192 from the [40 synthetic assignments](evidence/display_witnesses.json) with the stored forecast precision. The [assignment verifier](scripts/display.py) also checks 96 small dual bounds against exhaustive permutations. The [exact-score checker](scripts/exact_scores.py) tests both unique and ambiguous assignments offline.

## Source checks and optional reconstruction

Verifying exact real-valued equality on the **fitted** predictions requires the original pairings. The commands below use the [optional dependencies](requirements.txt). Each source check reads two pinned archives, about 24.5 MB combined. To avoid repeat downloads, add --nasa and --archive to each with paths to the NASA and Yan ZIP files.

    python -m pip install -r requirements.txt
    python -B scripts/extract.py
    python -B scripts/display.py --source
    python -B scripts/exact_scores.py
    python -B scripts/source_linked.py

The [extractor](scripts/extract.py) checks all 4,242 test forecasts. The display check verifies the same three-decimal reports and boundaries on native values. The exact-score check tests uniqueness on 24 fitted partitions, two forecast precisions and two score conventions. All 96 checks leave one assignment of target values per forecast list. The [linked source check](scripts/source_linked.py) tests all five base-model rank permutations in each cohort against the original forecasts and checks each synthetic list at full precision. No training code is run.

To search for alternative witnesses and redraw the figures, supply unused output names. Both search procedures may take several minutes. The three-decimal search is heuristic and can return different candidates. A reader can certify the archived witnesses directly with replay.py.

    python -B scripts/display_search.py new-display.json
    python -B scripts/display.py --witnesses new-display.json --source
    python -B scripts/trades.py fresh-trades.json
    python -B replay.py --trades fresh-trades.json
    python -B scripts/plot.py triage-redrawn.pdf
    python -B scripts/plot_coverage.py coverage-redrawn.pdf

## How to read the evidence

* No raw NASA files, engine identifiers, sensor readings or training code are included. The capped life distributions are aggregate counts. Forecasts are independently sorted and stored as integer ten-thousandths of a cycle. The actual forecast-to-target mapping is omitted.
* [Relative ranks and certificates](evidence/linked.json) use row order by the CNN-LSTM with dual attention. Ranks are zero-based. The [checker](scripts/linked.py) verifies 33 synthetic linked lists, integer prices and the bounds with [recorded counts](evidence/linked_check.json). The [order tests](scripts/link_order.py) check both complexity arguments on [small cases](evidence/link_order.json).
* Each model's four service-count rows refer to the first 10%, next 10%, next 10% and remainder in forecast rank, with cumulative ceilings. The columns count cases whose capped true remaining lives are at most 15, 30 or 60. These rows are used only to reconstruct observed coverage. The quartile counts provide separate optional constraints for the sensitivity test.
* Score budgets include an integer sum of squared errors and integer bias sum in the stored units, plus outward intervals for the sums of the two exponential conventions at scale 10 to the power 22. The [bounds](scripts/bounds.py) check score ceilings. The [loss calculations](scripts/metrics.py) support exact comparisons with rounding intervals.
* The three-decimal witnesses list synthetic true-life values by increasing forecast rank. No actual forecast-to-engine assignment is included.
* Prediction profiles and the new reassignment tests adapt [Hong Yan's 2026 code and run artifacts](https://doi.org/10.5281/zenodo.21330745) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original author did not participate in this audit.

### Independent extensions

The [second linked audit](GROUPS.md) and [grouped enumeration](scripts/linked_groups.py) recheck the three ranges even at +0.01 slack on both scores. The [source check](scripts/linked_native_audit.py) is optional and needs both original archives. The [displacement result](DISPLACEMENT.md) and [finite checks](scripts/displacement.py) consider adjacent reversals and the role of distinct life counts.

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
