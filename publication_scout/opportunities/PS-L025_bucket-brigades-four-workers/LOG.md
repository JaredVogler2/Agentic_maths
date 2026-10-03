# PS-L025 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (run claude/jolly-faraday-7qhvlh, deep-dive agent)
- **Did:** created the folder; read ADLM 2026 (arXiv:2604.17127v1) and the BBE99 author preprint in full, skimmed
  BE96 and Gurumoorthy et al. 2009, checked arXiv for all recent "bucket brigade" papers (only an unrelated robot
  paper, arXiv:2608.27085); Semantic Scholar/OpenAlex blocked by rate limits. Derived and verified the closed-form
  reset map; wrote an independent event-driven verifier; reproduced the 2-/3-worker baselines; ran an n = 4 sweep
  (24 orders x 5 speed sets); certified 13 attracting cycles exactly; exact experiments for decreasing speeds
  (n = 3..6); symbolic face return maps (n = 3, 4) and a positivity certificate; wrote deep_dive.md (GO).
- **Found:** F01 baseline (89/89 BBE99 Region-k cycle lengths; minor ordering typo in ADLM's proof of Thm 1.3);
  F02 certified n = 4 cycles (periods up to 184, coexistence, order pattern insufficient); F03 proof draft of an n = 4
  fastest-to-slowest classification (standard cycle or <= 4 exceptional orbits, incl. a 2-cycle) and a reduction of
  general n to Lemma E_n; F04 n = 4 local stability region and flip-hyperplane neutral families.
- **Negative results:** ADLM's 63,667-cycle at v = (1.2,3,1) not found from 8 starts (inconclusive); exact iteration
  cannot close non-superstable cycles (denominator growth), so float detection + exact certification was used;
  arithmetic-progression speed sets are non-generic (flip hyperplane).
- **Commits / CI:** none by this agent (orchestrator commits).
- **Next:** red-team F03; citation-index forward-citation check; measure-zero part; ties; Lemma E_5.

## 2026-10-03 (red team)
- **Did:** red team + independent replication (§9.4) without reading the discovery code. Wrote red_team/replication/
  (own exact event simulator rt_sim.py; rt_checks.py R1-R5; rt_enum4.py period<=6 pattern-word enumeration;
  rt_bbe99.py; rt_En.py; rt_ties.py). Re-read ADLM v1 in full for statement fidelity. Ran a 30-min novelty attack
  (WebSearch x3 extended, arXiv API, Semantic Scholar citations endpoint, author site).
- **Found:** F01-F04 survive. Closed form == simulator on 4000 instances; ADLM ordering erratum confirmed; BBE99
  lengths incl. 20345/18761 reproduced (float); 13/13 F02 cycles certified by an exact Schur-Cohn test; F03 Lemmas
  1/2/E_4 re-derived with no gap; 671 adversarial exact orbits gave no counterexample; the enumeration finds exactly
  the 5 predicted orbits at 4 speed vectors. New F05: the tie case (2,1,1,1) has neutral 4-cycle families, so strict
  speeds are essential. Partial informal prior art S11 (1998 folklore on the generic outcome).
- **Changed:** F02 caveat corrected (three examples are on the flip hyperplane); F03 verification and novelty notes
  added; deep_dive significance lowered from 4 to 3, plus an addendum; SOURCES S11 and a search line added; F05 added;
  opportunity.json next_gate updated; README/STATUS updated. No label downgrades. Ladder unchanged (3).
- **Next:** OpenAlex forward citations; expert reading of F03; measure-zero part; tie-case statement.

* 2026-10-03 run claude/jolly-faraday-v7iv3b: blind C8 reconstruction (NO_GAP) + comparison agent (NO_GAP) + forward-citation check (no prior art). Level 3 → 4 → 5. New finding F06 (all four exceptional orbits exist for all strictly decreasing speeds; PROOF_DRAFT). F03 claim wording on periodic-orbit enumeration corrected. Role → primary.
* 2026-10-03 run claude/jolly-faraday-v7iv3b (wave 2): self-contained write-up of Theorem A + certificate script (PASS); hostile referee MINOR_FIXES (10 minor issues), all applied; F07 Theorem A′ for weak ties (PROOF_DRAFT, unrefereed). Level 5 → 6.
* 2026-10-03 run claude/jolly-faraday-ajtslt (workflow, 4 agents): CI gate built (SPEC.md, check_minimal.py stdlib-only, 10 negative controls, manifest, `.github/workflows/ps-l025-publication.yml`); Actions runs 37138664416 (5238dbc) and 37140337785 (fb14b7b) green. Separate statement-fidelity check: FAITHFUL_WITH_QUALIFIERS; required wording edits applied to the write-up (manifest regenerated). F07 refereed: NO_GAP. Level-8 novelty re-audit: no prior art; Childress 2005 notes added as S12 and cited for the chain-of-minima form. F03/F06/F07 → INDEPENDENTLY_VERIFIED_CANDIDATE (F03 marked superseded in part). Level 6 → 9. Part C packaging (C10-C13) started.
* 2026-10-03 run claude/jolly-faraday-ajtslt (second workflow): manuscript, expert packet, author brief, venue fit, handoff checklist; hostile package critic (NOT_READY on two procedural blockers, both cleared: m1–m6 dispositions recorded, package committed 7f5cc87 with gate run 37147070264 green). Level 9 → 11, `EXPERT_REVIEW_READY`, status awaiting_human.
