# Agentic Maths Research Lab

## Research goal

Develop results that other researchers can test, challenge and build on. Each advance should identify the question it answers, show what changed relative to prior work and preserve enough evidence for an independent replay. Track publication readiness, technical applications and disclosure history separately. Public release can affect patent rights.

## Find a research problem

| Start here | Contents |
|---|---|
| [Research portfolio](portfolio/README.md) | 20 working papers in operations research, industrial engineering and AI. [Studies 11–20](portfolio/ai/README.md) add model-serving, agent evaluation, maintenance, scheduling and inventory results with standalone reproducibility packages. |
| [Downloads and research archive](problems/archives/2026-12-28/README.md) | Review packets for 08–11, six study snapshots, working notes and [large data files](https://github.com/JaredVogler2/Agentic_maths/tree/research-data-2026-12-28) |
| [Cross-disciplinary problems](problems/README.md) | 12 problem folders with dated progress logs, sources, scripts and results |
| [Evidence for review](problems/records/README.md) | 08, 11, 09 and 12 with proposed contributions, critical checks, related work and a reproducible archive |
| [Established projects by field](problems/PORTFOLIO.md) | 78 project READMEs, including parked and completed work |
| [Research hub](publication_scout/README.md) | Program documentation, [current status](publication_scout/MASTER_STATUS.md) and [generated findings index](publication_scout/INDEX.md) |
| [New problem template](problems/TEMPLATE.md) | Structure for a question, evidence, reproduction and progress |

Scheduled runs follow the [discovery program](prompts/DAILY_DISCOVERY_PROGRAM.md).

## Original program · September 2026

The portfolio and operating prompts below describe the first research cycle.

A reproducible, agent-oriented research program for attacking **open mathematics problems that are computationally searchable and independently verifiable**.

## Objective

The repository is deliberately not centered on famous headline conjectures. It prioritizes problems with:

1. a precise open statement;
2. a finite or parametrically searchable component;
3. cheap independent verification of positive results;
4. meaningful mathematical value if resolved or materially improved;
5. an attack surface for SAT/SMT, CP-SAT, MILP, exact arithmetic, graph algorithms, CAS, evolutionary/local search, GPU enumeration, or automated proof tools;
6. enough structure for multiple coding agents to pursue genuinely different approaches.

## First research portfolio

### Tier A — concrete externally documented open targets
- **P01 — Baillie–PSW pseudoprime:** construct a composite passing the standard BPSW test.
- **P02 — Rational Diophantine septuple:** find seven distinct nonzero rationals with all 21 pair products plus one rational squares.
- **P03 — Earth–Moon / biplanar graph construction:** improve the constructive lower-bound side of the biplanar chromatic-number problem.
- **P04 — Exact congruence-cover problem:** search for a finite exact cover in which every congruence class hits the interval at least three times.
- **P05 — Exact congruence-cover family:** investigate the remaining all-n existence question with minimum modulus at least 3.
- **P06 — Gog–Magog bijection:** computationally discover a statistic-preserving bijection / recursive rule.

### Tier B — discovery engines
- **P07 — OEIS open-conjecture miner**
- **P08 — Graph-invariant conjecture and counterexample engine**
- **P09 — Extremal graph counterexample factory**
- **P10 — Diophantine construction miner**
- **P11 — FrontierMath/open-problem scout**

## Operating prompts
- **00_MASTER_ORCHESTRATOR.md** — top-level research director.
- **00_NOVELTY_AND_OPENNESS_GATE.md** — mandatory current-status/prior-art check.
- **00_VERIFICATION_PROTOCOL.md** — independent verification and certificate requirements.

## Critical rule

A computation is not a proof unless the proof is actually complete. A search that finds no counterexample establishes only the explicitly searched finite region. Every claimed discovery must have a machine-checkable certificate or a rigorous proof, an independent verifier, and a fresh literature/prior-art search.

## Sources used to seed the portfolio

The initial portfolio was screened on 2026-09-23 against current public sources including Samaritan Research / FrontierMath Open Problems, the American Institute of Mathematics problem-list collection, OEIS, and MathOverflow's discussion of open problems amenable to computational experiments. Agents must re-check status at the beginning and end of every serious run because open problems can be solved at any time.
