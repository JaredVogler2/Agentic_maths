# T2-R05 — IRDCS of every length n >= 17 with minimum modulus >= 3 (repository P05, MathOverflow Q2)

**take2 ID:** T2-R05 (= repository P05). **Queue:** `ACTIVE_PUBLICATION_WORKFLOW` (recommended by the audit of 2026-09-26).
take2 took over the publication workflow on 2026-09-26. The repository P05 session (branch
`claude/optimistic-euler-em45dv`) has been dormant since 2026-09-24, and its branch is merged. take2 does not edit
anything outside `take2/`.

**Last update:** 2026-09-26, about 12:00 UTC (post-referee housekeeping and LaTeX manuscript draft; see
"Post-referee fixes" below).

## Frozen problem statement
An IRDCS of length n is a finite set of congruences x = a_i (mod m_i) with pairwise distinct moduli m_i >= 2 such that
every x in [1, n] satisfies exactly one congruence and every congruence is satisfied by at least two integers of
[1, n] (Myerson-Poon-Simpson, Discrete Math. 309 (2009)). **Q2** (G. Myerson, MathOverflow 462981, answer 499017): is
there, for every n >= 17, an IRDCS of length n with minimum modulus m_1 >= 3? The question was still open on
MathOverflow on 2026-09-26.

