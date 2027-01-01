# Evidence and related work

## Observations and permissions

* The [Sierra Research historical release](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/data/tau2/results/final) is the source of the nine default four-trial files listed in [sources.json](evidence/sources.json). The included [MIT notice](evidence/TAU2-LICENSE.txt) applies to the source release. Only anonymized score masks appear here. The [historical warning](https://github.com/sierra-research/tau2-bench/blob/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/data/tau2/results/final/README.md) distinguishes these data from leaderboard submissions. The maintainers report that 29 airline and 114 retail tasks changed, while the telecom tasks verified against 1.x.
* [June 10, 2025 public runner](https://github.com/sierra-research/tau2-bench/blob/37199f36924c8896f5e048360691f8476cd89ba1/src/tau2/run.py#L206-L214) and [orchestrator](https://github.com/sierra-research/tau2-bench/blob/37199f36924c8896f5e048360691f8476cd89ba1/src/tau2/orchestrator/orchestrator.py#L118-L121) show a shared label per trial and the seed calls. The [LLM utility](https://github.com/sierra-research/tau2-bench/blob/37199f36924c8896f5e048360691f8476cd89ba1/src/tau2/utils/llm_utils.py) permits dropping unsupported parameters. This public snapshot postdates the historical runs. The recorded implementation hashes in [extract.py](scripts/extract.py) differ. The paired labels do not certify reproducibility or common random draws.
* [Official 2026 submission index](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions) and [public hosting configuration](https://github.com/sierra-research/tau2-bench/blob/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/.env.example). [current_sources.json](evidence/current_sources.json) pairs exact metadata URLs with checksummed public S3 artifacts. Four complete 97-task AllTools panels were selected from 2026 submissions, with one additional incomplete file audited. All 16 published pass-to-the-k summaries of the four included models are reproduced from the individual rewards. Only aggregate banking counts are released. No rights over third-party S3 content are assumed. Consult the original terms before further use. [Release notes](https://github.com/sierra-research/tau2-bench/blob/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/CHANGELOG.md) document differences between 1.x and 2.0.
* The historical and 2026 releases were retrieved January 1, 2027 UTC. The archived source hashes pin exact bytes even where mutable public URLs are unavoidable.

## Four-agent voice audit

The [voice source ledger](evidence/voice_retry_sources.json) pins 16 public files in [Sierra Research’s τ²-Bench repository](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79), verified January 1, 2027 UTC. This includes the [manifest](https://raw.githubusercontent.com/sierra-research/tau2-bench/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions/manifest.json), [official frame](https://raw.githubusercontent.com/sierra-research/tau2-bench/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/data/tau2/benchmarks/voice.json), [scoring code](https://raw.githubusercontent.com/sierra-research/tau2-bench/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/src/tau2/metrics/benchmark.py) and the metadata and trial summaries for the four most recent of eight full-frame entries. Dates are submission dates. All have complete task scores in the regional-release-data-v16 revision, with matching task sets, binding revisions and trial index zero. Their four condition fingerprints differ.

| System | Date in 2026 | Protocol notes from submitters |
|:--|:--|:--|
| [Gemini Live 1](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions/gemini-live-1_google_2026-12-16) | Dec 16 | High thinking, default production instructions. |
| [GPT Live 1.2](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions/gpt-live-1-2_openai_2026-12-13) | Dec 13 | Agent identifier gpt-live-aji-alpha. Changed caller screening, tuning on public tasks, a restart and a local preparation issue were disclosed. |
| [Phonic 1.1](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions/phonic-1-1_phonic_2026-11-23) | Nov 23 | Own caller voices with reported matching settings. |
| [Ava Zero](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions/ava-zero_avartha_2026-11-19) | Nov 19 | Hosted system with separate frontend and backend models. |

All four report GPT-5.5 Low as caller. Three explicitly mention seed 300. This does not establish shared caller draws or interchangeable conditions. The analysis uses only task rewards. The [derived histogram](evidence/voice_retry.json) credits Sierra Research and submitting teams at Google, OpenAI, Phonic and Avartha. See the [repository license](evidence/TAU2-LICENSE.txt), copyright 2025 Sierra Research. No conversations, task identifiers, audio, trial files or submitter contacts are included.

## Eight-agent extension on concentrated verifier misses

[When should a fourth agent be available?](AUDIT.md) uses the same four submissions and the remaining four entries under `voice_v2_submissions` in the same pinned manifest. The [standalone script](scripts/voice_audit.py) contains the 21-file source ledger with hashes and checks the 144 cell scores and eight full system scores. Verified January 1, 2027 UTC. The additional packages follow.

| Submitted system | 2026 date | Scored trials | Notes |
|:--|:--|--:|:--|
| [Gemini 3.8 Live extended thinking](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions/gemini-3-8-live-extended-thinking_google_2026-10-07) | Oct 7 | 898 | Historical export. High thinking. |
| [GPT Live 1](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions/gpt-live-1_openai_2026-10-20) | Oct 20 | 891 | Historical export. Medium reasoning. |
| [Grok Voice Think Fast 2.0](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions/grok-voice-think-fast-2-0_xai_2026-10-20) | Oct 20 | 898 | Historical export. High reasoning. |
| [Phonic 1](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions/phonic-1_phonic_2026-10-29) | Oct 29 | 900 | Own caller voices. |

The [historical publication guide](https://github.com/sierra-research/tau2-bench/blob/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/docs/voice-v2-publication.md) describes a corrected Gemini export with 900 scored calls. The pinned October package has two errors. The trial file governs here and the discrepancy is unresolved. Across all eight entries, 13 infrastructure errors are excluded from scored counts. Their effect on the transfer is checked under all binary completions. Entries cover the same 900 keys with eight distinct condition fingerprints. No shared caller draws, live trigger rates, fair comparison of protocols or interventional retry effects are inferred.

The histogram in the script credits Sierra Research and the Google, OpenAI, xAI, Phonic and Avartha submitting teams under the accompanying [MIT notice](evidence/TAU2-LICENSE.txt). In each domain the first number is a multiplicity, followed by six-language masks as in the four-agent audit. From least to most significant, the low eight bits mark failures of G, O, A, P, X, Q, g, o as defined in the supplement. The next eight mark infrastructure errors in the same order. The projected four-agent histogram matches the original extract.

Closest comparisons include [T.-R. Chen on stopped histories and rerouting](https://arxiv.org/abs/2607.08665v3), [Sheng and Lu on version changes](https://arxiv.org/abs/2608.13607v1) and [Zheng and coauthors on shared evidence across verifiers](https://arxiv.org/abs/2609.10969v3). The supplement derives an exact region in audit sensitivity and budget for the value of further backup attempts on a finite panel. It does not estimate those parameters. The comparison to [budgeted uncertainty](https://doi.org/10.1287/opre.1030.0065) and [adversarial filter ordering](https://doi.org/10.1145/1497290.1497300) uses bibliographic abstracts. See the supplement for scope and other primary sources.

## Shared records

The two studies analyze **13,375 distinct scored records**. They share 1,300 text and 3,100 voice scores, or 4,400 records overall. Shared text records are the default GPT-4.1 and o4-mini telecom panels (456 each) and the Opus 5 banking panel (388). Shared voice records are all 1,800 December Gemini and GPT scores and 1,300 October scores on the 13 cells with full coverage in both earlier arms. All four voice submission hashes and 72 cell totals agree. The 18 December paired tables agree too, with 732 shared successes, 60 Gemini-only successes, 63 GPT-only successes and 45 joint failures.

| Scored records | Third-attempt study | Resource-limits study | Shared | Distinct |
|:--|--:|--:|--:|--:|
| Text | 4,888 | 2,600 | 1,300 | 6,188 |
| Voice | 7,187 | 3,100 | 3,100 | 7,187 |
| Total | 12,075 | 5,700 | 4,400 | 13,375 |

The third-attempt study uses 489 further scores from the earlier pair and 3,598 from four backup packages. It tests matched replay under restricted information and verifier misses. The resource-limits study also uses quality summaries. It restricts the linkage between quality and task records. The shared task rewards provide no independent replication.

The [break-even check](scripts/break_even.py) uses only the 114 historical retail masks. It recomputes the half-value decision directly under three sets of constraints. The three banking lower-end gaps for one model triple arise from a single all-failure tensor.

## Primary sources read

* Victor Barres, Honghua Dong, Soham Ray, Xujie Si and Karthik Narasimhan, [τ²-Bench: Evaluating Conversational Agents in a Dual-Control Environment](https://arxiv.org/abs/2506.07982v1), 2025. Establishes benchmark tasks, simulator and reliability convention. We also checked [the later revision](https://arxiv.org/abs/2506.07982v2).
* Soham Ray and coauthors, [τ-Voice](https://arxiv.org/abs/2603.13686v1) and [τ-Multilingual](https://arxiv.org/abs/2609.35820v1), 2026 preprints. The task alignment follows the multilingual setting. Only the task rewards from the pinned submissions enter this study. Quality ratings are analyzed in the companion resource-limits study.
* Stephan Rabanser and coauthors, [Towards a Science of AI Agent Reliability](https://arxiv.org/abs/2602.16666v3), 2026. Discusses repeated seeds, reliability and correlated failures. The present analysis fixes realized outputs and varies the replay design.
* Teng-Ruei Chen, [What Does a Routing Oracle Measure Under Stochastic Decoding? Coupling, Scorer Choice, and Single-Commit Ceilings](https://arxiv.org/abs/2607.03436v4), 2026. Gives taskwise marginal union limits, a product construction and a distinction between routing and hindsight. Our question conditions on eligibility and constrains the same three-label law across tasks.
* Josef Chen, [When Does Combining Language Models Help? A Co-Failure Ceiling on Routing, Voting, and Mixture-of-Agents Across 67 Frontier Models](https://arxiv.org/abs/2606.27288), 2026 preprint. Proposition 3 explicitly establishes the insufficiency of pairwise error laws. This is a starting point here.
* Arjun Kodagehalli Ramachandra and Karthik Natarajan, [Tight Probability Bounds with Pairwise Independence](https://arxiv.org/abs/2006.00516v6), SIAM Journal on Discrete Mathematics, 2023. Sharp Bernoulli probability bounds, including intersections. We derive the elementary three-event case for comparison to the shared-label model.
* Nathan Linial and Zur Luria, [On the Vertices of the d-Dimensional Birkhoff Polytope](https://arxiv.org/abs/1208.4218), Discrete & Computational Geometry, 2013. Latin squares do not exhaust the vertices. A 2026 banking score tensor here makes that distinction operational.
 
Wolfgang Dinkelbach’s [On Nonlinear Fractional Programming](https://doi.org/10.1287/mnsc.13.7.492) (1967) supplies the standard method named in the computation. Bibliographic details were confirmed in Crossref. The optimality test in the paper is self-contained.

The literature review is targeted. Other work on multi-marginal transportation, Fréchet classes or forecast reconciliation could subsume parts of the framework. No priority claim is made.
