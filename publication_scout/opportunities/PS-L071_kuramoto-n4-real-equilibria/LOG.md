# PS-L071 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (claude/jolly-faraday-w0hui6)
- Did: high-ceiling probe (§8.5). Created folder; 30-min openness check (deep_dive.md §2); wrote exact verifier
  (Groebner/charpoly/Sturm) and independent Krawczyk + arb checks; reproduced MNMH 2016 Table I (16 real) exactly;
  built a numpy parameter-homotopy screener (12/12 agreement with exact counts); ran ~40 CPU-min of hill-climbing in
  four parameter spaces.
- Found: the lead's "14 = C(6,3)" is wrong (C(6,3) = 20) and >= 14 is prior art (F01). Certified 18 real equilibria
  at P = 0 with signed couplings (F02; contradicts MNMH's <= 16 conjecture; 18 was already reported numerically by
  Lindberg et al. 2020). Certified 16 with all couplings positive (F04). No 20 found (F03, null).
- Commits / CI: none (orchestrator commits).
- Next: exact P = 0 sextic analysis; novelty audit of F02/F04 (Lindberg thesis).

## 2026-10-03 (claude/jolly-faraday-4236np, randomized v1.3 draw, role finish-and-primary)
- Did: workflow `wf_93f5e8bd-c26` (A2 exact P = 0 analysis, A3 discriminant-aware CMA-ES search, novelty audit; one red
  team per attack) and `wf_4ab625ec-8c0` (statement-fidelity review; mechanism + K5 probe). Orchestrator re-ran the
  exact certificates and wrote an independent float sanity checker (verification/orchestrator_check/).
- Found: **F05** certified 20/20 real with all couplings positive (high-value signal, §9.6); **F08** integer family with
  20/20 real and its blow-up mechanism; **F06** exact P = 0 conic ∩ cubic reduction; **F07** positive couplings reach 18
  at P = 0 (refutes A2's class-0/4 conjecture). Negative: K5 probe reached 38 real (observed), below the published ≥ 40;
  A3's claim that every CMA run > 160 s found 20 was false (one 180 s run peaked at 18; red team). F02 is a certified
  verification of a known claim (novelty audit); F04 is superseded.
- Ladder 3 → 7 (see STATUS level history). Level 8 blocked on owner bibliographic tasks T1/T2/T4.
- Commits: fd5e8e57, a226eeab and this run's final commit; owner notified by push notification.
- Next: Part C (SPEC.md + minimal checker + CI gate on F05/F08), separate red team of F08, rigorous blow-up proof.
