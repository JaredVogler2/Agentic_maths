# F09 Lemma L1 is a special case of Ocetkiewicz's 2009 dominance rule; strengthened sufficient condition for P4

Opportunity: PS-L017 · Date found: 2026-10-04 · Label: `PARTIAL_PRIOR_ART` · Track(s): P

## Claim
(i) Lemma L1 (F06: n - 3 <= c_1 implies P4) has a correct proof (red-team line-by-line check), and its swap identity is
the special case of eq. (6) in Ocetkiewicz (2009, Automatyka 13(2):521-529), whose dominance rule gives P4 when
c_1 >= 1/alpha_min. (ii) Red-team strengthening (proof draft): with u the minimum of the middle coefficients,
c_1 >= sum_{t=1}^{n-3} u^{-t} implies P4; in particular P4 holds whenever every rate is >= the golden ratio, which covers
all integer instances (including all of S1's). Proved on paper by an agent (PROOF_DRAFT level), identities checked
exactly.

## Evidence
`red_team/RED_TEAM_2026-10-04.md` §1 row 8 and §3; `red_team/replication/rt_lemma.mjs` → `rt_lemma_output.txt` (6,000
random violating configurations, 0 identity failures; 4,224 configurations in the strengthened range, 0 failures;
mutated identity rejected).

## Verification
Agent-only (discovery agent's proof, red-team re-derivation and exact identity checks). Not re-run by the salvage
run. A human check of the strengthening is needed before any use.

## Novelty
Ocetkiewicz 2009 read in full text (Polish) by the red team, accessed 2026-10-04 (sha256 in `literature/SOURCES.md`
S11); not re-read by the salvage run. Ocetkiewicz 2013 (Optimization) unread (403). Novelty class (§10): rediscovery
for L1 (partial); the strengthened condition is a close relative of the published rule (no separate novelty claim).

## Caveats and open questions
The constants of Ocetkiewicz's second dominance condition are garbled in the text extraction (UNVERIFIED). Since P4 is
false (F08), this lemma has no further use beyond pruning.

## Provenance
Discovery agent and red team of claude/jolly-faraday-q88f9i, 2026-10-04; integrated by claude/jolly-faraday-yp0iq0
(salvage, unverified WIP from a dead run as far as the salvage run is concerned). Reproduce:
`cd red_team/replication && node rt_lemma.mjs 77`.

## Promotion
Not promoted.
