# Sources for Five-stage futility designs

[Problem](README.md) · [Screening method](../../publication_scout/scouts/2026-12-27-cross-disciplinary/SOURCES.md)

## Research and data links

- [paper](https://doi.org/10.1080/10618600.2025.2612633)
- [supplement](https://doi.org/10.6084/m9.figshare.31062046.v1)
- [PS-L066](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L066_k-stage-phase2-designs/STATUS.md)
- [four timed-out jobs](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L066_k-stage-phase2-designs/work/A1_exact_bnb/timeouts_C.jsonl)

## Literature search

SciSpace, 27 December 2026. Each query returned 20 records. Screening used titles and selected abstract excerpts. Publication status and priority need confirmation.

- Do any exact algorithms certify all K=5 phase II single arm futility design optima or minimax values from Chen's particle swarm tables with alpha and beta both 0.10?
- Have exact methods independently replicated Chen Fang Chen Zhou Lee Wong's Swarm-Based Search Procedure for Finding Optimal Multi-Stage Designs for Phase II Clinical Trials?

### Selected records

- [Optimal futility stopping boundaries for binary endpoints](https://scispace.com/papers/optimal-futility-stopping-boundaries-for-binary-endpoints-12yot0srpu?utm_source=chatgpt&utm_medium=tool) — 2024 · Michaela Maria Freitag, Xieran Li, Geraldine Rauch · BMC Medical Research Methodology · Journal Article

## 27 December 2026 · Follow-up evidence

- [timed-out rows](../../publication_scout/opportunities/PS-L066_k-stage-phase2-designs/work/A1_exact_bnb/timeouts_C.jsonl)
- [Table S2 transcriptions](../../publication_scout/opportunities/PS-L066_k-stage-phase2-designs/verification/internal_consistency.out)
- [class C definition](../../publication_scout/opportunities/PS-L066_k-stage-phase2-designs/work/A1_exact_bnb/README.md)

## Separate error limits and a second exact search · 27 December 2026

This targeted SciSpace screen used titles and selected abstract excerpts. Each question returned 20 records with possible overlap. The search cannot establish priority. Full texts and later versions require comparison.

- Which papers give exact optimality or sensitivity regions under separate type I and type II errors for multi-stage futility-only binomial designs with five stages?
- What exact search algorithms for single arm phase II trials did multistage designs for binary outcomes using conditional power compare to optimal k-stage designs? year:2025-

The [separate-limit calculation](SEPARATE.md) asks which schedule wins for every budget pair in four small rectangles. [Optimal futility stopping boundaries for binary endpoints](https://scispace.com/papers/optimal-futility-stopping-boundaries-for-binary-endpoints-12yot0srpu?utm_source=chatgpt&utm_medium=tool) considers binary futility boundaries. [Design paper Samples of exact k-stage group sequential designs for Phase II and Pilot studies](https://scispace.com/papers/design-paper-samples-of-exact-k-stage-group-sequential-45ep2235xa?utm_source=chatgpt&utm_medium=tool) addresses exact multistage group tests. [Adaptive clinical trials based on design-optimal e-values with automatic curtailment: An application to single-arm trials with binary data](https://scispace.com/papers/adaptive-clinical-trials-based-on-design-optimal-e-values-k8gn31l2ksh2?utm_source=chatgpt&utm_medium=tool) considers a different sequential design class. Compare objective, permissible looks, early decisions and error definitions before comparing optima.

The screened records did not establish an independent solution to these four schedules or their two-parameter regions. The original paper and supplement linked above still require direct verification against the repository's transcription. The findings are conditional mathematical benchmarks.

## 28 December 2026 UTC · Direct supplement and code comparison

We retrieved [version 1 of the Figshare deposit](https://api.figshare.com/v2/articles/31062046/versions/1). The MD5 digests matched the deposit. The [supplement PDF](https://ndownloader.figshare.com/files/61001188) had SHA-256 `28dad9f15ae969c439d13f42160e539ccf9207baf0be016742851dca7789f372`. The [code ZIP](https://ndownloader.figshare.com/files/61001191) had SHA-256 `bb6d8fa5309be7a469bb1828bf3a20235a41509ce7521a8c6f8df7d74145aba1`. We read the files without running their optimizer.

Table S2 on page 12 specifies five looks, a .15 probability difference and limits (.10,.10). The schedules for comparison with the four former timeout rows are as follows. Expected sizes are as displayed to two decimal places.

| Objective | p₀ | Cumulative cutoff / time | EN₀ |
|---|---:|---|---:|
| Minimax | .30 | 9/34 14/48 17/54 20/61 25/69 | 49.00 |
| Minimax | .50 | 17/37 18/40 27/54 36/67 41/72 | 53.97 |
| Optimal | .40 | 6/19 14/36 20/48 29/67 41/91 | 46.33 |
| Optimal | .50 | 9/21 16/33 25/48 37/68 49/89 | 45.10 |

In `kStageP2A_Objective.R` the feasible minimax criterion is N + EN₀/N. Since 0 < EN₀ ≤ N, this orders designs by N and then by EN₀. The other criterion is EN₀. The C++ routine in `kstagecli/kStageP2A.cpp` uses continuation above the previous cumulative cutoffs and a lower-tail stop at the current look. At qk = 0 the cutoff routine in `util.R` rounds each cohort size times a number in [0,1] to an integer increment. This matches the deterministic class C cutoff convention. The [new mixture analysis](MIXTURES.md) introduces a different error requirement across schedules.

**Nominal versus realized N.** In `genKStageDesign.R` and `util.R`, the nominal continuous total is allocated as fixed minima plus a residual times five nonnegative weights summing to one. The squared sine/cosine representation realizes every such weight vector in exact arithmetic by using the fraction of remaining weight at each step as the next squared cosine. Each cohort is rounded separately. Thus the realized total is within 2.5 of the nominal one. With integer search endpoints the realized total lies within two beyond either endpoint. Both shifts are possible even with the default minimum cohorts (10,1,1,1,1). At nominal 70 the five unrounded cohorts (20.6,12.6,12.6,12.6,11.6) sum to 70 and round to 72. At nominal 30 the cohorts (12.4,4.4,4.4,4.4,4.4) sum to 30 and round to 28.

Table S3 lists configurable minima and nominal limits. The default upper limit 70 cannot account for every Table S2 total. No particular run settings are inferred. The four earlier deterministic winners and all displayed randomized components satisfy m1 ≥ 10 observations at the first look, at least one per later cohort and nonnegative cutoff increments. For integer nominal intervals containing their realized totals they are representable by taking unrounded integer cohorts. Thus restricting the deterministic benchmark to these cohort minima preserves its optimum when the other assumptions and inclusion of the winner hold. Exact run settings, broader priority and independent proof review remain open.

## 28 December 2026 · Comparing design classes

A targeted SciSpace screen asked “Which sequential trial designs optimize expected sample size using randomized stopping and pre-randomized single-arm multistage binomial futility designs?” and returned 20 records, with overlap. [Law, Grayling and Mander](https://scispace.com/papers/optimal-curtailed-designs-for-single-arm-phase-ii-clinical-14ak2aomcl?utm_source=chatgpt&utm_medium=tool) study curtailment with stopping after individual observations. [Hutson](https://scispace.com/papers/optimizing-one-sample-tests-for-proportions-in-single-and-jfkyp1ejv781?utm_source=chatgpt&utm_medium=tool) studies optimization of single- and two-stage tests for proportions. These are related design problems. The [three-calendar claim](MIXTURES.md) specifically concerns random choice of up to five scheduled observation times before observing outcomes, interim futility decisions, unconditional error limits and four specified numerical cases. Further comparison with optimal group sequential testing, discrete randomization, and random mixtures of stopping rules is necessary before claiming priority.

## 28 December 2026 UTC · Sources for the calendar manuscript

The [review manuscript](calendars.pdf) uses the two minimax schedules from Table S2 audited above. Its other two comparison rows and the first three-calendar certificates were public by [revision 93a06e166844e082f0ec5bef73dcc66ae2c2430f](https://github.com/JaredVogler2/Agentic_maths/tree/93a06e166844e082f0ec5bef73dcc66ae2c2430f/problems/09-five-stage-designs). The [new conditional calculation](scripts/calendar_checks.py) independently checks the numerical comparison and the error perturbations.

Crossref records supplied publication details for [Chen et al.](https://api.crossref.org/works/10.1080/10618600.2025.2612633), [Simon](https://api.crossref.org/works/10.1016/0197-2456%2889%2990015-9) and [Neyman and Pearson](https://api.crossref.org/works/10.1098/rsta.1933.0009). The power bound is derived in Section 6 of the manuscript. The detailed design comparison draws on the Figshare supplement and software above.

Europe PMC abstracts support two narrower contextual statements. [Hutson, PMID 40805264](https://europepmc.org/article/MED/40805264) introduces simulated normal noise into a proportion test. [Law, Grayling and Mander, PMID 35077268](https://europepmc.org/article/MED/35077268) consider stochastic curtailment including early stopping for promising outcomes. This latter paper differs from the Law et al. record in the earlier screen. The records establish context only. A systematic full-text search for prior three-calendar necessity results remains open.

## 28 December 2026 UTC · External review comparisons

Two additional SciSpace searches returned 20 records each before deduplication.

- When do constrained finite horizon optimal stopping and sequential hypothesis testing require mixtures of multiple deterministic sampling or stopping policies to minimize expected sample size under type I and II error constraints?
- Which studies consider choosing fixed group sizes or randomizing observation stage times before sampling in optimal group sequential tests with Bernoulli responses?

The following comparisons use abstract excerpts, with citation metadata checked through Crossref. A full-text priority comparison remains open.

| Reading | Question for a specialist |
|---|---|
| [Therneau, Wieand and Chang](https://scispace.com/papers/optimal-designs-for-a-grouped-sequential-binomial-trial-37k6n52qum?utm_source=chatgpt&utm_medium=tool), [Biometrics 1990](https://doi.org/10.2307/2532095) | Their geometric characterization and enumeration concern grouped binomial trials. Does the admissible design class include convex mixtures over different complete calendars with ordered-history decisions? |
| [Novikov and Popoca-Jiménez](https://scispace.com/papers/optimal-group-sequential-tests-with-groups-of-random-size-5gehl8idgq?utm_source=chatgpt&utm_medium=tool), [Sequential Analysis](https://doi.org/10.1080/07474946.2022.2070213) | The abstract specifies independent random group sizes with given distributions. What changes when the full joint law across groups is a decision variable? |
| [Novikov](https://scispace.com/papers/group-sequential-hypothesis-tests-with-variable-group-sizes-3a2dnk90?utm_source=chatgpt&utm_medium=tool), [Communications in Statistics](https://doi.org/10.1080/03610926.2023.2231155) | Compare the role of observation-dependent choices of sample size with the preassigned schedule here. |

The earlier [ten-page draft](https://github.com/JaredVogler2/Agentic_maths/blob/2c9e44a039762f3330596677f31278f46bf6685f/problems/09-five-stage-designs/calendars.pdf) predates the exact cost of omission. Both versions are public.
