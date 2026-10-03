# PS-L079 status

Track(s): P, O · Ladder level: 1 · Label: `PARTIAL_PRIOR_ART` · Status: parked · Role: none · Decision: KEEP_SCOUTING ·
Lead class (brief §5.1): unreproduced/fragile computational claims + clear metric
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (provenance class AI-core for the certifier)

**Frozen statement (quote the source's wording):**
* Lead question (lead.md): "what is the globally optimal switch configuration and loss value under the exact
  (nonconvex) AC branch-flow equations with the usual voltage limits, certified ... How many published 'optimal' values
  are reproducible, and which are inconsistent".
* S1 footnote 3: "we also believe that there are inconsistencies regarding the parameters of the network in the
  literature".
* Narrowed residual question (after F01): are rigorous, all-AC-solution certificates published for a 33-136-bus suite,
  together with an audit of published values?

**Why an agent can win here (§5):** the work is mechanical: enumeration or branch-and-bound, rigorous certificates and a literature audit.

**Strongest prior art (with inspection level):**
* Khodabakhsh et al., arXiv:1711.03517 (full text).
* Bohigas-Daranas et al., arXiv:2511.22957 (full text; 2026 brute-force benchmark, float).
* Hijazi-Thiebaux, PSCC 2014 (abstract only; provable gaps, some global optima).
* Morton & Mareels 2000 (known via S1; unread).
* Jabr-Singh-Pal 2012 and Taylor-Hover 2012 (bibliographic only).
* Chiang-Baran 1990 and Wang et al. arXiv:1602.08372 (snippet; method family of the LB).

**Openness:** `PARTIAL_PRIOR_ART` for the 33-bus. The residual is `OPENNESS_UNCONFIRMED` (searched 2026-10-03; no
interval-certified DNR paper found; K1 sources unread, F06).

**Attack strategies:**
* A1 (done, F02-F04): enumeration plus certificate on case33bw. The red team replicated it blind.
* A2 (blocked on data): 69-bus. The tree count is 407,924, but the tie-line endpoints are unverified.
* A3 (not started): 119-bus tree branch-and-bound with the monotone LB.
* A4 (pilot only, F05): audit of published values.

Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03; status at 2026-10-03 22:21 UTC):**
* K1: KILL, or PARK as a track-O data release only, if a published work already gives exact-AC global optima with a gap
  certificate for the 33, 69 and 119-bus systems AND an audit or catalogue of published values exists. Status: OPEN,
  not triggered. Unresolved because Hijazi-Thiebaux 2014, Taylor-Hover 2012 and Jabr 2012 are unread.
* K2: PARK if citable data for at least three of {69, 84, 119, 136} cannot be pinned within one work block. Status:
  OPEN, not yet attempted with a full block. Candidate source: arXiv:2511.22957 / DNRlib.
* K3: if the LB tree branch-and-bound does not certify the 119-bus within 4 CPU-hours, the scope reduces to <= 84 buses.
  If that leaves no publishable unit, KILL. Status: not started.
* K4: if fewer than 3 published "optimal" values are found inconsistent with certified optima for their own stated data,
  drop the audit angle. Status: 1 candidate so far (F05, Gautam et al.); attribution unresolved.

**High-value signal (brief §9.6):** none.

**Evidence so far:**
* Discovery logs: `verification/certify33.log`, `lb_vs_nr33.log`, `vlimit095_33.log`, `negative_controls33.log` (4/4 behaved as required) and
  `published_configs33.log`; `reproduction/REPRODUCTION.md`.
* Red-team blind replication: `red_team/replication/rt_replicate33.log`, `rt_part2_33.log`, `rt_hp_vs_lb.log`.
* Red-team report: `red_team/RED_TEAM_2026-10-03.md`, verdict SURVIVES_WITH_CORRECTIONS. All corrections have been applied.
* Caveat: every implementation, check and search was done by agents (correlated evidence). The arb/FLINT library is
  shared by both certificate implementations.

**Next gate (one work block):**
1. K1: read the three convex-relaxation papers in full.
2. K2: pin data, and make the kW unit explicit in `work/common/mpcase.py` (the red team flagged the text heuristic).
3. K3: certify the 69-bus, then attempt the 119-bus branch-and-bound.

Milestone for 1 → 2 → 3 on the residual: reproduce a published non-33-bus baseline, then certify its optimum.

**Human-only items:** optional library access to the IEEE / PSCC papers (Hijazi-Thiebaux 2014, Jabr 2012, Taylor-Hover
2012, Morton-Mareels 2000).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | dated openness audit (result: partial prior art; residual unconfirmed). The 33-bus baseline was reproduced and certified (F02, F03), but level 2 was withheld until the MISOCP prior art is read |
| 2026-10-03 | 1 → 1 (no change) | finalizer after red team (SURVIVES_WITH_CORRECTIONS). Level 1 now refers to the narrowed residual only. It is not advanced on the non-novel 33-bus certificate (a second brute-force confirmation, arXiv:2511.22957, was found). Status active → parked (KEEP_SCOUTING) |
