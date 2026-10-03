# PS-L024 status

Track(s): P · Ladder level: 4 · Label: `CANDIDATE_COUNTEREXAMPLE` · Status: parked · Role: none · Lead class
(brief §5.1): published conjecture with exactly checkable small cases (lever 4) + cheap-to-verify counterexample
(lever 1)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** Zayas-Cabán & Cochran, PEIS 37(3) 833–851 (2023),
doi:10.1017/S0269964822000213, Section 5.1, pp. 839–840: "In the single-server Markovian model with preemption and
abandonments during service, one might conjecture that if it is optimal to serve in station 1 (2) in state
(𝑥1, 𝑥2), then it is also optimal to serve at station 1 (2) when there are more customers in station 1 (2) in state
(𝑥1 + 1, 𝑥2) ((𝑥1, 𝑥2 + 1))." Model, criteria and our reading of "optimal to serve": `deep_dive.md` §1.

**Why an agent can win here (§5):** see `lead.md`: the authors never solved the MDP; exact policy iteration on
truncated chains plus a substitution checker finds and certifies counterexamples in seconds.

**Strongest prior art (with inspection level):** Larrañaga, Ayesta & Verloop, Perf. Eval. 70(10) 2013 (full text,
Sections 1–3.3): for p = 0 (the two-class abandonment queue, a special case of the conjecture) optimal switching
curves decreasing in n1 — i.e. violations of the x1-half — are proved for the fluid model and reported numerically
for the stochastic model. The conjecture's authors cite this paper. No source found for p > 0.

**Attack strategies:** A1 float policy iteration (scipy): done. A2 exact rational policy iteration + certificates
(python-flint) + substitution verifier (stdlib): done. A3 parameter sweeps (random, rational grid, the paper's own
design): done/finishing. A4 exact truncation-error bound for discounted criteria (coupling with M/M/∞): done for the
cases listed in `verification/truncation_bound_L30.out` and `truncation_bound_P_L20.out`. Explored regions and dead approaches: `work/SEARCH_LEDGER.md`.

**Kill criteria (registered 2026-10-03; note: written down after the float pilot and the first exact runs, so they are not a true pre-registration for this run's checks; they bind all later runs):** (K1) the strict violations disappear when L is
doubled or under a second boundary rule → artefact, KILL the counterexample claim; (K2) the exact checker rejects
the float candidate → KILL that candidate; (K3) a source is found that already gives p > 0 counterexamples →
relabel `PRIOR_ART_COLLISION` / rediscovery; (K4) the red team shows our model reading differs from the paper's
(routing, abandonment in service, cost accounting) → re-run under the corrected reading before any claim stands.
Outcome this run: K1 not triggered (signs stable for L = 14…160 block; SRT converges to the same values); K2 not
triggered; K3 triggered only for p = 0 (F02); K4 pending red team.

**High-ceiling budget and milestones:** not a campaign.

**High-value signal (brief §9.6):** none declared. Reason: the conjecture is informal ("one might conjecture"), its
p = 0 case is already contradicted in prior literature (F02), and the p > 0 instances rest on the same known
mechanism, so significance is scored 3, below the §9.6 threshold of 4.

**Evidence so far:** findings F01–F05; `verification/verify_certificates.py` (39 certificates, 8,775 states, 40
claims), `verification/negative_controls.py` (9/9 rejected), `verification/truncation_bound.py` (24/27 discounted
claims lifted to the infinite model: all p > 0 cases and C6; outputs `verification/truncation_bound_L30.out`,
`truncation_bound_P_L20.out`); the paper's own design: 1,501/6,400 instances non-monotone (float, F05).

**Decision (deep_dive.md §5):** PARK after the red-team pass; the conjecture is answered (false), remaining value low
because the p = 0 case and the mechanism were already in LAV 2013.

**Next gate:** red team: (1) re-derive the model from the paper and confirm the reading (routing at completion,
abandonment of the customer in service, lump costs folded into the rate); (2) attack the coupling lemma in
`verification/truncation_bound.py` (S ≤ Z domination; policy coupling); (3) independently recompute C1 and C2 (the
cleanest tandem instances) under both criteria. Then decide whether a short note (with an average-cost truncation
argument and an explanation of the C3/C4 shape) is worth it.

**Human-only items:** none now. Optional: access to Down–Koole–Lewis (2011) full text and Ayhan (2022) note
(paywalled) to complete the prior-art audit (≤ 10 minutes each with institutional access).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | – → 0 | lead PS-L024 from `raw_leads.json` |
| 2026-10-03 | 0 → 1 | openness audited (`deep_dive.md` §2): p > 0 open as far as searched; p = 0 PARTIAL_PRIOR_ART (LAV 2013) |
| 2026-10-03 | 1 → 2 | Theorems 4.5/4.6 static priorities reproduced exactly on truncated chains (F01) |
| 2026-10-03 | 2 → 3 | exact-certified strict violations for p = 1/2 and p = 1, both halves, both criteria (F03); discounted ones lifted to the infinite model by an exact truncation bound where it applies |

**Red-team note (2026-10-03):** `red_team/RED_TEAM_REPORT_2026-10-03.md`: verdict SURVIVES.
- The model reading matches operator T verbatim, so K4 is not triggered.
- An independent exact Fraction solver (block rule L=14 and triangle truncation M=28) reproduces all 40 claims and the F01 baselines.
- The coupling lemma was re-derived and is sound; 24/27 discounted claims are lifted again.
- All 205 stored F05 hits were re-checked and reproduce at an adequate L.
- No new literature collision was found.

No label or level change was made by the red team.
| 2026-10-03 | 3 → 4 | red team SURVIVES: model re-derived from the paper (operator T, p. 836); independent exact rational policy iteration reproduces all 40 strict violations; coupling lemma re-derived (red_team/RED_TEAM_REPORT_2026-10-03.md) |

## Orchestrator update 2026-10-03 ~16:20 UTC (claude/jolly-faraday-hmxakl)
Red team (separate agent, own counter/solver written without reading the discovery code; see
`red_team/RED_TEAM_REPORT_2026-10-03.md`): **SURVIVES**. Ladder 3 → 4 (survived adversarial attack). Level 5 is not
claimed: the replication was done by the same model family (correlated verification); an uncorrelated check is the
next gate.
