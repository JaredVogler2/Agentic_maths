# F06 Red-team review of the written proof of F01 (cases 78 and 123): survives, with one minor text gap

Opportunity: PS-L075 · Date found: 2026-10-03 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` (an independent re-computation and hostile reading of F04/`manuscript/F01_proof.md`; correlated with the authors, being the same model family; not reviewed by a human) · Track(s): P

## Claim
A hostile referee, independent of the agents who wrote `manuscript/F01_proof.md`, tested all four parts of the
argument with new code. The code imports no project code.
1. **Statement fidelity: SURVIVES.**
   * The conjecture, definitions, case numbering, open status and radii of cases 78 and 123 match the primary
     sources: SoCG 2023 Conjecture 3; arXiv:2211.02905 (where it is numbered Conjecture 2); the thesis §5.1 and
     Thm 3.2; FHS21 Annexe A.
   * The radii were re-derived from the FHS21 coronas alone.
   * **Minor GAP:** S1 and S2 define density as a limsup over squares [−n,n]². The manuscript asserts, without proof,
     that this is ≤ δ⁺. A one-paragraph averaging argument closes the gap; it is given in the report.
2. **Upper bound (Lemmas 1–6, Theorem B): SURVIVES.**
   * No periodicity, boundary or completeness gap was found.
   * Lemma 4 was reproduced by an unpruned enumeration: 48,042 count vectors, a third angle formula, arb at 400 bits.
   * B₇₈ = 0.9102079224696123022210965… and B₁₂₃ = δ_T(123) = 0.9094548637038017570043791… were reproduced by an
     exact extreme-ray analysis of the incidence cone.
3. **Certificates: SURVIVES.**
   * α > β is certified independently in arb: δ − B = 1.3799094e-3 ± 3e-11 (case 78) and 1.9029814e-3 ± 2e-11
     (case 123).
   * The claimed minimal polynomials (degrees 16, 88, 4, 11) are irreducible, vanish at the independent balls, and
     isolate them. This is a consistency check only; the degrees are not re-proved.
4. **Competitor packings: SURVIVES.**
   * The packings were rebuilt from the prose of §4. They match the 30-digit tables to 4e-30 and have 15 contacts per
     cell.
   * An exact rational certificate that does not depend on any tangency identity (dilation 1+1e-9) gives densities
     ≥ 0.911587830013 and ≥ 0.911357843258.
   * The all-three-sizes variant holds at N = 9 / 8 and fails at N = 8 / 7.

Side observation (data, not about F01): with the same method, the csv density values of cases **49** (0.958895) and
**147** (0.922238) lie above the corona-incidence bound for those radii (0.917221 and 0.921270). Both csv rows are
provably internally inconsistent: their triangle counts contradict their own r-coronas. This matches the earlier red
team's F02 note.

Novelty class: no separate novelty. This finding is verification of F01/F04 (F01's class: *new result*).

## Evidence
`red_team/replication_F01proof/` contains these scripts, with outputs in `*_output.txt`, `rt3_*.json` and hashes in
`MANIFEST.sha256`:
* `rt3_radii_coronas.py`: radii from the coronas; unpruned enumeration.
* `rt3_bound.py`: incidence cone; B; β polynomials.
* `rt3_competitor.py`: construction; contacts; rational certificate; comparison; all-three-sizes; controls.
* `rt3_minpolys.py`: α polynomials.
* `rt3_enum_control.py`: enumeration negative controls.
* `rt3_soundness_all_cases.py`: the 164-case soundness control.

The report is `red_team/REDTEAM_F01_proof_2026-10-03.md`.

## Verification
* The checks used exact arithmetic (Fractions, sympy) and arb ball arithmetic at 400 bits.
* Objects checked:
  * 48,042 count vectors;
  * 8 extreme rays;
  * 1182 exact pair/translate checks;
  * 2 + 2 minimal-polynomial claims;
  * 164 cases in the soundness control.
* Negative controls: 12/12 rejected on the competitor certificate, 8/8 on the enumeration (radii shifted by
  1e-8 or 1e-6), and 2/2 on the polynomials.
* Soundness control: 162 of 164 cases give a bound ≥ their own δ_T. The 2 failures are defective csv rows.
* All evidence comes from the same model family as the reviewed work. No human has checked it.

## Caveats and open questions
* GAP-1c (density over squares) must be fixed in the manuscript text.
* Two items still depend on the literature: the existence of the ternary packings (needed only under the stricter
  reading of the hypothesis), and FHS21, which was read in its 2018 French arXiv version.
* The degrees of α and β are not independently proved.
* The Comput. Geom. 2023 journal version is still unread (G5, ladder 8).
* The 2026 survey (S4) was not re-read in this run.

## Provenance
Red team (hostile referee), run claude/jolly-faraday-8pbn9a, 2026-10-03. Sources fetched and read 2026-10-03:
arXiv:2211.02905v1, arXiv:1808.10677v2, the LIPIcs SoCG 2023 PDF, and the thesis PDF (pdftotext; downloads in a
scratch directory, not committed). Reproduce: `sh red_team/replication_F01proof/run_all.sh`. Disclosure status: private.

## Promotion
Not promoted. Recommendation for PS-L075: ladder level 7 after the §2 density edit to `manuscript/F01_proof.md`.
EOF
