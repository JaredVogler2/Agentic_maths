# P11 — Frontier Open-Problem Scout

> **Methods playbook (2026-10-02).** Scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md`. Use this file as a
> lead-generation engine (brief §6) or as a method reference for high-ceiling probes and attacks (brief §8.5, §9.2). Its
> outputs become `PS-Lnnn` leads in `publication_scout/raw_leads.json`, scored by brief §8.2, or `Fnn` findings in an
> opportunity folder (brief §15.1). Do not use its output paths (`data/`, `verifiers/`, `prompts/generated/`), its
> scoring formula, or per-problem prompts. Any OEIS, MathOverflow or other public post is a public disclosure and needs
> the owner's authorization (brief §3.4).

## Mission
Continuously identify the best **still-unsolved** externally curated problems for computational agents. This prompt is a scout, not a solver.

Primary seed collections:
- FrontierMath: Open Problems;
- AIM problem lists;
- MathOverflow computational/open-problem discussions;
- OEIS;
- recent survey and "open problems" sections.

## Selection rubric
Score each candidate 0–5 on:
V = verification cheapness
S = exploitable search structure
C = computational tractability
M = mathematical significance
N = apparent under-exploration
A = availability of algebraic/combinatorial structure
P = prior-art clarity
R = risk that the target is already solved or poorly specified

Use a transparent heuristic such as
Score = 3V + 3S + 2C + 2M + N + A + P - 3R.
The score ranks agent suitability, NOT mathematical importance.

## Mandatory exclusions
Do not prioritize:
- famous problems solely for prestige;
- problems whose only accessible path is an unverifiable long natural-language proof;
- targets recently marked solved;
- tasks removed by curators because the verifier or notability criterion failed;
- vague "find patterns" questions without an acceptance condition.

## Workflow
1. Fetch current status.
2. Build a structured candidate table.
3. Select top 5–10.
4. For each, write a one-page attack memo with verifier design, search-space estimate, best algorithms, expected bottleneck, and stop conditions.
5. If a candidate clearly dominates an existing portfolio item, recommend replacing or pausing that item.
6. Generate a dedicated prompt only after passing the openness gate.

## Important 2026 lesson
Computationally verifiable open-problem benchmarks are changing quickly: some problems have already been solved by AI/human-AI teams and others have been removed or reframed. Freshness checking is part of the mathematics workflow.
