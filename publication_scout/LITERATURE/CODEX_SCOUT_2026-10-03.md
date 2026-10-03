
# Codex scouting report: ten high-probability publication candidates

**Date checked:** 2026-10-03 UTC  
**Scope:** new areas outside the current 56-lead pool, with emphasis on public testbeds, exact validators, and results that can become a paper without proprietary data.  
**Status:** provisional scouting leads, not claims of novelty or acceptance. Each lead has a pre-registered 48-hour pilot and a kill rule. No public submission, contact, or disclosure is authorized by this note.

## How to read the ranking

H means high conditional publication likelihood: a public benchmark or validator exists, a small result is separable, and the first experiment can falsify the idea quickly. H- means high-to-medium: still credible, but more exposed to compute, licensing, or novelty risk. A pilot must pass before a lead is promoted to GO or receives an opportunity folder.

| rank | lead | area | likelihood | why it is publishable |
|---:|---|---|---|---|
| 1 | SC-01 | IHTC-2024 health-care timetabling | H | live benchmark, official validator, open upper-bound table |
| 2 | SC-02 | open-energy solver robustness | H | public LP/MPS set, reproducible runner, immediate numerical question |
| 3 | SC-03 | ERCOT RTC+B storage bidding | H- | new market design, versioned data, runnable reference stack |
| 4 | SC-04 | battery model fidelity and decision value | H- | public code and a clean sensitivity/crossover question |
| 5 | SC-05 | FD-Bench fluid-ML reproducibility | H- | open benchmark with 85 baselines and 10 scenarios |
| 6 | SC-06 | RealPDEBench sim-to-real transfer | H- | paired real/sim data and fixed metrics |
| 7 | SC-07 | HydroGym RL transfer claims | H- | 42 validated environments and a precise transfer claim |
| 8 | SC-08 | ProOPF executable-model verification | H- | 12K requests, 121 expert cases, executable ground truth |
| 9 | SC-09 | stochastic-OR benchmark sensitivity | H- | public code, canonical queue models, explicit sensitivity protocols |
| 10 | SC-10 | calendar-aware RCPSP benchmark | H- | 12 CC-BY instances with reproducible generators and validators |

## SC-01 — IHTC-2024: exact decomposition audit and remaining upper bounds

**Question.** After locking the admission-day, room, and operating-theater decisions, how often can the nurse-to-room-and-shift layer be closed exactly, and which remaining public instances admit a certified cost improvement?

**Evidence.** IHTC-2024 publishes 30 public instances, test instances, solution files, and a C++ validator. A September 2026 paper already improved five instances by exact nurse-layer reoptimization and reports improvements of 0.075%–0.125%. The opportunity is therefore not repeat the paper; it is a complete, independently reproducible audit of all instances, with new improvements only where the existing decomposition leaves slack.

**48-hour pilot.** Download the public instances, validator, and best solutions. Reproduce the five reported scores from the Zenodo pipeline; then run the same exact layer model on every remaining public solution and produce a table of closed/uncertified layers, objective deltas, and runtime.

**Kill rule.** Stop if the validator/data cannot be reproduced, or if every untouched instance is either already layer-optimal or requires the full coupled problem.

**Minimum publishable unit.** A certified reproducibility note plus any new upper-bound certificates; even a negative all-public-nurse-layers-audited result is useful if the harness and certificates are released.

**Route.** Operations Research / OR analytics / automated timetabling special issue.

