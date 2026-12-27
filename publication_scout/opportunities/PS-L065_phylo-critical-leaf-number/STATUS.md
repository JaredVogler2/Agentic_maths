# PS-L065 status

> **Update · 27 December 2026.** The [Problem 08 manuscript](../../../problems/08-six-state-phylogenies/MANUSCRIPT.md) now proposes the exact threshold for every r ≥ 4 by an argument independent of the finite census. See the [dated log and checks](../../../problems/08-six-state-phylogenies/README.md). External proof and priority review are pending. The material below preserves the earlier project state.

Track(s): P · Ladder level: 3 · Label: `PROOF_DRAFT` · Status: active · Role: none (randomized pool) · Lead class:
finite combinatorics with computer-checkable base cases + structural induction
Responsible human: Jared Vogler · Conception record: n/a (track P)

**Frozen statement:** Li & Long, arXiv:2606.06905v1 (5 Jun 2026), define r-state as using at most r states and pose
Conjecture 7.1: for every r>=4, n_r=3r+1. Here the main target is n_6=19 (published lower bound n_6>=19).

**Current evidence:** F01-F06. Exhaustive positive certificates exist for every r=6 shape at n=19 (5,098),
n=20 (11,020), and n=21 (23,846). The n=21 result was already committed by an earlier 2026-10-03 run but omitted from
this card/status; the randomized 20:21 UTC run recovered and integrated it. Its separate definition-level verifier
confirmed 120 certificates and rejected 120 negative controls. Full second-pass verification of the entire n=21 census
is still pending.

**New structural reduction (F06, proof draft):** for n>=7 the close-cherry graph (distance <3 interior edges) is a
matching, so c cherries contain at least ceil(c/2) pairwise 3-separated cherries. Combining this with the
Long-Wang/Bordewich-Semple lifting lemmas gives the generic r-state induction step: if T has r-1 separated cherries and
the n-(r-1) case attains the Semple-Steel bound, then T does too. Thus for r=6 every tree with >=9 cherries reduces
n -> n-5; only <=8-cherry trees require a new special construction.

**Strongest prior art:** Li-Long 2026 full text; Long-Wang 2025 full text; Huber-Linz-Moulton-Semple 2024 full text;
Bordewich-Semple 2015 abstract only. Long-Wang Sec. 5.4-5.5 explicitly contains the r=5 instance (>=7 cherries leads
to four separated cherries and a four-leaf deletion induction). Same-day searches did not locate the general
2r-3-cherry statement, but novelty is UNVERIFIED until Bordewich-Semple 2015 and forward citations are read in full.

**Attack strategies:**
- A1 compute: exhaustive certificate search n=22,23, sharded and resumable; avoid another non-checkpointed monolithic run.
- A2 theory: **compression completed in F07**. The <=8-cherry class is exactly 12 reduced skeleton topologies with at most 13 positive-integer path-length parameters.
- A3 proof: use Long-Wang Lemmas 1-3 to construct five-edge characters on each compressed topology.
- A4 verification: hostile audit of F06 hypotheses and independent full census/certificate validation for base cases.

**Kill/reframe criteria:** prior-art settlement of n_6; failure of the <=8-cherry compression/construction after two
substantive theory blocks triggers a change of attack class or PARK; a certified non-definable n>=19 tree becomes a
high-value counterexample rather than a kill.

**Next gate:** complete n=22,23 in the compute lane AND solve/partition the **12 symbolic reduced-skeleton families** from F07. For each topology, derive a uniform five-cut-edge rule valid for all positive path lengths or a finite set of parameter inequalities/exceptions suitable for exact computation.

**Human-only items:** expert proof audit and any contact with the Long group. Nothing has been contacted or disclosed.

## Level history
| date | from → to | why |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness audit; S1 Conj. 7.1 open |
| 2026-10-03 | 1 → 2 | published boundaries/baselines reproduced (F01) |
| 2026-10-03 | 2 → 3 | new r=6 n=19,20 certified constructions (F02) |
| 2026-10-03 | 3 → 3 | F05 recovered n=21; F06 reduces >=9-cherry trees; S4 full prior-art audit completed; F07 compresses <=8-cherry trees to 12 symbolic skeleton families. Still no level 4 until adversarial proof/census verification. |
