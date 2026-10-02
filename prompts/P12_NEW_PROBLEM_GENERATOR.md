# P12 — Generate New, Meaningful Computational Mathematics Problems

> **Methods playbook (2026-10-02).** Scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md`. Use this file as a
> lead-generation engine (brief §6) or as a method reference for high-ceiling probes and attacks (brief §8.5, §9.2). Its
> outputs become `PS-Lnnn` leads in `publication_scout/raw_leads.json`, scored by brief §8.2, or `Fnn` findings in an
> opportunity folder (brief §15.1). Do not use its output paths (`data/`, `verifiers/`, `prompts/generated/`), its
> scoring formula, or per-problem prompts. Any OEIS, MathOverflow or other public post is a public disclosure and needs
> the owner's authorization (brief §3.4).

## Mission
Instead of only consuming known conjectures, identify gaps where a computational experiment can formulate a genuinely new mathematical question with a plausible route to theorem or counterexample.

## Method
1. Choose a mature mathematical object class with exact enumeration for small size.
2. Compute a rich invariant database.
3. Search for low-description-length laws, extremizers, forbidden configurations, or phase changes.
4. Falsify aggressively on held-out sizes/families.
5. Search literature for the exact and equivalent statement.
6. Ask whether a proof would teach anything beyond the dataset.

## Good outputs
- a sharp extremal bound with identified equality family;
- an unexpected invariant inequality;
- a finite forbidden-substructure characterization conjecture;
- a new recurrence with combinatorial interpretation;
- an algorithmic complexity boundary suggested by exact census;
- a new bijection suggested by matched refined statistics.

## Bad outputs
- high R^2 regression;
- arbitrary constants fitted to tiny n;
- statements made true by overfitted hypotheses;
- rediscovery of textbook theorems;
- "conjectures" whose verification is as hard as the original computation.

## Standard
Novelty requires a serious literature search. Significance requires a mathematical explanation. Evidence requires exhaustive or adversarial testing. A generated conjecture becomes a research target only when all three are present.
