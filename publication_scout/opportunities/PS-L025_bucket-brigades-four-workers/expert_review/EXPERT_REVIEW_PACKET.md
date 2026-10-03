# PS-L025 expert review packet: four-worker bucket brigades ordered from fastest to slowest

Date: 2026-10-03 (run `claude/jolly-faraday-ajtslt`). **Review this commit:** `fb14b7b05a5f66ac6c2f740d78891a5040545412`.
This is a **proposed new result pending independent expert review and bibliographic confirmation**. It is not peer
reviewed, not published, and no priority is claimed. All text, proofs and programs were produced by AI agents (instances
of one model family, Anthropic Claude) under the direction of Jared Vogler, who chose no problem and conceived no result
(`publication_scout/CONTRIBUTION_LOG.md`). **No human has yet checked the mathematics.**

**What we ask of you: please try to falsify the theorem** (§10). Reading time for the core argument (write-up Sections
2–8): about 30–40 minutes.

## 1. The exact claim

Model: the no-station bucket brigade of Alghouass–Driouch–Lagmah–Meunier [S1, Sec. 1.2] (arXiv:2604.17127v1): workers
1..n on [0,1], constant speeds v_i > 0, no overtaking, a caught-up worker moves at min(own speed, successor's current
speed), instantaneous walk-back with hand-off when worker n reaches 1 (immediate reset if x_n = 1). F is the reset map
on post-reset states x = (0, x_2, x_3, x_4). Gaps d_k = x_{k+1} − x_k (x_5 := 1); zero set Z; glue count g = |Z|.

> **Theorem A.** Let n = 4 and v_1 > v_2 > v_3 > v_4 > 0. For every initial state x there is a finite t_0 (the first time
> from which g(F^t x) is constant) such that F^{t_0}(x) lies on exactly one of: (1) the standard 4-cycle
> (0,0,0) → (1,1,1) → (0,1,1) → (0,0,1); (2) the balanced fixed point x* (then t_0 = 0, x = x*); (3) a 4-cycle O_1 with
> one zero gap; (4) a 4-cycle O_adj with two adjacent zero gaps; (5) a 2-cycle O_opp with two opposite zero gaps. All
> five exist for every such v (explicit rational closed forms). There is no other asymptotic behaviour.

> **Theorem A′.** The same for v_1 > v_2 ≥ v_3 ≥ v_4 with v_2 > v_4, except that O_adj exists only if v_3 > v_4 (at
> v_3 = v_4 it degenerates onto the standard cycle and no orbit ends in the adjacent class).

**Sharpness.** For v_1 > v_2 = v_3 = v_4 a continuum of non-isolated periodic orbits exists, so the analogue fails.

**Scope (statement-fidelity memo `red_team/STATEMENT_FIDELITY_2026-10-03.md`, verdict FAITHFUL_WITH_QUALIFIERS).** A
[S1, Thm 1.3]-type answer for **four workers, constant speeds, instantaneous walk-back, v_1 > v_2 ≥ v_3 ≥ v_4 with
v_2 > v_4**; excludes v_2 = v_3 = v_4 and v_1 = v_2; covers 1 of the 24 strict orderings plus two tie families; **no
measure or rate statements**. It is a partial answer to the question [S1, Sec. 3.3, p. 9]: "Describing the asymptotic
behavior of bucket brigades for four workers and more (still assuming constant velocities and instantaneous walk-balks)
seem to be a challenging open problem." (sic)

## 2. Why it appears new, and the strongest prior art

* **The question is posed as open** in [S1] (18 Apr 2026, v1 only as of 2026-10-03; p. 9 re-read 2026-10-03, pdf
  sha256 `cff74e21…c147924`). [S1] has 0 citing works in Semantic Scholar and OpenAlex (2026-10-03; OpenAlex by single-work cited_by_count only, its citing lists were blocked).
