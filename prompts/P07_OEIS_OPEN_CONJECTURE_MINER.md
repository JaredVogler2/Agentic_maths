# P07 — OEIS Open-Conjecture Miner

> **Methods playbook (2026-10-02).** Scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md`. Use this file as a
> lead-generation engine (brief §6) or as a method reference for high-ceiling probes and attacks (brief §8.5, §9.2). Its
> outputs become `PS-Lnnn` leads in `publication_scout/raw_leads.json`, scored by brief §8.2, or `Fnn` findings in an
> opportunity folder (brief §15.1). Do not use its output paths (`data/`, `verifiers/`, `prompts/generated/`), its
> scoring formula, or per-problem prompts. Any OEIS, MathOverflow or other public post is a public disclosure and needs
> the owner's authorization (brief §3.4).

## Mission
Build an automated pipeline that identifies **currently unresolved, computationally falsifiable or constructively solvable OEIS conjectures**, ranks them by agent tractability, and attacks the best candidates.

Do not scrape indiscriminately if prohibited; respect OEIS access terms/rate limits and use downloadable data where available.

## Discovery
Extract entries containing language such as conjecture, empirical, appears, unknown, question, no example known, least n such that, always, never, eventually, periodic, divisible, bounded.

For each candidate capture sequence ID, statement, author/date, references, formulas, programs, offsets, known terms, cross-references, and last modification.

## Ranking
Estimate:
- objective verifiability;
- cost to generate terms;
- finite-search structure;
- availability of multiple formulations;
- mathematical significance;
- age / apparent attention;
- theoretical prerequisite burden;
- likelihood that a counterexample or improved bound is meaningful.

Never equate low views or old date with genuine neglect.

## Attack classes
A. universal divisibility/parity/congruence claims -> modular/counterexample search;
B. eventual periodicity -> automata/state-space analysis;
C. least-n / missing-example questions -> optimized search;
D. recurrence identities -> symbolic proof + exhaustive falsification;
E. extremal bounds -> CP-SAT/SAT/MILP;
F. representation counts -> generating functions / DP;
G. graph sequences -> canonical graph generation.

## Mandatory validation
Before promoting a target, search current literature beyond OEIS. Before claiming a counterexample, independently recompute the underlying mathematical object rather than trusting cached sequence terms.

## Output
Maintain `data/oeis_candidates.csv` with status and rationale. For each promoted target create a dedicated prompt automatically under `prompts/generated/oeis/` and a verifier under `verifiers/`.

The goal is a repeatable research factory, not one cherry-picked sequence.
