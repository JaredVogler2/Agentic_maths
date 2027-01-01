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

## Shared records

The two studies analyze **11,088 distinct scored records**. They share 1,300 text scores and 1,800 voice scores, or 3,100 records overall. The text overlap consists of the default GPT-4.1 and o4-mini telecom panels (456 each) and the Opus 5 banking panel (388). The voice overlap comprises all 900 December Gemini Live 1 scores and all 900 December GPT Live 1.2 scores. The submission file hashes match and the 18 paired voice tables agree. In those 900 task pairs both succeed on 732, Gemini alone on 60, GPT alone on 63 and neither on 45. These shared successes and failures add no observations.

| Scored records | Third-attempt study | Resource-limits study | Shared | Distinct |
|:--|--:|--:|--:|--:|
| Text | 4,888 | 2,600 | 1,300 | 6,188 |
| Voice | 3,600 | 3,100 | 1,800 | 4,900 |
| Total | 8,488 | 5,700 | 3,100 | 11,088 |

The resource-limits study includes an additional 1,300 October calls on complete comparison cells. Its reconstruction also checks excluded calls for completeness. The third-attempt study includes 1,800 additional November calls. Both studies use the same task rewards on shared records. Their questions differ and their results cannot be treated as independent replications.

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
