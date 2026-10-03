# PS-L071 status

Track(s): P · Ladder level: 3 · Label: `CANDIDATE_COUNTEREXAMPLE` · Status: parked · Role: none · Lead class
(brief §5.1): finite search with cheap exact verification
Responsible human: Jared Vogler · Conception record: n/a (track P)

**Frozen statement (quote the source's wording):** "It is open as to whether or not this bound is tight for any case
n >= 4" (Lindberg et al., arXiv:2010.03069, Sec. IV-B; bound = C(2n-2, n-1) = 20 for K4); "It is an open question
(first posed in [2, Question 5.1]) whether the upper bound of C(2n-2,n-1) can be achieved for n >= 4" (Coss et al.,
arXiv:1705.06568v2, Sec. 1). See deep_dive.md §1.

**Why an agent can win here (§5):** cheap exact verification of any found instance; small parameter space (5-8 dims).

**Strongest prior art (with inspection level):** MNMH arXiv:1603.05908 (full text): 16 real, conjecture <= 16;
Lindberg et al. arXiv:2010.03069 (full text): 18 found numerically, 20 open; Harris–Hauenstein–Szanto arXiv:2002.04707
(full text Sec. 4): uniform coupling max 10.

**Attack strategies:** A1 hill-climb screening + exact certification: done 2026-10-03, best 18 (signed), 16 (positive);
A2 exact analysis of the P = 0 sextic reduction: not started; A3 discriminant-aware search (routing functions): not
started. Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** if A2 proves the P = 0 cap is 18 and A3 (>= 10^6 evaluations) finds no
20 with P != 0, retire the 20 target.

**High-ceiling budget and milestones (brief §8.5; campaigns only):** not a campaign (probe only).

**High-value signal (brief §9.6):** none for the high-ceiling target (20). Side results F02, F04 are modest.

**Evidence so far:** verification/exact_count.py (+ mnmh_table1_reproduction.out), verification/krawczyk_angles.py,
findings/F02, F04 certificate_params.json + exact_count.out + independent_checks.out.

**Next gate:** see opportunity.json next_gate.

**Human-only items:** specialist bibliographic check (MathSciNet; Lindberg thesis) before any claim that the certified
18 or the positive-coupling 16 is new.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness of the 20 question checked (deep_dive.md §2) |
| 2026-10-03 | 1 → 2 | MNMH Table I 16-real instance reproduced exactly (verification/mnmh_table1_reproduction.out) |
| 2026-10-03 | 2 → 3 | certified 18 (F02) and positive-coupling 16 (F04) |
