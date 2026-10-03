# Codex targeted review — 2026-10-03

**Branch:** research/run-2026-10-03-codex-review. **Role:** finish/review. **Claim:** PS-L042.
**Status:** full First-Fit reproduction passed; no ladder promotion; Kryptos overclaim corrected.

## Plan and outcomes

1. Audit First-Fit's reduction, reproduce the finite result and investigate the blocked Smith thesis: DONE for proof review, full regeneration and targeted thesis inspection; PARTIAL for broader novelty. No mathematical blocking flaw found.
2. Correct Kryptos R6.1 with an executable counterexample: DONE and merged in Kryptos PR #60 (`8d9176b2cce2da19a59b3244037ea4486bd92c2e`).

## Evidence

PS-L042 stayed at level 7, VERIFIED_FINITE_RESULT. The full gate regenerated unrestricted invariants of 66, 7,057 and 4,876,733 states. All passed. The width-4 checker verified 793 initial states and 34,371,727 legal transitions. Three lower-bound witnesses passed a new standard-library checker. Two corrupt invariants, ten malformed/invocation controls and three positive search controls behaved as expected. Full log and proof review are in the opportunity folder.

Correctness fixes: negative-control CLI exit propagation; strict invariant parser; explicit parameter/mask limits; a one-command gate which fails on unexpected return codes/results. The automaton transition mathematics was not changed. This was fresh execution of the existing upper search, not a new independent search implementation.

Smith's public dissertation was recovered and the relevant sections inspected. No FF(4)=11 collision was found in that material; the possible later Li–Wu work and broader citation audit remain open. Source checksum and inspection limits are in the review memo. The owner no longer needs to fetch that PDF.

Kryptos: exact inverse arithmetic refutes arbitrary-running-key exclusion. Eighteen synthetic crib-compatible reconstructions passed across six forms. The score tables are preserved; conclusions now distinguish heuristic language evidence from an exact impossibility claim. No K4 solution is asserted.

## Scope and live work

Theorem M (PS-L055) is claimed by `claude/jolly-faraday-k2ueab` (10:24 UTC), already carrying a publication gate; disc packing (PS-L075) by `claude/jolly-faraday-1rh1ns` (11:23 UTC). Their files were left to those runs. PS-L077/066 also have a live branch. This was the owner's scoped follow-up, not a full daily-program integration run. Bucket brigades and Agentic_solvers were not modified.

Git clone lacked credentials; pinned files were materialized through the authenticated connector. Repository structure/index inputs were read at main `37ffe383c58393ffc29fb0880311d9924957c5db`. Both index generation and `--check` pass: 20 opportunities. No subagents, author contact, submission, spending or human-review claims.

## Remaining work

1. Expert review of First-Fit Lemma C and broader novelty audit. No publication-ready designation yet.
2. Integrate Theorem M and disc-packing results when their live owners finish.
3. Resume the four-worker bucket-brigade proof review as the IE-focused next project.

## Integration

Kryptos PR #60 merged. Agentic_maths: this report accompanies the review PR; its final merge result is recorded in the session response. Checks are local full reproduction plus the repository index check. CI status is checked separately before merging.

All review remains AI-generated. Cross-model review strengthens the evidence but does not constitute independent human validation.