* **Strongest prior art.**
  * [S1, Thm 1.3]: the n = 3 analogue (fixed point, standard 3-cycle, one θ-cycle). Theorem A is its n = 4 analogue; the
    proof method (monotone glue count + expanding face return maps) is different from [S1]'s n = 3 case analysis.
  * Bartholdi–Eisenstein 1998 teaching note [S11] (and a 1996 two-picker simulation, bbwh.pdf): informal statement that
    with faster-to-slower sequencing "Eventually the faster workers will be constantly blocked by the slowest worker".
    This is case 1 of Theorem A (the outcome of all but 1 of 960 random starts in C5; no measure statement is proved), stated without proof, without exceptional orbits and without exact
    landing. **Please judge how much this folklore reduces the contribution.**
  * Bartholdi–Bunimovich–Eisenstein 1999 [S2]: n = 2, 3 in all orders, and the remark (Sec. 7, author preprint) that for lines of more than
    three workers "examples to the contrary are easily found" (putting the fastest worker last no longer guarantees
    convergence).
  * Childress 2005 NYU course notes [S12]: the reset map as a "chain of minima" for n workers (informal), and a numerical
    claim of chaos for n = 4 at non-monotone speeds. Nothing on decreasing speeds.
* **Searched (2026-10-03):** 371 citers of [S2]/[S3] on Semantic Scholar with abstracts screened; zbMATH Open (all
  bucket-brigade documents); Crossref; HAL; arXiv; Bartholdi's author directory (21 files); Lim's 2005 PhD thesis (full
  text); 17 web queries (incl. Japanese). Nothing states or proves an n ≥ 4 classification in a non-slowest-to-fastest
  order. Novelty class: **APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW** — apparently new; specialist bibliographic
  confirmation required (`literature/NOVELTY_REAUDIT_2026-10-03.md`).
* **Not checked (blocked or paywalled):** MathSciNet; Google Scholar "cited by"; OpenAlex citing lists; zbMATH cited-by;
  Bratcu–Dolgui 2005 survey (JIM 16(2)) and 2009 (IJPR 47(2)); Mînzu–Bratcu 2000 (Galati Annals); Bratcu–Mînzu 2001
  (IFAC) and Bratcu–Henrioud–Mînzu 2001 (ISATP); Armbruster 2004 chapter; Peters 2004; Hirotani et al. 2006, 2011; Hong
  2010 thesis; Armbruster–Gel–Murakami 2007. Full list with links: re-audit §5.

## 3. Proof skeleton

Logical structure: **proved lemmas + exact symbolic identities (C1–C4, C4T, each hand-expandable) ⇒ Theorems A, A′.**
Section numbers refer to `manuscript/THEOREM_A_WRITEUP.md`.

1. **Closed form (§2, Prop. 2.1).** z_4 = 1, z_i = min(x_i + r_i s, z_{i+1}), r_i = v_i/v_4, s = 1 − x_4; F(x) = (0, z_1,
   z_2, z_3). Existence and uniqueness of the blocked motion by a squeeze argument (no ODE theory, any positive speeds).
2. **Lemma 1 (§3).** Glue is never lost: Z(Fx) ⊇ rot Z(x). So g is non-decreasing, bounded by 3, eventually constant.
3. **Lemma 2 (§3).** If g(Fx) = g(x) then Z(Fx) = rot Z(x) and d' = M_Z d, an explicit linear "leader" map. Lemma 3 is the
   converse (positivity off rot Z ⇒ M_Z d is the true image).
4. **Face return maps (§4).** Four rotation classes for |Z| ≤ 2 (empty, one, adjacent, opposite; periods 1, 4, 4, 2).
   Characteristic polynomials on the direction space: χ_∅ = λ³ + r_3λ² + r_2λ + r_1; χ_1 = λ² − Tλ + D with
   T = 2r_1r_3 + r_2² − r_2r_3², D = r_1²r_2; χ_adj = λ − r_1r_3; χ_opp = λ + r_2.
5. **Lemma E_4 (§5).** All roots have modulus > 1 (direct Eneström–Kakeya argument for χ_∅; D > 1 and χ_1(±1) > 0 via
   explicit positive decompositions for χ_1; r_1r_3 > 1; r_2 > 1).
6. **Lemma 4 / Cor. 5 (§6).** A bounded orbit of an expanding affine map is its fixed point; hence once g is constant
   the orbit is *exactly* on the unique periodic orbit of its class (finite-time landing).
7. **Existence (§7).** Closed forms of the four exceptional orbits; every off-zero gap is a ratio of polynomials with
   explicit positive decompositions (also: nonnegative coefficients after r_3 = 1+γ, r_2 = r_3+β, r_1 = r_2+α).
8. **Conclusion (§8, §8A).** g* = 3 ⇒ standard cycle; g* ≤ 2 ⇒ exact landing on the class's orbit, which exists.

## 4. Exact computational dependency

