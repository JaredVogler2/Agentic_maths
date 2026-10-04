# PS-L038 status

Track(s): P · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: parked · Role: none · Lead class (brief §5.1):
finite construction / small-instance extremal search
Responsible human: Jared Vogler

**Frozen statement (source wording):** FST (arXiv:2104.04977v2, §7): "It would be interesting to determine the exact
value of δ3, or at least to narrow the gap between its lower bound and upper bound. Computer assisted techniques,
such as those used in the proof of Theorem 3, may turn out useful for this purpose." Target: a 3-agent additive
instance with 10-12 goods and best achievable ratio < 39/40, or chores > 44/43 (details: `deep_dive.md` §1).

**Why an agent can win here (§5):** exact exhaustive checking of 3^12 allocations is milliseconds in C, so an agent can
mechanise FST's per-class method over many more structures at m = 10-12. Weakened by this run's pilot: negative
examples are isolated (F03), so generic local search does not work; and since Ezra-Garbuz (Sept 2026) beat the
universal bound with n = 4, an n = 3 result only narrows δ3 (lower significance than the lead assumed).

**Strongest prior art:** FST 2021 (full text); Feige-Norkin 2022 (abstract; δ3 ≤ 1/12); Ezra-Garbuz arXiv:2609.15085
(full text; red team re-read the PDF 2026-10-04); Hummel arXiv:2302.00264 (abstract). See `deep_dive.md` §2.

**Attack strategies:** A1 soft-max simulated annealing on integer values (done; null, F03); A2 big-M lazy-cut MILP over
fixed MMS-partition structure (done; did not converge, F04); A3 (not started) FST-style per-class pure LP: enumerate
agents' MMS partitions and blocking assignments, LP per class; A4 (not started) CP-SAT on integer values; A5 (not
started) n = 4 search around Ezra-Garbuz's instance. Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):**
- K1: if, when unparked, a structure-enumerating exact method (A3 or A4) cannot rediscover a gap of 1/40 at m = 9 from
  scratch within 20 minutes on 2 cores, KILL (no method with traction).
- K2: if a calibrated method covers all FST-type structures at m = 10 (MMS partitions of shapes realisable as a 3x3
  grid plus one item) and finds nothing beyond 1/40, record the null result and KILL the m = 10 route.
- K3: if a paper appears reporting Gap(3, m) > 1/40 or a chores gap > 1/43, KILL (prior art).

**High-value signal (brief §9.6):** none.

**Evidence so far:** F01 (openness and competition gate), F02 (FST instances reproduced exactly, two implementations,
12/12 substantive mutation controls rejected; the 2 "wrong-claim" controls are vacuous, see red_team/REDTEAM_2026-10-03c_baseline-and-eg.md), F03 (negative: FST instance isolated; annealing null at m = 9-11), F04 (negative:
big-M MILP does not converge). All checks agent-written: correlated evidence, no human review.

**Decision:** PARK (see `deep_dive.md` §5).

**Next gate (falsifiable):** K1 calibration test of an FST-style per-class LP or CP-SAT method at m = 9.

**Human-only items:** none.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness and competition gate written (F01) |
| 2026-10-03 | 1 → 2 | FST goods 39/40 and chores 44/43 reproduced exactly (F02) |
