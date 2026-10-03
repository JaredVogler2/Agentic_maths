# PS-L044 Five identical point vortices: relative equilibria and stability (Kim 2026, Remark 1.5)

**Status:** active · **Track(s):** P · **Ladder level:** 1 · **Label:** `PRIOR_ART_COLLISION` · **Portfolio role:**
exploratory (high-ceiling probe, 2026-10-03)

## The question
List all relative equilibria of N = 5 identical point vortices in the plane (modulo translation, rotation, scaling,
relabelling) with a proof of completeness, decide which are stable, and so prove or refute Kim's Remark 1.5
(arXiv:2609.15090): the regular pentagon and the centred square (Mayer's two five-magnet patterns) are the only stable
five-vortex configurations. Frozen statement and normalisation: `deep_dive.md` §1.

## Why it matters
Classical question on vortex crystals (Thomson, Mayer, Aref); posed in print in Sept 2026.

## Why an agent can win here (§5)
It cannot: the classification is already published exactly (Faugère-Svartz, ISSAC 2012; Wang, arXiv:2610.00358,
2026-09-30), and Roberts (SIADS 2013) reduces stability to a Hessian sign check.

## Where things stand
- Openness check (`deep_dive.md` §2): `PRIOR_ART_COLLISION`. Exactly five shapes: pentagon, centred square,
  collinear, E-, E+ (Wang Thm 5.4). Wang's exact script re-run here: 6.4 s, all exact checks passed
  (`literature/wang2026_verification_run.txt`).
- Float pilot (`work/A0_pilot_stability/`): Morse indices 0, 0, 1, 2, 3 for pentagon, centred square, E-, E+,
  collinear, consistent with Kim's conjecture. Not certified.

## Findings
| finding | label | one-line claim |
|---|---|---|

## Next gate
Recommendation STOP. Optional closure: certify the five Morse indices in ball arithmetic and record it as a finding,
then park/kill.

## Layout
`lead.md` · `deep_dive.md` · `literature/` (Wang's script and its run log) · `work/A0_pilot_stability/` (float pilot).