The claim depends on the 8 files in `verification/manifest.sha256` (all verified OK at fb14b7b):

| file | sha256 |
|---|---|
| `manuscript/THEOREM_A_WRITEUP.md` | `416c65a323f6c776d246649257361b496e59ea70988510304c49be451478ebda` |
| `verification/theorem_a_certificates.py` | `6c6e8a13d247994dc8be1cac708f2c668e52dbd0cb31fc425adc37e6e67ad0c4` |
| `verification/verify_all.py` | `7407a53a2f5cf4cc7f1ccc562cfad1acb2177d64aed8202911c68a82739fcd11` |
| `verification/event_sim.py` | `fcd365f8646a4ab4ef1858b659a147d09b0fcd2ea09bfbd498f17dadf0a1d69d` |
| `verification/check_minimal.py` | `5737d93e108166693d59895eb9b0cd2148ec5299d01f7c0dbf508e2b9483e088` |
| `verification/SPEC.md` | `f48281fb985b0e63ccacb9346e79bea3b6faeaabece10dc3e814a9fde701fb19` |
| `verification/verify_publication.sh` | `89c84688e81c2b14b10622cfd746aef4e79d2bc52fa08be7d59164a8af2b45ca` |
| `work/A1_exact_reset_map/certified_cycles4.json` | `78d63b4855c64d8106c9bdbb8d5d5d5a4525422eaac9c3045991361ffe90974e` (F02 only, not used by Theorem A) |

What the computer certifies for the proof: C1 (11 face step maps), C2 (11 return-map characteristic polynomials), C3
(Lemma E_4 identities), C4 (exceptional orbits: fixed-point equations, 28 gaps, 44 positivity certificates, 7 hand
decompositions), C4T (70 tie-face certificates). Cross-checks against a definition-level event simulation: C0 (3000
resets), C5 (960 orbits, 4805 regime points, 4962 Lemma 1/2 steps), C5N (near ties), C5T (21 tie vectors), C6 (example);
C7 (5 planted errors rejected). All arithmetic is exact (sympy rationals / `fractions.Fraction`); no floating point.
`verification/SPEC.md` states each certified property from the definitions.

## 5. How to reproduce

```sh
git checkout fb14b7b05a5f66ac6c2f740d78891a5040545412
python3 -m pip install sympy==1.14.0 mpmath==1.3.0
bash publication_scout/opportunities/PS-L025_bucket-brigades-four-workers/verification/verify_publication.sh
```

About 30 s on one core; the last line is `PASS`. Stages: S0 dependency pins; S1 certificate script (26 asserted counts);
S2 `verify_all.py` (V1–V7); S3 `check_minimal.py` (standard library only, written from SPEC.md); S4 10 negative controls;
S5 manifest; S6 evidence JSON. A minimal hand-sized check: `python3 verification/check_minimal.py` (about 1 s).

## 6. Successful clean-checkout CI run

Workflow `.github/workflows/ps-l025-publication.yml` (GitHub-hosted `ubuntu-latest`, Python 3.11.16, pinned actions):

* run **37140337785** on `fb14b7b05a5f66ac6c2f740d78891a5040545412` — `success` (2026-10-03 17:23 UTC; log ends
  `runtime: 24s`, `PASS`); evidence artifact 11279974517 `ps-l025-verification-fb14b7b05a5f66ac6c2f740d78891a5040545412`,
  expires 2027-01-01. https://github.com/JaredVogler2/Agentic_maths/actions/runs/37140337785
* run 37138664416 on checkpoint `5238dbc8d26aa78e123ef3c5253e4fd1fbf693c3` — `success` (superseded: fb14b7b changed
  write-up wording after it).

Both conclusions were read with `gh run view` on 2026-10-03.

## 7. Frozen commit / tag

* **Theorem-artifact commit:** `fb14b7b05a5f66ac6c2f740d78891a5040545412`.
* **Tag `ps-l025-expert-review-v1`: not created; to be created by the owner** (the agent is not permitted to run git
  branch/tag operations in this run):

  ```sh
  git tag ps-l025-expert-review-v1 fb14b7b05a5f66ac6c2f740d78891a5040545412 && git push origin ps-l025-expert-review-v1
  ```
