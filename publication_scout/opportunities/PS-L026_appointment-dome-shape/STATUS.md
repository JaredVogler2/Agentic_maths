# PS-L026 status

Track(s): P · Ladder level: 0 · Label: `OPENNESS_UNCONFIRMED` · Status: parked · Role: none · Lead class
(brief §5.1): rank 4 (applied probability / queueing conjecture)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** Lead PS-L026: "For n customers with i.i.d. exponential service
times served by one server, with deterministic appointment times chosen to minimize a weighted sum of expected
waiting, idle time and overtime (no no-shows), are the optimal inter-appointment times always dome-shaped (increasing
then decreasing)?" Sources: Hassin-Mendel 2008 Sec. 2.5.1, "The interval width increases for the first few
customers, then stays almost constant until it decreases for the last few customers"; Bauerhenne-Kolisch-Schulz
(arXiv:2402.12561v2) Sec. 4, "variants of the well-known plateau-dome pattern". Model variants V1 (waiting + idle) and
V2 (+ overtime, session length T) and the weak dome definition (no valley: no i < j with x_{i+1} < x_i and
x_{j+1} > x_j) are frozen in deep_dive.md Sec. 1 and verification/SPEC.md.

**Why an agent can win here (§5):** cheap certified optima (explicit objective, Krawczyk + pathwise convexity) make a
counterexample search exact. A proof for all n has no computational lever (see lead.md).

**Strongest prior art (with inspection level):** Hassin-Mendel 2008 (full text): SQP optima "believed to be optimal",
dome observed. Kaandorp-Koole 2007 (full text): discrete slots, multimodularity, dome observed. Bekker-Bharti-Mandjes
2023 (full text): dome "known in the literature". Kuiper-Kemper-Mandjes 2015 (metadata only) and Wang 1997
(abstract only): not read.

**Attack strategies:** A1 exact chain objective + reproduction: done (F01). A2 float sweep V1/V2: done, 0
violations. A3 arb Krawczyk certification: done, 579/579 DOME (F02). A4 large-n plateau test: done, monotone
plateau, 5/5 DOME. Not done: parametric certificate in omega; n = 3 symbolic proof; no-show / phase-type variants.
Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** if reopened, no certified valley in a one-run probe of the no-show
(p < 1) or phase-type variants, and no written proof idea for n = 4 within one further run, gives KILL. A collision
(a proof found in Kuiper et al. 2015, Wang 1997 or a citing paper) gives `PRIOR_ART_COLLISION` and KILL.

**High-ceiling budget and milestones:** n/a.

**High-value signal (brief §9.6):** none.

**Evidence so far:** `verification/run_all.sh` (check_values: 46 exact comparisons; check_optima: certified optima
with n <= 5 rechecked symbolically; negative_controls_certify: 20 + 20; summarize_certs: 584 instances).

**Next gate:** settle openness (read S5 and S8 in full; forward citations of S2 and S5). Owner task (10 min) if the
publisher blocks access: fetch the Kuiper et al. 2015 PDF (doi 10.1007/s11134-014-9398-6).

**Human-only items:** none required while parked.

**Red-team note (2026-10-03, red team / independent replicator; no level or label change).** See
`red_team/RED_TEAM_REPORT_2026-10-03.md`. Verdict SURVIVES. An independent Lindley-law evaluator re-verifies F01 (41 clients), F02
(584/584 stationary and dome-shaped; min margin 1.47e-13) and F03. An extra 366-instance valley hunt (ω in [0.001, 0.005] and [0.995, 0.999],
wI > 1, T/n in {0.3, 0.5, 1.5, 2}, V2 n up to 16) found no valley after high-precision refinement. Corrections:
(1) stored JSON midpoints are rounded to about 30 digits, so the minimiser lies about 5e-30 (not 1e-40) from the stored midpoint;
(2) the field `t_n_lt_T` means "sign of T - t_n fixed on the box" and is true in the 151 rows with t_n > T;
(3) the V2 grid has 283 distinct optima, not 384 (T is irrelevant when t_n > T);
(4) "dome" is the weak (no-valley) reading; under the lead's literal "increasing then decreasing" the F03 regimes are not domes.
Forward-citation check still blocked (APIs rate-limited); openness unconfirmed.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 0 | Openness gate partly done (deep_dive.md Sec. 2): forward citations blocked by API rate limits, S5/S8 unread. Level 1 is therefore not claimed, and the reproduced baseline (F01) cannot count as level 2 until it is. Counterexample hunt negative (F02). PARK. |
| 2026-10-03 | 0 → 0 | Red team (red_team/RED_TEAM_REPORT_2026-10-03.md): SURVIVES; no collision found; openness still unconfirmed. |
