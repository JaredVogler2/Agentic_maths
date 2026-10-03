# F01 The "beat 11/16" target is already claimed publicly (unrefereed GitHub catalog up to 0.69155)

Opportunity: PS-L078 · Date found: 2026-10-03 · Label: `PARTIAL_PRIOR_ART` · Track(s): P

## Claim
The lead's stepping-stone goal ("a certified graph with connectivity above 11/16") is already claimed in public by
the GitHub repository ssiddhantsood/kuramoto-11-16-witness (S7 in `literature/SOURCES.md`): finite simple graphs
built as blow-ups of 6-8 class weighted templates (clique fibers + partial "residue-orbit" cross blocks), with
- an independently audited witness N = 80,002, δ = 55,018, δ/(N−1) = 55018/80001 ≈ 0.687716 (per its README);
- a catalog whose top entry is µ = δ/(N−1) ≈ 0.691553760567 with N = 2·10^60 (status "CONFIRMED /
  independent_2048bit_arb_audit" per its records/README.md).
First commit 2026-07-29, last commit 2026-09-26 (GitHub commits page). Commits are co-authored by "cursoragent"
and a merged branch is named "codex/hessian-stability-certificate", so it was probably produced with AI coding
agents. No arXiv preprint for it was found (2026-10-03). The published literature (S1, Aug 2026) still states
11/16 as the best lower bound.
This is a literature/repository observation, not a mathematical claim of ours.

## Evidence
README.md, records/README.md, the top record's README.md, graph_spec.json and record.json were downloaded
(raw.githubusercontent.com) and read on 2026-10-03. The GitHub API was not reachable from this session (proxy
403), so the commit dates come from the WebFetch rendering of the commits page.

## Verification
We did not run S7's verifiers. F02 independently certifies S7's top *weighted template* (masses, densities, phases
taken from its graph_spec.json) at the template level. The finite-graph transverse argument of S7 (biregular norm
bound) was read but not re-checked.

## Novelty
Novelty class (§10): literature identification (of a competing, unrefereed source). It lowers the novelty of
the lead: anything we produce must beat ~0.69155, not 11/16.

## Caveats and open questions
- S7 is unrefereed; its claims might contain errors. An independent finite-graph check of one of its smaller
  records (N = 80,002 needs a structured verifier, not a dense matrix) would be a modest contribution.
- Priority: if S7's author posts a preprint, any further work here becomes a rediscovery or an improvement on it.

## Provenance
Found by the deep-dive agent, run claude/jolly-faraday-7qhvlh, 2026-10-03, via web search. Disclosure: private.

## Promotion
Not promoted.

## Red-team note (2026-10-03, `red_team/REDTEAM_2026-10-03.md`)
- **Survives; label unchanged (`PARTIAL_PRIOR_ART`), and competition is stronger than recorded.**
- The GitHub API confirms S7's created_at as 2026-07-29 and updated_at as 2026-09-26. The red team re-downloaded the
  top record's graph_spec.json; its sha256 matches the copy used here. The six class degrees, recomputed from the
  spec in integer arithmetic, match S7's numbers.
- On 2026-10-03 the same author created two new public repositories, `ssiddhantsood/kuramoto-block-limit` and
  `ssiddhantsood/kuramoto-step-graphon-persistence` (READMEs and GOALS read). They contain:
  - finite-dimensional block optimisation, with the six-block limit about 0.691553760598 as a conjectured boundary
    optimiser;
  - a proved step-graphon quotient/transverse splitting and a "clique blow-ups preserve strict stability" theorem;
  - planned optimality within the six-block topology, and Lean formalisation.
- They cite Bramburger-Holzer-Williams, arXiv:2402.09276 (graphon to graph persistence), which is now S11 in
  SOURCES.md.