* **Later commits.** This packet, `AUTHOR_BRIEF.md`, `VENUE_FIT.md`, `HANDOFF_CHECKLIST.md` and `manuscript/MANUSCRIPT.md`
  are metadata/presentation files added after fb14b7b; none is in the manifest, and the manifest files are unchanged
  (`sha256sum -c verification/manifest.sha256` OK on 2026-10-03). Check with `git diff --stat fb14b7b <later commit>`.

## 8. Files to read, in order

1. This packet.
2. `manuscript/THEOREM_A_WRITEUP.md` §1–§8A (model, Prop. 2.1, Lemmas 1–4, face table, Lemma E_4, closed forms, proofs);
   §10 limitations; §11 tag table. This is the verified text.
3. `red_team/STATEMENT_FIDELITY_2026-10-03.md` — how the model and statement match [S1] (verbatim quotes of S1 §1.2,
   Thm 1.3, §3.3).
4. `verification/SPEC.md` — exactly what each computer check asserts.
5. `literature/NOVELTY_REAUDIT_2026-10-03.md` §3–§5 — closest prior art and blocked sources.
6. Optional: `manuscript/MANUSCRIPT.md` (journal-style presentation); `red_team/C8_BLIND_RECONSTRUCTION_2026-10-03.md`
   (blind re-derivation); `red_team/REFEREE_WRITEUP_2026-10-03.md` and `red_team/REFEREE_F07_2026-10-03.md` (AI
   referee reports); `findings/F01`–`F07`.

## 9. Known limitations

* **No human has reviewed the proof.** The proof, a blind reconstruction (C8) that did not read the proof, two hostile
  referee passes, the statement-fidelity check, the novelty audits and every checker were produced by AI agents of one
  model family. **Their agreement is correlated evidence**; a misreading of the model shared by all agents would not be
  caught.
* **The checkers are AI-written.** Three implementations (sympy certificates, event simulator, stdlib minimal checker)
  agree, but this is an algorithmic cross-check, not independent human verification. C1 recomputes Lemma 2's
  conclusion under the same rigid-phase hypothesis (it is not an independent test of the branch logic; C5(b)/(c) are).
* **Scope.** n = 4; one ordering class; v_2 = v_3 = v_4 and v_1 = v_2 excluded; no measure-zero statement for the
  exceptional basins; no bound on the landing time; n ≥ 5 only conditional (not claimed).
* **Bibliography.** MathSciNet and the paywalled Bratcu/Mînzu/Hirotani papers were not read (§2). The typical outcome (case 1)
  is informal folklore since 1998 [S11].
* **Model wording.** [S1] states the blocking rule in two wordings (1.2.1 vs 1.2.2); the write-up proves they coincide
  for non-increasing speeds. Please confirm this is the intended model.

## 10. Request: please try to falsify the theorem

A useful review names the first invalid inference, a definition mismatch, a computation you cannot reproduce, or a
prior-art collision. If you find none, please say which components you checked.

1. **Model.** Is the model in write-up §1–§2 exactly the no-station model intended in [S1, Sec. 1.2 and 3.3] (blocking
   rule, instantaneous hand-off, immediate reset when x_n = 1, post-reset initial states)? Is "fastest to slowest"
   (worker 1 fastest, at the start of the line) the reading you would expect?
2. **Prop. 2.1.** Is the uniqueness (squeeze) argument for the blocked motion valid for every absolutely continuous
   motion obeying the rules, and is the chain-of-minima closed form correct at simultaneous catch-ups and at s = 0?
3. **Lemma 2 (rigid phase).** Is it correct that when the glue count does not increase, every free worker stays strictly
   free up to the reset, so the map is the single linear map M_Z? (A tie that creates a new zero gap is supposed to
   increase g.) This is the step a reader is most likely to doubt.
4. **Exhaustiveness.** Are the four rotation classes (∅; one; adjacent; opposite) with |Z| ≤ 2, plus g = 3, really all
   cases, and is the period-p return map well defined for each?
5. **Lemma E_4.** Is the direct Eneström–Kakeya argument for χ_∅ and the χ_1(±1) > 0 argument for χ_1 complete, including
   the weak-inequality case of Theorem A′?
6. **Finite-time landing.** Is "a bounded forward orbit of an expanding affine map on the face is its fixed point"
   correctly applied (the orbit stays in the face for all later times by Lemma 2)?
7. **Existence.** Do the closed forms of O_1, O_adj, O_opp give genuine orbits of the true map (via Lemma 3), for every
   v in the class?