Sources: [IHTC site](https://ihtc2024.github.io/), [recent exact-reoptimization paper](https://arxiv.org/abs/2610.00044), [solution/validator archive](https://doi.org/10.5281/zenodo.22061899).

## SC-02 — Open Energy Benchmark: solver rankings under numerical normalization

**Question.** Do solver rankings and optimality-gap conclusions survive standardized scaling, presolve, feasibility tolerances, and reproducible version pinning across open energy-planning LP/MILP instances?

**Evidence.** The Open Energy Benchmark supplies public LP/MPS files, a runner, solver configurations, historical yearly versions, and an analysis website. That makes a narrow numerical-robustness paper possible without proposing a new solver.

**48-hour pilot.** Select 20 representative models spanning size and formulation family. Run HiGHS and SCIP (and Gurobi only if an existing license is available) under pinned versions and three tolerance/scaling regimes. Record wall time, termination status, primal/dual residuals, objective agreement, memory, and rank correlation.

**Kill rule.** Stop if all rankings are invariant to meaningful tolerances and no reproducible numerical/termination discrepancy appears.

**Minimum publishable unit.** A reproducible solver-benchmark-sensitivity artifact with a standardized metadata schema, confidence intervals over repeated runs, and a documented correction to any unstable ranking.

**Route.** Energy Systems / Optimization and Engineering / benchmark paper.

Source: [open-energy-transition/solver-benchmark](https://github.com/open-energy-transition/solver-benchmark).

## SC-03 — ERCOT RTC+B: causal bidding under forecast-error stress

**Question.** In the post-December-2025 Real-Time Co-optimization Plus Batteries market, how much value is attributable to the six-dimensional co-optimized action space rather than to forecast skill, and where do causal LP policies fail under controlled forecast error?

**Evidence.** The open ercot-rtcb-bench repository provides versioned post-RTC+B data, a 117-day historical release, a perfect-foresight upper bound, causal LP baselines, an audit record, and a current v0.2 re-pinning. The repository explicitly documents two forecast-error improvements that failed preregistered replication—an unusually strong starting point for a careful paper.

**48-hour pilot.** Re-run the canonical v0.2 backtest. Add a deterministic forecast-error sweep (bias, variance, and correlated reserve-price errors) while holding the policy class fixed. Report regret to the perfect-foresight bound, infeasibility/constraint counts, and whether the published ordering changes.

**Kill rule.** Stop if the data card cannot support a clean causal perturbation, or if the ordering is unchanged and the paper would only restate the repository.

**Minimum publishable unit.** A preregistered robustness map and audit file that distinguishes market-design value from forecast-model value; no claim of market profitability beyond the benchmark assumptions.

**Route.** Applied Energy / Energy Economics / Climate-AI workshop.

Source: [ercot-rtcb-bench](https://github.com/karthikmattu06-hue/ercot-rtcb-bench), DOI [10.5281/zenodo.20204994](https://doi.org/10.5281/zenodo.20204994).

## SC-04 — Battery model fidelity: a crossover map for dispatch decisions

**Question.** When does a higher-fidelity battery model change the decision (dispatch, reserve, or degradation trade-off), rather than merely improve state-of-charge trajectory fit?

**Evidence.** The public bess-opt-benchmark code accompanies a 2025 study comparing model fidelity for MPC-based storage optimization. The code, lockfile, and parallel simulation runner make a controlled parameter sweep feasible.

**48-hour pilot.** Reproduce one published scenario, then sweep resistance/efficiency drift, forecast-error scale, cycle penalty, and horizon. Build a crossover map of cases where the simple and detailed models choose different actions and where the objective/regret difference exceeds a predeclared threshold.

**Kill rule.** Stop if the models never change the action ranking in the tested domain, or if the published code cannot be run without an unavailable proprietary solver.

**Minimum publishable unit.** A decision-centric sensitivity paper with exact scenario definitions, paired dispatch traces, and a public analysis notebook; do not overclaim generality beyond the tested regime.

**Route.** Journal of Energy Storage / Applied Energy short paper.

Sources: [paper](https://arxiv.org/abs/2506.17059), [MIT-licensed code](https://github.com/martincornejo/bess-opt-benchmark).

## SC-05 — FD-Bench: case-wise generalization and leakage audit

**Question.** Does the published ranking of data-driven fluid simulators persist under case-wise splits that hold out entire flow scenarios, resolutions, initial conditions, or time windows, rather than random samples?

**Evidence.** FD-Bench claims a unified, reproducible evaluation of 85 baselines across 10 flow scenarios and explicitly includes resolution/initial-condition/time-window generalization. That makes a focused audit complementary to, rather than duplicative of, the benchmark.

**48-hour pilot.** Run the smallest public subset containing at least five models and three scenarios. Compare random, trajectory-wise, and scenario-wise splits; compute rank correlation, physical residuals, and uncertainty over seeds. Freeze all preprocessing before looking at results.

**Kill rule.** Stop if the public code/data are unavailable, or if rankings and conclusions are unchanged under all meaningful split definitions.

**Minimum publishable unit.** A reproducible split protocol, rank-stability table, and one actionable recommendation for future fluid-ML benchmarks.

**Route.** Journal of Computational Physics / ML for Physical Sciences / reproducibility track.

Source: [FD-Bench](https://arxiv.org/abs/2505.20349).

## SC-06 — RealPDEBench: which metric predicts sim-to-real transfer?

**Question.** Among data-oriented and physics-oriented metrics, which ones predict real-world error after simulation pretraining, and does a small calibration set beat generic fine-tuning?

**Evidence.** RealPDEBench has five paired real/sim datasets, three tasks, eight metrics, and ten baselines; the paper reports measurable sim/real discrepancies and provides the data and instructions.

**48-hour pilot.** Choose one dataset with a clear temporal task. Reproduce one baseline, then compare zero-shot simulation transfer, normalization-only calibration, and a small real-data fine-tune. Pre-register the metric-to-real-error correlation and report confidence intervals over seeds.

**Kill rule.** Stop if a dataset or baseline cannot be reproduced, or if every metric is equally uninformative and no calibration effect is detectable.

**Minimum publishable unit.** A metric-predictiveness and calibration study, with a public evaluation script and strict separation of calibration and test data.

**Route.** ICLR/NeurIPS scientific-ML workshop or a physics-ML journal.

Sources: [paper](https://arxiv.org/abs/2601.01829), [benchmark site](https://realpdebench.github.io/).

## SC-07 — HydroGym: controlled audit of transfer-efficiency claims

**Question.** Does the reported roughly 50% reduction in training episodes transfer across seeds, Reynolds numbers, geometries, and solver choices, versus a fixed classical controller baseline?

**Evidence.** HydroGym advertises 42 validated environments, non-differentiable and differentiable solvers, and transfer studies with approximately 50% fewer episodes. The claim is specific enough for an inexpensive reproduction before attempting an algorithmic extension.

**48-hour pilot.** Use one 2-D environment and one held-out Reynolds-number or geometry shift. Run five fixed seeds for RL with and without transfer, plus the classical controller, under equal simulator-call budgets. Report effect sizes, not just mean episodes.

**Kill rule.** Stop if the environment cannot be installed, if equal-compute accounting is impossible, or if the transfer advantage vanishes with five seeds.

**Minimum publishable unit.** A compute-matched transfer audit with released seeds/configuration and a clear boundary on where the efficiency claim holds.

**Route.** AIAA Journal / Journal of Fluid Mechanics: Machine Learning and Data Sciences / RL-for-science workshop.

Source: [HydroGym](https://arxiv.org/abs/2512.17534).

## SC-08 — ProOPF: executable-model verification and deterministic repair

**Question.** Can a lightweight verifier-plus-repair pass convert structurally invalid language-model OPF programs into feasible, solver-accepted models, and what failure classes remain?

**Evidence.** ProOPF-D contains 12K natural-language requests paired with executable implementations; ProOPF-B contains 121 expert-annotated cases with ground-truth code. That enables an evaluation based on executable feasibility and objective quality rather than text similarity.

**48-hour pilot.** Run the public 121-case suite with two accessible open models or recorded public outputs. Classify syntax, variable-domain, constraint, unit, and feasibility errors. Add a deterministic repair pass (schema checks, unit/domain checks, solver-backed infeasibility diagnosis) and measure pass-rate and objective changes.

**Kill rule.** Stop if model outputs cannot be obtained under a reproducible license, or if the benchmark already contains an equivalent repair protocol.

**Minimum publishable unit.** A failure taxonomy, a deterministic verifier/repair baseline, and a held-out evaluation split; no claim that repaired models are operationally safe.

**Route.** INFORMS Journal on Data Science / software-engineering-for-optimization / LLM-for-OR venue.

Source: [ProOPF](https://arxiv.org/abs/2602.03070).

## SC-09 — Stochastic-OR benchmark: sensitivity beyond the canonical examples

**Question.** How stable are analytical and learning-based policy rankings across the public benchmark's instance families, hyperparameters, and policy-class restrictions?

**Evidence.** The OR-benchmark companion exposes two canonical queueing models, five case studies, hyperparameter sensitivity, and a restriction-vs-unrestricted policy comparison. This is intentionally a benchmark-audit lead, not a duplicate queueing theorem from the existing pool.

**48-hour pilot.** Re-run the two-class queue and N-model experiments with the published seeds. Add a held-out grid of slowdown thresholds and holding-cost ratios; compare rank stability, sample complexity, and policy-class effects with paired confidence intervals.

**Kill rule.** Stop if results are exactly stable and the extension produces no structural interaction, or if the code cannot reproduce the companion figures.

**Minimum publishable unit.** A benchmark extension that isolates one robust interaction (for example, when action masks help or distort learning) and releases all seed-level results.

**Route.** Operations Research / INFORMS Journal on Computing / reproducibility track.

Sources: [OR-benchmark companion](https://dakshmittal30.github.io/OR-benchmark-website/), [code link](https://github.com/namkoong-lab/OR-benchmark-experiments).

## SC-10 — CA-RCPSP: calendar constraints reverse heuristic rankings

**Question.** Do work calendars, breaks, holidays, and disruptions reverse the ranking of common RCPSP heuristics compared with unconstrained continuous-time instances?

**Evidence.** The CC-BY CA-RCPSP repository provides 12 reproducible multi-scale instances (tiny through large), explicit calendar objects, expert-informed disruption scenarios, a nine-point validator, generators, and baseline results.

**48-hour pilot.** Reproduce all 12 instances and validate them. Solve the tiny/small cases exactly or to certified bounds; apply controlled calendar perturbations (break placement, holiday density, shift pattern) to compare four heuristics on makespan, calendar compliance, and disruption recovery.

**Kill rule.** Stop if the baseline tables cannot be reproduced, if the 12 instances are too underpowered for a paired effect, or if calendar perturbations never change rankings.

**Minimum publishable unit.** A controlled calendar-ablation benchmark with exact small-case checks, effect sizes, and a released perturbation generator.

**Route.** Journal of Scheduling / Computers & Industrial Engineering / benchmark paper.

Sources: [dataset and code](https://github.com/aftab-fr/carm-plus-dataset), DOI [10.5281/zenodo.20553817](https://doi.org/10.5281/zenodo.20553817).

## Intake and anti-duplication decision

These are provisional SC-* candidates, not yet PS-Lnnn leads or GO opportunities. They deliberately avoid counting the existing open-shop, queueing, IRDCS, and tree-labelling work as new discoveries. Promote only the candidates whose 48-hour pilot passes its kill rule and whose novelty check finds no direct duplicate. No new opportunity folder is created in this scouting block.

## Direct-scan limitation

Five requested scouting agents were dispatched, but all hit the platform usage cap before returning research. This report is therefore a direct primary-source scan by the root agent, with that limitation recorded rather than silently treating the scouts as successful.
