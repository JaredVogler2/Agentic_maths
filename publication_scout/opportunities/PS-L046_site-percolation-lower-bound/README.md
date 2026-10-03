# PS-L046 Rigorous lower bound for the square-lattice site percolation threshold

**Status:** active · **Track(s):** P · **Ladder level:** 5 · **Label:** `PROOF_DRAFT` · **Portfolio role:** none (GO queue; open §9.6 signal)

## The question
Raise the rigorous lower bound p_c^site(Z^2) > 0.556 of van den Berg & Ermakov (Random Struct. Alg. 8 (1996)
199–212), which has stood for 30 years. The numerical value is ≈ 0.59275. Every improvement must be certified by an
exact, independently checkable computation.

## Why it matters
It is a classical constant whose rigorous bracket [0.556, ≈0.663–0.667] is far wider than its numerical precision.
Rigorous bounds are cited in percolation texts and in the work that uses them (vdBE mention applications). A
certified method that scales with compute would also apply to other site thresholds.

## Why an agent can win here (§5)
The record comes from a hand-made local comparison (8 vertices, 13 inequalities). Its authors note that more
conditioning information would help but skipped it as too much work. Exact automated propagation of beliefs over
all histories costs seconds.

## Where things stand
* **2026-10-03 (v8tfe7):** p_c^site(Z²) ≥ 0.556788 (F01), above the 1996 record 0.556 (van den Berg–Ermakov; their method's exact value 0.5560829). Exact-rational certificate, self-contained stdlib checker, independent red-team certificate, full written reduction (Theorem A, PROOF_DRAFT). Small gain; the single-parent method tops out at 0.5567881 (F03). Needs a probabilist's review.
* **F01** (`PROOF_DRAFT`): p_c^site(Z^2) ≥ **0.556788**, certified in exact rationals. Method: the full-history
  version of the vdBE growth-process comparison. The history is a tree, so the posteriors are exact belief
  propagation; a box post-fixed point covers all reachable beliefs.
* **F02** (`REPRODUCED_BASELINE`): vdBE reproduced exactly; their method gives 0.5560829132.
* **F03**: the single-parent method is exhausted at 0.5567881. The L-lattice route has a ceiling of about 0.576
  (Monte Carlo). The exact BBW box route is infeasible.
* Strongest prior art: vdBE 1996 (full text). No later rigorous lower bound was found; Oberly–Wierman work on upper
  bounds only.

## Findings
| finding | label | one-line claim |
|---|---|---|
| [F01](findings/F01_full-history-bound-0556788/FINDING.md) | `PROOF_DRAFT` | p_c^site(Z^2) ≥ 0.556788 (exact-rational certificate + reduction lemma, unreviewed) |
| [F02](findings/F02_vdbe-0556-reproduced/FINDING.md) | `REPRODUCED_BASELINE` | vdBE table and bound reproduced; the method's exact value is 0.5560829132 |
| [F03](findings/F03_method-ceilings/FINDING.md) | `OBSERVED_PATTERN` | ceilings: single-parent 0.5567881; L-route ≈ 0.576 (MC); exact BBW infeasible |

## Next gate
1. Red-team the reduction lemma and redo the forward-citation check of vdBE.
2. A6: multi-parent / adaptive exploration with separator conditioning. Done when an exact certificate reaches
   ≥ 0.5575 within 3 work blocks; otherwise finish F01 as a short note or park.

Reproduce: `cd work && python3 A2_certify_box.py 443212 1000000`.
