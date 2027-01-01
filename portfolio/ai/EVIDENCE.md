# Evidence, dates and transfer limits

[Series index](README.md) · 1 January 2027

A newer model can change observed decisions. A claim proved for explicit assumptions remains conditional on those assumptions. Every model-dependent number below belongs to a named release or generated panel. The studies do not establish a current ranking of deployed systems.

## What should be retested after a model update?

- **Serving and scheduling.** Measure the new cache layout, page sharing, draft ranks, token accounting and execution costs. The [shared-page plan](peak/SHARING_PLAN.md) specifies a stress test outside the original no-sharing model.
- **Retries and evaluation.** Repeat the same tasks with new outputs and frozen scoring rules. Record the same person's linked decisions where permitted. Updating just the judges tests only part of the evaluation pipeline.
- **Operations research.** Recheck physical assumptions when the system changes. For instance, the [inventory result](inventory/fifth.pdf) depends on the specific empirical distribution and continuous orders. A public [sales check](inventory/sales.pdf) found 12 exact matches in 7,422 eligible histories. It supplies no realized inventory costs.

## What moved when the evidence changed?

- **A change in checkpoint size.** On 512 matched prompts in [Study 13](trees/), changing between Qwen3.5-0.8B and 2B altered 508 strings of first-choice, second-choice and other ranks. Transferred nominal robust trees lost 70 of 80 within-template comparisons to a refit and tied the other ten. A one-prompt product refit recovered 60.3% to 80.9% of the mean improvement in these two directions. See the [transfer record](trees/evidence/transfer.txt) and [subset record](trees/evidence/refresh.txt). Four templates and one family do not supply a general sample-size recommendation.
- **A change in the retry panel.** Three pairwise tables can leave a third attempt undecided in [Study 17](fallback/). The half-value example in 2025 retail did not recur in 2026 banking. With [eight October to December 2026 voice packages](fallback/audit.pdf), a backup ranked last on 106 earlier joint failures and first on 45 December joint failures. A common list chosen on the earlier pair gained 3.75 success units on the December pair at a quarter price. Withholding each task family before selecting the list changed the result to a loss of 1.25. The same four backup packages appear in both comparisons. An earlier four-package domain rule is a separate sensitivity test.
- **A change in benchmark date and scoring policy.** In the December 2026 submissions of [Study 18](gates/), the Gemini Live 1 entry trails GPT Live 1.2 by three task successes. Counting successes only with an Interaction pass yields a lead of 73 to 279 for the Gemini entry. Dropping nonresponse or excluding telecom removes the positive guarantee. The October packages do not show the same guarantee on the common complete cells. Among the 732 December tasks both entries solved, the Interaction lead remains 24 to 322. Adding the Generation requirement on those same successes admits a difference from −15 to 222. When a policy ignores nonresponse, a [single monotone rule](gates/unlinked.pdf) using the other four flags and exact issue shares can force a reversal on both comparisons only with a penalty cap above 8/61 for unscored Generation. The entries differ in evaluation conditions. The intervals bound unknown associations and ratings on a fixed set of calls.
- **A change in linkage.** [Study 19](triage/linked.pdf) holds five forecasts together on each simulated engine. With the same ceilings on two scores, the worst total falls from 488 with separate lists to 401 on linked rows. The linked case permits every count from 11 to 401. Keeping the reported quartile histograms leaves 27 to 99. These limits concern one fifth of each cohort and a 15-cycle horizon. They do not estimate performance on an operating fleet.
- **A change in vote conversion.** In [Study 20](calibration/), the number of judges needed to reproduce the 100K panel’s human totals can change with the treatment of weak votes. A single randomized rule on the seven shared judges’ votes needs at least about 0.590% common tolerance on expected point totals. Exact matching on 100K forces a discrepancy above 1% on 140K. The timing of the judge release and the age of the answers being judged must be reported separately.
- **A check on 2026 answers.** The [JudgmentBench supplement](calibration/judgment.pdf) uses eight automatic judges and 1,530 observations from lawyers. Human votes and the two original judges were already present in May. November added six judges on the same assignments. The responses come from three prompted profiles of one generator. Matching both human recovery means, every pooled pair histogram and 24 task likelihoods still permits 300 to 918 disagreements in steps of two. The maximum number of unchanged likelihoods is 24 out of 30 under the two exact mean constraints. This construction allows the selection to depend on human data. In a separate [unknown-link game](calibration/blind.pdf), plans use one judge per triple and reproduce a human histogram on every draw. The May pair guarantees zero matching triples. The November panel can guarantee about 67.53 out of 510 in expectation. An [exact count of plans](calibration/support.pdf) shows six weighted plans already guarantee over 99.7% of this optimum. [Ten equally likely entries](calibration/uniform.pdf) guarantee at most 58.4. One unprotected assignment does better than the optimal ten-plan lottery on the observed links.

