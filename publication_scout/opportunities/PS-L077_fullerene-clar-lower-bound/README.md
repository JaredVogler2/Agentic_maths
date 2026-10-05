# PS-L077: Carr–Wang–Ye lower bound for the Clar number of fullerenes

**Question.** Is C(G) ≥ (v−20)/10 for every fullerene G on v vertices, with equality iff G has a non-trivial cyclic
5-edge-cut? This is Conjecture 2.6 as quoted by Graver & Hartung, MATCH 87 (2022) 629–644, from Carr, Wang & Ye,
Discrete Optim. 13 (2014) 49–54.

**Answer found (2026-10-03, computationally certified; F01 blindly replicated by an independent agent, ladder level 5; statement fidelity pending the original 2014 text).** No, as stated.
* Part (a) fails for 8 fullerenes, all with v ≤ 80: 44:38 (C = 2), 62:1824 (4), 68:6331 (4), 72:10482 (5),
  74:13295 (5), 74:13492 (5), 78:22010 (5), and icosahedral C80 80:31924 (C = 4 against the bound 6). See F01.
* The equality clause fails at every v = 40, 50, …, 100 (F02).
* For 82 ≤ v ≤ 112 every fullerene satisfies the bound (4 761 296 isomers), each with an independently checked
  Clar-cover witness (F03). At v = 110 only the (5,0) tube attains equality.
* The minimum Clar numbers per v were already published for n ≤ 84 (Fowler et al., ADAM 9 (2026) #P1.02, Table 1),
  but nobody connected them to the conjecture. Our contribution is a literature identification, a certified
  recomputation, and the extension to v ≤ 112 (4 892 495 isomers for 20 ≤ v ≤ 112).
* Side result: the Witek–Kang 2020 ZZ polynomial for 44:38 has a spurious x³ term (F04).

**Layout.**
* `lead.md`: lead record, quoted statement, §5 paragraph.
* `deep_dive.md`: prior-art audit, scores, decision.
* `STATUS.md`, `LOG.md`.
* `literature/NOTES.md`: sources with inspection levels; PDFs/text of the open-access ones.
* `work/buckygen/`: generator.
* `work/A1_cpsat/`: CP-SAT solver, all isomers v ≤ 70.
* `work/A2_cengine/`: C branch-and-bound + blossom sweep, v ≤ 112, with witness checks in `wcheck/`.
* `work/A3_spiral/`: canonical spirals for labels.
* `work/results/`: tables.
* `verification/`: independent verifiers, controls and their outputs.
* `findings/F01..F04`.

**Reproduce (from this folder).**
1. `make -C work/buckygen/buckygen-1.1`, then `gcc -O2 -o work/A2_cengine/clarbound work/A2_cengine/clarbound.c` and
   `gcc -O2 -o work/A3_spiral/spiralc work/A3_spiral/spiralc.c`.
2. `cd verification && python3 verify_clar_value.py claims_violators.json` (about 3 min) and `python3 controls.py`.
3. Sweep: `work/A2_cengine/run_witness.sh 82 84 … 112`.


## Publication direction — 2026-10-05

The preferred publication unit is a short **correction/literature-identification note**. The Clar minima themselves are already present in prior tables; the proposed contribution is the apparently unrecorded contradiction with the Carr–Wang–Ye lower-bound conjecture plus independent exact certification of the explicit counterexamples.

Canonical package:
- `HARVEST.md`
- `manuscript/CORRECTION_NOTE_DRAFT.md`
- `literature/CWY_STATEMENT_RECHECK_2026-10-05.md`
- `expert_review/PRE_SUBMISSION_REVIEW_PACKET.md`

The decisive C80 Ih example has Clar number 4 versus conjectured bound 6. Level remains 5 pending direct inspection of the original 2014 conjecture text and independent specialist review.
