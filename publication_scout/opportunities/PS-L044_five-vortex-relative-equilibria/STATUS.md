# PS-L044 status

Track(s): P · Ladder level: 1 · Label: `PRIOR_ART_COLLISION` · Status: active · Role: exploratory (high-ceiling
probe) · Lead class (brief §5.1): complete classification with computer-assisted proof
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (not used; track P)

**Frozen statement (quote the source's wording):** Kim, arXiv:2609.15090v2, Remark 1.5: "It is natural to expect that
the two configurations that Mayer found on five magnets are the only stable configurations in the five-vortex
system." The two are the regular pentagon and "the square with a center configuration" (same Remark). "Stable" is
not defined by Kim; used here as Lyapunov stability modulo rotation, which for positive circulations equals
nondegenerate minimality of H on the impulse level set (Roberts 2013). Details: `deep_dive.md` §1.

**Why an agent can win here (§5):** no advantage left; see `lead.md`.

**Strongest prior art (with inspection level):** Wang, arXiv:2610.00358 (2026-09-30; full text of relevant sections,
script run): exact classification, five shapes. Faugère-Svartz, ISSAC 2012 (abstract + secondary): exact solution for
N = 5, 6, 7. Roberts 2013 (abstract): stability criterion.

**Attack strategies:** A0 float stability pilot: done (Morse indices 0,0,1,2,3). A1 interval/Krawczyk completeness
proof: not started, superseded by prior art.

**Kill criteria (pre-registered 2026-10-03):** (1) the classification is already published rigorously: TRIGGERED
(Wang 2026, Faugère-Svartz 2012); (2) the stability of all five shapes is already published: not verified (numerical
catalogues likely, UNVERIFIED).

**High-ceiling budget and milestones:** probe only; no campaign.

**High-value signal (brief §9.6):** none.

**Evidence so far:** `deep_dive.md` §2 (sources table), `literature/wang2026_verification_run.txt`,
`work/A0_pilot_stability/pilot_output.txt`.

**Next gate:** recommendation STOP; optional ball-arithmetic certification of the five Morse indices as a closing
finding.

**Human-only items:** none.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness check written (deep_dive.md §2): PRIOR_ART_COLLISION (Wang 2026, Faugère-Svartz 2012) |
