[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 17 · Agent reliability

# The value of a third agent after two failures

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/fallback/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

Even three fixed pairwise trial tables can leave the decision to buy a third attempt unresolved.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md)

## First questions for review

Check the shared trial law on text, the common worst-case table on voice and how a real verifier handles errors. Would the rule still help on new task families with matched conditions?

## Study guide

How often can a third agent rescue a task the first two missed? In the text replays, the evaluator applies one trial-matching law to all tasks. In the voice replay each system has one trial per task, and the evaluator can deliberately suppress the higher-order outcome counts. The main analyses assume fresh starts and perfect success checks.

* In the June 2025 retail panel, 86/185 and 96/185 are both attainable recovery rates while preserving all three uniform pair tables. Product resampling gives 91/185. Simply matching the same trial number across all models gives 26/48 and reverses the half-value decision. This latter rule changes the pairwise tables.
* The minimum total variation from product matching to half-value break-even is **1/32** with only the single labels uniform, **9/256** if the initial pair must also be uniform and **3/32** with all three pairs uniform. Each bound is exact.
* In a separate 2026 banking panel with 1,552 observed attempts, one model triple requires fractional matching to attain the lower endpoints. Deterministically assigning one backup label per initial pair misses those endpoints. The gap is small.
* The four newest voice-v2 submissions in the pinned November and December 2026 data have 3,600 scored calls. The candidate backups each recover 13 of 45 shared failures. Just five recoveries coincide. At a price of a quarter success per call, a policy that uses only the service domain has a positive fixed-panel guarantee of 0.25 success units across 900 opportunities. The total drops to −4 when holding out whole task families, under all 120 fixed tie priorities.
* These are exact bounds on replay designs. Real retries can carry state, lack reliable verification or use a prescribed randomization. No seed-coupling assumption about model providers is inferred from the logs.

The companion resource-limits study shares 3,100 of these 8,488 scores. The overlap includes 912 telecom and 388 banking trials plus all 1,800 December voice calls. The two studies analyze 11,088 distinct records in all and address different questions.

Start with [the manuscript](paper.md), [source and license notes](SOURCES.md) and [verification transcript](evidence/replay.txt).

## Offline replay

From this directory, use Python 3.10 or later. The checks need only the standard library.

    python -B quickcheck.py
    python -B replay.py

The first command verifies two explicit pairwise-uniform schedules and the sharp distance to break-even with all pair tables fixed. The second checks [all three break-even distances](scripts/break_even.py) plus 174 ratio and 24 distance certificates with exact rational arithmetic, exercises negative controls and recomputes assignment and Latin-square comparisons. It also compares the full voice transcript with the archived integer checks. It should finish in seconds with a PASS line. Do not enable Python optimization.

The [historical masks](evidence/panel.csv) use one bit per label from 0 to 3. A one means failure. C, G and O denote the historical Claude, GPT and o4-mini arms. The [banking file](evidence/banking.json) retains only aggregate counts of all failures and sole successes in each of 64 lexicographically ordered cells for every three-model subset. In this file C, G, K and Q denote Opus 5, Grok 4.5, Kimi K3 and Qwen 3.8 Max. The [certificates](evidence/certificates.json) store sparse, zero-based primal and dual vectors as fractions. [Model definitions](scripts/model.py) and [distance constraints](scripts/frontier.py) fix the ordering.

## Voice replay and verification errors

The [offline voice script](scripts/voice_retry.py) verifies the [certificate and transcript](evidence/voice_retry_results.txt). It independently enumerates compatible tables by inclusion-exclusion and by splitting the four initial outcome groups. Both methods agree on all 169 distinct sets of margins, including training folds. The final test allows missed failures and unnecessary calls. With no missed failures, seven unnecessary calls among 855 resolved requests erase the observed gain of a uniform third attempt at the quarter-value price.

The [histograms](evidence/voice_retry.json) group canonical tasks by domain and six-language failure pattern. Each row starts with a multiplicity, then the failure masks for en, es, hi, ko, pt, zh. Mask weights 1, 2, 4 and 8 mark failures of Gemini Live 1, GPT Live 1.2, Ava Zero and Phonic 1.1. The observed outcomes are separate simulations. Provider settings differ and no sequential calls were tested.

Run the standalone voice check with the first command. The optional second command verifies 16 public sources and reconstructs the histogram in memory. To use local files add `--archive-dir PATH` with files named by the [ledger](evidence/voice_retry_sources.json) keys.

    python -B scripts/voice_retry.py
    python -B scripts/rebuild_voice_retry.py

## Text source reconstruction and optional solver

Network access is only needed for independent source reconstruction. No command below executes third-party source code. Fetches are in memory and can require several gigabytes of available RAM.

    python -B scripts/extract.py
    python -B scripts/current.py --include-excluded

The first verifies about 211 MB against the [2025 manifest](evidence/sources.json) and compares the score masks. The second checks about 1.03 GB against the [2026 manifest](evidence/current_sources.json) and compares all 1,024 aggregate counts. Omit the flag to skip the incomplete model. Both support a local directory via --archive-dir. Use the original filenames in the first manifest and the unique name fields in the second. The pinned checksums will reject changed S3 files. The public release and the displayed leaderboard may change over time.

[Optional dependencies](requirements.txt) reproduce optimization and plotting. Supply unused output names.

    python -m pip install -r requirements.txt
    python -B scripts/solve.py recomputed.json
    python -B replay.py --cert recomputed.json
    python -B scripts/plot.py retail-redrawn.pdf

The [solver](scripts/solve.py) proposes witnesses. Different optimal solutions are allowed, but the replay requires exact feasibility and agreement of primal and dual values. The [plot](scripts/plot.py) uses the archived certificates.

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
