# Mandatory Novelty and Openness Gate

> **Superseded 2026-10-02.** Autonomous and scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md`. This file is
> kept for history and as a methods reference; where it conflicts with that brief, the brief wins. Do not use its output
> paths, labels, allocation or resume files.

Run this protocol BEFORE expensive computation and AGAIN before reporting a discovery.

## 1. Freeze the statement
Write the exact target, definitions, quantifiers, sign restrictions, distinctness conditions, equivalence conventions, and current best bound/object. Identify the earliest and most recent sources you can find.

## 2. Current-status search
Search current primary and near-primary sources:
- original authors' maintained pages/bibliographies;
- arXiv and journal databases;
- MathOverflow where relevant;
- OEIS for sequence problems;
- AIM problem lists;
- FrontierMath/Open Problems where relevant;
- GitHub/Zenodo/data repositories for computational records;
- citations to the most recent paper.

Search synonyms and mathematical formulations, not merely the problem's nickname.

## 3. Adversarial refutation search
Act as if the problem is already solved and your job is to find the solution you missed. Search:
- exact title;
- key equations;
- equivalent formulations;
- claimed records;
- recent preprints;
- author names + problem keywords;
- citations since the latest survey.

## 4. Classification
Write one:
- `OPEN_CONFIRMED_AS_OF_YYYY-MM-DD`
- `OPEN_BUT_STATUS_UNCERTAIN`
- `PARTIALLY_SOLVED_REFRAME_REQUIRED`
- `SOLVED_RETIRE`

Include URLs, dates, quotations only when short and necessary, and bibliographic metadata.

## 5. Novelty test for our candidate
Compare the candidate against known objects under all relevant symmetries/equivalences. Re-run searches using distinctive numerical values, invariants, construction language, and method keywords.

## 6. Stop condition
If openness or novelty cannot be established, do not claim a discovery. Preserve the computation as exploratory work and state exactly what remains uncertain.
