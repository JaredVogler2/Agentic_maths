# Reproduction: FST 3-agent, 9-item instances (goods 39/40, chores 44/43)

- Source: Feige, Sapir, Tauber, "A tight negative example for MMS fair allocations", arXiv:2104.04977v2 (WINE 2021),
  §2 (goods, valuation matrices of agents R, C, U) and §6 (chores). Full text read 2026-10-03; PDF sha256
  9498f46d2f01c26e67501fe9ab68a9a41923ea0a56d98d8bcaf856969a7070a2 (not committed; arXiv licence).
- Instances transcribed into `verification/instances_fst.json` (items e1..e9 in row-major order).
- Implementation 1 (definition level): `verification/mms_exact.py`, plain `itertools.product` over all 3^9 = 19,683
  labelled assignments for each agent's MMS and over all 19,683 allocations, `fractions.Fraction` ratios.
  Output `verification/fst_repro.out`: goods MMS = [40, 40, 40], best ratio 39/40 (MATCH); chores MMS = [43, 43, 43],
  best ratio 44/43 (MATCH). Runtime 0.3 s, Python 3, no dependencies.
- Implementation 2 (different algorithm/language): `work/A1_soft_annealing/mms_sa.c` evaluator (recursive enumeration
  with item 0 pinned for MMS, integer cross-multiplication for ratios), run with 0 annealing time on the seeds:
  39/40 and 44/43 (see `work/SEARCH_LEDGER.md`, row R0). Not fully independent: same author/session (correlated).
- Negative controls: `verification/negative_controls.py` -> `negative_controls.out`: 12 random single-entry ±1/±2
  mutations all change the ratio (all become 1, i.e. an MMS allocation appears), and a wrong claim is rejected;
  14 controls, 14 rejected (red-team note 2026-10-04: the wrong-claim control is a tautological assert and
  does not exercise the verifier; count it as 12 substantive controls).
- Discrepancies: none. FST's own computer-assisted parts (Theorem 3 LP classes; 9-chore optimality) were not
  reproduced.
- Trust: strong enough to build searches on.
