# F06 All patterns above 1.5737 on <= 5 vertices: terminal structure P3+K2, unshared direct-edge NE, Hamiltonian-path optimum, one tight Nash constraint

Opportunity: PS-L040 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Every pattern above 1.5737 found on ≤ 5 vertices has DFKM's terminal structure P3+K2 (T = t1 = t3, third
pair disjoint), a unique NE with every player alone on its direct edge, an optimum that is an edge-disjoint Hamiltonian
path with T at one end, and exactly one tight Nash constraint at the limit. Potential-cut root LPs equal 286/175, so
potential-based arguments alone do not close the gap (consistent with DFKM Thm 5).

## Evidence
`../../work/PS-A03_pos3/README.md` §5; `results/families/*_mechanism.txt`.

## Verification
Agent analysis of search output.

## Novelty
Deep-dive audit 2026-09-27 (`../../work/source_deep_dive_PS-L040.md` §2): DFKM TCS 2015 read in full (states the k = 3 value is unknown; best lower bound 1769/1126); 24 distinct citers of DFKM / Bilò–Bove screened at title level; exact-number search for 1769/1126 found only DFKM. Openness for 'any lower bound above 1769/1126' recorded as OPEN_CONFIRMED_AS_OF_20260927 with residual risk: Bilò–Bove 2011 and Lee–Ligett EC 2013 full texts unread, ETH theses unsearched. Not re-audited for this specific value; one web search on 2026-10-03 (snippet level) found nothing newer than DFKM.
Novelty class (§10): new result (observation).

## Caveats and open questions
Only within the searched (incomplete) space.

## Provenance
Produced 2026-09-27 by the earlier program's PS-A03 agent and orchestrator on branch `origin/claude/relaxed-euler-glw42o` (head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A03 files last changed in `6be6ad4d`, pilots `410ce1d5`). Never merged to `main`; imported here 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core. Disclosure status: private.

## Promotion
Not promoted.
