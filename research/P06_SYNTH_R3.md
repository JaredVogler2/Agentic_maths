# P06 synthesis R3: the Tier-B target T2* (an (s,t)-preserving (n,2) Gog-Magog bijection)

Status: IN PROGRESS (resumed run, 2026-09-26 16:30 UTC). This note is written incrementally.
Owner files: `src/p06/synth/r3/`, `results/P06/synth/r3/`, this note. Nothing here is a bijection claim or
a novelty claim. Labels follow `prompts/00_VERIFICATION_PROTOCOL.md`.

## 0. Summary so far

* The killed run left code (W-frame, fibres, kappa, statistics, a local-move search) and
  `results/P06/synth/r3/fibres_k2.json`; it wrote no note. Its findings are re-checked below.
* **W-frame** (sec. 1): Gog(n,k) and Magog(n,k) are two subsets of ONE set W(n,k), and Krattenthaler's
  (s,t) has the SAME formula on both. VERIFIED_FINITE_RESULT for k <= 3, n <= 8 (set equality with
  the F1 generators), and a two-line proof (sec. 1).
* The s = 1 and t = 1 fibre recursions are the SAME W-operation on both families (sec. 2).
* **Five jointly equidistributed statistics** on (n,2) (sec. 3, EXPERIMENTAL_SIGNAL, n = 4..8).
* **Row-wise bubbling** (Krattenthaler's kappa read in the W-frame) is a product bijection that preserves
  four of the five statistics; it lands in Magog for 55% of Gog(7,2) (sec. 4).