## Evidence by study

**[11 · Prefix scheduling](prefix/SOURCES.md)**. The 2026 Harvard Madsys release supplies two prefix traces. The primary experiment groups consecutive completions in eights. A second analysis uses arrival order. Requests in a group are treated as ready together and the retained prefix starts empty. The loss is measured in modeled block work and completion cost.

**[12 · Memory limits for decoding](peak/SOURCES.md)**. The FreeInference agent trace supplies request lengths. The experiment constructs simultaneous launches and imposes overruns. A separate finite example uses a 16-token page. The observed frequencies refer to the constructed batches.

**[13 · Speculative decoding](trees/SOURCES.md)**. In January 2027 the project ran two pinned 2026 Qwen3.5 checkpoints on the same 512 generated prompts. Greedy target ranks were recorded at six positions even past a rejection. No serving kernel or realized latency was measured.

**[14 · Status update scheduling](age/SOURCES.md)**. Mathematical inputs and generated histories with independent successes. The population limit fixes two classes and tie precedence. A separate finite-population result permits more classes and population-dependent constants.

**[15 · Lost-sales inventory](inventory/SOURCES.md)**. A public Maryland sales panel illustrates a hypothetical model with independent demand and real orders. The proof covers every nonnegative fifth observation for the specified four values. Separate results compare fully adaptive ordering and projection, including the case of a fitted forecast.

**[16 · Branching inspections](inspection/SOURCES.md)**. The worst-case construction has independent fair tests. A fixed list must pay for irrelevant tests through certification. The read-once bound permits distinct probabilities. The separate monotone DNF construction uses a probabilistic existence argument.

**[17 · Third-attempt recovery](fallback/SOURCES.md)**. The 2025 retail and telecom panels and 2026 banking panel are separate. The extended analysis of eight October to December 2026 voice packages reuses the same four backups against two primary pairs. These are retrospective assignments of recorded outcomes.

**[18 · Agent resource limits](gates/SOURCES.md)**. Two text comparisons and two pairs of 2026 voice submissions. December refers to the submitted packages. The online simulator, grading and configuration were not held identical. The uncertainty interval allows arbitrary within-cell pairings given the available summaries.

**[19 · Maintenance triage](triage/SOURCES.md)**. Simulated NASA C-MAPSS engines, a July 2026 release and five fitted predictors of remaining life. The 510 cases count 102 engines five times. A separate audit keeps the five forecasts on each engine linked. Precision policies are hypothetical.

**[20 · Human and automated votes](calibration/SOURCES.md)**. Soft-Elo (2026) scores earlier Arena outputs. The 18,927 battles form a common-coverage subset. JudgmentBench adds 1,530 lawyer choices on 2026 answers from three prompted profiles of one model. The May release was expanded to eight automatic judges in November. Selectors can use hindsight.

## Overlap and interpretation

Studies 17 and 18 share 1,300 text records and 3,100 voice scores. The 12,075 and 5,700 analyzed records give 13,375 distinct scores after subtracting the 4,400 in common. The studies address different questions on overlapping data.

Numbers of paths, assignments, parameter choices and alternate rules are computational coverage counts. They are not independent human subjects or independent deployments. The papers state how the data are generated or selected. The replay scripts test numerical claims. Proofs, originality, operational impact and publication priority still need external assessment.

## What was reproduced?

Each study has a short check and a full offline replay in a fresh copy, with recorded output and a SHA-256 file list. Study 11 uses a C++17 compiler for its complete run, and Study 13 uses pinned scientific Python libraries. Original model inference, fetching third-party archives and redrawing figures are separate operations. In Study 19 the exact real-score result needs the original pairings from the pinned sources. In Study 20 reconstructing the local histogram extrema and some other vote-level constraints also needs the original files. The distributed material retains aggregated tables and derived evidence in accordance with the respective study source ledgers.

The source ledgers distinguish manuscript inspection, bibliographic records and abstract-only comparisons. Some article pages require institutional access or limit automated requests. A resolved DOI establishes the identity of a reference. It does not establish a full-text priority review. All projected next experiments are proposals.
