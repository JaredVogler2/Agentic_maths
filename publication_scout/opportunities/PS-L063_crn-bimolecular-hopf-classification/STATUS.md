# PS-L063 status

Track(s): P · Ladder level: 0 · Label: `OPENNESS_UNCONFIRMED` · Status: active · Role: none · Lead class (brief §5.1):
blocked by tedium / computation stopped early (provisional)
Responsible human: Jared Vogler · Conception record: n/a (track P)

**Frozen statement (quote the source's wording):** not frozen yet. Source wording (S1 Remark 4.8): "Up to dynamical
equivalence, there are 19 bimolecular (3, 4, 3) networks where nondegenerate Hopf bifurcation is ruled out but an
equilibrium can still have a pair of purely imaginary eigenvalues, and degenerate periodic orbits can occur. ... These
networks will be examined further in future work." Provisional statement: `deep_dive.md` §1.

**Why an agent can win here (§5):** throughput on symbolic conditions with exact certificates (`lead.md`).

**Strongest prior art (with inspection level):** Banaji-Boros arXiv:2207.04971v3 (PDF on file; passages read
2026-10-04). Follow-ups 2023-2026 unread.

**Attack strategies:** A1 independent enumerator reproducing Lemma 3.4: not started; A2 symbolic Hopf conditions +
positivity certificates for the 19 Remark 4.8 classes: not started; A3 next-class census: not started. Ledger:
`work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04 by salvage run claude/jolly-faraday-yp0iq0; brief §8.3 defaults, adapted):**
- K1: no first falsifiable signal (a reproduced S1 count, or a recorded discrepancy) after two work blocks → PARK or
  KILL.
- K2: novelty collision — a 2023-2026 paper or preprint already classifies the chosen class or settles the 19 networks
  → `PRIOR_ART_COLLISION`, KILL in the same run (record what survives).
- K3: no ladder change in 6 work blocks or by 2026-10-11 (7 calendar days), whichever comes first → change attack class
  or demote to the GO queue.

**High-ceiling budget and milestones:** n/a

**High-value signal (brief §9.6):** none

**Evidence so far:** `literature/bb2022.pdf`, `literature/SOURCES.md` (verbatim quotes; the .txt extraction is
truncated).

**Next gate:** novelty gate (deep_dive §2) → level 1; then reproduce Lemma 3.4 counts → level 2.

**Human-only items:** none yet.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | – → 0 | folder created by run claude/jolly-faraday-0vi36n (died); state recorded by salvage run claude/jolly-faraday-yp0iq0 |
