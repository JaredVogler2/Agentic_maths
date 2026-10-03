# F05 If all three players have the same terminal pair, PoS = 1 (two-line proof)

Opportunity: PS-L040 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `PROOF_DRAFT` · Track(s): P

## Claim
If all three players share the same pair (s, t), PoS = 1: all players on one shortest s–t path P* is an NE, because a
deviation of one player to a path Q changes its cost by dev(Q) − c(P*)/3 = c(Q∖P*) − c(P*∖Q)/3 ≥ 0 (as c(Q) ≥ c(P*)).
That NE costs c(P*) = OPT. Status: elementary proof (agent).

## Evidence
`../../work/PS-A03_pos3/README.md` §2 S2.

## Verification
Agent proof only.

## Novelty
Deep-dive audit 2026-09-27 (`../../work/source_deep_dive_PS-L040.md` §2): DFKM TCS 2015 read in full (states the k = 3 value is unknown; best lower bound 1769/1126); 24 distinct citers of DFKM / Bilò–Bove screened at title level; exact-number search for 1769/1126 found only DFKM. Openness for 'any lower bound above 1769/1126' recorded as OPEN_CONFIRMED_AS_OF_20260927 with residual risk: Bilò–Bove 2011 and Lee–Ligett EC 2013 full texts unread, ETH theses unsearched. Not re-audited for this specific value; one web search on 2026-10-03 (snippet level) found nothing newer than DFKM.
Novelty class (§10): rediscovery (likely).

## Caveats and open questions
Elementary; surely known (UNVERIFIED_FROM_MEMORY).

## Provenance
Produced 2026-09-27 by the earlier program's PS-A03 agent and orchestrator on branch `origin/claude/relaxed-euler-glw42o` (head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A03 files last changed in `6be6ad4d`, pilots `410ce1d5`). Never merged to `main`; imported here 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core. Disclosure status: private.

## Promotion
Not promoted.
