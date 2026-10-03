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
