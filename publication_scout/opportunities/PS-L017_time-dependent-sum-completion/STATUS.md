# PS-L017 status

Track(s): P · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: parked · Role: none · Lead class (brief §5.1):
rank 1 (exact re-check of published claims) for the sub-lead; rank 5 for the complexity question itself
Responsible human: Jared Vogler · Conception record: n/a (no track I)

**Frozen statement (quote the source's wording):** S1 (Gawiejnowicz & Kurc, J. Sched. 23(6):733-744, 2020), Sec. 1:
"pj(t) = 1 + αj t ... Cj(aπ) = Cj−1(aπ) + pπj(Cj−1(aπ)) = 1 + aπj Cj−1(aπ), (1) with C0(aπ) = 0 + 1 + απ0 · 0 = 1";
objective sum_{j=0}^{n} Cj. Sec. 2: "the time complexity of problem (P) is still unknown". Full statement and the list of
checkable claims C1-C6: `deep_dive.md` §1.

**Why an agent can win here (§5):** only on the exact re-check sub-lead (lever 4). The complexity question has no
computational lever (`lead.md`).

**Strongest prior art (with inspection level):**
- S1 (full text).
- Atsmony & Mosheiov, CIE 2022 (abstract): states the question is open; gives a lower bound and a heuristic.
- Kubo-Makino-Sakamoto arXiv:2402.10451 (full text): NP-hardness for general 3x3 upper-triangular ordering, a class
  that contains (P).
- Unread: Gawiejnowicz review 2020; EJOR survey 2025; Gawiejnowicz-Gajda CIE 2023; GKP DAM 2006; Ocetkiewicz 2013.

**Attack strategies:**
- A1, exact enumeration and re-check: done. See F02 and F03.
- A2, structure of optima: done for the pilot.
  - F04: local optima of the cyclic-shift descent.
  - F05: regular-family table.
  - F06: conjecture P4 with partial proof L1.
  - F07: three rank rules falsified.
- A3, general proof of P4: not started (gated on the owner's novelty check).

Explored regions and dead approaches: `work/SEARCH_LEDGER.md`.

**Kill criteria (registered 2026-10-04 at the end of the pilot, NOT before it - see LOG.md):**
- K1: the owner's reading of Ocetkiewicz 2013, GKP 2006, the 2020 review, the 2025 survey or the 2023 CIE note shows
  P4 (or L1) and the regular-family pattern are known → KILL. F02-F05 stay banked as reproduction and remarks.
- K2: any exact optimum with c_2 adjacent to c_1 is found → P4 is FALSIFIED → KILL, unless F05's pattern is novel and
  provable.
- K3: one bounded proof run (at most one work block) does not prove P4 beyond L1 → KILL.

**High-ceiling budget and milestones:** n/a (not on the high-ceiling shortlist).

**High-value signal (brief §9.6):** none. F03 contradicts a printed table average only statistically and is of low
significance. F04 refutes no published claim, since S1 makes no exactness claim for the heuristic.

**Evidence so far:**
- `bash verification/verify_all.sh` → `verification/verify_all_output.txt`: manifest OK; 5/5 C examples identical;
  ALL_EXAMPLES_REPRODUCED; Lemma L1 identities with negative controls; P4 and cross-check spot runs.
- `reproduction/REPRODUCTION.md`.
- Findings F01-F07.

**Next gate:** owner tasks below (about 10 minutes each); then apply K1, or allow one A3 run (K3).

**Human-only items:**
1. Read Ocetkiewicz, "Partial dominated schedules and minimizing the total completion time of deteriorating jobs",
   Optimization 62 (2013) 1341-1356. Check for a property like P4 (second/third-largest rates at the ends).
2. Read Gawiejnowicz-Kurc-Pankowska, DAM 154 (2006) 2150-2166, doi:10.1016/j.dam.2005.04.016 (bronze OA on
   ScienceDirect). Check for P4 and for the optimal schedule of a = (n+1, ..., 2).
3. Read the open-problem section of Gawiejnowicz, J. Sched. 23:3-47 (2020), doi:10.1007/s10951-019-00630-w, and of
   EJOR 329(3):719-746 (2025), doi:10.1016/j.ejor.2025.05.024. Check whether the status of (P) changed.
4. Optional: Gawiejnowicz & Gajda, CIE 178 (2023) 109081 (heuristics for V-shaped sequences; relevant to F04).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | openness confirmed at full-text level for S1 and abstract level for S3; citing lists screened; 2020-2025 surveys unread (caveat in `deep_dive.md` §2) |
| 2026-10-04 | 1 → 2 | S1 Examples 1-5 and Properties/Theorems reproduced exactly by two implementations (F02) |
