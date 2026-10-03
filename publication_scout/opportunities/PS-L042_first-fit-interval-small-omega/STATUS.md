# PS-L042 status

Track(s): P · Ladder level: 7 · Label: `PRIOR_ART_COLLISION` (statement; proof apparently first) · Status: parked · Role: none · Lead class
(brief §5.1): finite exact-value question with certificate route
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** Li-Wu 2012 talk slides (S2), slides 15-16: "FF(3) = 12 − 5 = 7",
"FF(4) ≥ 16 − 5 = 11", where FF(k) is the maximum number of colours First-Fit uses on interval graphs with clique
number k (over presentation orders). Question here: certify FF(3) <= 7, and decide whether FF(4) >= 12.

**Why an agent can win here (§5):** a written reduction (deep_dive.md §3, Lemma C) turns the question into finite
automaton reachability without length bound; exhaustive search + inductive-invariant certificate on one core.

**Strongest prior art (with inspection level):** Kierstead-Smith-Trotter 2016 (full text sections 1-2); Li-Wu 2012
slides (full text); Narayanaswamy-Babu 2008 (metadata). Smith 2010 thesis accessed in the Codex review; results/wall sections and conclusion inspected, no FF(4)=11 statement found there.

**Attack strategies:** A1 SAT on bounded-length walls: superseded (bounded only); A2 automaton reachability with
invariant certificate: done for w <= 4; A3 FF(5) via pruned/symmetric state space: not started. Ledger:
`work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** K1 a source already proving FF(4) = 11 -> F03 becomes rediscovery,
label PRIOR_ART_COLLISION, PARK. K2 a flaw in Lemma C or any disagreement between implementations -> FALSIFIED,
retract F02/F03. K3 no FF(5) progress in 2 work blocks -> finish the note at w <= 4.

**PRIOR ART (2026-10-03, F04): Gyárfás–Lehel, J. Graph Theory 12 (1988) p. 223, state "f(4) = 11" (and f(2) = 4, f(3) = 7) without proof. K1 met → PRIOR_ART_COLLISION, PARK. F02/F03 are now a certified proof of stated values (novelty class: new proof of a known result).** Former high-value signal (withdrawn): 2026-10-03, F03 (FF(4) = 11, believed not in the literature); next milestone:
human review of Lemma C + novelty re-audit (level 8).

**Evidence so far:** F01 (lower-bound certificates, `verification/certs/w*.json`, checker
`verification/check_ff_certificate.py`); F02 (FF(2)<=4, FF(3)<=7: invariants `verification/certs/invariant_w2k5.txt`,
`invariant_w3k8.txt`); F03 (FF(4)<=11: 4,876,733-state invariant, regenerable, checked by
`verification/check_invariant.c`; independent `verification/ff_upper_bfs2.cpp` agrees on the exact state count).
Logs: `verification/logs/`. Original implementation reviews used one model family; the Codex review adds a different family and fresh execution. Human review remains outstanding.

**Next gate:** owner decision under K1: PARK, or reframe as "first certified proof of f(4) <= 11, stated without proof in Gyárfás–Lehel 1988" (human MathSciNet/zbMATH check first). CI gate `verification/verify_publication.sh` + `.github/workflows/ps-l042-publication.yml` added 2026-10-03. Superseded: Expert review of Lemma C and broader novelty audit, including possible later Li-Wu work; Smith thesis access restored and relevant sections inspected; full local reproduction gate passed (see expert_review/CODEX_REVIEW_2026-10-03.md).

**Human-only items:** expert review of Lemma C and the novelty conclusion; any external contact or submission decision. No need to fetch the Smith thesis now.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | literature audit (SOURCES.md, deep_dive §2): FF(4) only known >= 11 |
| 2026-10-03 | 1 → 2 | lower-bound certificates re-checked (F01) |
| 2026-10-03 | 2 → 3 | exhaustive search REJECT for (3,8) and (4,12) |
| 2026-10-03 | 3 → 4 | negative controls on both checkers (logs/invariant_negative_controls_20261003.log, logs/cert_checks_20261003.log); separate red-team agent audited Lemma C line by line and found no error (red_team/RT_F02_2026-10-03.md) |
| 2026-10-03 | 4 → 5 | independent re-implementations (ff_upper_bfs.py, ff_upper_bfs2.cpp, closure_dump.py) reproduce exact state counts; the red team's own replicator (red_team/F02_replicator/rt_ff.cpp, different representation, plus a backward-fixpoint algorithm for w <= 3) reproduces (2,5), (3,8) and, run by the orchestrator, (4,12): 4,876,733 states, REJECT; (4,11) ACCEPT (red_team/RT_F03_2026-10-03.md) |
| 2026-10-03 | 5 → 6 | Lemma C written with proof (deep_dive §3) |
| 2026-10-03 | 6 → 7 | inductive-invariant certificates checked by check_invariant.c from the automaton definition (F02, F03) |


| 2026-10-03 | 7 → 7 | Codex proof audit, full regeneration/check, robust reproduction gate and targeted Smith-thesis inspection. No novelty or expert-review promotion. |
| 2026-10-03 | 7 → 7 | level-8 novelty re-audit: PRIOR_ART_COLLISION (Gyárfás–Lehel 1988 state f(4)=11 without proof; literature/NOVELTY_REAUDIT_2026-10-03.md, skeptic pass concurs); one-command CI gate added; K1 → parked |