## Status and labels (details in `AUDIT.md`, `REFEREE_2026-09-26.md`, `MANIFEST_H4.md`)
| result | label (2026-09-26) |
|---|---|
| **Main Theorem** (repository): an IRDCS with every modulus >= 3 exists for every n >= 17; with the n <= 16 enumeration, iff n = 11 or n >= 17. Conditional on the 351 certificates (H) (`research/P05_PROOF.md`) | **`PROOF_DRAFT`, `READY_FOR_EXPERT_REVIEW`** (take2 audit; the hostile referee concurs, verdict NO_ERROR_FOUND). Not `READY_FOR_SUBMISSION`. Novelty: `NO_PRIOR_ART_FOUND` in the sources searched up to 2026-09-26, hence **`NOVELTY_REQUIRES_EXPERT_REVIEW`** |
| (H): 351 certificate files, manifest `f0768e6c...ee6f8b` | `VERIFIED_FINITE_RESULT` (re-verified on 2026-09-26 by the audit's four checkers, the referee's two and `h4_manifest.py`) |
| **S11** (take2): an IRDCS with every modulus >= 4 exists for every n >= 17; for n >= 1, iff n >= 17. Lemma E (both lanes mod 2 lifted, an N3 cover on one and an M3 cover on the other) for n >= 217; one direct certificate for each 17 <= n <= 216 | **`PROOF_DRAFT`, `READY_FOR_EXPERT_REVIEW`** (referee: MINOR_ISSUES, bookkeeping only, no mathematical error; the issues were fixed on 2026-09-26, see below). Conditional on **(H4)**, 459 files, manifest **`b714ca56249e5a09366edb92cfc5ebdd08528b5498a3c19665119ba1e1c596eb`** (`MANIFEST_H4.md`). Novelty **`NOVELTY_REQUIRES_EXPERT_REVIEW`**. An expert may regard it as an immediate corollary of the N3/M3 families (finding F9). Moreover, the two-lane step itself is prior art: Emanuel 2011 §2.4.0.3 shows that an IRDCS with all moduli even and different from 2 is exactly two IRDCS with disjoint modulus sets on the odd and even positions, with a first example of length 66 (**`PRIOR_ART_FOUND`** for the step, found on 2026-09-26; credited in `paper/main.tex` Remark 4.4). No all-length statement was found |
| (H4) = N3 41..81 + M3 109..326 + one direct certificate with every modulus >= 4 for each 17 <= n <= 216 (192 stored P files and the 8 `cert_m4` files); 114 of the 459 files lie outside (H) | `VERIFIED_FINITE_RESULT` (referee's two checkers; `h4_manifest.py`; repository verifiers for the 8 `cert_m4` files) |
| Where Lemma E applies: E(n) is constructible for every n >= 217 from (H) alone, and for **195** <= n <= 215 with the extra files M3/98..107. It is not constructible at n = 216 (lanes 108, 108) or for n <= 194. (The audit row S11 said 196; the referee's F5 corrected it to 195.) This is a statement about the construction, not about non-existence | `VERIFIED_FINITE_RESULT` (referee C9, C10) |
| "Only if" of S11 and of the Main Theorem: no IRDCS for n <= 10 or 12 <= n <= 16; both IRDCS of length 11 contain modulus 3 | `VERIFIED_FINITE_RESULT` + **`PRIOR_ART_FOUND`** (MPS 2009; OEIS A123298; Emanuel 2011 Ch. 5). Cite it, do not present it as new |
| Every modulus divisible by 3, for 98..107 and all n >= 109 (269 files, manifest `a4a2362c...f9b664`) | `PROOF_DRAFT`; partial prior art (n = 129 by MPS 2007/2009 and n = 99 by Emanuel 2011 were known) |
| Characterisation "every modulus divisible by 3 iff n >= 98, n != 108" | `CONJECTURE`-grade. n = 108 rests only on solver agreement, with no archived certificate |

**Wording note (finding F6).** `AUDIT.md` §4 R12 says that CP-SAT found the 8 `cert_m4` certificates with status
"OPTIMAL". The model in `t2r05_min_modulus4_pilot.py` has **no objective**, so this is only CP-SAT's status for a solved
feasibility model ("feasible, status OPTIMAL, no objective"). The minimum moduli listed there (4, 5, 7, 10, 4, 13, 15,
28) are incidental and were not optimised.

**Referee report.** `REFEREE_2026-09-26.md` is the hostile referee report of 2026-09-26. It gives a verdict summary
(§0), re-derives the proof by hand (§1-§7, with Lemma E in §7), and describes its own implementation with checks C1-C18
(§8). It then attacks (H) (§9) and lists findings F1-F11 (§10) and the submission gaps (§11). Its code and logs are in
`referee_2026-09-26/`.

## Post-referee fixes (2026-09-26)
* **F2 (pinning).** (H4) is pinned in `MANIFEST_H4.md`: the recomputed manifest matches `b714ca56...96eb`, and the exact
  hashing convention and a coreutils one-liner are given.
* **F3.** The check that S11 follows from (H) alone for n >= 217 is the referee's C8/C11/C14; the orchestrator's
  `independent_check/` used the repository's base-first construction.
* **F4.** `certs_m4_v2/` holds header-fixed copies of the 8 `cert_m4` files (`"min_modulus": 4`,
  `"family_label": "P4"`, solver provenance). A re-run of the pilot's CP-SAT model reproduced all 8 class lists exactly.
  The originals are unchanged, and (H4) with the copies is (H4-v2) = `aaaf3d0a...a516`.
* **F5.** The range is 195..215, not 196..215 (see the table above).
* **F6.** The "OPTIMAL" wording is corrected in the note above.
* **F7, F8, F10.** These are handled in the manuscript (`paper/`): n = 11 is given by the explicit cover, the n <= 16
  non-existence is cited as prior art, and S11 is the headline with (H4) throughout.
* **Prior art for the two-lane step (new, 2026-09-26).** Emanuel's thesis §2.4.0.3 contains the decomposition behind Lemma E (see the S11 row). The manuscript credits it, and this strengthens F9.
* **F1, F9, F11.** No change. Human review, authorship/AI disclosure, the DOI archive and formalisation remain open;
  novelty stays `NOVELTY_REQUIRES_EXPERT_REVIEW`; the characterisation is not claimed in the manuscript.

`AUDIT.md` itself is unchanged except for a dated "post-referee fixes" note appended at its end.

Bottleneck: human-gated publication steps. These are expert review (G. Myerson), the authorship and AI-disclosure
decision, the certificate archive (DOI), and compiling and proofreading the LaTeX draft in `paper/` (no TeX toolchain
in this container). Secondary: certification of the n = 108 non-existence (only needed for the characterisation).

## Files
| file | contents |
|---|---|
| `AUDIT.md` | full take2 audit (Prompt2 §21): file map, labels, reproducibility, issues, literature (dated URLs), publishable parts, bottleneck, expected return, next steps; post-referee note at the end |
| `REFEREE_2026-09-26.md`, `referee_2026-09-26/` | hostile referee report and its code/logs (`referee_check.py`, `referee_extra.py`, `H4_manifest_lines.txt` = the 459 manifest lines of (H4)) |
| `independent_check/` | the orchestrator's independent check of S11 (`s11_check.py`, `small_enum.py`, logs) |
| `MANIFEST_H4.md` | the pinned finite hypothesis (H4) of S11: definition, manifest hash, exact hashing convention, reproduction, `certs_m4_v2` provenance, run log |
| `h4_manifest.py`, `h4_manifest.log` | recomputes the (H), 269-file M3 and (H4) manifests from the files, checks every file from the definition, writes `certs_m4_v2/` (`--write-v2`) |
| `certs_m4_v2/` | header-fixed copies of the 8 `cert_m4` certificates; `cpsat_rerun_2026-09-26.log` (CP-SAT provenance re-run), `verifier_runs_2026-09-26.log` (C/Python/Rust verifiers on the copies) |
| `paper/` | LaTeX manuscript draft (`main.tex`, amsart), `refs.bib` (verified entries only), `README.md` (scope decision, build notes, bibliography verification), the reference checker `check_h4.py` (30 lines, printed in Appendix A) with its mutation tests `check_h4_mutations.py`/`.log`, the syntax checker `check_latex.py`, and `PART_II_OUTLINE.md` (T2-R04 three-hits material as a possible Part II; a human decision) |
| `t2r05_independent_check.py` | take2's from-the-definition checker of all 622 certificates, the (H) and M3 manifests, and the fixed-rule construction from the (H) files only (standard library) |
| `t2r05_m3_lanes.c`, `t2r05_m3_lanes_L30.log` | SAT-free enumerator of all IRDCS of length L <= 30 (counts equal OEIS A123298) and the resulting M3(n) = empty decisions for n <= 90 |
| `t2r05_min_modulus4_pilot.py` | Lemma E construction check for n in [196, 3000] (the pilot's range; E(195) also exists, F5) and the CP-SAT search that produced `cert_m4/` |
| `cert_m4/nNNNN.json` | 8 certificates (n = 20, 22, 37, 79, 98, 104, 133, 190) with every modulus >= 4, accepted by the repository's C, Python and Rust verifiers with `--min-modulus 4`; unchanged originals, pinned by (H4) |
