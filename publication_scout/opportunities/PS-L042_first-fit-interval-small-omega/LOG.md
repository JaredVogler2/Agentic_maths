# PS-L042 log

* 2026-10-03 session 1 (cut off by usage limit): literature/SOURCES.md; certificate checker; invariant checker;
  A1 SAT (w=3,k=8, P<=128 UNSAT with DRAT); A2 automaton; certificates w2k4, w3k7, w4k11 (+ shrunk w4k11_min);
  first w4k12 REJECT run (4,876,733 states). No status files written.
* 2026-10-03 session 2: re-ran certificate checker + controls on all four certificates (logs/cert_checks_20261003.log);
  wrote Lemma C with proof (deep_dive §3); re-ran ffauto with full alphabet for (2,5), (3,8), (4,12): REJECT,
  66 / 7057 / 4,876,733 states; check_invariant OK on all three (63 s for w=4); wrote independent
  ff_upper_bfs.py and ff_upper_bfs2.cpp: identical state counts; negative controls C1-C10 all as expected
  (logs/invariant_negative_controls_20261003.log); brief novelty re-check (WebSearch: FF(3)/FF(4)/Grundy phrasings;
  arXiv:2608.29603 abstract; Smith thesis still 404). Findings F01-F03, status files. Decision GO (finish).
  CPU used this session: about 10 CPU-minutes.


* 2026-10-03 Codex review (research/run-2026-10-03-codex-review): reviewed Lemma C; regenerated 66/7057/4876733-state unrestricted invariants; all passed. Added standard-library reproduction gate and independent lower-witness replay, repaired negative-control exit propagation and checker parsing. Retrieved Smith thesis and inspected relevant sections; no exact-value collision found in those sections. No ladder change. See expert_review/CODEX_REVIEW_2026-10-03.md.

* 2026-10-03 run claude/jolly-faraday-v7iv3b: level-8 novelty re-audit by substance + skeptic pass → PRIOR_ART_COLLISION: Gyárfás–Lehel 1988 (JGT 12, p. 223) state f(2)=4, f(3)=7, f(4)=11 without proof (F04). K1 met → status parked, role none, label PRIOR_ART_COLLISION; F03 novelty class → new proof of a known result. Added one-command gate verification/verify_publication.sh (9 stages, PASS locally in 5m25s), manifest.sha256, evidence JSON and .github/workflows/ps-l042-publication.yml. Owner decision needed on reframing.
