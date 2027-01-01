# Evidence, dates and transfer limits

[Series index](README.md) · 1 January 2027

A newer model can change observed decisions. A claim proved for explicit assumptions remains conditional on those assumptions. Every model-dependent number below belongs to a named release or generated panel. The studies do not establish a current ranking of deployed systems.

## What moved when the evidence changed?

- **A change in checkpoint size.** On 512 matched prompts in [Study 13](trees/), changing between Qwen3.5-0.8B and 2B altered 508 strings of first-choice, second-choice and other ranks. Transferred nominal robust trees lost 70 of 80 within-template comparisons to a refit and tied the other ten. A one-prompt product refit recovered 60.3% to 80.9% of the mean improvement in these two directions. See the [transfer record](trees/evidence/transfer.txt) and [subset record](trees/evidence/refresh.txt). Four templates and one family do not supply a general sample-size recommendation.
- **A change in the retry panel.** Preserving pairwise tables can leave a third attempt undecided in [Study 17](fallback/). The half-value example in the 2025 retail panel did not recur in the 2026 banking panel. The latter has a quarter-value example. The domain, models and test setup changed. On a four-model voice panel from November and December 2026, a domain-specific backup rule with a positive fixed-panel guarantee lost four net success units when tested on withheld task families at a quarter-value call price.
- **A change in benchmark date and scoring policy.** In the December 2026 submissions of [Study 18](gates/), the Gemini Live 1 entry trails GPT Live 1.2 by three task successes. Counting successes only with an Interaction pass yields a lead of 73 to 279 for the Gemini entry. Dropping nonresponse or excluding telecom removes the positive guarantee. The October packages do not show the same guarantee on the common complete cells. Among the 732 December tasks both entries solved, the Interaction lead remains 24 to 322. Adding the Generation requirement on those same successes admits a difference from −15 to 222. The entries differ in evaluation conditions. The intervals bound unknown associations and ratings on a fixed set of calls.
- **A change in vote conversion.** In [Study 20](calibration/), the number of judges needed to reproduce the 100K panel’s human totals can change with the treatment of weak votes. A single randomized rule on the seven shared judges’ votes needs at least about 0.590% common tolerance on expected point totals. Exact matching on 100K forces a discrepancy above 1% on 140K. The timing of the judge release and the age of the answers being judged must be reported separately.

## Evidence by study

**[11 · Prefix scheduling](prefix/SOURCES.md)**. The 2026 Harvard Madsys release supplies two prefix traces. The primary experiment groups consecutive completions in eights. A second analysis uses arrival order. Requests in a group are treated as ready together and the retained prefix starts empty. The loss is measured in modeled block work and completion cost.

**[12 · Memory limits for decoding](peak/SOURCES.md)**. The FreeInference agent trace supplies request lengths. The experiment constructs simultaneous launches and imposes overruns. A separate finite example uses a 16-token page. The observed frequencies refer to the constructed batches.

**[13 · Speculative decoding](trees/SOURCES.md)**. In January 2027 the project ran two pinned 2026 Qwen3.5 checkpoints on the same 512 generated prompts. Greedy target ranks were recorded at six positions even past a rejection. No serving kernel or realized latency was measured.

**[14 · Status update scheduling](age/SOURCES.md)**. Mathematical inputs and generated histories. Reliability is independent across devices and attempts. The long-run bounds fix the parameters. The synchronized-start example also permits reliability to vary with population size.

**[15 · Lost-sales inventory](inventory/SOURCES.md)**. Constructed demand laws with exact costs. The first law uses demand 1, 2 or 6. The all-lead example uses 1, 2 or 66. Both comparisons use an empty start and permit real orders. Numerical parameter choices were exploratory.

**[16 · Branching inspections](inspection/SOURCES.md)**. Explicit families, exhaustive small trees and probabilistic existence arguments. All unit-cost fair constructions have independent 50% outcomes. A fixed list pays for irrelevant tests until the system answer is determined.

**[17 · Third-attempt recovery](fallback/SOURCES.md)**. The June 2025 retail and telecom observations and 2026 banking observations are separate finite panels. Pairing trial labels changes the replay distribution. Four November and December 2026 voice packages supply a separate test of hiding higher-order counts, with one trial per task and model. The method requires an explicit verifier and a defensible model of retries.

**[18 · Agent resource limits](gates/SOURCES.md)**. Two text comparisons and two pairs of 2026 voice submissions. December refers to the submitted packages. The online simulator, grading and configuration were not held identical. The uncertainty interval allows arbitrary within-cell pairings given the available summaries.

**[19 · Maintenance triage](triage/SOURCES.md)**. The engineering benchmark uses simulated NASA C-MAPSS engines. A July 2026 forecast release supplies five predictors. The same 102 urgent engines enter five comparisons, giving 510 predictor–engine cases. The precision policies are counterfactual reporting scenarios.

**[20 · Human and automated votes](calibration/SOURCES.md)**. The 2026 Soft-Elo release supplies judge assessments of earlier Arena comparisons. The 18,927 cases are a common-coverage subset. The MT-Bench application uses older records again. Assignment uses human results in hindsight.

## Overlap and interpretation

Studies 17 and 18 share 1,300 text records and 1,800 voice scores. The 8,488 and 5,700 analyzed records give 11,088 distinct scores after subtracting the 3,100 in common. The two studies answer different questions and should not be treated as independent replications.

Numbers of paths, assignments, parameter choices and alternate rules are computational coverage counts. They are not independent human subjects or independent deployments. The papers state how the data are generated or selected. The replay scripts test numerical claims. Proofs, originality, operational impact and publication priority still need external assessment.

## What was reproduced?

Each study has a short check and a full offline replay in a fresh copy, with recorded output and a SHA-256 file list. Study 11 uses a C++17 compiler for its complete run, and Study 13 uses pinned scientific Python libraries. Original model inference, fetching third-party archives and redrawing figures are separate operations. In Study 19 the exact real-score result needs the original pairings from the pinned sources. In Study 20 reconstructing the local histogram extrema and some other vote-level constraints also needs the original files. The distributed material retains aggregated tables and derived evidence in accordance with the respective study source ledgers.

The source ledgers distinguish manuscript inspection, bibliographic records and abstract-only comparisons. Some article pages require institutional access or limit automated requests. A resolved DOI establishes the identity of a reference. It does not establish a full-text priority review. All projected next experiments are proposals.
