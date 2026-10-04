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

## 2026-10-03 (claude/jolly-faraday-tnc5k0)
- Did: Part C steps C4–C6 for the headline F05 (+ F08 secondary). Wrote `verification/SPEC.md` (system from the
  definition, gauge, meaning of equilibrium/real, counting method in pseudocode); `verification/minimal_checker.py`
  (standard library only, no project imports: fraction-free Buchberger, full S-pair audit of the final basis, standard
  monomials, Krylov minimal polynomial + RUR, squarefree test, exact back-substitution of the RUR into all six
  equations, Sturm count + exact isolation); `verification/negative_controls.py` (controls, tamper tests, assumption
  audit, family stress); `verification/manifest.sha256` (17 files); `verification/verify_publication.sh` (named stages
  S0–S8, pinned sympy 1.13.3 / python-flint 0.7.1 / mpmath 1.3.0 / numpy 2.2.6 mandatory, evidence JSON, PASS last);
  `.github/workflows/ps-l071-publication.yml` (path-filtered); `expert_review/HANDOFF_CHECKLIST.md`.
- Found (F09): the stdlib checker gives F05 D = 20, squarefree, 20 real (~106 s); F08 N = 20, 18, 30: 20 real; N = 17:
  18; controls cand20_pos_den10000 16, F02 18, F04 16, third20_den1000 14 (all equal to the earlier records); F05 with
  b12 doubled: 10; dropped Groebner element and perturbed RUR rejected. A first draft spent 9.5 min on float-free
  Fraction bisection; replaced by integer-homogenised Sturm evaluation (no change to any count).
- Local gate run 2026-10-03: PS_L071_PUBLICATION_VERIFY_PASS in 678 s (4 CPUs shared; `verification/verify_publication_local_2026-10-03.log`).
- Ladder: stays 7. Commits / CI: none by this agent (orchestrator commits; CI green on GitHub not yet observed).
- Next: orchestrator push + check the CI run (level 9 condition); C0 harvest, C2/C3 written argument, F08 red team (C8).

## 2026-10-04 red team 2026-10-03c (Part C, independent agent)
- Attacked the F05 headline, the bijection and the dropped E4, F08 at N = 17/18/20/30, the local gate and F09. Used a fresh
  method with no project code: interval Krawczyk in angle variables (mpmath.iv) for the lower bound, and sympy F5B with a
  different variable order for the upper bound D = 20. Result: F05 has exactly 20 solutions, all real and simple. F08 at
  N = 18/20/30 has 20 real; at N = 17 it has ≥ 18 certified, and uncertified complex Newton finds 2 non-real. The manifest
  gives 17/17 OK, and the minimal checker rerun exits 0. arXiv:2603.05673 brings no new collision (already in the audit).
- All claims SURVIVE. No corrections; level 7 unchanged. Report: red_team/REDTEAM_2026-10-03c_partC.md; code:
  red_team/rt_2026-10-03c/.

## 2026-10-04 (claude/jolly-faraday-tnc5k0, orchestrator)
CI: `.github/workflows/ps-l071-publication.yml` ran green on GitHub (run 37165915448, commit `d2ca44ae`, push event). C6 satisfied on that commit; level stays 7 because level 8 (owner bibliographic checks T1/T2/T4) cannot be skipped. A later run (37167401494, merge commit `3bde2e24`) was in progress when this entry was written; see the daily report.

## 2026-10-04 finish run
Publication-facing short-note draft and pre-submission review packet added. The finite F05 theorem is deliberately separated from the still-unproved asymptotic blow-up mechanism. Ladder remains 7 because level 8 is the human primary-source bibliography gate; CI is already green and becomes usable immediately after that gate.
