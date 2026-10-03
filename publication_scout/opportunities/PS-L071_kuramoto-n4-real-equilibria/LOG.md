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