8. **Prior art.** Does any known result — in [S2], the Bratcu–Dolgui or Mînzu–Bratcu papers, Hirotani et al., an OR or
   dynamics thesis, or MathSciNet/zbMATH citers of [S2]/[S3] — already contain or imply this classification? How much
   does the 1998 folklore [S11] reduce the contribution?
9. **Computer-assisted part.** Is it acceptable that polynomial identities and positivity certificates are checked by
   sympy (they are also given in hand-expandable form), or should the paper present them differently?
10. **Venue and value.** Is this a publishable note on its own (and where: ORL, a dynamics journal, an applied OR
    journal), or should it wait for a measure-zero statement, more orderings, or n ≥ 5?

## 11. Suggested experts (found in the actual literature)

| person | why | source |
|---|---|---|
| Frédéric Meunier (printed in [S1]: "CERMICS, ENPC, Institut Polytechnique de Paris, Marne-la-Vallée, France"; listed last; corresponding-author status not checked) | posed the question; proved the n = 3 analogue; the most direct judge of fidelity and novelty, and may have n = 4 work in preparation | [S1] (affiliation as printed on arXiv html, fetched 2026-10-03) |
| Y. Alghouass, A. Driouch, M. Lagmah (printed in [S1]: "École polytechnique, Institut Polytechnique de Paris, Palaiseau, France") | co-authors of [S1]; know the n = 3 proof and its case analysis | [S1] |
| John J. Bartholdi III | co-author of the foundational paper [S3], of [S2] and of the folklore note [S11]; can say whether the n = 4 statement is known informally in the community | [S2], [S3], [S11]; author directory www2.isye.gatech.edu/~jjb (current affiliation not separately verified) |
| Donald D. Eisenstein | co-author of [S3], [S2], [S6], [S11] | same (affiliation UNVERIFIED) |
| Leonid A. Bunimovich | dynamical-systems co-author of [S2] (the n = 2, 3 dynamics); judge of the dynamical argument | [S2] (affiliation UNVERIFIED_FROM_MEMORY) |
| Dieter Armbruster | dynamics of bucket brigades with non-dominating speeds [S5]; a dynamical-systems/OR bridge | [S5] (affiliation UNVERIFIED; ASU repository listing seen in search snippets) |
| Yun Fong Lim | PhD thesis on generalizations of bucket brigades [N1]; [S6], [S8], [N11]; a student of the originating group (advisers Bartholdi and Eisenstein, per [N1]) | [N1], [S6] (current affiliation UNVERIFIED) |

No contact details beyond those printed in [S1] were collected. **Nobody has been contacted.**

## 12. Draft outreach email — NOT SENT (requires the owner's explicit authorisation; the owner must also decide the AI disclosure wording and whether to send at all)

> Subject: Four-worker bucket brigades, fastest to slowest — request for a critical reading
>
> Dear Professor Meunier,
>
> In your 2026 preprint with Y. Alghouass, A. Driouch and M. Lagmah (arXiv:2604.17127, Sec. 3.3) you describe the
> asymptotic behaviour of bucket brigades with four or more workers as a challenging open problem. I would be grateful
> for your critical opinion on a proposed partial answer.
>
> Claim (for four workers, constant speeds, instantaneous walk-back, v1 > v2 > v3 > v4): every orbit of the reset map
> lands, after finitely many resets, exactly on the standard 4-cycle or on one of four explicit exceptional periodic
> orbits (the fixed point, two 4-cycles and a 2-cycle), all of which always exist; the same holds for v1 > v2 ≥ v3 ≥ v4
> with v2 > v4, and fails at v2 = v3 = v4. The proof uses a monotone count of zero gaps and expansion of the face return
> maps. It makes no measure or rate statement and does not address other orderings or n ≥ 5.
>
> Important disclosure: the analysis, proofs, verification code and write-up were produced by AI systems, and so far
> only AI systems of the same family have checked them; no human expert has. I would like to know, before going
> further, whether you see an error, whether the result is already known to you, or whether you or your co-authors are
> working on it.
>
> A short packet (about 30 minutes of reading) and a one-command exact verification are available on request. I fully
> understand if you do not have time.
>
> With best regards,
> [owner's name and affiliation]

## 13. Status

Repository state after this packet: candidate for `EXPERT_REVIEW_READY` (see `HANDOFF_CHECKLIST.md` for the evidence
and the open human gates). That is not solved, not published, not peer reviewed and not priority-confirmed.
