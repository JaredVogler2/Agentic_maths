# PS-L046 verification

* `check_histories_bruteforce.py`: independent check written from the definitions (no belief propagation). It runs
  the real vdBE growth process on Z^2 with adversarially biased samplers, enumerates the ε's of all tested vertices
  to get exact posteriors, and checks two things: that the parent belief lies in the certified box of A2, and that
  the children law dominates π_{1−p} at p = 0.4433. It prints how many histories it checked. Output:
  `check_histories_bruteforce.out`.
* Exact certificate: `../work/A2_certify_box.py NUM DEN` (exact Fractions; prints the containment and inequality
  counts). Output: `../work/A2_certify_box.out`.
* Controls: `../work/neg_control_eta.out` (deleting the diagonals breaks the vdBE check), and A2 at 0.5568 (not
  certified).
* `manifest.sha256`: hashes of the scripts and outputs as written on 2026-10-03.

## Added 2026-10-03 (level 5-6 step)
* `check_boxes_exact.py`: stand-alone exact checker (standard library + fractions only). It reads ONLY
  `../findings/F01_full-history-bound-0556788/certified_boxes_0556788.json` and checks conditions (C1)-(C6) of
  `../findings/F01_full-history-bound-0556788/PROOF_reduction.md` §5 without hulls or symmetry reduction. Output
  `check_boxes_exact.out`: both certificates PASS (218 containments and 599 domination inequalities each), and 4 of 4
  negative controls FAIL as they should (cert boxes at 0.556789, stored best-effort boxes at 0.556789, 36 of 36
  single-coordinate box shrinkings, adjacency without the diagonal). Runtime about 3 s.
* The certificate JSON is produced by `../work/A2b_export_boxes.py OUT.json` (heuristic float fixed point plus
  widening; only the written boxes matter).
* `FIDELITY.md`: statement-fidelity memo quoting vdBE Theorem 2.1 and its definitions (2.1)-(2.2).
* `manifest.sha256` was NOT updated for these files; see `new_files.sha256`.
