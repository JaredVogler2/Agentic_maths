# F01 The N = 7 Coulomb case is already claimed by a public machine-checked Lean proof

Opportunity: PS-L083 · Date found: 2026-10-03 · Label: `PRIOR_ART_COLLISION` · Track(s): P

## Claim
Literature identification, not a mathematical claim of ours. As of 2026-10-03 the exact question of this lead ("Prove
rigorously (with a checkable certificate) that the pentagonal bipyramid uniquely minimizes the Coulomb (1/r) energy
of 7 points on the unit sphere") has a public, unrefereed, machine-checked answer:
- GitHub `huwngtran/thomson-n7-lean` (S4), README "Snapshot of 2026-09-27": Lean 4 theorems `thomson_seven` and
  `thomson_seven_unique`, "for every configuration x of seven distinct points on the unit sphere of R^3,
  E(x) = sum_{i<j} |x_i - x_j|^-1 >= E(P) = 14.4529774142..., where P is the regular pentagonal bipyramid, and that
  equality holds only when x is P moved by a linear isometry and relabelled." 17,895 lines; Mathlib only; standard
  axioms; Lean Comparator and a second kernel (nanoda) reported as passing. "The proof was produced by ten Claude
  Sonnet 5.5 agents over about 15 hours in September 2026." Repository description (search result): "Statement not
  human-certified. Not peer reviewed." Announced in a Vals AI blog post on 2026-09-28 (S5) and in the news (S10);
  Wikipedia mentions it (S8).
- GitHub `alejandrozarco/thomson-n7-log` (S6, Zenodo 10.5281/zenodo.23086382, 2026-09-29 to 10-03): the same result
  for the logarithmic energy (conjecture of Armentano et al., arXiv:2502.10152) and the Riesz s = 2 energy, with
  certificates and a Lean formalisation; "not peer reviewed".
- The method comes from Kryvonos-Liehr-Taylor, arXiv:2609.22077 (2026-09-18, S3), who prove the N = 8 log and
  Coulomb cases (computer-assisted, Lean-verified). Their Table 1 of known minimisers omits N = 7.

## Evidence
`literature/SOURCES.md` (S3-S8, inspection levels, hashes in `literature/SHA256SUMS.txt`); READMEs saved as
`literature/README_*.md`.

## Verification
We did not build or audit the Lean proof (the GitHub API for the repository was not enabled for this session; the
README was read through raw.githubusercontent.com). Our verifier (F02) agrees with the claimed E(P) to 20 digits.

## Novelty
Searched 2026-10-03: arXiv API (ids 2301.05090, 1001.3702, 2609.22077, 2502.10152; queries on "Thomson",
"seven points", "pentagonal bipyramid"); Semantic Scholar citations of 2301.05090 (one: S3); three web searches;
Wikipedia. The scout record (2026-10-02, "no N = 7 activity found") missed S4, published five days earlier.
Novelty class (§10): literature identification.

## Caveats and open questions
- S4 is unrefereed and AI-agent produced; its statement is "not human-certified". A human check of the Lean statement
  (`ComparatorChallenges/ThomsonN7.lean`, first 310 lines) is the remaining gap, but that is reviewing someone else's
  result, not a contribution for this program.
- The same model family (Claude) produced S4 and this probe; agreement between them is correlated evidence.

## Provenance
Probe run claude/jolly-faraday-ajtslt, 2026-10-03 (one agent; Claude Opus model family). Reproduce: read
`literature/SOURCES.md` and re-run the arXiv/GitHub lookups listed there.

## Promotion
Not promoted.
